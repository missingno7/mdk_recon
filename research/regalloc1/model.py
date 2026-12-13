"""WCCD386 11.0, base profile, from repo root with python -B. See REPORT.md."""
import sys, os, json, struct, argparse
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'build/regalloc1'
sys.path.insert(0,str(HERE.parent))
from stackslots import predict as stack

def savings(blocks):
    totals = [sum(row[i]*20**min(5,row[0]) for row in blocks)&0xffffffff for i in (1,2)]
    return max(0,min(0xfffffffe,totals[0]-totals[1]))

def priorities(rounds):
    scores = {}
    for seq in rounds:
        for r in seq:
            if r['fresh'] or r['id'] not in scores:
                scores[r['id']] = savings(r['blocks'])
        visited = set()
        links = {r['id']:r['link'] for r in seq}
        for r in seq:
            if not (r['constant'] and r['fresh']):
                continue
            p = r['link']
            while p:
                scores[r['id']] = (scores[r['id']]+scores[p]) & 0xffffffff
                if p in visited:break
                p = links[p]
            visited.add(r['id'])
        bonus = max((scores[r['id']] for r in seq if r['constant'] and r['valid']),default=0)
        for r in seq:
            if r['fresh'] and not r['constant'] and scores[r['id']]:
                scores[r['id']] = (scores[r['id']]+bonus)&0xffffffff
        yield [dict(r,savings=scores[r['id']]) for r in seq]

def rank(items):
    return stack.shell(items, lambda a,b: a['savings']>b['savings'])

def interference(row):
    busy = copies = 0
    seq = row['range']
    src = seq[0][2] if seq and seq[0][0]==41 and seq[0][1]==-1 else 0
    for i,(op,d,x,live,active,zap,index) in enumerate(seq[1:],1):
        copies &= ~max(d,0)
        if d == -1:
            copies = max(x,0) if op==41 else 0
            if op==41:src = x
        if op==41 and x==-1:copies |= max(d,0)
        if op!=85:
            if i+1<len(seq) and (row['usage']&136 or seq[i+1][4]):
                busy |= zap | max(d,0)
            elif active and index:
                busy |= zap
        if active:busy |= live & ~copies
        if op in (42,55,85):copies = 0
    if row['constant'] and src>0:busy &= ~src
    return busy

def scratch(requests, legacy=False):
    pos = {}
    for r in requests:
        regs = tuple(r['choices'])
        if not legacy and 0 in regs:
            regs = regs[:regs.index(0)]
        i = pos.get(regs,0)
        for _ in regs:
            i = (i+1)%len(regs)
            if not (regs[i] & r['exclude']):
                pos[regs] = i
                yield regs[i]
                break
        else:yield 0

def schedule(ready, legacy=False):
    best = None
    for node in ready:
        ptr,cost,height,stall,num,line,prev,adjust,*refs = node
        if (not best or (cost,-height)<(best[1],-best[2]) or
                (cost,-height)==(best[1],-best[2]) and
                ((not legacy and refs and adjust & best[8]) or stall>best[3] or stall==best[3] and
                 ((line==prev and best[5]!=prev) or num>best[4]))):
            best = node
    return best[0] if best else None

def affinity(row,reg):
    full = row['width']
    score = 0
    for op,d,x,y in row['ir']:
        if op == 41:
            if (x == -1 and d in (reg,-2)) or (d == -1 and x in (reg,-2)):
                score += full
            elif d > 0 and d & reg:
                score += full//2
        else:
            args = (x,y)
            if (d == reg and -1 in args) or (d == -1 and reg in args):
                score += full//2
    return score

def colour(row):
    """Eligible after range exclusion, reservations and greed. 0 means no colour."""
    given = row['given']
    excluded = (interference(row)|row['reserved']) if 'range' in row else row['exclude']
    eligible = [r for r in row['choices'] if not (r & excluded) and
                not row.get('greed',{}).get(str(r),0)]
    winner = max(eligible, key=lambda r:(affinity(row,r),given & r == r), default=0)
    if winner and not row.get('needs') and 'saved' in row:
        charge = 2 if winner & row['saved'] and not winner & given else 0
        if row['constant']:
            value = row['savings']//20
            charge += 2*20**min(5,row['depth'])
        else:
            value = (row['savings']-row['penalty']) & 0xffffffff
        if value < charge:return 0
    return winner

def assign(leaves):
    given = 0
    for r in leaves:
        winner = colour(dict(r,given=given))
        yield r['name'],winner
        given |= winner

def predict(data,legacy=False):
    sorts = priorities(data['weight']) if 'weight' in data else data.get('sorts',[])
    return dict(order=[[c['name'] for c in rank(s)] for s in sorts],
                registers=list(assign(data.get('leaves',[]))),
                scratch=list(scratch(data.get('rover',[]),legacy)),
                schedule=[[schedule(step['ready'],legacy) for step in b] for b in data.get('sched',[])],
                homes=stack.predict(data['home'])[2] if 'home' in data else {})

