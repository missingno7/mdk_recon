"""Read locked images without running the project writers. Run from repository root."""
import csv, json, sys, re, bisect
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0,'tools')
import pe, xref, tumap
from funcmap import hx
out=Path('research/tumap')
tmp=Path('build/tumap')
tmp.mkdir(parents=True,exist_ok=True)
def rows(path):
    with open(path,encoding='utf-8-sig',newline='') as h:
        return list(csv.DictReader(h))
def write(file,data):
    with (out/file).open('w',encoding='utf-8',newline='') as h:
        w=csv.DictWriter(h,data[0],lineterminator='\n')
        w.writeheader()
        w.writerows(data)
def word(a): return int(a,16)
def codes(img):
    return img.section_bytes('AUTO'),img.image_base+img.section('AUTO').rva,sorted(img.reloc_sites())
def near(s,a,b):
    return [v-a for v in s[bisect.bisect_left(s,a):bisect.bisect_left(s,b)]]
def search(code,rel,branch,sib):
    """Match fixed chunks, with identical base relocation locations. Keep ambiguities."""
    data,base,sites=sib
    mask=sorted(set(rel+branch))
    parts=[(a,code[a:b]) for a,b in zip([0]+[v+4 for v in mask],mask+[len(code)]) if a<b]
    off,seed=max(parts,key=lambda p:len(p[1]))
    hits=[]
    start=0
    while True:
        j=data.find(seed,start)
        if j<0:break
        start=j+1
        k=j-off
        if k>=0 and k+len(code)<=len(data) and all(data.startswith(p,k+x) for x,p in parts):
            if near(sites,k+base,k+base+len(code))==rel:
                hits.append(k+base)
    return hits
def main():
    ix=xref.Index()
    report=tumap.group(ix)
    print('paths',len(report['runs']),'runs',len(report['conflicts']),'conflicts')
    img=ix.img
    raw,base,sites=codes(img)
    images={n:pe.load(n) for n in ('mdk95','mdk3dfx')}
    sibs={n:codes(im) for n,im in images.items()}
    for im in [img,*images.values()]:
        print(im.name,[m.decode() for m in re.findall(rb'\.\.\\mdksrc\\[a-zA-Z0-9_\\]+\.c',im.data,re.I)])
    names={word(r['pc_va']):r for r in rows('research/crosswalk/names.csv')}
    order={word(r['pc_va']):r for r in rows('research/crosswalk/tu_order.csv')}
    ps={r['path']:{f['name'] for f in r['functions']} for r in json.load(open('research/ps1/sourcefiles.json'))}
    print('ps exact',sum(r['ps1_name_mangled'] in ps.get(r['ps1_file'],()) for r in names.values()),len(names))
    labels={word(r['va']):r['working_label'] for r in rows('research/labels/labels.csv') if r['canonical_func_start']=='True'}
    demo={word(r['retail_MDKD3D_address']):r for r in rows('research/demo/correspondence.csv') if r['retail_MDKD3D_address']}
    stems=json.load(open('research/demo/sources.json'))
    print('demo',[(k,next(iter(v.values()))) for k,v in stems.items() if next(iter(v.values()))])
    result=[]
    prev=base
    for v,f in sorted(ix.funcs.items()):
        if f['kind'] not in ('function','asm-candidate'):continue
        end=word(f['end'])
        body=raw[v-base:end-base]
        gap=raw[prev-base:v-base]
        rel=near(sites,v,end)
        calls=[];branch=[];ind=fp=0
        for a,b in ix.spans[v]:
            for pc,n,m,op in ix.md.disasm_lite(raw[a-base:b-base],a):
                fp+=m.startswith('f')
                if m=='call':
                    if op.startswith('0x'):calls.append(word(op))
                    else:ind+=1
                if m in ('call','jmp') and n==5 and op.startswith('0x') and not v<=word(op)<end:
                    branch.append(pc+1-v)
        hits={k:search(body,rel,branch,s) for k,s in sibs.items()}
        paths={r['text'].replace('\\','/').lower() for r in ix.paths(v)}
        refs={word(r['target']) for r in ix.references(v) if r['section'] in ('.bss','DGROUP')}
        strings={a:t for a in sorted(refs) if (t:=xref.literal(img,a)) and len(t)>=3}
        psname=names.get(v,{})
        d=demo.get(v,{})
        result.append(dict(v=v,e=end,k=f['kind'],ok=f['eligible'],gap=len(gap),zero=bool(gap) and not any(gap),
            pad=end-word(f['code_end']),paths=sorted(paths),refs=sorted(refs),strings=strings,rel=rel,branch=branch,hits=hits,
            calls=calls,ind=ind,fp=fp,pointers=len(f['ptr_refs']),label=labels.get(v,''),
            ps=psname.get('ps1_file','').split('\\')[-1].lower().split('.')[0],name=psname.get('c_name',''),conf=psname.get('confidence',''),
            stem=order.get(v,{}).get('stem_hypothesis',''),demo=d.get('demo_address',''),dc=d.get('confidence','')))
        prev=end
    print(len(result),sum(f['e']-f['v'] for f in result),Counter((f['zero'],f['v']%16==0) for f in result if f['gap']))
    (tmp/'scan.json').write_text(json.dumps(result),encoding='utf8')
if __name__=='__main__':main()
