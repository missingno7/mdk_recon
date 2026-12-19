"""python build/f1_conn/show.py FILE#k [from to]: compact listing of a compiled body"""
import sys, os
sys.path.insert(0,'build/f1_conn'); sys.path.insert(0,'tools')
import t as T
from compact import compact
f=sys.argv[1]; k=0
if '#' in f: f,k=f.split('#'); k=int(k)
b,l=T.load([f])
r=T.run([b[k]],[l[k]])[0]
code=r[2]
lo=int(sys.argv[2],16) if len(sys.argv)>2 else 0; hi=int(sys.argv[3],16) if len(sys.argv)>3 else 1<<30
for a,s in compact(code,0):
    if lo<=a<=hi: print('+%03x %s'%(a,s))