def trace_first(row, leaves=(), rover=(), home=None):
    """Use a gate.rebuild public with got/want bytes. Returns None if unanchored.

    Permuter: anchor = trace_first(baseline, reg_events, rover_events, home_pass)
    Choice files: record anchor['want'] and the original source hash, then compare
    the instruction at that offset after each full TU build. Check peers separately.
    Trace inputs are optional. Pass the matching public's reg and rover ['events']
    lists and the full home pass from observe() in the same TU context.
    """
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    def decode(buf):
        return [(a,(m+' '+v).strip()) for a,_,m,v in md.disasm_lite(bytes(buf),0)]
    got,want = bytearray(row['got']),row['want']
    if len(got)==len(want):
        for offset in row.get('unknown',()):
            if 0<=offset<len(got):got[offset] = want[offset]
    return first_divergence(decode(got),decode(want),leaves,rover,home)

def first_divergence(got, want, leaves=(), rover=(), home=None):
    """Diagnostic only. Pass [(offset, Capstone text), ...] for both extents.

    Join optional trace lists by public. See trace_first for gate integration.
    Use the output as an anchor to review. Never score unaligned instructions,
    infer a unique IR owner from a register name, or use this as a match test.
    """
    import difflib, re
    names = 'eax edx ecx ebx esi edi ax dx cx bx si di al ah dl dh cl ch bl bh'.split()
    masks = dict(zip(names,[0x1000003,0x80000c0,0x4000030,0x200000c,0x10000100,
        0x20000200,3,192,48,12,256,512,2,1,128,64,32,16,8,4]))
    token = re.compile(r'\b(?:'+'|'.join(names)+r')\b|ebp - (?:0x[\da-f]+|\d+)')
    def shape(ins):
        return token.sub(lambda m:'HOME' if ' - ' in m[0] else 'REG',ins[1])
    def saves(seq):
        if [x[1] for x in seq[:2]]!=['push ebp','mov ebp, esp']:return 0
        end = 2
        while end<len(seq) and seq[end][1] in ('push ebx','push ecx','push edx','push esi','push edi','push eax'):
            end += 1
        return end
    gend,wend = saves(got),saves(want)
    seq = difflib.SequenceMatcher(None,list(map(shape,got)),list(map(shape,want)),autojunk=False)
    for i,j,n in seq.get_matching_blocks():
        for p,(g,w) in enumerate(zip(got[i:i+n],want[j:j+n])):
            if i+p<gend or j+p<wend:continue
            if g[0]!=w[0] and g[1].startswith('pop '):continue
            for k,(a,b) in enumerate(zip(token.findall(g[1]),token.findall(w[1]))):
                if a==b:continue
                d = dict(got=g,want=w,operand=k,old=a,new=b,shape=shape(w),
                         aligned_run=n,kind='home' if a.startswith('ebp ') else 'register')
                if d['kind']=='home':
                    if home is not None and gend and gend==wend:
                        homes = stack.predict(home)[2]
                        d['owners'] = [[key for key,loc in homes.items()
                                        if loc==4*(gend-2)-int(t[6:],0)] for t in (a,b)]
                else:
                    old,new = masks[a],masks[b]
                    d['leaves'] = []
                    for r in leaves:
                        if r.get('actual')!=old or new not in r['choices']:continue
                        busy = r.get('exclude',0)
                        d['leaves'].append(dict(name=r['name'],savings=r['savings'],
                            first=r.get('first'),last=r.get('last'),busy=bool(new&busy),
                            affinity=[affinity(r,x) for x in (old,new)]))
                    d['scratch'] = [i for i,x in enumerate(scratch(rover)) if x==old]
                return d
    return None

