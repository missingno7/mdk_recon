"""Seeded full-TU Watcom search. Search results are review material only."""
import argparse
import csv
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import difflib
from functools import lru_cache
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
from permute_build import Compiler, Expanded
import capstone
import cc
from common import BUILD, load_json, dump_json, sha256_bytes, sha256_file
import compare
import gate
import parked
import symbols
from permute_edits import catalogue, bounds


def workers(requested=None):
    """Default to 75% of logical CPUs, reserving two idle CPUs when possible."""
    cpus = os.cpu_count() or 1
    load = cpu_load(cpus)
    return max(1,min(requested or cpus*3//4,int(cpus*(1-(load or 0)))-2)), load


def cpu_load(cpus):
    load = None
    if sys.platform == 'win32':
        import ctypes as c
        def times():
            ticks = [c.c_ulonglong() for _ in range(3)]
            if not c.windll.kernel32.GetSystemTimes(*map(c.byref,ticks)):
                raise c.WinError()
            return [x.value for x in ticks]
        a = times()
        time.sleep(.2)
        idle,kernel,user = [b-x for b,x in zip(times(),a)]
        load = 1-idle/max(1,kernel+user)
    elif hasattr(os,'getloadavg'):
        load = os.getloadavg()[0]/cpus
    return load


@lru_cache(maxsize=256)
def instructions(data):
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    md.skipdata = True
    return [(data[a:a+n],m,parked.REG.sub('R',op)) for a,n,m,op in md.disasm_lite(data,0)]


def distance(x,y):
    """Align whole instructions. Cheap substitutions for allocator differences."""
    if x==y:
        return 0
    a,b = instructions(x), instructions(y)
    i = 0
    while i<min(len(a),len(b)) and a[i]==b[i]:
        i+=1
    a,b = a[i:],b[i:]
    while a and b and a[-1]==b[-1]:
        a.pop()
        b.pop()
    score = 0
    for op,l,r,u,v in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal':
            continue
        score += abs((r-l)-(v-u))*6
        for p,q in zip(a[l:r],b[u:v]):
            score += 1 if p[1:]==q[1:] else 3 if p[1]==q[1] else 6
    return score


@lru_cache(maxsize=1024)
def measure(want,got,prefix):
    mismatches = abs(len(want)-len(got))+sum(x!=y for x,y in zip(want,got))
    return mismatches,distance(want[prefix:],got[prefix:])


def metric(row):
    if 'want' not in row:
        return dict(cost=1000000,status=row['status'],size=row['size'])
    prefix = row['va']-row.get('diff_base',row['va'])
    n,d = measure(row['want'],parked.masked(row),prefix)
    cost = n+4*d+2*abs(len(row['want'])-len(row['got']))
    return dict(cost=cost,bytes_off=n,instructions=d,status=row['status'],size=row['size'],
                missing=len(row['missing']),raw=row.get('raw',False))


def assess(rows,target,control=None):
    if target not in {r['name'] for r in rows if 'want' in r}:
        raise ValueError('missing or unplaced target '+target)
    metrics = {r['name']:metric(r) for r in rows}
    strict = gate.accepted(rows)
    baseline = control or (metrics,strict)
    gate.protect(baseline[1],strict)
    if metrics.keys()!=baseline[0].keys():
        raise ValueError('public set changed')
    penalty = sum(max(0,metrics[n]['cost']-old['cost'])+
                  100*(old['status']=='RELOC_NORMALIZED' and metrics[n]['status']=='DIFF')
                  for n,old in baseline[0].items() if n!=target)
    r = next(r for r in rows if r['name']==target)
    score = metrics[target]['cost']+penalty
    return dict(score=score,penalty=penalty,strict=len(strict),closure=r.get('closure'),
                **metrics[target]),baseline


def object_key(data):
    """Cache key for a validated OMF, excluding THEADR and dependency paths/times."""
    i = 0
    kept = bytearray()
    while i < len(data):
        j = i+3+int.from_bytes(data[i+1:i+3],'little')
        dependency = data[i]==0x88 and data[i+3:i+5]==b'\x80\xe9'
        if data[i]!=0x80 and not dependency:
            kept.extend(data[i:j])
        i = j
    return sha256_bytes(kept)


def c_name(target):
    match = re.fullmatch(r'_(\w+)@\d+', target)
    return match[1] if match else target.removesuffix('_')


def opportunities(rows, target, claimed, baseline):
    return {r['name']:dict(va=f"{r['va']:08x}", size=r['size'], closure=r.get('closure'))
            for r in rows if r['status']=='STRICT' and not r.get('held')
            and r['name']!=target and r['name'] not in claimed and r['name'] not in baseline}


class Lane:
    def __init__(self,args,folder,compiler,ctx):
        self.compiler = compiler
        self.expanded = None
        self.args = args
        self.tu = args.tu
        if self.tu:
            gate.tu_path(self.tu)
        self.at = compare.placements(args.at,args.placements,self.tu)
        self.ctx = ctx
        if args.test_symbols:
            print('TEST ONLY - unproven bindings, ineligible for acceptance',flush=True)
            data = load_json(args.test_symbols)
            if data.get('test_only') is not True or data['oracle']!=self.ctx[0].name:
                raise ValueError('need test-only fixture for this oracle')
            for name,rec in data['symbols'].items():
                if rec['status']!='unproven':
                    raise ValueError('fixture binding must be unproven')
                symbols.bind(self.ctx[2],name,int(rec['va'],16))
                self.ctx[2].status.setdefault(name,'test-only')
        self.folder = folder
        self.profile = cc.profile('base')
        self.path = args.src.resolve()
        raw = self.path.read_bytes()
        self.crlf = b'\r\n' in raw
        self.src = raw.decode('latin1').replace('\r\n','\n')
        self.target = args.target
        self.name = args.function or c_name(self.target)
        self.cache = {}
        self.raw_cache = {}
        self.control = None
        self.counts = Counter()
        self.input = folder/'base'
        self.input.mkdir()
        (self.input/self.path.name).write_bytes(raw)
        for header in self.path.parent.glob('*.h'):
            shutil.copyfile(header,self.input/header.name)
        self.inputs = {p.name:sha256_file(p) for p in self.input.iterdir()}

    def encode(self,s):
        return (s.replace('\n','\r\n') if self.crlf else s).encode('latin1')

    def workspace(self,slot):
        # Watcom can change register allocation with cwd length. Match
        # cc.compile_one's cc/cXXXXXXXX relative to the run scratch root.
        depth = len(str(self.folder))-len(os.environ['MDK_SCRATCH'])
        return self.folder/str(slot).rjust(len('cc/cXXXXXXXX')-depth,'w')

    def prepare(self,initial):
        work = self.workspace('pp')
        try:
            path,err = self.compiler.compile(self,work,self.encode(self.src),True)
            if err:
                return err
            text = path.read_text('latin1')
            expanded = Expanded(self,text)
            path,err = self.compiler.compile(self,work,self.encode(text))
            if err or object_key(path.read_bytes()) != initial['object']:
                return err or 'preprocessed object differs'
            self.expanded = expanded
            return 'verified'
        except (ValueError,subprocess.TimeoutExpired) as exc:
            return str(exc)

    def build(self,item):
        index,s = item
        work = self.workspace(index)
        cached = self.expanded.apply(s) if self.expanded else None
        try:
            if self.control is None:
                obj = work/'unit.obj'
                p = self.profile
                rc,log = cc.compile_one(self.input/self.path.name,obj,p['flags'],p['install'],p['tool'],
                                        extra_include=(self.path.parent,),
                                        as_name=self.tu.removeprefix('src/') or None)
                if rc:
                    return None,log[:500],False
            else:
                obj,err = self.compiler.compile(self,work,self.encode(cached or s))
                if err:
                    return None,err,bool(cached)
        except subprocess.TimeoutExpired:
            return None,'timeout',bool(cached)
        return obj,sha256_file(obj),bool(cached)

    def evaluate(self,result):
        obj,raw,cached = result
        if cached:
            self.counts['preprocessed']+=1
        self.counts['compiles']+=1
        if not obj:
            self.counts['compile_errors']+=1
            return dict(error=raw)
        if raw in self.raw_cache:
            self.counts['duplicates']+=1
            return dict(self.raw_cache[raw],duplicate=True)
        try:
            mod = compare.object_module(obj)
        except ValueError as exc:
            if not self.control:
                raise
            self.counts['rejected']+=1
            return dict(error=str(exc),raw_sha256=raw)
        digest = object_key(obj.read_bytes())
        if digest in self.cache:
            self.counts['duplicates']+=1
            return dict(self.cache[digest],duplicate=True,raw_sha256=raw)
        try:
            rows = list(compare.Comparison(mod,*self.ctx,self.at,
                        self.tu,self.args.find or not self.at).reports())
            if not self.control and self.target not in {r['name'] for r in rows}:
                self.target+='_'
            if not self.control:
                row = next((r for r in rows if r['name']==self.target),None)
                self.changes = parked.diagnose(row)[1] if row else []
            grade,self.control = assess(rows,self.target,self.control)
            grade['opportunities'] = opportunities(rows,self.target,
                self.ctx[2].claims.get(self.tu,()),self.control[1])
        except ValueError as exc:
            if not self.control:
                raise
            self.counts['rejected']+=1
            grade = dict(error=str(exc))
        grade['object']=digest
        grade['raw_sha256']=raw
        self.cache[digest] = self.raw_cache[raw] = grade
        return grade

    def diff(self,s):
        path = self.args.src.as_posix()
        return ''.join(difflib.unified_diff(self.src.splitlines(True),s.splitlines(True),
                                             'a/'+path,'b/'+path))

    def replay(self,item):
        """Recheck the winner through the ordinary source/preprocessor gate."""
        folder = self.folder/'review'
        folder.mkdir()
        for header in self.input.glob('*.h'):
            shutil.copyfile(header,folder/header.name)
        path = folder/self.path.name
        path.write_bytes(self.encode(item.text))
        rows,stamp = gate.rebuild(path,self.tu,'base',self.ctx,self.at,self.args.find or not self.at)
        result,_ = assess(rows,self.target,self.control)
        if any(item.record[k]!=v for k,v in result.items()):
            raise ValueError('fresh replay disagrees with search')
        dump_json(folder/'receipt.json',dict(**stamp,tu=self.tu,test_only=bool(self.args.test_symbols),
                                            rows=compare.receipt(rows)))


@dataclass
class Entry:
    text: str
    steps: list
    record: dict

    def rank(self):
        r = self.record
        return (r['status']!='STRICT',r['score'],r['status']=='DIFF',len(self.steps),r['id'])


class Search:
    def __init__(self,lane,args):
        self.lane,self.args = lane,args
        self.rand = random.Random(args.seed)
        self.seen = set()
        self.beam = []
        self.reserve = []
        self.exact = []
        self.incidental = {}
        self.neighbours = []
        self.catalogue = lru_cache(maxsize=24)(lambda s:list(catalogue(s,lane.name)))

    def propose(self,n):
        batch = []
        for _ in range(n*40):
            if self.neighbours:
                e = self.neighbours.pop()
                s,steps = e.apply(self.lane.src),[e.label]
            else:
                start = self.rand.random()
                if start<.25:
                    parent = self.root
                elif start<.55 and self.reserve:
                    parent = self.rand.choice(self.reserve)
                else:
                    parent = self.rand.choice(self.beam)
                if len(parent.steps)>=7:
                    parent = self.root
                s,steps = parent.text,parent.steps.copy()
                for step in range(2 if self.rand.random()<.54 else 1):
                    try:
                        opts = self.catalogue(s)
                    except ValueError:
                        opts = []
                    if not opts:
                        break
                    e = self.rand.choice(opts)
                    s = e.apply(s)
                    steps.append(e.label)
            digest = sha256_bytes(s.encode('latin1'))
            if digest in self.seen:
                continue
            self.seen.add(digest)
            if gate.violations(s):
                continue
            batch.append((s,steps))
            if len(batch)==n:
                break
        return batch

    def accept(self,entry):
        r = entry.record
        if 'error' in r:
            return
        for name,extent in r.get('opportunities',{}).items():
            if name not in self.incidental:
                self.incidental[name] = dict(id=r['id'],elapsed=r['elapsed'],**extent)
        if r['status']=='STRICT' or r.get('opportunities'):
            (self.lane.folder/f"hit{r['id']}.diff").write_bytes(self.lane.encode(self.lane.diff(entry.text)))
        if r['status']=='STRICT':
            self.exact.append(r)
        if r.get('duplicate'):
            # A simpler expression of the same complete object is worth
            # retaining for review. Never displace the unchanged control.
            for i,old in enumerate(self.beam):
                if old.record['object']==r['object'] and old.steps:
                    if (len(entry.steps),len(self.lane.diff(entry.text))) < (len(old.steps),len(self.lane.diff(old.text))):
                        self.beam[i] = entry
                        self.beam.sort(key=Entry.rank)
                    break
        else:
            self.beam.append(entry)
            self.beam.sort(key=Entry.rank)
            del self.beam[self.args.beam:]
        # Keep even neutral source spellings as parents for coupled changes.
        if len(self.reserve)<48:
            self.reserve.append(entry)
        else:
            self.reserve[self.rand.randrange(48)] = entry

    def save(self):
        for i,item in enumerate(self.beam[:5]):
            (self.lane.folder/f'best{i}.diff').write_bytes(self.lane.encode(self.lane.diff(item.text)))
        dump_json(self.lane.folder/'summary.json',dict(
            **self.meta,elapsed=round(time.perf_counter()-self.start,3),counts=dict(self.lane.counts),
            unique_objects=len(self.lane.cache),baseline=self.root.record,
            best=[item.record for item in self.beam[:5]],exact=self.exact,incidental=self.incidental))

    def run(self,pool,count,load):
        lane,args = self.lane,self.args
        self.start = time.perf_counter()
        bounds(lane.src,lane.name)
        if gate.violations(lane.src):
            raise ValueError(gate.violations(lane.src))
        initial = lane.evaluate(pool.submit(lane.build,(0,lane.src)).result())
        if 'error' in initial:
            raise ValueError(initial['error'])
        self.root = Entry(lane.src,[],dict(id=0,steps=[],**initial))
        self.seen.add(sha256_bytes(lane.src.encode('latin1')))
        self.accept(self.root)
        self.neighbours = self.catalogue(lane.src).copy()
        self.rand.shuffle(self.neighbours)
        self.neighbours.sort(key=lambda e: e.label.startswith(('real zero','group ','separate loops','coordinate pair')))
        counts = Counter(e.label for e in self.neighbours)
        print(lane.target,'applicable edits',len(self.neighbours),dict(counts),flush=True)
        self.meta = dict(applicable=len(self.neighbours),edits=dict(counts),argv=sys.argv[1:],
                         profile=lane.profile,seed=args.seed,workers=count,load=load,
                         seconds=args.seconds,src=str(args.src),function=lane.name,
                         test_only=bool(args.test_symbols),inputs=lane.inputs,
                         target=lane.target,tu=lane.tu,placements=lane.at)
        dump_json(lane.folder/'peers.json',lane.control)
        self.save()
        print('baseline',self.root.record,flush=True)
        self.meta['preprocessing'] = pool.submit(lane.prepare,initial).result()
        if args.trace:
            from permute_trace import guided
            edits,info = guided(lane,args,self.start)
            self.meta['prediction'] = info
            self.neighbours.extend(reversed(edits))
        with ((lane.folder/'trials.jsonl').open('w') as log,
              (lane.folder/'diffs.jsonl').open('w') as diffs):
            while not (self.exact and args.stop):
                done = lane.counts['compiles']-1
                remaining = args.iterations-done if args.iterations else 8
                if remaining<=0 or (args.seconds and time.perf_counter()-self.start>=args.seconds):
                    break
                batch = self.propose(min(8,remaining))
                if not batch:
                    self.meta['exhausted']=True
                    break
                for j,result in enumerate(pool.map(lane.build,enumerate(s for s,_ in batch))):
                    s,steps=batch[j]
                    grade = lane.evaluate(result)
                    record = dict(id=done+j+1,steps=steps,elapsed=round(time.perf_counter()-self.start,3),
                                  source=sha256_bytes(lane.encode(s)),**grade)
                    print(json.dumps(record),file=log)
                    print(json.dumps(dict(id=record['id'],diff=lane.diff(s))),file=diffs)
                    self.accept(Entry(s,steps,record))
                log.flush()
                diffs.flush()
                if done%64==0 or (self.exact and self.exact[-1]['id']>done):
                    self.save()
        self.meta['search_seconds'] = round(time.perf_counter()-self.start,3)
        self.meta['fresh_review'] = False
        self.save()
        pool.submit(lane.replay,self.beam[0]).result()
        self.meta['fresh_review'] = True
        self.save()
        print('best',self.beam[0].record,'counts',lane.counts,'hits',len(self.exact),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('src',type=Path,nargs='?')
    parser.add_argument('target',nargs='?')
    parser.add_argument('--queue',type=Path,help='CSV with TU,name and optional src,function,seconds')
    parser.add_argument('--root',type=Path,default=BUILD/'perm',help='scratch parent under build/')
    parser.add_argument('--function',help='C identifier if target is a decorated OMF public')
    parser.add_argument('--tu',default='')
    parser.add_argument('--at',action='append',default=[])
    parser.add_argument('--find',action='store_true')
    parser.add_argument('--placements',type=Path)
    parser.add_argument('--test-symbols',type=Path)
    parser.add_argument('--jobs',type=int)
    parser.add_argument('--beam',type=int,default=10)
    parser.add_argument('--seed',type=int,default=1)
    parser.add_argument('--trace',type=Path,help='baseline stackslots trace.json')
    parser.add_argument('--home-ids',type=Path,help='JSON mapping local names to baseline master IDs')
    parser.add_argument('--samples',type=int,default=1000,help='trace-only proposal budget')
    parser.add_argument('--saved-bytes',type=int,default=0,help='saved bytes below EBP before locals')
    parser.add_argument('--iterations',type=int)
    parser.add_argument('--seconds',type=int)
    parser.add_argument('--stop',action='store_true',help='stop after first batch with a STRICT result')
    parser.add_argument('--out',required=True,help='fresh short directory name under build/perm')
    args=parser.parse_args()
    if bool(args.trace)!=bool(args.home_ids) or args.samples<=0 or args.saved_bytes<0:
        parser.error('use --trace with --home-ids, positive samples and nonnegative saved bytes')
    if args.queue:
        if args.src or args.target or args.trace or args.test_symbols or args.function or args.tu or args.at:
            parser.error('queue uses per-row sources, TUs and functions, no trace or fixture')
        if not args.seconds:
            parser.error('give --seconds as the per-function budget')
    elif not args.src or not args.target or args.src.suffix.lower()!='.c':
        parser.error('expected a C translation unit and target')
    if not args.root.resolve().is_relative_to(BUILD.resolve()):
        parser.error('scratch must be under build/')
    if not re.fullmatch('[a-zA-Z0-9_-]{1,14}',args.out):
        parser.error('use a short alphanumeric run name')
    if args.iterations is None and args.seconds is None:
        args.iterations=128
    if min(args.jobs if args.jobs is not None else 1,args.beam,args.seconds or 1,args.iterations or 1)<1 or args.seconds==0 or args.iterations==0:
        parser.error('budgets, beam and jobs must be positive')
    folder = args.root.resolve()/args.out
    folder.mkdir(exist_ok=False,parents=True)
    os.environ['MDK_SCRATCH']=str(folder)
    count,load = workers(args.jobs)
    compiler = Compiler(cc.profile('base'))
    ctx = gate.context(symbols.ledger())
    with ThreadPoolExecutor(count) as pool:
        def run(options,directory):
            search = Search(Lane(options,directory,compiler,ctx),options)
            search.run(pool,count,load)
        if not args.queue:
            run(args,folder)
            return
        with args.queue.open(encoding='utf-8-sig',newline='') as f:
            rows = list(csv.DictReader(f))
        if not rows or not {'TU','name'} <= rows[0].keys():
            parser.error('expected nonempty CSV with TU,name')

        def process(item):
            i,row = item
            directory = folder/f'q{i:03}'
            directory.mkdir()
            result = dict(directory=directory.name,target=row['name'],tu=row['TU'])
            try:
                options = argparse.Namespace(**vars(args))
                options.tu,options.target = row['TU'],row['name']
                options.src = Path(row.get('src') or options.tu)
                options.function = row.get('function')
                options.seconds = int(row.get('seconds') or args.seconds)
                if options.seconds<1 or options.src.suffix.lower()!='.c':
                    raise ValueError('expected positive seconds and C source')
                run(options,directory)
            except Exception as exc:
                result['error'] = str(exc)
                print(directory,repr(exc),file=sys.stderr,flush=True)
            return result

        # Controllers never compile on their own threads. Bound active lanes
        # so a long queue does not spend every budget waiting for a worker.
        with ThreadPoolExecutor(min(len(rows),count,max(2,(count+3)//4))) as controllers:
            results = list(controllers.map(process,enumerate(rows)))
        dump_json(folder/'queue.json',dict(workers=count,load=load,results=results))
        if any('error' in r for r in results):
            raise SystemExit(1)


if __name__=='__main__':
    main()
