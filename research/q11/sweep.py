"""Single-axis builds. Keep TMP/TEMP and driver constant across cwd trials."""
from probe import *
from collections import defaultdict
def one(axis,n,d,rel,src,prof,fo='unit.obj',**kw):
    cmd,env=command(d,rel,src,prof,fo=fo,**kw)
    obj=d/fo
    obj.unlink(missing_ok=True)
    subprocess.run(cmd,cwd=d,env=env,check=True,capture_output=True,timeout=60)
    mod=compare.object_module(obj)
    pubs=sorted((o,name) for name,i,o,_ in mod.publics if i and compare.code(mod.segments[i]))
    code=text(mod)
    pub='setup_one_ob_' if 'setup' in str(src) else 'tcmd_alien_'
    i=next(i for i,(_,name) in enumerate(pubs) if name==pub)
    lo,hi=pubs[i][0],pubs[i+1][0]
    return dict(axis=axis,n=n,cwd=len(str(d)),rel=len(rel),full=len(str(d/rel)),fo=len(fo),cmd=len(subprocess.list2cmdline(cmd)),
                tmp=len(env['TMP']),env=1+sum(len(k)+len(v)+2 for k,v in env.items()),size=hi-lo,body=sha(code[lo:hi]),text=sha(code))
def run(which):
    rel,src,prof=(setup,cursor,'base') if which=='cursor' else (alcmd,Path('src')/alcmd,'base-d2')
    rows=[]
    def add(axis,n,d=42,arg=rel,**kw):
        rows.append(one(axis,n,cwd(d),arg,src,prof,**kw))
    def flush():
        with (R/(which+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
        groups=defaultdict(list)
        for row in rows:groups[row['axis'],row['size'],row['body'][:6]].append(row['n'])
        for key,ns in groups.items():print(key,*ns,flush=True)
    for n in range(31,101):add('cwd',n,n)
    flush()
    for n in (33,36,37,40,41,42,45,49,50,53,54,55,60,67,80,97):
        rows.append(one('repeat',n,cwd(n,'p'),rel,src,prof))
    for n in (31,32,36,37,40,41,42,44,50,61,97):add('tmp',n,temp=cwd(n))
    for n in (1,2,3,4,5,8,11,16,30,128,8192):add('env',n,extra={'OTHER':'X'*n})
    flush()
    for n in range(5,34):add('fo',n,fo='o'*(n-4)+'.obj')
    for n in range(1,21):add('argv',n,flags=['-zq']*n)
    for n in range(0,21):add('source',n,arg='s'*n+rel)
    for n in range(0,21):add('constant-full',n,52-n,arg='s'*n+rel)
    for n in range(0,21):add('dot',n,arg='./'*n+rel)
    flush()
if __name__=='__main__':run(sys.argv[1])
