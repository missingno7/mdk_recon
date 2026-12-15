"""One-axis negative and positive controls on the 40-byte setupob case."""
from sweep import *
def controls():
    rows=[]
    def add(axis,n,d=40,rel=setup,**kw):
        r=one(axis,n,cwd(d),rel,cursor,'base',**kw)
        rows.append(r)
    add('base',0)
    for n in (31,32,36,37,40,41,42,44,50,61,97):add('tmp',n,temp=cwd(n))
    for n in (1,2,3,4,5,8,11,16,30,128,8192):add('env',n,extra={'OTHER':'X'*n})
    for n in range(5,34):add('fo',n,fo='o'*(n-4)+'.obj')
    for n in range(1,21):add('argv',n,flags=['-zq']*n)
    for n in range(21):add('source',n,rel='s'*n+setup)
    for n in range(10):add('constant-full',n,40-n,'s'*n+setup)
    for n in range(21):add('dot',n,rel='./'*n+setup)
    ent,base=command.install
    sysinc=[str(base/p) for p in ent['include']]
    for n in range(31,52):add('unused_inc',n,inc=[cwd(n),*sysinc,Path('src/include').resolve()])
    for n in range(31,44):
        headers=cwd(n,'h')
        for f in ('materials.h','geometry.h','mdk.h','mdktime.h','mdkmem.h','setupob.h'):
            shutil.copyfile(Path('src/include')/f,headers/f)
        add('used_inc',n,inc=[Path('src/share').resolve(),*sysinc,headers])
    with (R/'controls.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
    groups=defaultdict(list)
    for row in rows:groups[row['axis'],row['size'],row['body'][:6]].append(row['n'])
    for k,a in groups.items():print(k,*a)
if __name__=='__main__':controls()
