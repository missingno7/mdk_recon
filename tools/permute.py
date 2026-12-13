"""Seeded full-TU Watcom search. Search results are review material only."""
import argparse
import csv
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from dataclasses import dataclass, replace
import difflib
from functools import lru_cache
import json
import os
from pathlib import Path
import random
import re
import tempfile
import subprocess
import sys
import time

sys.dont_write_bytecode = True
from permute_residue import residue
from permute_plan import Choices, orders, plausible, weight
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
    if match:
        return match[1]
    return target[:-1] if target.endswith('_') else target.removeprefix('_')


def source_name(src,target):
    name = c_name(target)
    if re.search(r'\b'+re.escape(name)+r'\s*\(',src):
        return name
    header = cc.SRC/'include'/'mac_names.h'
    if '#include "mac_names.h"' in src and header.exists():
        aliases = re.findall(r'^#define\s+(\w+)\s+'+re.escape(name)+r'\s*$',header.read_text('latin1'),re.M)
        if len(aliases)==1:
            return aliases[0]
    return name


def opportunities(rows, target, claimed, baseline):
    return {r['name']:dict(va=f"{r['va']:08x}", size=r['size'], closure=r.get('closure'))
            for r in rows if r['status']=='STRICT' and not r.get('held')
            and r['name']!=target and r['name'] not in claimed and r['name'] not in baseline}


@dataclass(frozen=True)
class ObjectBytes:
    data: bytes

    def read_bytes(self):
        return self.data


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
        self.profile_name = args.profile or ('msvc42' if self.tu=='src/movie/mve_player.c' else 'base')
        self.profile = cc.profile(self.profile_name)
        self.path = args.src.resolve()
        raw = self.path.read_bytes()
        self.crlf = b'\r\n' in raw
        self.src = raw.decode('latin1').replace('\r\n','\n')
        self.target = args.target
        self.name = args.function or source_name(self.src,self.target)
        self.cache = {}
        self.raw_cache = {}
        self.control = None
        self.counts = Counter()
        self.input=self.path.parent
        self.headers={p.name:p.read_bytes() for p in self.input.glob('*.h')}
        self.inputs={name:sha256_bytes(data) for name,data in self.headers.items()}
        self.inputs[self.path.name]=sha256_bytes(raw)

    def encode(self,s):
        return (s.replace('\n','\r\n') if self.crlf else s).encode('latin1')

    def temporary(self):
        # Same cwd length as cc.compile_one's cc/cXXXXXXXX. Independent
        # contexts also clean up failed workers whose results are never read.
        parent=Path(os.environ['MDK_SCRATCH'])/'cc'
        parent.mkdir(exist_ok=True)
        return tempfile.TemporaryDirectory(dir=parent,prefix='p')

    def source(self,work,text):
        for name,data in self.headers.items():
            (work/name).write_bytes(data)
        path=work/self.path.name
        path.write_bytes(self.encode(text))
        return path

    def prepare(self,initial):
        if self.profile_name!='base':
            return 'canonical driver'
        with self.temporary() as td:
            return self.expand(initial,Path(td))

    def expand(self,initial,work):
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
        _,s = item
        cached = self.expanded.apply(s) if self.expanded else None
        with self.temporary() as td:
            work=Path(td)
            try:
                if self.control is None or self.profile_name!='base':
                    obj = work/'unit.obj'
                    p = self.profile
                    rc,log = cc.compile_one(self.source(work,s),obj,p['flags'],p['install'],p['tool'],
                                            extra_include=(self.path.parent,),
                                            as_name=self.tu.removeprefix('src/') or None)
                    if rc:
                        return None,log[:500],False
                else:
                    obj,err = self.compiler.compile(self,work,self.encode(cached or s))
                    if err:
                        return None,err,bool(cached)
                data=obj.read_bytes()
                return ObjectBytes(data),sha256_bytes(data),bool(cached)
            except subprocess.TimeoutExpired:
                return None,'timeout',bool(cached)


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
        digest = object_key(obj.read_bytes()) if self.profile_name=="base" else sha256_bytes(obj.data[:4]+obj.data[8:])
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
                self.residue = residue(row) if row else dict(kind="unplaced")
                self.changes = parked.diagnose(row)[1] if row else []
            grade,self.control = assess(rows,self.target,self.control)
            if getattr(self.args,'model',False):
                from permute_model import score
                grade['decision']=score(next(r for r in rows if r['name']==self.target))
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
        """Recheck the winner and incidental claims through the source gate."""
        with self.temporary() as td:
            path=self.source(Path(td),item.text)
            rows,stamp=gate.rebuild(path,self.tu,self.profile_name,self.ctx,self.at,self.args.find or not self.at)
        result,_ = assess(rows,self.target,self.control)
        if any(item.record[k]!=v for k,v in result.items()):
            raise ValueError('fresh replay disagrees with search')
        peers=opportunities(rows,self.target,self.ctx[2].claims.get(self.tu,()),self.control[1])
        if peers!=item.record.get('opportunities',{}):
            raise ValueError('fresh replay disagrees on incidental hits')
        if (result['status']=='STRICT' and item.record['id']) or peers:
            dump_json(self.folder/f"hit{item.record['id']}.receipt.json",
                      dict(**stamp,tu=self.tu,test_only=bool(self.args.test_symbols),rows=compare.receipt(rows)))