def observer(mode):
    from stackslots import trace
    class Watch(trace.Trace):
        def __init__(self):
            super().__init__()
            self.points = {'reg':(0x70915,0x7095a,0x70a42,0x6dd82),
                           'weight':(0x68994,0x68ec5,0x5288b,0x6dd82),
                           'sched':(0x7f5b8,0x7f66d,0x7f710,0x5562e),
                           'rover':(0x7dfd0,0x7e07b,0x7e076,0x555e4),
                           'cost':(0x52783,0x527fa,0x6dd82,0x68994),
                           'sort':(0x70d6e,0x70d73,0x70973,0x6dd82)}[mode]
            self.part = []
            self.current = None
            self.blocks = []
            self.sums = {}
        def name(self,p):
            if not p: return 'null'
            k = self.u(p+4)&255
            if k == 2:
                return f"t{self.u(p+36)}@{self.u(p+16)}/{self.u(p+8)}"
            if k == 3: return f"r{self.u(p+12)}"
            return 'class'+str(k)
        def conflicts(self,p):
            out = []
            while p:
                z = struct.unpack('<22I',self.read(p,88))
                out.append(dict(id=p,name=self.name(z[2]),savings=z[5],exclude=z[8],
                                flags=z[21]&65535,first=z[14],last=z[15]))
                p = z[0]
                if len(out)>20000:raise ValueError('bad list')
            return out
        def interval(self,z,t):
            # Compress the inputs needed for move scores. -1 denotes the tree owner.
            def op(p):
                if p in t[2:4]: return -1
                if not p:return 0
                if self.u(p+4)&255 == 3: return self.u(p+12)
                if self.u(p+4)&255 == 2 and self.u(p+40)&0x80000:return -2
                return 0
            ir,seq = [],[]
            bits = z[17:21]+z[16:17]
            p,block = z[14],z[3]
            for i in range(50000):
                ins = struct.unpack('<20I',self.read(p,80))
                code = ins[9]&255
                active = not any(bits) or any(x&y for x,y in zip(bits,ins[3:8]))
                if code == 0x55:
                    seq.append([code,0,0,ins[2],active,0,False])
                    if p == z[15]:break
                    block = self.u(block+44)
                    p = self.u(block+4)
                    continue
                count = ins[16]>>24
                d,x,y = op(ins[13]),op(ins[18]) if count else 0,op(ins[19]) if count>1 else 0
                dest = ins[13]
                indexed = bool(dest and self.u(dest+4)&255==4 and self.u(dest+12)==z[2])
                seq.append([code,-1 if dest==z[2] else max(0,d),-1 if ins[18]==z[2] else max(0,x),
                            ins[2],active,self.u(ins[12]+12),indexed])
                if code!=41:
                    if not count:x = op(0)
                    if code not in (1,2,5,9,10,11):y = op(0)
                if code == 41 or -1 in (d,x,y):ir.append([code,d,x,y])
                if p == z[15]:break
                p = ins[1]
            else:raise ValueError('range')
            return ir,seq
        def hit(self,c):
            pc = c.Eip-self.base
            if pc in (0x6dd82,0x555e4,0x5562e):
                self.rows.append(dict(events=self.part,after=True))
                self.part = []
                self.sums = {}
            elif mode=='weight' and pc==0x68994:
                self.blocks = []
                self.sums[c.Eax] = self.blocks
            elif pc == 0x68ec5:
                self.blocks.append([self.u(c.Edx+184),c.Eax,self.u(c.Esp+20)])
            elif pc == 0x68994 and not self.part:
                self.part.append(list(struct.unpack('<6I',self.read(self.base+0x9ffc4,24))))
            elif pc == 0x52783:
                self.part.append(dict(saved=c.Eax,reg=c.Edx,name=self.name(self.u(c.Ecx+8))))
            elif pc == 0x527fa:
                self.part[-1].update(value=c.Ebx,cost=c.Esi)
            elif pc == 0x7e076:
                self.ins = self.u(c.Eax+56)
                self.operands = [self.name(self.u(c.Eax+j)) for j in (52,72)]
            elif pc == 0x7dfd0:
                ptr = self.u(c.Esi)
                self.part.append(dict(index=(ptr-c.Edx)//4 if ptr else 0,
                    choices=list(struct.unpack('<8I',self.read(c.Edx,32))),
                    exclude=c.Ebx,ins=self.ins,operands=self.operands))
            elif pc == 0x7e07b and self.part and 'actual' not in self.part[-1]:
                self.part[-1]['actual'] = self.u(c.Eax) if c.Eax else 0
            elif pc == 0x7f5b8:
                self.part.append([])
                self.ready = []
            elif pc == 0x7f66d:
                p = self.u(c.Ecx+4)
                # When a tied candidate adjusts an index used by the incumbent,
                # a dependency can override stall priority. Model physical overlap.
                adjust = refs = 0
                dest = self.u(p+52)
                if self.u(p+68)&128 and dest and self.u(dest+4)&255==3:
                    adjust = self.u(dest+12)
                for arg in [dest]+[self.u(p+72+4*i) for i in range(self.u(p+64)>>24)]:
                    if arg and self.u(arg+4)&255==4:
                        arg = self.u(arg+12)
                    if arg and self.u(arg+4)&255==3:
                        refs |= self.u(arg+12)
                self.ready.append([c.Ecx,struct.unpack('<i',struct.pack('<I',c.Eax))[0],
                    self.u(c.Ecx+20),self.u(c.Ecx+16)&255,self.u(p+56),
                    self.u(p+62)&65535,self.u(c.Esp+20)&65535,adjust,refs])
            elif pc == 0x7f710:
                self.part[-1].append(dict(ready=self.ready,actual=c.Esi))
                self.ready = []
            elif pc == 0x5288b:
                group = []
                for r in self.conflicts(self.u(self.base+0x9ec78)):
                    k = r['id']
                    p = self.u(k+8)
                    group.append(dict(id=k,name=r['name'],blocks=self.sums.get(k,[]),
                        fresh=bool(r['flags']&2),valid=bool(r['flags']&8),
                        constant=self.u(p+4)&255==2 and bool(self.u(p+40)&0x1000000),
                        link=self.u(k+16)))
                self.part.append(group)
            elif pc == 0x70d6e:
                self.part.append(dict(before=self.conflicts(c.Eax)))
            elif pc == 0x70d73:
                self.part[-1]['actual'] = [x['id'] for x in self.conflicts(c.Eax)]
            elif pc == 0x70973:
                self.part.append([c.Esi,c.Eax])
            elif pc == 0x70915:
                z = struct.unpack('<22I',self.read(c.Edi,88))
                t = struct.unpack('<7I',self.read(self.u(c.Esp),28))
                rr = []
                for i in range(80):
                    reg = self.u(c.Ebx+4*i)
                    if not reg:break
                    rr.append(reg)
                ir,seq = self.interval(z,t)
                self.current = dict(name=self.name(z[2]),owner=self.name(t[2]),savings=z[5],
                    choices=rr,exclude=z[8]|self.u(c.Esp+8),given=self.u(self.base+0x9ec2c),
                    width=t[6],greed={},ir=ir,range=seq,needs=bool(self.u(c.Esp+24)&255),
                    reserved=self.u(c.Esp+8),usage=self.u(z[2]+24)&65535,
                    constant=self.u(z[2]+4)&255==2 and bool(self.u(z[2]+40)&0x1000000),
                    depth=self.u(z[3]+184),fast=bool(self.u(self.base+0x9ec89)&16),
                    penalty=self.u(self.base+0x9eee0),
                    flags=z[21]&65535)
                self.part.append(self.current)
            elif pc == 0x7095a:
                if c.Eax&255:self.current['greed'][str(c.Esi)] = c.Eax&255
            elif pc == 0x70a42 and self.current is not None:
                self.current['actual'] = c.Ebx
                self.current = None
    return Watch

