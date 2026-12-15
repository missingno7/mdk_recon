import re,sys;sys.path.insert(0,'tools')
import bsearch as B, bsearch_try as T
H=open('build/inasm/inasm.h').read()
def rd(p): return open(p,encoding='latin1',newline='').read().replace('\r\n','\n')
def fn(s,name,new):
    m=[x for x in re.finditer(r'(?m)^[^\n;#]*\b'+name+r'\([^;{]*\)\s*\{',s)][-1]; e=s.index('\n}',m.end())
    return s[:m.end()]+new(s[m.end():e])+s[e:]
def put(s):                                     # after the last leading #include
    k=0
    for m in re.finditer(r'(?m)^#include[^\n]*\n',s): k=m.end(); 
    return H+'#line 1\n'+s
J=[]
x=rd('src/share/xform3d.c')
b34='\n    inasm_MAT_vecmult34(mat, pnt, out);'
J.append(('src/share/xform3d.c','transformPoint_',0x46dcd4,fn(put(x),'transformPoint',lambda b:b34)))
J.append(('src/share/xform3d.c','mat3_mul_vec_',0x46dd38,fn(put(x),'mat3_mul_vec',lambda b:b34.replace('34(','34_nt('))))
J.append(('src/share/xform3d.c','project_point_',0x46e1e8,fn(put(x),'project_point',lambda b:b34+'\n'+b[b.index('\n    if (out->y > out->z)'):])))
f=rd('src/main/fall_3d.c').replace('static int fall_round(float);','').replace('fall_round(','inasm_fistp(')
f=put(f)
cut=lambda t:re.sub(r'(?ms)^(?!extern)[^\n;#]*\binasm_fistp\([^;{)]*\)\s*\{.*?^\}\n','',t)
f=cut(f)
for n,v in (('FALL3D_FadeToBlack_',0x410c28),('FALL3D_FadeToWhite_',0x410cc0),('FALL3D_Action_',0x4114a4),('FALL3D_RenderAliens_',0x411aa4),('FALL3D_RenderLandscape_',0x41357c)): J.append(('src/main/fall_3d.c',n,v,f))
l=rd('candidates/r8mis/ready/004123e8.c'); l=put(l.replace('static int fall_round(float);','').replace('fall_round(','inasm_fistp('))
l=cut(l)
J.append(('src/main/fall_3d.c','los2mat_',0x4123e8,fn(l,'los2mat',lambda b:re.sub(r'CROSS\((\w+), *(\w+), *(\w+)\)',r'inasm_MAT_cross(&\2, &\3, &\1)',b))))
s=put(rd('candidates/r8str/ready/004366f4.c'))
J.append(('src/main/stream.c','STREAM_GetLookMatInStream_',0x4366f4,fn(s,'STREAM_GetLookMatInStream',lambda b:re.sub(r'CROSS\((\w+), *(\w+), *(\w+)\)',r'inasm_MAT_cross(&\2, &\3, &\1)',b))))
for tu,n,va,t in J:
    p=f'build/inasm/{va:08x}.c'; open(p,'w',encoding='latin1',newline='').write(t)
    try:
        B.start((tu,p,n,va)); u=B.UNIT; b=u.src[u.h+len(u.head):u.b]; r=B.compile_batch([b,b]); q=B.inplace(b)
        print(f'{va:08x}',n,'size',u.size,'batch',r[1][1:5] if 1 in r else None,'in place',q[1:5] if q else None,flush=True)
    except Exception as e: print(n,repr(e)[:300])
