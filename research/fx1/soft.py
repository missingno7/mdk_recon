from view import *
def matches(a,v):
    b=v+D[a]['size']
    ab,rel=fields[a]
    return v>=lo and absfields(sw,v,b)==ab and patterns[a]==masked(sw,v,b,ab+rel)
S={a:num(tum[a]['mdk95']) for a in games if a in tum and tum[a]['mdk95'] and matches(a,num(tum[a]['mdk95']))}
for _ in range(5):
    for it in (games,reversed(games)):
        prev=None
        for a in it:
            if a in S:prev=a
            elif prev and abs(a-prev)<20000 and matches(a,v:=S[prev]+a-prev) and all(
                v+D[a]['size']<=w or w+D[k]['size']<=v for k,w in S.items()):
                S[a]=v
            else:prev=None
votes=defaultdict(Counter)
for a,v in S.items():
    for k in fields[a][1]:
        votes[dest(d,a+k,True)][dest(sw,v+k,True)]+=1
swframes=sorted({p for p in range(lo,0x47d000,4) if sw.text[p-lo:p-lo+3]==b'\x55\x89\xe5'})
def subcalls(v,w):
    return [int(o,16) for p,n,m,o in ix.md.disasm_lite(sw.text[v-lo:w-lo],v) if m=='call' and o.startswith('0x')]
def showframes(l,h,known=S):
    r={v:name(a) for a,v in known.items()}
    for a,c in votes.items():
        for v in c:r.setdefault(v,'?'+name(a))
    for v,w in zip(swframes,swframes[1:]):
        if l<=v<h:
            print('%x %4d'%(v,w-v),r.get(v,''), ' '.join(r.get(x,sw.thunk.get(x,hx(x)[2:])) for x in subcalls(v,w))[:165])
if __name__=='__main__':
    print(len(S))
    for a,c in sorted(votes.items()):
        if a in games and a not in S:print(hx(a),name(a),','.join('%x x%d'%(v,n) for v,n in c.items()))
    showframes(0x46c650,0x47ae70)
