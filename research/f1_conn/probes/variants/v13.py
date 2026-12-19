import sys; sys.path.insert(0,'build/f1_conn')
import gen3
from gen3 import *
base=body('base')
R0="return &arena_list.g_arenas[h->id];"
alts={'a+=':"{ arena = arena_list.g_arenas; arena += h->id; return arena; }",
      'a;ret a+id':"{ arena = arena_list.g_arenas; return arena + h->id; }",
      'a;ret &a[id]':"{ arena = arena_list.g_arenas; return &arena[h->id]; }",
      'a=&[]':"{ arena = &arena_list.g_arenas[h->id]; return arena; }",
      }
B=[base]
n=base.count(R0)
names=['p0','p1','p2','p3','p6','p7','p5','el']
for k,v in alts.items():
    for i in range(n):
        parts=base.split(R0)
        s=R0.join(parts[:i+1])+v+R0.join(parts[i+1:])
        B.append(s.replace('/* base */','/* %s only %s */'%(k,names[i])))
write('build/f1_conn/v/v13.txt',B)
