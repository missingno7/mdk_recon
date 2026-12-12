from pairs import *
def spectra(m):
    def collect(side):
        out=c.defaultdict(c.Counter)
        for i,a in m.items():
            for v in R(S[i] if side else P[a]):
                if side or '00490000'<=v<'0059b000': out[v][i]+=1
        return out
    return collect(True),collect(False)
def targets(m):
    ps,pc=spectra(m)
    for g in sorted(G,key=lambda g:g['address']):
        v=g['address']
        if not (0x800b7b00<=v<0x800ba600 or 0x800bc8dc<=v<0x800e5900):continue
        disc=hex8(v+(132 if v<0x800bc800 else 8))
        r=ps[disc]
        if len(r)<2:continue
        def score(t):
            overlap=len(r.keys()&t.keys())
            dice=2*overlap/(len(r)+len(t))
            return round(.8*dice+.4*sum((r&t).values())/(sum(r.values())+sum(t.values())),3)
        best=sorted(((score(t),tgt) for tgt,t in pc.items() if len(t.keys()&r.keys())>=2),reverse=True)
        if best:yield g,disc,r,best
if __name__=='__main__':
    ps,pc=spectra(M)
    for g,disc,r,b in targets(M):
        score,v=b[0]
        if score>=.43:
            print(g['name'],v[3:],len(r),len(pc[v]),len(r.keys()&pc[v].keys()),score,b[1][0] if len(b)>1 else '-',','.join(map(str,sorted(r.keys()&pc[v].keys())[:6])))
