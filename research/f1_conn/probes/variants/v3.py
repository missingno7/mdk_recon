import sys; sys.path.insert(0,'build/f1_conn')
from gen2 import *
base=body('base', diag('one','>'), diag('one','<'))
# else arm starts at the last '} else if ((('
i=base.rindex('} else if (((')
head,tail=base[:i],base[i:]
B=[]
def v(label, old, new, n=1, where='tail'):
    t=tail; h=head
    if where=='tail':
        assert t.count(old)>=n, (label,t.count(old))
        parts=t.split(old); t=old.join(parts[:n])+new+old.join(parts[n:])
    B.append((h+t).replace('/* base */','/* %s */'%label))
LO="h->area.min.z-5.0f"
v('E zlo1 nz=lo (ge)', "p->z >= "+LO, "p->z >= (nz = %s)"%LO)
v('E zlo2 nz=lo (p<)', "(p->z < "+LO, "(p->z < (nz = %s)"%LO)
v('E zlo3 nz=lo (last<)', "(last->z < "+LO, "(last->z < (nz = %s)"%LO)
v('E z nz=p->z ge', "p->z >= "+LO, "(nz = p->z) >= "+LO)
v('E z nz=p->z <', "(p->z < "+LO, "((nz = p->z) < "+LO)
v('E z nz=last->z <', "(last->z < "+LO, "((nz = last->z) < "+LO)
v('E zhi nz=max le', "p->z <= h->area.max.z", "p->z <= (nz = h->area.max.z)")
v('E xlo nz=min ge', "p->x >= h->area.min.x", "p->x >= (nz = h->area.min.x)")
v('E ylo nz=min ge', "p->y >= h->area.min.y", "p->y >= (nz = h->area.min.y)")
v('E yhi nz=max le', "p->y <= h->area.max.y", "p->y <= (nz = h->area.max.y)")
write('build/f1_conn/v/v3.txt',B)
