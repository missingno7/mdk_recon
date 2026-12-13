"""One-axis profile trial on the interpreter scaffold in the 26-peer TU."""
import csv
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import capstone
sys.path.insert(0,'tools')
import blockdiff as bd
import cc

OUT = Path('build/vm')
ROOT = Path('research/vm')
REF = Path('candidates/vm01a')
TU = 'src/main/tr_alcmd.c'
os.environ['MDK_SCRATCH'] = str(OUT)
OUT.mkdir(exist_ok=True, parents=True)
img = bd.pe.load()
funcs = bd.funcmap.inventory(img)
db = bd.symbols.bindings(img, funcs)
at = bd.compare.placements([], REF/'tr_alcmd.placements.json', TU)
at['tcmd_alien_'] = 0x440bc8
code = (REF/'tr_alcmd.c').read_text()
pilot = (ROOT/'pilot.c').read_text()
rows = sorted(csv.DictReader(open(ROOT/'cases.csv')),key=lambda r:r['target_va'])
bodies = {1:'alien->cmdptr = xcmdptr;', 6:'alien->action = 6;', 9:'STOP_SCRIPT(alien)',
          11:'alien->rank = *xcmdptr++;', 15:'alien->action = 15;',75:'alien->action = 0;',
          125:'SCRIPT(alien).depth = 0;',211:'alien->vel.x = alien->vel.y = alien->vel.z = 0;'}
for i,field in enumerate(('maxspeed','accel','decel','speed'),50):
    bodies[i] = 'READ_VALUE(alien->'+field+')'
labels = [f"        case {i}: {bodies.get(i, f'unmodeled({i});')}" + (' break;' if i!=9 else '')
          for r in rows if (i:=int(r['case'])) not in (7,30,141)]
path = OUT/'pilot.c'
path.write_text(code.replace('extern void tcmd_alien(alien_data *a);',pilot.replace('/* CASES */','\n'.join(labels))))
md = capstone.Cs(3,4)
oracle = bd.Graph(bd.oracle(img,0x440bc8,funcs[0x440bc8]),1)
flags = cc.profile('base')['flags']
debug = cc.profile('debug')['flags']
axes = {'base':flags,'base1':flags+['-d1'],'base2':flags+['-d2'],
        'base2od':flags+['-d2','-od'],
        'time2':['-ot' if f=='-oaxt' else f for f in flags]+['-d2'],
        'timeod':['-ot' if f=='-oaxt' else f for f in flags]+['-od'],
        'time1od':['-ot' if f=='-oaxt' else f for f in flags]+['-d1','-od'],
        'max2':['-ox' if f=='-oaxt' else f for f in flags]+['-d2'],
        'd2':debug[:-1], 'd1':['-d1' if f=='-d2' else f for f in debug[:-1]],
        'd2base':['-d2']+flags, 'd2last':[f for f in debug if f!='-d2']+['-d2'],
        'od':[f for f in debug if f!='-d2'],'od1':['-d1' if f=='-d2' else f for f in debug],
        'debug':debug}

def instructions(g):
    return {a:[k.mnemonic+' '+k.op_str for k in md.disasm(b.code,a)] for a,b in g.blocks.items()}

def normalized(text):
    text = re.sub(r'ebp - (?:0x[\da-f]+|\d+)', 'ebp - SLOT', text)
    text = re.sub(r'0x[0-9a-f]{5,}', 'ADDR', text)
    return re.sub(r'^(j\w+|call) .*',r'\1',text)