def observe(src,rel,mode):
    from stackslots import trace
    old = trace.Trace
    try:
        if mode!='home':trace.Trace = observer(mode)
        return trace.observe(src,OUT,rel)
    finally:
        trace.Trace = old

def disassembly(obj):
    import compare,capstone
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    mod = compare.object_module(obj)
    pubs = sorted((i,o,n) for n,i,o,_ in mod.publics if i and compare.code(mod.segments[i]))
    result = {}
    for j,(i,o,n) in enumerate(pubs):
        end = pubs[j+1][1] if j+1<len(pubs) and pubs[j+1][0]==i else mod.segments[i].size
        result[n] = [f'{a:x} {m} {v}'.rstrip() for a,s,m,v in md.disasm_lite(bytes(mod.segments[i].data[o:end]),0)]
    return result


CASES = {
    'col_lut':('COL_Reset_',0x407f38,'reg',
        'Name the RHS pointer first to put the successor ahead of the destination at 81. Expect EBX for successor.'),
    'tr_alien':('destroy_alien_quiet_',0x43d7bc,'reg',
        'Declare arena before next to give arena the earlier ID at 43. Expect ESI for arena.'),
    'tr_alops':('find_jump_set_',0x460a6c,'rover',
        'Load n before best to occupy EBX at the second dword request. Expect ESI after skipping ECX and EBX.'),
    'draw_effect':('draw_effect_',0x40d6c0,'home',
        'Reuse fraction for the negated depth so it uses t15 at -8 locally (-16 EBP).')
}

def change(stem,s):
    if stem=='col_lut':
        return s.replace('i++)\n        nodes[i].child[0] = &nodes[i + 1];',
                         'i++) {\n        ColourNode *next = &nodes[i + 1];\n        nodes[i].child[0] = next;\n    }',1)
    if stem=='tr_alien':
        a,b = s.split('void destroy_alien_quiet(alien_data *alien)\n{',1)
        return a+'void destroy_alien_quiet(alien_data *alien)\n{'+b.replace(
            'alien_data *next;\n    arena_struct *arena;', 'arena_struct *arena;\n    alien_data *next;',1)
    if stem=='tr_alops':
        return s.replace('best = 999999;\n        for (n = room->nhot, h = room->hotlist;',
                         'n = room->nhot;\n        best = 999999;\n        for (h = room->hotlist;',1)
    if stem=='draw_effect':
        return s.replace('if (b->x < -b->z)','fraction = -b->z;\n            if (b->x < fraction)',1).replace(
            'if (b->y < -b->z)','if (b->y < fraction)',1)
    raise ValueError(stem)

