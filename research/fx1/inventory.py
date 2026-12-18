"""Reviewed order within anchored runs. See REPORT for the interpretation of role matches."""
from gaps import *
# One D3D VA per residual Watcom frame, in FX order, dash for no defensible peer.
peers="""
401cb8 402368 40272c 401464 401518
410c28 410cc0 4114a4 411aa4 4152e0 41f540 41f5c0
4238c0 425ab4 42793c 428f9c 429100 429730 429838 4298f8 42aa30 42ae18
42bcc4 42bd20 42e654 42e9a0 42fb18 43078c 430cf0 431590 432b74
433b50 435210 4352ac 43592c 4371f0 438a70 438bcc 438bfc 4398f0
4185f0 41b0c0 41ba68 41e128 41e53c 41e658 41eb10 41ef90 41f398 440bc8 4646a4
46ec98 46ecd8 46ed58 46edb8 46ee28 46eeb0 46efcc 46f018 46f044 46f19c 46f2d8 46f320 46f368 46f3b0 46f408
46f460 46f634 46f6b8 46f8a0 46f93c 46f9bc 470100 4701ac
470230 4702d0 4703ec 470694 47070c 4708b0 4709d8 470a88
472610 - 471908 471290 471954 471c20 471ea4 4721b0 472420
473d10 473d18 473ebc 474314 472730 472754 473c90 473ccc 4743ac - 474450 -
- - - - - 47449c - 474894 474a20 474ab0 474b2c 474b84 474c0c 474c9c 474dcc 474e80 47558c 4756b8
- 475868 475ae8 475b2c 475b4c
477088 477870 478be8 4791e8
""".split()
Z={v:a for a,v in anchor.items() if v<0x474760}
frames=[v for v in range(lo,0x474760,4) if raw(v,v+3)==b'\x55\x89\xe5' and v not in Z]
for v,a in zip(frames,peers,strict=True):Z[v]=num(a) if a!='-' else None
assert not {v for v in gh if v<0x474760 and v not in Z}
# Last bytes verified as terminal, exclude following zero fill or inline switch prefix.
def end(v,w):
    if Z[v] in anchor:return v+D[Z[v]]['size']
    while w-4 in f.reloc_sites() and w<=f.u32_va(w-4)<0x474760:w-=4
    if w in (0x40abd0,0x46f9d0):return w-14 if w==0x40abd0 else w-12
    if raw(w-3,w) not in [b'\x8d\x40\0',b'\xc2\x04\0',b'\xc2\x0c\0',b'\xc2\x10\0']:
        while raw(w-1,w)==b'\0':w-=1
    return w
E={v:end(v,w) for v,w in zip(sorted(Z),sorted(Z)[1:]+[0x474760])}
rt=runtime()
Z.update({v:a for a,v in rt.items()})
Z.update({v:a for a,v in anchor.items() if v>=0x480f30})
imports={n:k for k,n in d.thunk.items()}
Z.update({v:imports.get(n) for v,n in f.thunk.items()})
for v,a in Z.items():
    if v not in E:E[v]=v+(6 if v in f.thunk else D[a]['size'])
M={a:v for v,a in Z.items() if a}
assert len(M)==sum(bool(a) for a in Z.values())
for v,w in zip(sorted(Z),sorted(Z)[1:]):
    assert v<E[v]<=w,hx(v)
def group(v):
    if v in f.thunk:return 'import'
    if 0x474760<=v<0x480f30:return 'runtime'
    if Z[v] and D[Z[v]]['kind']=='asm':return 'asm'
    return 'C'
def unit(v):
    a=Z[v]
    if v in f.thunk:return f.thunk[v].split('!')[0]
    if group(v)=='runtime':return '|'.join(D[a].get('members',[]))
    if 0x46ef70<=v<0x46f460:return '3dfx/palette'
    if 0x46f920<=v<0x472390:
        return '3dfx/'+next(n for b,n in [(0x46f9d0,'overlay'),(0x470e20,'draw'),(0x4710a0,'display'),
            (0x471368,'texmem'),(0x471d28,'texture'),(0x472390,'gfxtback')] if v<b)
    if a not in src:return ('movie/' if a>=0x485b80 else 'main/')+tu(a)
    return tu(a)[4:].split('.')[0]
if __name__=='__main__':
    for v in frames:
        a=Z[v]
        z=raw(v,E[v])
        if not re.search(rb'(?:\xc3|\xc2.\x00|\xeb.|\xe9....)(?:\x90|\x8b\xc0|\x8d\x40\x00)?$',z,re.S):print(hx(v),'end?',z[-10:].hex())
        if a and a in anchor:print('collision',hx(a))
        if v in gh and max(b for x,b in gh[v])>=E[v]:print('overrun',hx(v),hx(E[v]),gh[v][-1])
    print(len(Z),len(M),Counter(group(v) for v in Z))
    for v,w in zip(sorted(Z),sorted(Z)[1:]):
        if any(raw(E[v],w)) and v<0x474760:print(hx(E[v]),w-E[v],raw(E[v],w)[:10].hex())