@dataclass
class Entry:
    text: str
    steps: list
    record: dict

    history: tuple = ()

    def rank(self):
        r = self.record
        if 'decision' in r:
            return (r['status']!='STRICT',-r['decision']['position'],r['bytes_off'],
                    r['penalty'],len(self.steps),r['id'])
        return (r['status']!='STRICT',r['score'],r['status']=='DIFF',len(self.steps),r['id'])


def drop_factor(src,history,index):
    """Replay disjoint edits after dropping a variable-width edit.

    Positions in history refer to successive source versions. A later edit
    before the dropped range moves the range itself. A later edit after the
    range moves by the dropped length delta. Never guess inside the range.
    """
    kept=[]
    for j,(e,old) in enumerate(history):
        if j==index:
            start=e.start
            end=start+len(e.replacement)
            shift=len(old)-len(e.replacement)
            continue
        if j>index:
            if e.end<=start:
                start+=len(e.replacement)-len(old)
                end+=len(e.replacement)-len(old)
            elif e.start>=end:
                e=replace(e,start=e.start+shift,end=e.end+shift)
            else:
                return None
        if src[e.start:e.end]!=old:
            return None
        src=e.apply(src)
        kept.append((e,old))
    return src,tuple(kept)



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
        self.pending = {}
        self.kind = 'operand'
        self.plan = None
        self.phase = 'random'
        self.confirmed = None
        self.catalogue = lru_cache(maxsize=24)(lambda s:list(catalogue(s,lane.name)))

    def propose(self,n):
        batch = []
        tries = 0
        while len(batch)<n:
            if self.neighbours:
                parent = getattr(self,'model_parent',self.root)
                edits = self.neighbours.popleft()
            elif self.phase!='random' or tries>=40*n:
                break
            else:
                tries+=1
                start = self.rand.random()
                if start<.25:
                    parent = self.root
                elif start<.55 and self.reserve:
                    parent = self.rand.choice(self.reserve)
                else:
                    parent = self.rand.choice(self.beam)
                if len(parent.steps)>=7:
                    parent = self.root
                edits = []
                current = parent.text
                for _ in range(2 if self.rand.random()<.54 else 1):
                    try:
                        opts = self.catalogue(current)
                    except ValueError:
                        break
                    if not opts:
                        break
                    e = self.rand.choices(opts,[weight(self.kind,o.label) for o in opts])[0]
                    edits.append(e)
                    current = e.apply(current)
            s = parent.text
            history = []
            for e in edits:
                history.append((e,s[e.start:e.end]))
                s = e.apply(s)
            digest = sha256_bytes(s.encode('latin1'))
            if digest in self.seen:
                continue
            self.seen.add(digest)
            if gate.violations(s) or not plausible(parent.text,s):
                self.lane.counts['filtered']+=1
                continue
            self.pending[s]=(parent,tuple(history))
            batch.append((s,parent.steps+[e.label for e in edits]))
        return batch

    def phases(self):
        lane,args = self.lane,self.args
        if getattr(args,'model',False):
            from permute_model import observe, proposals, listed
            expanded = set()
            self.meta['predictions']=[]
            while not listed(lane.target,**getattr(args,'skip_keys',{})):
                if args.deadline and time.perf_counter()>=args.deadline:
                    break
                parents = sorted(self.beam+self.reserve,key=Entry.rank)
                parent = next((p for p in parents if p.record['id'] not in expanded
                               and len(p.steps)<7),None)
                if parent is None:
                    break
                self.model_parent=parent
                expanded.add(parent.record['id'])
                pred = dict(parent=parent.record['id'])
                try:
                    pred.update(observe(lane,parent))
                except subprocess.TimeoutExpired:
                    pred['error']='trace timeout'
                edits = list(proposals(parent.text,lane.name,parent.record['decision'],pred,
                                       self.catalogue(parent.text),self.plan if not parent.steps else None,
                                       args.choice_cap))
                if len(self.meta['predictions'])<64:
                    self.meta['predictions'].append(pred)
                if edits:
                    yield 'model',edits
            yield 'exhausted',[]
            return
        if args.choices_only:
            yield 'choices',list(self.plan.products(args.choice_cap))
            return
        if args.trace:
            from permute_trace import guided
            edits,info = guided(lane,args,self.start)
            self.meta['prediction'] = info
            yield 'trace',[(e,) for e in edits]
        ranked = orders(lane.src,lane.name,lane.residue)
        self.meta['orders']=len(ranked)
        self.meta['implicated']={e.start:h for e,h in ranked}
        yield 'orders',[(e,) for e,h in ranked]
        opts = self.catalogue(lane.src)
        moves = ('narrow scope','lift scope')
        yield 'scope',[(e,) for e in opts if e.label in moves]
        if self.plan:
            yield 'choices',list(self.plan.products(args.choice_cap))
        singles = [e for e in opts if e.label not in moves]
        self.rand.shuffle(singles)
        singles.sort(key=lambda e:-weight(self.kind,e.label))
        yield 'singles',[(e,) for e in singles]
        yield 'random',[]

    def confirm(self,entry,pool):
        if entry.record.get('status')!='STRICT' and not entry.record.get('opportunities'):
            return
        self.lane.counts['confirmations']+=1
        try:
            pool.submit(self.lane.replay,entry).result()
        except (ValueError,RuntimeError,subprocess.TimeoutExpired) as exc:
            entry.record['error']='confirmation failed: '+str(exc)
            self.meta.setdefault('failed_confirmation',[]).append(entry.record['id'])
            return
        if entry.record['status']=='STRICT' and not self.confirmed:
            self.confirmed=entry
            self.meta['confirmed']=entry.record['id']

    def reduce(self,pool,logs):
        """Remove one replayable factor at a time until no deletion wins."""
        winner = self.confirmed
        lane = self.lane
        self.phase='minimise'
        while len(winner.history)>1:
            for i in range(len(winner.history)):
                trial=drop_factor(lane.src,winner.history,i)
                if trial is None:
                    continue
                text,hist=trial
                factors=dict(e.names for e,_ in hist if e.label.startswith('choice '))
                if self.plan and not self.plan.allowed(factors):
                    continue
                if gate.violations(text) or not plausible(lane.src,text):
                    continue
                digest=sha256_bytes(text.encode('latin1'))
                source=sha256_bytes(lane.encode(text))
                steps=[e.label for e,_ in hist]
                if digest in self.seen:
                    # A simpler hit may have drained in the winning batch.
                    prior=next((r for r in self.exact if r.get('source')==source),None)
                    if prior:
                        winner=Entry(text,steps,prior,hist)
                        break
                    continue
                self.seen.add(digest)
                grade=lane.evaluate(pool.submit(lane.build,(0,text)).result())
                lane.counts['minimisation']+=1
                record=dict(id=lane.counts['compiles']-1,steps=steps,source=source,
                            phase=self.phase,elapsed=round(time.perf_counter()-self.start,3),**grade)
                candidate=Entry(text,steps,record,hist)
                self.confirm(candidate,pool)
                self.log(logs,candidate,winner,[winner.history[i]],removed=True)
                self.accept(candidate)
                if grade.get('status')=='STRICT' and 'error' not in record:
                    winner=candidate
                    break
            else:
                break
        return winner


    def log(self,logs,entry,parent,history,removed=False):
        r=entry.record
        t=dict(id=r['id'],parent=parent.record['id'],phase=self.phase,
               edits=[dict(family=e.label,start=e.start,end=e.end,names=e.names) for e,_ in history],
               delta=r['score']-parent.record['score'] if 'score' in r else None)
        if removed:
            t['removed']=True
        for key in ('elapsed','source','object','status','score','decision','bytes_off','cost','penalty','duplicate','error','opportunities'):
            if r.get(key) is not None and (key!='opportunities' or r[key]):
                t[key]=r[key]
        print(json.dumps(t,separators=(',',':')),file=logs)

    def accept(self,entry):
        r = entry.record
        if 'error' in r:
            return
        for name,extent in r.get('opportunities',{}).items():
            if name not in self.incidental:
                self.incidental[name] = dict(id=r['id'],elapsed=r['elapsed'],**extent)
        if (r['status']=='STRICT' and r['id']) or r.get('opportunities'):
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
        for i,item in enumerate(self.beam[:self.args.keep]):
            (self.lane.folder/f'best{i}.diff').write_bytes(self.lane.encode(self.lane.diff(item.text)))
        dump_json(self.lane.folder/'summary.json',dict(
            **self.meta,elapsed=round(time.perf_counter()-self.start,3),counts=dict(self.lane.counts),
            unique_objects=len(self.lane.cache),baseline=self.root.record,
            best=[item.record for item in self.beam[:self.args.keep]],exact=self.exact,incidental=self.incidental))

    def run(self,pool,count,load):
        """Yield stalled slices to the queue. Retain beam and dedup state."""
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
        self.kind=lane.residue['kind']
        counts = Counter(e.label for e in self.catalogue(lane.src))
        print(lane.target,self.kind,'applicable edits',sum(counts.values()),flush=True)
        self.meta = dict(permuter=4 if getattr(args,'model',False) else 3,
                         applicable=sum(counts.values()),edits=dict(counts),argv=sys.argv[1:],
                         profile=lane.profile,seed=args.seed,workers=count,load=load,
                         seconds=args.seconds,src=str(args.src),function=lane.name,
                         test_only=bool(args.test_symbols),inputs=lane.inputs,
                         target=lane.target,tu=lane.tu,placements=lane.at,residue=lane.residue,
                         slices=[],fresh_review=False,source_hash=lane.inputs[lane.path.name])
        if args.choices_only and not args.choices:
            raise ValueError('--choices-only requires a sidecar')
        if args.choices:
            self.plan=Choices(lane.src,self.meta['source_hash'],load_json(args.choices),lane.control[1])
        self.meta['protected']=lane.control[1]
        self.save()
        self.confirm(self.root,pool)
        if 'error' in self.root.record:
            raise ValueError(self.root.record['error'])
        if not self.confirmed and not getattr(args,'model',False):
            self.meta['preprocessing'] = pool.submit(lane.prepare,initial).result()
        self.phase=None
        last = 0
        best = self.root.record['score']
        reason = 'baseline' if self.confirmed else None
        slice_start = self.start
        with (lane.folder/'trials.jsonl').open('w') as logs:
            phases = self.phases()
            while not reason:
                if getattr(args,'model',False):
                    from permute_model import listed
                    if listed(lane.target,**getattr(args,'skip_keys',{})):
                        reason='regmatch1'
                        break
                if args.choices_only and self.phase=='choices' and not self.neighbours:
                    reason='choices'
                    break
                done = lane.counts['compiles']-1
                now=time.perf_counter()
                if args.deadline and now>=args.deadline:
                    reason='deadline'
                    break
                if args.iterations and done>=args.iterations:
                    reason='iterations'
                    break
                while not self.neighbours and self.phase!='random':
                    self.phase,edits=next(phases)
                    self.meta['phase']=self.phase
                    self.neighbours=deque(edits)
                    if self.phase=='exhausted':
                        reason='exhausted'
                        break
                    if args.choices_only:
                        break
                    if self.phase=='singles':
                        last=done
                if reason:
                    break
                if self.phase=='model':
                    # A trace can span a queue update or the wall deadline.
                    if listed(lane.target,**getattr(args,'skip_keys',{})):
                        reason='regmatch1'
                        break
                    if args.deadline and time.perf_counter()>=args.deadline:
                        reason='deadline'
                        break
                now=time.perf_counter()
                timed = args.seconds and now-slice_start>=args.seconds
                stalled = self.phase in ('singles','random') and done-last>=args.patience
                if timed or stalled:
                    reason='stagnation' if stalled else 'seconds'
                    self.meta['slices'].append(dict(reason=reason,trial=done))
                    if not args.deadline:
                        break
                    self.meta['stop_reason']=reason
                    self.save()
                    self.catalogue.cache_clear()
                    yield self.meta
                    slice_start=time.perf_counter()
                    self.start+=slice_start-now
                    last=done
                    reason=None
                    continue
                remaining = args.iterations-done if args.iterations else 8
                width = (1 if done<8 else 4) if self.phase=='orders' else 8
                if self.phase=='model':
                    width=1
                batch = self.propose(min(width,remaining))
                if not batch:
                    if self.phase!='random':
                        continue
                    reason='exhausted'
                    self.meta['exhausted']=True
                    break
                for j,result in enumerate(pool.map(lane.build,enumerate(s for s,_ in batch))):
                    s,steps=batch[j]
                    parent,history=self.pending.pop(s)
                    grade = lane.evaluate(result)
                    record = dict(id=done+j+1,steps=steps,phase=self.phase,
                                  elapsed=round(time.perf_counter()-self.start,3),
                                  source=sha256_bytes(lane.encode(s)),**grade)
                    entry=Entry(s,steps,record,parent.history+history)
                    self.confirm(entry,pool)
                    self.log(logs,entry,parent,history)
                    self.accept(entry)
                    if record.get('score',best)<best and 'error' not in record:
                        best,last=record['score'],record['id']
                logs.flush()
                if self.confirmed:
                    reason='confirmed'
                elif done%64==0:
                    self.save()
            self.meta['stop_reason']=reason
            self.meta['search_seconds'] = round(time.perf_counter()-self.start,3)
            if self.confirmed:
                winner=self.reduce(pool,logs)
                self.meta['minimal']=winner.record['id']
                self.beam=[winner]+[x for x in self.beam if x.record is not winner.record]
        self.save()
        if reason=='regmatch1':
            return self.meta
        pool.submit(lane.replay,self.beam[0]).result()
        self.meta['fresh_review'] = True
        self.save()
        print(lane.target,reason,lane.counts['compiles'],self.beam[0].record['status'],flush=True)
        return self.meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('src',type=Path,nargs='?')
    parser.add_argument('target',nargs='?')
    parser.add_argument('--queue',type=Path,help='CSV with TU,name and optional va,src,function,seconds,choices')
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
    parser.add_argument('--stop',action='store_true',help='compatibility flag, confirmation is now the default')
    parser.add_argument('--patience',type=int,default=64)
    parser.add_argument('--choices',type=Path)
    parser.add_argument('--model',action='store_true',help='WCC386 decision-guided search only')
    parser.add_argument('--choices-only',action='store_true',help='restrict search to the supplied products')
    parser.add_argument('--choice-cap',type=int,default=128)
    parser.add_argument('--minutes',type=float,help='queue campaign wall budget, recycle stalled rows')
    parser.add_argument('--profile',choices=('msvc42','base'))
    parser.add_argument('--keep',type=int,default=3)
    parser.add_argument('--clean',type=Path)
    parser.add_argument('--out',help='fresh short directory name under build/perm')
    args=parser.parse_args()
    if args.model:
        from permute_model import listed
        if args.trace or args.choices_only or args.profile=='msvc42' or args.tu=='src/movie/mve_player.c':
            parser.error('--model needs base profile without --trace or --choices-only')
        if args.target and listed(args.target):
            print('skipped regmatch1',args.target)
            return
    if bool(args.trace)!=bool(args.home_ids) or args.samples<=0 or args.saved_bytes<0:
        parser.error('use --trace with --home-ids, positive samples and nonnegative saved bytes')
    if args.clean:
        from permute_clean import clean_runs
        print(clean_runs(args.clean))
        return
    if not args.out or args.keep<1:
        parser.error('expected --out and positive --keep')
    if args.choices_only and args.trace:
        parser.error('choice-only search cannot use trace proposals')
    args.deadline=None
    if args.patience<1 or args.choice_cap<1 or (args.minutes is not None and
            (not args.queue or not 0<args.minutes<float('inf'))):
        parser.error('positive patience, choice cap and queue-only minutes required')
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
    version=4 if args.model else 3
    dump_json(folder/'summary.json',dict(permuter=version,state='starting'))
    count,load = workers(args.jobs)
    compiler = Compiler(cc.profile('base'))
    ctx = gate.context(symbols.ledger())
    with ThreadPoolExecutor(count) as pool:
        def search(options,directory):
            return Search(Lane(options,directory,compiler,ctx),options).run(pool,count,load)
        if not args.queue:
            next(search(args,folder),None)
            return
        with args.queue.open(encoding='utf-8-sig',newline='') as f:
            rows = list(csv.DictReader(f))
        if args.model and rows and {'family','measurement','va','TU','name'}<=rows[0].keys():
            from permute_model import blockers
            rows=list(blockers(rows))
            dump_json(folder/'queue.json',rows)
        if not rows or not {'TU','name'} <= rows[0].keys():
            parser.error('expected nonempty CSV with TU,name')
        start=time.perf_counter()
        if args.minutes:
            args.deadline=start+args.minutes*60
        results=[dict(directory=f'q{i:03}',target=r['name'],tu=r['TU'],reason='pending') for i,r in enumerate(rows)]
        sessions={}
        def process(i):
            row,result=rows[i],results[i]
            directory=folder/result['directory']
            try:
                keys=dict(alias=row.get('alias',''),va=row.get('va',''))
                if args.model and (listed(row['name'],**keys) or row['TU']=='src/movie/mve_player.c'):
                    result['reason']='regmatch1' if listed(row['name'],**keys) else 'unsupported profile'
                    return False
                if i not in sessions:
                    directory.mkdir()
                    options = argparse.Namespace(**vars(args))
                    options.skip_keys=keys
                    options.tu,options.target = row['TU'],row['name']
                    options.src = Path(row.get('src') or options.tu)
                    options.function = row.get('function')
                    if row.get('va'):
                        options.at=[options.target+'='+row['va']]
                        options.find=True
                    if row.get('choices'):
                        options.choices=Path(row['choices'])
                    options.seconds = int(row.get('seconds') or args.seconds)
                    if options.seconds<1 or options.src.suffix.lower()!='.c':
                        raise ValueError('expected positive seconds and C source')
                    sessions[i]=search(options,directory)
                try:
                    meta=next(sessions[i])
                    again=True
                except StopIteration as exc:
                    meta=exc.value
                    again=False
                result.update(residue=meta['residue'],reason=meta['stop_reason'],
                              slices=len(meta['slices']),confirmed=meta.get('confirmed'),
                              fresh_review=meta['fresh_review'])
                return again
            except Exception as exc:
                result.update(error=str(exc),reason='error')
                print(directory,repr(exc),file=sys.stderr,flush=True)
                return False

        # A stalled row goes to the back only in a timed campaign. A resumed
        # row keeps its source hashes, object cache, random state and beam.
        ready = deque(range(len(rows)))
        active = {}
        capacity = min(len(rows),count,max(2,(count+3)//4))
        with ThreadPoolExecutor(capacity) as controllers:
            while ready or active:
                while ready and len(active)<capacity:
                    i=ready.popleft()
                    if args.deadline and time.perf_counter()>=args.deadline and i not in sessions:
                        results[i]['reason']='unstarted'
                        continue
                    active[controllers.submit(process,i)]=i
                if active:
                    for future in wait(active,return_when=FIRST_COMPLETED).done:
                        i=active.pop(future)
                        if future.result():
                            ready.append(i)
                        else:
                            sessions.pop(i,None)
                dump_json(folder/'summary.json',dict(permuter=version,workers=count,load=load,results=results,
                          elapsed=round(time.perf_counter()-start,3)))
        if any('error' in r for r in results):
            raise SystemExit(1)


if __name__=='__main__':
    main()
