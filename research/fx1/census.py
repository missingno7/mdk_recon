from inventory import *
import hashlib
from functools import lru_cache

game=sorted(v for v in Z if group(v) in ('C','asm'))
identity={v for v in game if (a:=Z[v]) and E[v]-v==D[a]['size'] and exact(a,v)}
pairs=defaultdict(lambda:defaultdict(set))
for v in sorted(identity):
    a=Z[v]
    for j in fields[a][0]:
        x,y=d.u32_va(a+j),f.u32_va(v+j)
        if x>=0x490000:pairs[x][y].add(v)
inv=defaultdict(set)
for x,ys in pairs.items():
    for y in ys:inv[y].add(x)
gv={num(r['mdkd3d']):num(r['mdk3dfx']) for r in rows('research/data1/gamevars.csv')}
def evidence(x,y):
    if len(inv[y])!=1 or len(pairs[x])!=1:return 'split'
    if x in gv:
        assert gv[x]==y
        return 'gamevars'
    if (s:=xref.literal(d,x)) and len(s)>=4 and s==xref.literal(f,y):return 'string'
    if len(pairs[x][y])>1:return 'multiple readers'
    return 'single reader'
def data_rows():
    for x,ys in sorted(pairs.items()):
        for y,refs in sorted(ys.items()):
            sec=d.section_at_rva(x-0x400000).name
            yield dict(mdkd3d=hx(x),mdk3dfx=hx(y),section=sec,fx_section=f.section_at_rva(y-0x400000).name,
                shift=y-x,evidence=evidence(x,y),readers=len(refs),first_reader=hx(min(refs)),
                equal4=int(d.read_va(x,4)==f.read_va(y,4)) if sec=='DGROUP' else '')
def targets(v):
    a=Z[v]
    for i,offsets in enumerate(fields[a]):
        for j in offsets:
            x,y=dest(d,a+j,i),dest(f,v+j,i)
            if x in M:status='entry' if M[x]==y else 'changed'
            elif x in d.iat:status='iat' if d.iat[x]==f.iat.get(y) else 'changed'
            elif x>=0x490000:status=evidence(x,y)
            elif x-a==y-v and a<=x<a+D[a]['size']:status='local'
            elif not i and x-a==y-v and -0x2000<x-a<0:status='AUTO prefix'
            elif x>=0x485b80 and x-y==0x4c50:status='movie interior'
            elif (x,y) in ((0x484b40,0x47fef0),(0x485b60,0x480f10)):status='runtime table'
            elif (x,y) in ((0x40fec0,0x40f290),(0x4645b0,0x4635a0),(0x4645bc,0x4635ac)):status='AUTO prefix'
            else:status='changed'
            yield dict(va=hx(v),offset=j,kind='rel32' if i else 'HIGHLOW',mdkd3d=hx(x),mdk3dfx=hx(y),status=status)
def lcs(a,b):
    # Bit-vector LCS over whole instruction tokens, retaining registers and constants.
    index=defaultdict(int)
    for k,t in enumerate(b):index[t]|=1<<k
    s=0
    for t in a:
        x=index[t]|s
        s=x&~(x-((s<<1)|1))
    return s.bit_count()
@lru_cache(None)
def tokens(img,v,end):
    ab=absfields(img,v,end)
    z=masked(img,v,end,ab)
    seq=[];calls=[]
    ranges=[(v,end)]
    if v in (0x440bc8,0x43a238):
        runs=[]
        sites=img.reloc_sites()
        for p in sub(img.sites,v,end):
            if p-4 not in sites and p+4 in sites and v<=img.u32_va(p)<end:
                q=p
                while q in sites and v<=img.u32_va(q)<end:q+=4
                runs.append((p,q))
        assert [y-x for x,y in runs]==[1012,16,16,24,24,24]
        ranges=list(zip([v]+[q for p,q in runs],[p for p,q in runs]+[end]))
    for p,n,m,o in (i for l,h in ranges for i in ix.md.disasm_lite(img.text[l-lo:h-lo],l)):
        if (m.startswith('j') or m=='call') and o.startswith('0x'):
            seq.append(m)
            if m=='call':calls.append(num(o))
        else:seq.append(z[p-v:p-v+n])
    return seq,calls
def delta(v,a):
    x,c=tokens(d,a,a+D[a]['size'])
    y,t=tokens(f,v,E[v])
    k=lcs(x,y)
    ratio=2*k/(len(x)+len(y))
    reasons=[]
    if [M.get(i) for i in c]!=t:reasons.append('call target/count')
    if len(fields[a][0])!=len(absfields(f,v,E[v])):reasons.append('global/reference count')
    if D[a]['size']!=E[v]-v:reasons.append('length')
    if len(x)==len(y) and len(x)-k<=6:
        for i,j in zip(x,y):
            if isinstance(i,bytes) and isinstance(j,bytes) and i!=j and len(i)==len(j) and i[0]==j[0]:
                reasons.append('operand');break
    if v in (0x41bcb0,0x41f1ac,0x42080c,0x438964):reasons=['diagnostic line immediate']
    if v==0x420f90:reasons=['menu constant 9 -> 8']
    if v==0x421098:reasons=['menu offset 31 -> 49']
    if v==0x474588:reasons=['drive type compare 5 -> 3']
    if v==0x40ab1c:reasons=['terminal alignment only']
    if v==0x416e38:reasons=['short -> near conditional branch']
    if v==0x471bdc:reasons=['texture member offsets']
    if v==0x43a238:return 'SAME-SHAPE','dispatch alignment and branch widths (dispatch.py)',round(ratio,5),len(x)-k,len(y)-k
    if reasons==['length']:reasons.append('instruction order/encoding')
    if not reasons:reasons.append('instruction sequence')
    return ('SAME-SHAPE' if ratio>=.85 and max(len(x),len(y))-k<=64 else 'DIFFERENT',
        ', '.join(reasons),round(ratio,5),len(x)-k,len(y)-k)
