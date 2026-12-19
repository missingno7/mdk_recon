import sys; sys.path.insert(0,'build/f1_conn')
from gen3 import *
import gen3
def span_custom(ax, repl):
    s=gen3.span_stmt(ax,'not')
    for a,b in repl: 
        assert a in s,(a,s); s=s.replace(a,b,1)
    return s
def body2(label, arm, axis_idx, repl, pre=''):
    # body with one span statement of one arm customised
    b=body(label)
    name,axes,final=[x for x in ARMS if x[0]==arm][0]
    key=("} else if (h->param == %s) {"%arm) if arm not in('e','0') else ("} else {" if arm=='e' else "if (h->param == 0) {")
    i=b.index(key)
    old=gen3.span_stmt(axes[axis_idx],'not')
    j=b.index(old,i)
    new=pre+span_custom(axes[axis_idx],repl)
    return b[:j]+new+b[j+len(old):]
B=[body('base'),
 body2('E x in: (nz=p->x) >= min','e',1,[("p->x >= h->area.min.x","(nz = p->x) >= h->area.min.x")]),
 body2('E x stmt: nz=p->x; nz >= min','e',1,[("p->x >= h->area.min.x","nz >= h->area.min.x")],pre="nz = p->x;\n"),
 body2('E z stmt: nz=p->z; in(nz)','e',0,[("p->z >= h->area.min.z-5.0f","nz >= h->area.min.z-5.0f")],pre="nz = p->z;\n"),
 body2('E z stmt: nz=lo; p->z >= nz','e',0,[("p->z >= h->area.min.z-5.0f","p->z >= nz")],pre="nz = h->area.min.z-5.0f;\n"),
 body2('E y hi: (nz=p->y) < max','e',2,[("(p->y < h->area.max.y)","((nz = p->y) < h->area.max.y)")]),
 body2('E y hi: (nz=last->y) < max','e',2,[("(last->y < h->area.max.y)","((nz = last->y) < h->area.max.y)")]),
 body2('E y hi: p->y < (nz=max)','e',2,[("(p->y < h->area.max.y)","(p->y < (nz = h->area.max.y))")]),
]
write('build/f1_conn/v/v10.txt',B)
