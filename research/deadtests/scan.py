"""Static search for unused integer compare flags. Run at repository root."""
from pathlib import Path
import bisect, collections, csv, hashlib, json, re, sys
import capstone as cs
sys.path[:0]=["tools","research/demo"]
import funcmap, pe, images
from common import load_json

out=Path("research/deadtests")
names={int(r["pc_va"],16):r["mac_name"] for r in csv.DictReader(open("research/mac/pc_names.csv"))}
md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32)
md.skipdata=True
# A full overwrite (or logical operation with AF undefined) ends any
# dependence on the preceding flags. INC/DEC preserve CF. Do not pass an
# unknown instruction, a call, or any flag consumer.
kill=set("cmp test add sub and or xor neg".split())
passive=set(("mov movzx movsx lea nop push pop xchg cdq cwde wait fld fldz fld1 fldpi "
             "fst fstp fild fistp fmul fdiv fdivp fdivr fdivrp fmulp fadd faddp "
             "fsub fsubr fsubp fsubrp fchs fxch fabs fnstsw").split())
def walk(ins,start):
    pc=start+ins[start][0]
    path=[]
    for _ in range(100):
        if pc not in ins: break
        n,m,v=ins[pc]
        path.append(f"{pc:08x} {m} {v}")
        if m in kill:
            return path
        if m=='jmp' and re.fullmatch('0x[0-9a-f]+',v):
            pc=int(v,16)
        elif m in passive or m in ('inc','dec'):
            pc+=n
        else: break

def scan(name,lo,data,spans=(),listing=None):
    hi=lo+len(data)
    ins={}
    # Restart at canonical span boundaries including after inline tables.
    # Also restore every independently listed instruction boundary.
    cuts=sorted({lo,hi}|{int(r[k],16) for r in spans for k in ('va','end') if lo<=int(r[k],16)<=hi})
    for start,end in zip(cuts,cuts[1:]):
        for a,l,m,v in md.disasm_lite(data[start-lo:end-lo],start):
            ins[a]=(l,m,v)
    for a,l in (listing or {}).items():
        if a not in ins or ins[a][0]!=l:
            x=next(md.disasm_lite(data[a-lo:a-lo+l],a),None)
            if x and x[1]==l: ins[a]=x[1:]
    starts=sorted((int(s['va'],16),s['kind']) for s in spans)
    owners={int(s['va'],16):int(s.get('owner',s['va']),16) for s in spans}
    counts=collections.Counter()
    unaligned={}
    # Cross-check the two exact encodings independent of linear alignment.
    # Decode each raw candidate along its own path, including direct jumps.
    for match in re.finditer(rb'(?=\x83(?:\x7d.|\xbd....)\x00)',data,re.S):
        a=pc=lo+match.start()
        local={}
        for _ in range(101):
            if not lo<=pc<hi or pc in local: break
            _,n,m,v=next(md.disasm_lite(data[pc-lo:pc-lo+15],pc))
            local[pc]=n,m,v
            if m=='jmp' and re.fullmatch('0x[0-9a-f]+',v): pc=int(v,16)
            elif pc!=a and m not in passive and m not in ('inc','dec'): break
            else: pc+=n
        counts['raw_ebp_zero']+=1
        if walk(local,a):
            counts['raw_dead']+=1
            if a not in ins or not walk(ins,a):
                assert ins[a-1][0:2]==(6,"jae")
                unaligned[f'{a:08x}']=dict(container=ins[a-1],ghidra=(listing or {}).get(a-1))
    for a,(l,m,v) in sorted(ins.items()):
        if m not in ('cmp','test'): continue
        owner,kind=starts[bisect.bisect_right(starts,(a,'~'))-1] if starts else (None,'linear')
        owner=owners.get(owner,owner)
        counts['compares']+=1
        path=walk(ins,a)
        if not path: continue
        counts['candidates']+=1
        stack=bool(re.fullmatch(r'dword ptr \[ebp - 0x[0-9a-f]+\], 0',v))
        if stack: counts["stack_zero"]+=1
        listing_ok=listing is not None and all(x in listing and listing[x]==ins[x][0] for x in [a]+[int(p[:8],16) for p in path])
        rows.append(dict(image=name,site=f'{a:08x}',insn=m+' '+v,stack_zero=stack,kind=kind,
                         owner=f'{owner:08x}' if owner else '',label=names.get(owner,''),
                         ghidra_path=listing_ok if listing else '',overwrite=path[-1],steps=len(path),trace=' | '.join(path)))
    return dict(base=f'{lo:08x}',length=len(data),sha256=hashlib.sha256(data).hexdigest(),
                unaligned=unaligned,**counts)

rows=[]
total={}
for name in load_json('config/oracles.json')['oracles']:
    img=pe.load(name)
    lo,_=funcmap.window(img)
    assert [s.name for s in img.sections if s.chars&0x20000000]==['AUTO']
    primary=name=='mdkd3d'
    total[name]=scan(name,lo,img.section_bytes("AUTO"),load_json(funcmap.SNAPSHOT)['spans'] if primary else (),
                     funcmap.ghidra(img)[1] if primary else None)
    if primary:
        assertions=[s.decode() for s in re.findall(rb'[ -~]{5,}',img.data) if b'assert' in s.lower()]
        total[name]["assert_strings"]=assertions
lo,data,*_=images.load(images.demo)
total["demo"]=scan("demo",lo,data)
with (out/'pc.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(out/'scope.json').write_text(json.dumps(total,indent=2))
assert {r['site'] for r in rows if r['image']=='mdkd3d'}>={'004422d1','00443263'}
print(total)
for r in rows:
    if r['image']=='mdkd3d': print(r['site'],r['insn'],r['label'],r['kind'],r['ghidra_path'],r['overwrite'])
