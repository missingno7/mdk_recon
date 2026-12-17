from a9check import *
import time
@njit(cache=True)
def seek(seed, rounds, base, lo, n, g,args,out,keep):
    np.random.seed(seed)
    top=base.copy()
    best=999
    for _ in range(rounds):
        v=base.copy()
        if seed or _:np.random.shuffle(v[lo:lo+n])
        bad=calc(v,g,args,out,keep)
        stale=0
        while stale<180:
            x=v.copy()
            for a in range(np.random.randint(1,4)):
                i,j=lo+np.random.randint(n),lo+np.random.randint(n)
                if np.random.random()<.5:
                    x[i],x[j]=x[j],x[i]
                else:
                    t=x[i]
                    if i<j:x[i:j]=x[i+1:j+1].copy()
                    else:x[j+1:i+1]=x[j:i].copy()
                    x[j]=t
            b=calc(x,g,args,out,keep)
            if b<bad:stale=0
            else:stale+=1
            if b<=bad:bad=b;v=x
            if bad==0:break
        if bad<best:best=bad;top=v.copy()
        if best==0:break
    return best,top
def optimize(name,seconds,start=0):
    M,c,g,names=get(name)
    best=100
    found={}
    t=time.time()
    for i in range(start,100000):
        b,x=seek(i,1,M.same,*M.top,g,M.args,M.out,M.keep)
        if b<=best:
            if b<best:
                calc(x,g,M.args,M.out,M.keep)
                print(i,b,wrong(M,x),round(time.time()-t,2),flush=True)
                best=b
            found[tuple(x.tolist())]=(b,restore(c,x))
        if time.time()-t>seconds or sum(1 for b,_ in found.values() if b==0)>=16:break
    print(i,'runs',len(found),'orders',flush=True)
    return [(f'{name}-{b}-{j}',v) for j,(b,v) in enumerate(sorted(found.values())[:40])]
if __name__=='__main__':
    vs=[]
    for name in sys.argv[3:]:
        vs+=optimize(name,int(sys.argv[2]))
    run(vs,sys.argv[1])
