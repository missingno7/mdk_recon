import sys; sys.path.insert(0,'build/f1_conn')
from gen3 import *
A=PX+"*"+H; Bp=PY+"*"+W
def tl(s5,sE): return {'5':s5,'e':sE}
one5="nz = %s - %s;\n if (nz > 0) %s"%(A,Bp,R); oneE="nz = %s - %s;\n if (nz < 0) %s"%(A,Bp,R)
B=[body('base'),
 body('5 none', tail=tl("if (%s - %s > 0) %s"%(A,Bp,R), oneE)),
 body('5 emb', tail=tl("if ((nz = %s - %s) > 0) %s"%(A,Bp,R), oneE)),
 body('E emb', tail=tl(one5,"if ((nz = %s - %s) < 0) %s"%(A,Bp,R))),
 body('5 0<nz', tail=tl("nz = %s - %s;\n if (0 < nz) %s"%(A,Bp,R), oneE)),
 body('E 0>nz', tail=tl(one5,"nz = %s - %s;\n if (0 > nz) %s"%(A,Bp,R))),
 body('5 A>B no nz', tail=tl("if (%s > %s) %s"%(A,Bp,R), oneE)),
 body('E nz=A; nz<B', tail=tl(one5,"nz = %s;\n if (nz < %s) %s"%(A,Bp,R))),
 body('E two', tail=tl(one5,"nz = %s;\n nz = %s - nz;\n if (nz < 0) %s"%(Bp,A,R))),
 body('E nz-=', tail=tl(one5,"nz = %s;\n nz -= %s;\n if (nz < 0) %s"%(A,Bp,R))),
 body('E if(!(nz<0)) continue', tail=tl(one5,"nz = %s - %s;\n if (!(nz < 0)) continue;\n %s"%(A,Bp,R))),
 body('5 if(nz<=0) continue', tail=tl("nz = %s - %s;\n if (nz <= 0) continue;\n %s"%(A,Bp,R),oneE)),
 body('E if(nz>=0) continue', tail=tl(one5,"nz = %s - %s;\n if (nz >= 0) continue;\n %s"%(A,Bp,R))),
]
write('build/f1_conn/v/v9.txt',B)
