import pickle,json
R=pickle.load(open('build/p4/xbuild.pkl','rb'))
S=json.load(open('config/symbols.json',encoding='utf-8')); S=S.get('symbols',S)
nm={}
for k,v in S.items():
    if v['kind']=='data': nm[int(v['va'],16)]=(k,v.get('tu') or '')
T=json.load(open('recovery.json'))['tus']; own=sorted((int(d['va'],16),int(d['va'],16)+d['size'],t) for t,e in T.items() for k,d in e.get('data',{}).items() if k=='_BSS')
def who(a): return next((t.split('/')[-1] for x,y,t in own if x<=a<y),'-')
one=lambda m:{a:max(b,key=b.get) for a,b in m.items()}
X,Y=one(R['mdk3dfx']),one(R['mdk95'])
L=sorted(a for a in set(X)|set(Y) if 0x49c000<=a<0x5a0000)
p=None
for a in L:
    x,y=X.get(a),Y.get(a); dx=None if x is None else x-a; dy=None if y is None else y-a
    if p:
        px,py,pa=p
        cx=dx is not None and px is not None and dx!=px; cy=dy is not None and py is not None and dy!=py
        if cx or cy or who(a)!=who(pa): print(f'{pa:x}->{a:x} gap d3d {a-pa:6d}  3dfx {"" if dx is None or px is None else a-pa+dx-px:>6}  95 {"" if dy is None or py is None else a-pa+dy-py:>6} | mod16 {a%16:2d} {x%16 if x else "--":>2} {y%16 if y else "--":>2} | {nm.get(pa,("",""))[0]}[{who(pa)}] -> {nm.get(a,("",""))[0]}[{who(a)}]')
    p=(dx if dx is not None else (p[0] if p else None),dy if dy is not None else (p[1] if p else None),a)
