"""Independent primary code/data observations. No inferred candidate offsets."""
import capstone,pe,symbols,funcmap,json,collections,bisect,re
from pathlib import Path
b=Path('build/proof4')
img=pe.load()
f=funcmap.inventory(img)
db=symbols.load()
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
md.skipdata=True
sites=sorted(img.reloc_sites())
targets={v:img.u32_va(v) for v in sites}
names={v:'/'.join(r.get('names',[])) for v,r in f.items()}
names.update({int(r['va'],16):n for n,r in db.items() if r['status'] in symbols.ACTIVE})
imports={v:d+'!'+n for d,n,v in img.imports() if n}
names.update(imports)
names={k:v for k,v in names.items() if v}
def name(v):return names.get(v,'%08x'%v)
calls=collections.defaultdict(list)
records={}
fields={}
for a,r in sorted(f.items()):
    z=img.read_va(a,r['size'])
    ins=[]
    for v,l,m,o in md.disasm_lite(z,a):
        hl=sites[bisect.bisect_left(sites,v):bisect.bisect_left(sites,v+l)]
        dst=int(o,16) if m in ('call','jmp') and re.fullmatch('0x[0-9a-f]+',o) else 0
        if dst in f:calls[dst].append([a,v])
        info=[]
        for p in hl:
            fields[p]=[a,len(ins)]
            x=targets[p]
            if x in names:info.append(names[x])
            elif 0x490000<=x<0x49c000:
                try:t=img.cstr_rva(x-img.image_base)
                except (ValueError,UnicodeError):continue
                if len(t)>=3 and t.isprintable():info.append(repr(t[:100]))
        if dst in f:info.append(name(dst))
        ins.append([v,m+' '+o,' '.join(info),dst,hl])
    records[a]=ins
    with (b/('%08x.txt'%a)).open('w',encoding='utf8') as h:
        for v,op,notes,_,_ in ins:print('%08x'%v,op,notes,file=h)
(b/'index.json').write_text(json.dumps(dict(records=records,fields=fields,calls=calls,targets=targets,names=names)))
print(len(records),len(fields),len(targets))
