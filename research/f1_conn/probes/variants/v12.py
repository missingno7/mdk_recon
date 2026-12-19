import sys; sys.path.insert(0,'build/f1_conn')
import gen3
from gen3 import *
base=body('base')
R0="return &arena_list.g_arenas[h->id];"
alts={'plus':"return arena_list.g_arenas + h->id;",
      'arena=':"{ arena = &arena_list.g_arenas[h->id]; return arena; }",
      'arena= plus':"{ arena = arena_list.g_arenas + h->id; return arena; }",
      'ret arena=':"return arena = &arena_list.g_arenas[h->id];",
      'deref':"return &*(arena_list.g_arenas + h->id);",
      'cast':"return (arena_struct *)&arena_list.g_arenas[h->id];",
      'idx0':"return &(&arena_list.g_arenas[h->id])[0];",
      }
B=[base]
n=base.count(R0)
for k,v in alts.items():
    B.append(base.replace(R0,v).replace('/* base */','/* all %s */'%k))
    for i in (n-1,n-2):   # else arm, p5 arm
        parts=base.split(R0)
        s=R0.join(parts[:i+1])+v+R0.join(parts[i+1:])
        B.append(s.replace('/* base */','/* %s only #%d */'%(k,i)))
write('build/f1_conn/v/v12.txt',B)