def tags(v):
    a=Z[v]
    if v in identity:
        tt=list(targets(v))
        flags=Counter(r['status'] for r in tt)
        note=''
        if flags['changed']:
            assert v==0x402aa0
            note='SndInit wrapper -> SoundInit body'
        if flags['split']:
            assert v in [0x4339cc,0x4341e8,0x46f418]
            if v==0x46f418:note='palette read buffer split'
        return ('SAME-SHAPE' if note else 'IDENTICAL',note,1,0,0,
            'redirect' if note else 'split-majority' if flags['split'] else 'single-reader data' if flags['single reader'] else 'supported' if tt else 'no fields',
            len(tt),flags['single reader'])
    if a:return (*delta(v,a),'code differs','','')
    return ('3DFX-ONLY','no established peer','','','','','','')
roles={
    0x46f9d0:'initialize Glide render state',
    0x470fd8:'alternate write LFB lock',
    0x471054:'front LFB write lock (movie)',
    0x4710a0:'initialize texture memory ranges',
    0x471138:'take free range descriptor',
    0x471168:'return texture memory range',
    0x471294:'allocate texture memory range',
    0x47130c:'print texture memory map',
    0x4715fc:'empty stub, uncertain identity',
    0x471d28:'clip and clear backdrop region'
}
def inventory():
    for v,a in sorted(Z.items()):
        kind=group(v)
        rec=dict(va=hx(v),end=hx(E[v]),bytes=E[v]-v,kind=kind,tu=unit(v),
            mdkd3d=hx(a) if a else '',d3d_tu=tu(a) if a in games else '',
            d3d_label=label(a) if a in games else f.thunk.get(v,'') or '|'.join(D.get(a,{}).get('names',[])),
            fx_only_role=roles.get(v,''),ghidra=int(v in gh),accepted_d3d=int(a in src) if v in game else '')
        if v in game:
            klass,note,r,minus,plus,state,n,single=tags(v)
            if v in identity:
                calls=[dest(f,v+j,True) for j in fields[a][1]]
            else:calls=tokens(f,v,E[v])[1]
            glide=' '.join(sorted({f.thunk[p].split('!')[1] for p in calls if f.thunk.get(p,'').startswith('glide')}))
            strength=('masked + placement' if v in identity else 'no peer' if not a else
                'role hypothesis' if unit(v).startswith('3dfx/') or unit(v)=='share/winsound' else 'order/structure')
        else:
            klass=note=r=minus=plus=state=n=single=glide=strength=''
        rec.update({'class':klass},delta=note,masked_equal=int(v in identity) if v in game else '',
            target_check=state,fields=n,single_reader_fields=single,peer_basis=strength,
            token_similarity=r,d3d_unaligned=minus,fx_unaligned=plus,glide=glide)
        yield rec
classes=['IDENTICAL','SAME-SHAPE','DIFFERENT','3DFX-ONLY']
def totals(rr):
    return [len(rr),sum(r['bytes'] for r in rr)]
def summary(rr):
    return {k:totals([r for r in rr if r['class']==k]) for k in classes}|{'all':totals(rr)}
def main():
    rr=list(inventory())
    write('functions.csv',rr)
    write('fields.csv',[r for v in sorted(identity) for r in targets(v)])
    data=list(data_rows())
    write('data.csv',data)
    write('d3d_absent.csv',[dict(va=hx(a),tu=tu(a),label=label(a),bytes=D[a]['size']) for a in games if a not in M])
    write('imports.csv',[dict(dll=k,symbol=n,iat=hx(v),thunk=hx(next(w for w,s in f.thunk.items() if s==k.lower()+'!'+n))) for k,n,v in f.imports()])
    paths=[]
    for img in (f,d):
        for m in re.finditer(rb'\.\.\\mdksrc\\[a-zA-Z0-9_\\]+\.c',img.data,re.I):
            sec=img.section('DGROUP')
            addr=m.start()-sec.rawoff+sec.rva+img.image_base
            paths.append(dict(image=img.name,path=m.group().decode(),va=hx(addr),
                references=' '.join(hx(p) for p in img.sites if img.u32_va(p)==addr)))
    write('paths.csv',paths)
    g=[r for r in rr if r['class']]
    t=[]
    for u in sorted(set(r['tu'] for r in g)):
        s=summary([r for r in g if r['tu']==u])
        t.append(dict(tu=u,**{k+'_'+n:value[i] for k,value in s.items() for i,n in enumerate(['count','bytes'])}))
    write('tus.csv',t)
    res=dict(sha256={i.name:hashlib.sha256(i.data).hexdigest() for i in (f,d)},
        inventory={k:totals([r for r in rr if r['kind']==k]) for k in ['C','asm','runtime','import']},
        game=summary(g),backend=summary([r for r in g if r['tu'].startswith('3dfx/')]),
        shared=summary([r for r in g if not r['tu'].startswith('3dfx/')]),
        direct_glide=summary([r for r in g if r['glide']]),
        without_d3d_acceptance=summary([r for r in g if r['accepted_d3d']==0 and r['mdkd3d']]),
        auto_unassigned=len(f.text)-sum(r['bytes'] for r in rr))
    (out/'summary.json').write_text(json.dumps(res,indent=2)+'\n')
    print(res)
if __name__=='__main__':main()






