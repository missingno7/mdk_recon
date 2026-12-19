import sys; sys.path.insert(0,'build/f1_conn')
import gen3
from gen3 import *
base=body('base')
R0="return &arena_list.g_arenas[h->id];"
v="{ arena = &arena_list.g_arenas[h->id]; return arena; }"
B=[]
parts=base.split(R0)
names=['0','1','2','3','6','7','5','e']
for m in range(256):
    s=parts[0]
    for i in range(8):
        s+=(v if m>>i&1 else R0)+parts[i+1]
    B.append(s.replace('/* base */','/* set %s */'%(''.join(names[i] if m>>i&1 else '.' for i in range(8)))))
write('build/f1_conn/v/v14.txt',B)
