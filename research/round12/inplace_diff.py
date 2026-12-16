import sys; sys.path.insert(0,'tools'); import bsearch as B, inspect
import bsearch_try as T
tu,f,name,va=sys.argv[1:5]
B.start((tu,f,name,int(va,16))); u=B.UNIT; b=u.src[u.h+len(u.head):u.b]
keep=[]; sc=u.score
def spy(g,n): keep.append(g); return sc(g,n)
u.score=spy
x=B.inplace(b); print('in place',x[1:5]); got=bytes(keep[-1])
if got: print('\n'.join(T.differences(u,got,14)))
