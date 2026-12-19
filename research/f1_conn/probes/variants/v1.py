import sys; sys.path.insert(0,'build/f1_conn')
from gen import *
B=[body('base'),
 body('zero 0 / 0.0',zeroE='0.0'),
 body('zero 0.0 / 0',zero5='0.0'),
 body('zero 0.0 both',zero5='0.0',zeroE='0.0'),
 body('zero 0.0f both',zero5='0.0f',zeroE='0.0f'),
 body('zero 0 / 0.0f',zeroE='0.0f'),
 body('zero 0.0f / 0',zero5='0.0f'),
 body('zero 0.0f / 0.0',zero5='0.0f',zeroE='0.0'),
 body('zero 0.0 / 0.0f',zero5='0.0',zeroE='0.0f'),
 body('z5 int 5',z5='5'),
 body('half .5f/.5 ',half6='0.5f'),
 body('no nz5',nz5=False),
 body('no nzE',nzE=False),
 body('no nz',nz5=False,nzE=False,nzdecl=''),
 body('no nz, nz declared',nz5=False,nzE=False),
 body('xor !=',xor='!='),
]
write('build/f1_conn/v/v1.txt',B)
