from base import *
anchor=anchors()
funcmap.EXPORT=tmp/'export.csv'
gh,ins=funcmap.ghidra(f) if funcmap.EXPORT.exists() else ({},{})
bycall=defaultdict(Counter)
for a,v in anchor.items():
    for k in fields[a][1]:
        bycall[dest(f,v+k,True)][dest(d,a+k,True)]+=1
def label(a):
    return src.get(a,('',hx(a)))[1]
def raw(a,b):return f.text[a-lo:b-lo]
def report():
    print(len(gh))
    prev=lo
    for v,a in sorted((v,a) for a,v in anchor.items() if v<0x474760)+[(0x474760,0x474760)]:
        if v>prev and any(raw(prev,v)):
            starts=sorted({w for w in set(gh)|set(bycall) if prev<=w<v}|
                    {w for w in range(prev,v,4) if raw(w,w+3)==b'\x55\x89\xe5'})
            print('%x-%x'%(prev,v), label(a), ' '.join('%x%s:%s'%(w,'+' if w in gh else '',','.join(label(t) for t in bycall[w])) for w in starts))
        prev=v+D[a]['size'] if a in D else v
if __name__=='__main__':report()