def inspect(g,name):
    ins = instructions(g)
    seq = [k for block in ins.values() for k in block]
    by_case = {i:[k for a,items in ins.items() if g.owners[a]=={i} for k in items] for i in bodies}
    common = [k for a,items in ins.items() if a<=g.dispatch_block for k in items]
    (OUT/(name+'.asm')).write_text('\n'.join(common+['\ncase '+str(i)+'\n'+'\n'.join(v) for i,v in by_case.items()]+seq[-30:]))
    def find(pattern):
        return next((x for x in common if re.fullmatch(pattern,x)),'')
    def has(pattern):
        return any(pattern==[normalized(x) for x in common[i:i+len(pattern)]] for i in range(len(common)))
    spill = find(r'mov dword ptr \[ebp - \w+\], eax')
    frame = find(r'sub esp, \w+')
    def slot(text):
        m = re.search(r'ebp - (\w+)',text)
        return int(m[1],0) if m else None
    homes = [slot(k) for k in common if k.startswith('inc dword ptr [ebp')]
    pre = []
    for a,b in g.blocks.items():
        if a>g.dispatch_block:
            break
        for raw,fields in b.tokens:
            k = next(md.disasm(raw,0))
            line = normalized(k.mnemonic+' '+k.op_str)
            pre.append('sub esp, FRAME' if line.startswith('sub esp,') else line)
    if name=='retail':
        inspect.reference = pre
    j = next((i for i,k in enumerate(common) if k.endswith(', 0xff') and k.startswith('cmp')),None)
    ii = [slot(k) for k in common if k.startswith('mov dword ptr [ebp') and k.endswith(', eax')]
    fetch = ['mov edx, dword ptr [ebp - SLOT]', 'inc dword ptr [ebp - SLOT]', 'xor eax, eax',
             'mov al, byte ptr [edx]', 'mov dword ptr [ebp - SLOT], eax']
    new = dict(profile=name,span=g.image.end-g.image.start,frame=int(frame.split()[-1],0) if frame else 0,
               spill=slot(spill) if seq[8:9]==[spill] else None,inc_homes=homes,
               table=g.switches[g.dispatch]-g.image.start,slots=len(g.cases),fetch=has(fetch),
               prologue=common[:9],eax_stores=ii,pre_instructions=len(pre),pre_shape=pre==inspect.reference,
               sentinel=common[j:j+6] if j else [],case9_loads=sum('dword ptr [ebp -' in k for k in by_case[9]),
               case211_loads=sum('dword ptr [ebp -' in k for k in by_case[211]))
    return new,by_case

def run():
    target,expected = inspect(oracle,'retail')
    results = [target]
    original = []
    for name,args in axes.items():
        obj = OUT/(name+'.obj')
        rc,log = cc.compile_one(path,obj,args,as_name='main/tr_alcmd.c')
        (OUT/(name+'.log')).write_text(log)
        if rc:
            raise RuntimeError(log[:1200])
        m = bd.compare.object_module(obj)
        ctx = bd.compare.Comparison(m,img,funcs,db,at,TU)
        def norm(seq):
            return list(map(normalized,seq))
        image = bd.candidate(m,'tcmd_alien_',ctx)
        try:
            g = bd.Graph(image,1)
            rec,actual = inspect(g,name)
            rec.update(shapes=[i for i in bodies if norm(expected[i])==norm(actual[i])],
                       blockdiff=bd.summary(oracle,g)['summary'])
        except ValueError as e:
            rec = dict(profile=name, traversal_error=str(e), table=min(image.tables)-image.start,
                       first=[k.mnemonic+' '+k.op_str for k in md.disasm(image.read(image.start,25),image.start)])
        rec.update(flags=args,
                   text_sha256=hashlib.sha256(image.data).hexdigest(),
                   peers={r['name']:[r['status'],len(r.get('got',b''))] for r in ctx.reports()
                          if r['name']!='tcmd_alien_'})
        results.append(rec)
        obj = OUT/('peer_'+name+'.obj')
        rc,log = cc.compile_one(REF/'tr_alcmd.c',obj,args,as_name='main/tr_alcmd.c')
        if rc:
            raise RuntimeError(log[:1200])
        m = bd.compare.object_module(obj)
        ctx = bd.compare.Comparison(m,img,funcs,db,{k:v for k,v in at.items() if k!='tcmd_alien_'},TU)
        peers = {r['name']:[r['status'],len(r.get('got',b''))] for r in ctx.reports()}
        totals = Counter(v[0] for v in peers.values())
        original.append(dict(profile=name,flags=args,peers=peers,counts=totals,
                             text_sha256=hashlib.sha256(m.segments[1].data).hexdigest()))
        print(name,rec.get('frame'),rec['table'],rec.get('pre_shape'),len(rec.get('shapes',[])),totals,flush=True)
    (ROOT/'profiles.json').write_text(json.dumps(results,indent=2)+'\n')
    (ROOT/'peers.json').write_text(json.dumps(original,indent=2)+'\n')

if __name__ == '__main__':
    run()