def check(ctx,src,tu,name,va):
    import gate,parked
    rows,stamp = gate.rebuild(src,tu,'base',ctx,{name:va})
    r = next(z for z in rows if z['name']==name)
    out = {k:r.get(k) for k in ('name','size','status','problems','missing','provisional_placements')}
    out['sha256'] = stamp['source_sha256']
    out['strict_peers'] = sorted(z['name'] for z in rows if z['status']=='STRICT' and z!=r)
    if 'want' in r:
        out['extent'] = len(r['want'])
        offsets = [i for i,(x,y) in enumerate(zip(r['want'],parked.masked(r))) if x!=y]
        out['masked_differences'] = len(offsets) if len(r['want'])==len(r['got']) else None
        out['first_offsets'] = offsets[:12]
    return out

def application(ctx):
    import difflib
    results = {}
    for stem,(n,va,mode,expect) in CASES.items():
        tu = 'src/main/'+stem+'.c'
        p = Path(tu)
        s = p.read_text(encoding='latin1')
        edit = change(stem,s)
        assert s!=edit
        other = OUT/p.name
        other.write_bytes(edit.replace('\n','\r\n' if b'\r\n' in p.read_bytes() else '\n').encode('latin1'))
        out = dict(prediction=expect,edit=''.join(difflib.unified_diff(s.splitlines(True),edit.splitlines(True),tu,'trial')))
        for label,source in (('before',p),('trial',other)):
            row = check(ctx,source,tu,n,va)
            data = observe(source,tu[4:],mode)
            assert len(data['publics'])==len(data['passes'])
            i = [pub for off,pub in data['publics']].index(n)
            part = data['passes'][i]
            row['asm'] = disassembly(OUT/'plain.obj')[n]
            if mode=='reg':
                row['leaves'] = [[r['name'],r['savings'],r['exclude'],colour(r),r['actual']] for r in part['events']]
                ss = observe(source,tu[4:],'sort')['passes'][i]['events']
                row['conflicts'] = [[[r['name'],r['savings']] for r in z['before']] for z in ss if isinstance(z,dict)]
            elif mode=='home':
                row['locations'] = stack.predict(part)[2]
                row['actual'] = {stack.key(a):a['loc'] for a in part['after'] if a['loc']<0 and not a['flags']&2}
            else:
                row['rover'] = part['events']
                row['predicted'] = list(scratch(part['events']))
            out[label] = row
        out['lost'] = sorted(set(out['before']['strict_peers'])-set(out['trial']['strict_peers']))
        results[stem] = out
        (OUT/'apps.json').write_text(json.dumps(results))
        print(stem,row['status'],row['size'],row.get('masked_differences'),out['lost'],flush=True)
    return results


HELD = ['main/memblock.c','main/demo.c','share/readbin.c','main/bni.c','main/timer.c',
        'main/interbsp.c','main/gf_text.c','main/streamer.c','share/derivs.c','main/fade.c']
FINAL = ['main/strmatch.c','share/gifwrite.c','main/optmouse.c','share/cyl_coll.c']

def collect(source,rel):
    """Separate hardware-stop passes, each checked against an ordinary complete OMF."""
    data = {}
    for mode in ('reg','sort','cost','home','rover','sched','weight'):
        run = observe(source,rel,mode)
        code = disassembly(OUT/'plain.obj')
        if not data:
            data = {n:dict(asm=v) for n,v in code.items()}
        if len(run['passes'])!=len(code) or code!={k:v['asm'] for k,v in data.items()}:
            raise ValueError(f'pass alignment failed {rel} {mode}')
        for name,p in zip(data,run['passes'],strict=True):
            data[name][mode] = p if mode=='home' else p['events']
    return data

def prepare(r):
    leaves = r['reg']
    costs = [v for v in r['cost'] if isinstance(v,dict)]
    masks = set(v['saved'] for v in costs)
    assert len(masks)<=1
    for v in leaves:v['saved'] = next(iter(masks),0)
    return dict(leaves=leaves,rover=r['rover'],home=r['home'],sched=r['sched'],weight=r['weight'],
                sorts=[v['before'] for v in r['sort'] if isinstance(v,dict)])

def inputs_only(r):
    p = prepare(r)
    home = p['home']
    return dict(weight=p['weight'],
        leaves=[{k:v for k,v in row.items() if k not in ('actual','given','exclude')} for row in p['leaves']],
        rover=[{k:v for k,v in row.items() if k not in ('actual','index')} for row in p['rover']],
        sched=[[dict(ready=s['ready']) for s in b] for b in p['sched']],
        home={k:home[k] for k in ('before','initial','bias','flip','references','single','intervals')})

