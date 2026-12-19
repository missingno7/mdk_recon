"""python build/f1_conn/mk.py BODYFILE[#k] OUT.c  : full TU copy with the body."""
import sys, os, re
os.environ.setdefault('MDK_SCRATCH','build/f1_conn')
sys.path.insert(0,'tools'); sys.path.insert(0,'build/f1_conn')
import bsearch as B
def make(body, out, ctx='src/main/traverse.c'):
    B.UNIT=B.Unit('src/main/traverse.c',ctx,'check_connect_',0x41c550)
    u=B.UNIT
    src=u.src[:u.h+len(u.head)]+body.rstrip('\n')+u.src[u.b:]
    open(out,'w',encoding='latin1',newline='').write(src)
if __name__=='__main__':
    from t import load
    f=sys.argv[1]; k=0
    if '#' in f: f,k=f.split('#'); k=int(k)
    b,l=load([f])
    make(b[k],sys.argv[2])
    print(l[k],'->',sys.argv[2])
