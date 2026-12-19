"""Score bodies and print the span table (reg/slot/S-E) against the original.
   python build/f1_conn/t.py FILE [FILE...] [--ctx COPY.c] [--full]"""
import sys, os, re
os.environ.setdefault('MDK_SCRATCH','build/f1_conn')
sys.path.insert(0,'tools'); sys.path.insert(0,'build/f1_conn')
import bsearch as B
from compact import compact
VA=0x41c550
def table(code):
    c=compact(code,0)
    rows=[]; last=None
    cur=[]
    frame=None; imuls=[]; dbl=[]
    lastcmp=None
    pend={}   # slot -> endpoint
    regend={}
    for a,s in c:
        m=re.match(r'sub esp, (\w+)',s)
        if m: frame=m.group(1)
        if s.startswith('F:'):
            e=re.findall(r'\b([SE])\.([xyz])',s); lastcmp=e[-1] if e else None
            lo='min' in s
            lastcmp=(lastcmp[0] if lastcmp else '?', (lastcmp[1] if lastcmp else '?')+('lo' if 'min' in s else 'hi'))
            for q in re.findall(r'fstp q\[ebp - (\w+)\]',s): dbl.append(q)
            continue
        m=re.match(r'mov \[ebp - (\w+)\], 1',s)
        if m and lastcmp: pend[m.group(1)]=lastcmp
        m=re.match(r'mov (e\w\w), 1',s)
        if m and lastcmp: regend[m.group(1)]=lastcmp
        m=re.match(r'xor (e\w\w), \[ebp - (\w+)\]',s)
        if m:
            r,sl=m.groups()
            pe=pend.get(sl,('?','?'))
            item=(pe[1],pe[0]+sl[2:],r)
            if item not in rows: rows.append(item)
        m=re.match(r'imul (e\w\w), id',s)
        if m: imuls.append(m.group(1))
    return frame,rows,imuls,dbl
ORIG=None
def orig():
    global ORIG
    if ORIG is None:
        L=open('build/f1_conn/orig.txt').read().splitlines()[1:]
        ORIG=b''.join(bytes.fromhex(l.split()[1]) for l in L)
    return ORIG
def fmt(t):
    frame,rows,imuls,dbl=t
    return frame,' '.join('%s:%s/%s'%(a,b,c[1:]) for a,b,c in rows),' '.join(i[1:] for i in imuls),' '.join(dbl)
def run(bodies,labels,ctx='src/main/traverse.c',full=False):
    B.start(('src/main/traverse.c',ctx,'check_connect_',VA))
    res={}
    for i in range(0,len(bodies),B.BATCH):
        for j,r in B.compile_batch(bodies[i:i+B.BATCH],code=True).items(): res[i+j]=r
    to=table(orig()); fo=fmt(to)
    out=[]
    for i,b in enumerate(bodies):
        if i not in res: print('%-28s does not compile'%labels[i]); out.append(None); continue
        r=res[i]; code=B.CODE[r[0]]
        t=table(code); f=fmt(t)
        nd=sum(1 for x,y in zip(to[1],t[1]) if x!=y)+abs(len(to[1])-len(t[1]))
        se=sum(1 for x,y in zip(to[1],t[1]) if (x[1][0],x[2])!=(y[1][0],y[2]))
        print('%-28s score %5d bytes %4d size %d frame %s flagdiff %2d sediff %2d imul %s%s dbl %s'%(labels[i][:28],r[2],r[3],r[1],f[0],nd,se,f[2],'' if f[2]==fo[2] else '(!)',f[3]))
        if full:
            for x,y in zip(to[1],t[1]):
                print('    %-22s %-22s %s'%('%s:%s/%s'%x,'%s:%s/%s'%y,'' if x==y else '<<'))
        out.append((r,t,code))
    return out
def load(files):
    bodies=[];labels=[]
    for f in files:
        for k,part in enumerate(re.split(r'(?m)^=====.*$',open(f).read())):
            part=part.strip()
            if not part: continue
            m=re.search(r'/\*(.*?)\*/',part)
            bodies.append(part+'\n'); labels.append(m.group(1).strip() if m else '%s#%d'%(f,k))
    return bodies,labels
if __name__=='__main__':
    args=sys.argv[1:]; full='--full' in args; args=[a for a in args if a!='--full']
    ctx='src/main/traverse.c'
    if '--ctx' in args:
        i=args.index('--ctx'); ctx=args[i+1]; del args[i:i+2]
    if not args:
        print(fmt(table(orig())))
    else:
        b,l=load(args); run(b,l,ctx,full)