def measure(r,legacy=False):
    inputs = prepare(r)
    leaves = r['reg']
    out = predict(inputs,legacy)
    assert predict(inputs_only(r),legacy)==out
    predicted = [k for n,k in out['registers']]
    regs = [v['actual'] for v in leaves]
    trial = {}
    def metric(k,got,want):
        assert len(got)==len(want)
        trial[k] = [sum(a==b for a,b in zip(got,want)),len(got)]
    metric('leaves',predicted,regs)
    metric('assigned',[a for a,b in zip(predicted,regs) if b],[b for b in regs if b])
    metric('rejected',[a for a,b in zip(predicted,regs) if not b],[b for b in regs if not b])
    multi = [i for i,v in enumerate(leaves) if sum(not (k&v['exclude'] or str(k) in v['greed']) for k in v['choices'])>=2]
    metric('multiple',[predicted[i] for i in multi],[regs[i] for i in multi])
    metric('masks',[interference(v)|v['reserved'] for v in leaves],[v['exclude'] for v in leaves])
    metric('first',[next((k for k in v['choices'] if not (k&v['exclude'] or str(k) in v['greed'])),0) for v in leaves],regs)
    metric('greed_off',[colour(dict(v,greed={})) for v in leaves],regs)
    metric('affinity_off',[colour(dict(v,ir=[])) for v in leaves],regs)
    metric('given_off',[colour(dict(v,given=0)) for v in leaves],regs)
    metric('worth_off',[colour(dict(v,needs=True)) for v in leaves],regs)
    used = 0
    prior = []
    for k in predicted:
        prior.append(used)
        used |= k
    metric('given',prior,[v['given'] for v in leaves])
    metric('scratch',out['scratch'],[v['actual'] for v in r['rover']])
    weighted = list(priorities(inputs['weight']))
    estimates = []
    for group,seq in zip(weighted,inputs['sorts'],strict=True):
        assert [x['name'] for x in group]==[x['name'] for x in seq]
        estimates.append([dict(x,id=y['id']) for x,y in zip(group,seq)])
    metric('savings',[v['savings'] for s in estimates for v in s],
           [v['savings'] for s in inputs['sorts'] for v in s])
    metric('sorts',[[v['id'] for v in rank(s)] for s in estimates],
           [s['actual'] for s in r['sort'] if isinstance(s,dict)])
    metric('stable', [sorted(s,key=lambda v:-v['savings']) for s in inputs['sorts']],
           [rank(s) for s in inputs['sorts']])
    expected_scores = [s for s in r['sort'] if isinstance(s,list)]
    scores = [[k,affinity(v,k)] for v in leaves for k in v['choices']
              if not (k&v['exclude'] or str(k) in v['greed'])]
    metric('scores',scores,expected_scores)
    h = r['home']
    metric('home_sort',[stack.homes(h)],[h['sorted']])
    metric('rough',[stack.shell(l,stack.rough) for l in h['rough']],h['rough_sorted'])
    actual = {stack.key(v):v['loc'] for v in h['after'] if v['loc']<0 and not v['flags']&2}
    keys = sorted(set(actual)|set(out['homes']))
    metric('homes',[out['homes'].get(k) for k in keys],[actual.get(k) for k in keys])
    metric('frames',[stack.predict(h)[1]],[h['frame']])
    seq = [(s,k) for block,pr in zip(r['sched'],out['schedule']) for s,k in zip(block,pr)]
    for tag,minsize in [('scheduler',1),('contested',2),('all_steps',0)]:
        metric(tag,[k for s,k in seq if len(s['ready'])>=minsize],
               [s['actual'] for s,k in seq if len(s['ready'])>=minsize])
    metric('blocks',out['schedule'],[[s['actual'] for s in b] for b in r['sched']])
    for key in ('leaves','homes','scratch'):
        m,n = trial[key]
        trial[key+'_functions'] = [int(n>0 and m==n),int(n>0)]
    trial['errors'] = [[i,v['name'],predicted[i],regs[i]] for i,v in enumerate(leaves) if predicted[i]!=regs[i]]
    return trial

def aggregate(rows):
    return {k:[sum(row[k][i] for row in rows) for i in range(2)] for k in rows[0] if k!='errors'}

def validate(ctx,rels=HELD,tag='held'):
    import gate
    state = json.loads((ROOT/'recovery.json').read_text())['tus']
    units = {}
    for rel in rels:
        tu = 'src/'+rel
        src = Path(tu)
        m = state[tu]
        assert m['profile']=='base'
        at = {k:int(v['va'],16) for k,v in m['functions'].items()}
        rows,stamp = gate.rebuild(src,tu,'base',ctx,at)
        assert stamp['source_sha256']==m['source_sha256']
        strict = {v['name']:v['size'] for v in rows if v['status']=='STRICT' and v['name'] in at}
        data = collect(src,rel)
        key = src.stem
        (OUT/(key+'.json')).write_text(json.dumps(data))
        stats = {k:measure(data[k]) for k in strict}
        units[tu] = dict(sha256=stamp['source_sha256'],size=strict,stats=stats,
                         excluded=[k for k in data if k not in strict])
        (OUT/(tag+'.json')).write_text(json.dumps(units))
        print(tu,len(strict),aggregate(list(stats.values()))['leaves'],flush=True)
    return units


