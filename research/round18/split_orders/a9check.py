from shuffle import *
import numpy as np
from numba import njit
from order import run as predict
def get(name):
    f=d.parent/name
    sp=(spec[0],str(f/'a.c'),*spec[2:])
    B.start(sp)
    u=B.UNIT
    c=u.body(u.src)
    decl=O.declarations(c)[2]
    O.M=M=O.Model((*sp,str(f/'t')),6,len(decl))
    print(name,M.check(),M.top,len(decl),M.args[9])
    counts={'*out':4, '*in':4, '*first':3,'*colour_out':4,'*colour_in':4,'*first_colour':3,'edges':3}
    g=np.full((len(M.same),5),-1,dtype=np.int64)
    rev=list(reversed(M.args[8][0,:M.args[9][0]]))
    lo,n=M.top
    names=[]
    for i in range(lo,lo+n):
        nm=decl[M.syms[M.names[i]]-M.first][1]
        names.append(nm)
        k=counts.get(nm,0)
        g[i,:k]=rev[:k]
        del rev[:k]
    print(' '.join(names),'extra',len(rev))
    return M,c,g,names
@njit(cache=True)
def calc(x,g,args,out,keep):
    k=args[9][0]
    for i in x:
        for j in g[i]:
            if j<0:break
            k-=1
            args[8][0,k]=j
    return predict(x,*args,out,keep)
def orderof(c,M,names):
    a=c.index('    enum {')
    l=c.rindex('    }\n\n',0,a)+7
    c=c[:2]+c[l:a]+c[2:l]+c[a:]
    new=M.same.copy()
    lo,n=M.top
    new[lo:lo+n]=[names.index(t[1])+lo for t in O.declarations(c)[2]]
    return new
def restore(c,order):
    z=O.reorder(c,order)
    p=z.index('    enum {')
    a,e,_=O.declarations(z)
    return z[:a]+z[e:p]+z[a:e]+z[p:]
def wrong(M,new):
    return ' '.join('%02x>%02x'%(8-v,8-u) for u,v in sorted(M.wrong(new).values(),key=lambda z:-z[1]))
if __name__=='__main__':
    for name,i in [('ss2',0),('ss1',1)]:
        M,c,g,names=get(name)
        for k,r in enumerate((d/'mix.tsv').read_text().splitlines()):
            if not r.startswith(str(i)+'-'):continue
            j=int(r.split()[0].split('-')[1])
            t=trials(i,36)[j][1]
            new=orderof(t,M,names)
            b=calc(new,g,M.args,M.out,M.keep)
            expected=' '.join(r.split()[6:])
            pred=wrong(M,new)
            print(i,j,b,expected==pred, '' if expected==pred else (set(expected.split())^set(pred.split())))
