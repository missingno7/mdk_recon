import json,pickle,re,sys; sys.path.insert(0,'tools')
from pathlib import Path
T=json.load(open('recovery.json'))['tus']
X={n:{a:max(b,key=b.get) for a,b in m.items()} for n,m in pickle.load(open('build/p4/xbuild.pkl','rb')).items()}
S=json.load(open('config/symbols.json',encoding='utf-8')); S=S.get('symbols',S)
refs=sorted(set(X['mdk3dfx'])|{int(v['va'],16) for v in S.values() if v['kind']=='data'})
own=sorted((int(d['va'],16),d['size'],t) for t,e in T.items() for k,d in e.get('data',{}).items() if k=='_BSS')
def deps(p,seen):
    for h in re.findall(r'(?m)^\s*#\s*include\s+"([^"]+)"',Path(p).read_text('latin1')):
        for q in (Path('src/include')/h,Path(p).parent/h):
            if q.exists() and q.name not in seen: seen.add(q.name); deps(q,seen); break
    return seen
pos,neg={},{}
for a,s,t in own:
    prev=max([r for r in refs if r<a],default=0); e=max([x+y for x,y,_ in own if x<a],default=0); last=max(prev+1,e)
    d={n:X[n].get(a) for n in X}; gap=a-last
    st='NOT16' if a%16 else ('needs16?' if gap>=4 else 'ok')
    print(f'{t:26s} {a:x} mod {a%16:2d} gap {gap:6d} {st:9s} 3dfx {d["mdk3dfx"]%16 if d["mdk3dfx"] else "-":>2} 95 {d["mdk95"]%16 if d["mdk95"] else "-":>2} {sorted(deps(t,set()))}')