def additional(ctx):
    """Directed experiments after the first predictions. Keep the two sets separate."""
    import difflib
    results = {}
    for stem in ('col_lut','tr_alien','draw_effect'):
        n,va,mode,_ = CASES[stem]
        tu = 'src/main/'+stem+'.c'
        p = Path(tu)
        s = p.read_text(encoding='latin1')
        if stem=='col_lut':
            loop = 'for (i = 0; i < NODE_COUNT - 1; i++)\n        nodes[i].child[0] = &nodes[i + 1];'
            variants = {
                'loop_base':s.replace(loop,'ColourNode *base = nodes;\n    '+loop.replace('nodes','base')),
                'end_index':s.replace('nodes[NODE_COUNT - 1].child[0]', 'nodes[i].child[0]',1),
                'name_dest':s.replace(loop,loop.split('\n')[0]+' {\n        ColourNode *cur = &nodes[i];\n        cur->child[0] = &nodes[i + 1];\n    }'),
                'next_from_dest':s.replace('&nodes[i + 1];','&nodes[i] + 1;',1)}
        elif stem=='tr_alien':
            a,b = s.split('void destroy_alien_quiet(alien_data *alien)\n',1)
            a += 'void destroy_alien_quiet(alien_data *alien)\n'
            model = b[b.index('    if (alien->model'):b.index('    arena = alien->arena;')]
            variants = {
                'load':a+b.replace('arena = alien->arena;\n    next = alien->next;', 'next = alien->next;\n    arena = alien->arena;',1),
                'store':a+b.replace('alien->next = next;\n    alien->arena = arena;', 'alien->arena = arena;\n    alien->next = next;',1),
                'name_model':a+b.replace(model,'    {\n        badguy *model = alien->model;\n    '+model.replace('alien->model','model').strip().replace('\n','\n    ')+'\n    }\n\n',1)}
        else:
            body = s.replace('if (b->x < -b->z)','neg_z = -b->z;\n            if (b->x < neg_z)',1).replace(
                'if (b->y < -b->z)','if (b->y < neg_z)',1)
            variants = {'dedicated':body.replace('float weight, fraction;', 'float weight, fraction, neg_z;'),
                        'near_only':body.replace('if (flags & CLIP_NEAR) {','if (flags & CLIP_NEAR) {\n            float neg_z;',1)}
        for key,edit in variants.items():
            assert edit!=s
            other = OUT/('more_'+p.name)
            other.write_bytes(edit.replace('\n','\r\n' if b'\r\n' in p.read_bytes() else '\n').encode('latin1'))
            row = check(ctx,other,tu,n,va)
            row['edit'] = ''.join(difflib.unified_diff(s.splitlines(True),edit.splitlines(True),tu,'trial'))
            trace = observe(other,tu[4:],'sort' if mode=='reg' else 'home')
            assert len(trace['publics'])==len(trace['passes'])
            i = [pub for off,pub in trace['publics']].index(n)
            part = trace['passes'][i]
            if mode=='reg':
                seq = next(z['before'] for z in part['events'] if isinstance(z,dict))
                row['conflicts'] = [[v['name'],v['savings']] for v in seq]
                row['order'] = [v['name'] for v in rank(seq)]
                row['asm'] = disassembly(OUT/'plain.obj')[n]
            else:
                row['locations'] = stack.predict(part)[2]
            results[key] = row
            print(key,row['status'],row['size'],row.get('masked_differences'),row.get('conflicts',''),flush=True)
            (OUT/'extra.json').write_text(json.dumps(results))
    return results


TINY = 'extern int f(int); int g(int a,int b){int x=a+b;return f(x)+a+b;}\n'

def probe_rows(data):
    results = {}
    for n,r in data.items():
        out = predict(prepare(r))
        g = dict(asm=r['asm'],stats=measure(r),homes=out['homes'],
                 leaves=[[x['name'],x['savings'],k,x['actual']] for x,(_,k) in zip(r['reg'],out['registers'])])
        if n.startswith('cost'):
            t = 4 if n in ('cost0_','cost_twice_','cost_thrice_') else 3
            v = next(x for x in r['weight'][0] if x['name']==f't{t}@0/4')
            g['cost'] = dict(id=t,rough=next(x['savings'] for x in r['home']['rough'][0] if x['id']==t),
                             blocks=v['blocks'],raw=savings(v['blocks']),
                             priority=next(x['savings'] for x in r['sort'][0]['before'] if x['name']==v['name']))
        results[n] = g
    return results

def save_order(asm):
    instructions = [s.split()[1:] for s in asm]
    saved = []
    for op in instructions:
        if op[0]=='push':
            saved.append(op[1])
        elif op!=['mov','ebp,','esp']:
            break
    expected = [r for r in ('ebp','ebx','ecx','edx','esi','edi') if r in saved]
    restores = [[v[1] for v in instructions[i-len(saved):i] if v[0]=='pop']
                for i,op in enumerate(instructions) if op==['ret']]
    return dict(push=saved,pop=restores,order_ok=saved==expected,
                reverse_ok=all(seq==saved[::-1] for seq in restores))

def summarize(units,first=False):
    legacy = []
    misses = {}
    for tu,u in units.items():
        data = json.loads((OUT/(Path(tu).stem+'.json')).read_text())
        u['prologues'] = {}
        for n in u['stats']:
            r = data[n]
            u['prologues'][n] = save_order(r['asm'])
            stats = measure(r)
            u['stats'][n] = stats
            if first:
                legacy.append(measure(r,True))
            if any(a!=b for a,b in (stats[k] for k in ('leaves','masks','savings','scheduler','scratch','homes','sorts','frames'))):
                misses[n] = stats
    result = dict(units=units,extent=sum(sum(u['size'].values()) for u in units.values()),
                  totals=aggregate([v for u in units.values() for v in u['stats'].values()]),misses=misses)
    if first:
        result['original'] = {k:v for k,v in aggregate(legacy).items() if k in
            ('scratch','scheduler','contested','blocks','leaves','homes','sorts','multiple','frames')}
    return result

def package(held,final,probes,tiny,apps,more):
    from stackslots import trace
    digest = trace.digest
    doc = dict(exe=trace.EXE,dll=trace.DLL,base=trace.cc.profile('base'),
               ledger=digest(ROOT/'recovery.json'),model=digest(Path(__file__)),
               stack_predict=digest(HERE.parent/'stackslots/predict.py'),stack_trace=digest(HERE.parent/'stackslots/trace.py'),
               probes_source=digest(HERE.parent/'stackslots/probes.c'),
               first=summarize(held,True),final=summarize(final),probes=probe_rows(probes),
               tiny=dict(source=TINY,input=inputs_only(tiny),expected=probe_rows({'g_':tiny})['g_']),
               applications=apps,followups=more)
    doc['probe_stats'] = aggregate([v['stats'] for v in doc['probes'].values()])
    for k in ('first','final'):print(k,doc[k]['extent'],doc[k]['totals'])
    (HERE/'controls.json').write_text(json.dumps(doc,indent=1)+'\n',encoding='ascii')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    task = parser.add_mutually_exclusive_group(required=True)
    task.add_argument('--predict',type=Path,help='Input JSON for one function, no compiler required')
    task.add_argument('--trace',type=Path,help='Compile one C TU and export inputs in build/regalloc1')
    task.add_argument('--suite',action='store_true',help='Rebuild all controls serially and write controls.json')
    task.add_argument('--apps',action='store_true',help='Recreate first edits and receipts in scratch')
    parser.add_argument('--function',help='OMF public including trailing underscore')
    parser.add_argument('--as-name',help='For scratch candidates, use e.g. main/tr_alops.c')
    args = parser.parse_args()
    if args.predict:
        data = json.loads(args.predict.read_text())
        if 'tiny' in data:data=data['tiny']['input']
        print(json.dumps(predict(data),indent=2))
        return
    os.environ['MDK_SCRATCH'] = str(OUT)
    OUT.mkdir(exist_ok=True,parents=True)
    from stackslots import trace
    if args.trace:
        if not args.function:parser.error('need --function')
        rel = args.as_name or args.trace.resolve().relative_to(ROOT/'src').as_posix()
        data = collect(args.trace,rel)
        r = data[args.function]
        target = OUT/'input.json'
        target.write_text(json.dumps(inputs_only(r),indent=1))
        (OUT/'observations.json').write_text(json.dumps(r,indent=1))
        print(target,measure(r))
        return
    import gate
    ctx = gate.context(json.loads((ROOT/'recovery.json').read_text()))
    if args.apps:
        application(ctx)
        return
    tiny = OUT/'tiny.c'
    tiny.write_text(TINY,encoding='ascii')
    g = collect(tiny,tiny.name)['g_']
    p = HERE.parent/'stackslots/probes.c'
    probes = collect(p,p.name)
    held = validate(ctx)
    final = validate(ctx,FINAL,'final')
    package(held,final,probes,g,application(ctx),additional(ctx))

if __name__=='__main__':
    main()

