import sys; sys.path[:0]=['build/p4/w4','build/p4/w6']; from bsp_t import *
if __name__=='__main__':
    F,o=forms(); D,r=o['temp gone 1 value gone 0 casts 00 inter 0']; P='            '
    V=P+"{\n                float value = (obj->bbox.min.y + obj->bbox.max.y) * 0.5;\n                centre.y = value;\n"+P+"}\n"; assert r.count(V)==1
    h=r.index('            Point3D centre, half_extent;\n'); e=r.index('            while (node) {\n                inasm_MAT_planedist(&centre'); 
    c=lambda a: f'(obj->bbox.min.{a} + obj->bbox.max.{a}) * 0.5'; q=lambda a: f'(obj->bbox.max.{a} - obj->bbox.min.{a}) * 0.5'
    CY={'block float':(V,''),'mid':(P+f'mid = {c("y")};\n'+P+'centre.y = mid;\n','float mid;'),'chain mid':(P+f'centre.y = mid = {c("y")};\n','float mid;'),'(float)':(P+f'centre.y = (float)({c("y")});\n',''),
        'second':(P+f'second = {c("y")};\n'+P+'centre.y = second;\n',''),'radius':(P+f'radius = {c("y")};\n'+P+'centre.y = radius;\n',''),'plain':(P+f'centre.y = {c("y")};\n',''),'first':(P+f'first = {c("y")};\n'+P+'centre.y = first;\n','')}
    HZ={'plain':(P+f'half_extent.z = {q("z")};\n',''),'double half':(P+f'half = {q("z")};\n'+P+'half_extent.z = half;\n','double half;'),'(float)':(P+f'half_extent.z = (float)({q("z")});\n',''),'(double)':(P+f'half_extent.z = (double)({q("z")});\n',''),
        '(double) diff':(P+'half_extent.z = (double)(obj->bbox.max.z - obj->bbox.min.z) * 0.5;\n',''),'chain double':(P+f'half_extent.z = half = {q("z")};\n','double half;'),'chain radius':(P+f'radius = half_extent.z = {q("z")};\n',''),'0.5 *':(P+'half_extent.z = 0.5 * (obj->bbox.max.z - obj->bbox.min.z);\n','')}
    S={'yxz':'half_extent.y * half_extent.y + half_extent.x * half_extent.x + half_extent.z * half_extent.z'}
    S['cast']='(double)('+S['yxz']+')'; n={}
    for (a,(ca,da)),(b_,(hb,db)),s in itertools.product(CY.items(),HZ.items(),S):
        for inter in (0,1,2):
            hd=r[:h].replace('split = &in_objlist[in_nobjs];\n                        *split','split = in_objlist + in_nobjs;\n                        *split') if inter==1 else r[:h].replace('&node->pln, &in_objlist[in_nobjs].bbox.min);','&node->pln, &split->bbox.min);') if inter==2 else r[:h]
            t=P+'Point3D centre, half_extent;\n'+''.join(P+x+'\n' for x in (da,db) if x)+'\n'+P+f'centre.x = {c("x")};\n'+ca+P+f'centre.z = {c("z")};\n'+P+f'half_extent.x = {q("x")};\n'+P+f'half_extent.y = {q("y")};\n'+hb+P+f'radius = sqrt({S[s]});\n'
            n[f'centre.y {a} | half.z {b_} | sqrt {s} | inter {inter}']=(D,hd+t+r[e:])
    print(len(n)); rng=random.Random(1); ex={}
    # collect ALL exact ones instead of stopping at the first
    import orders; t0=time.time(); best={}
    def batch():
        out=[]
        for _ in range(40):
            k=rng.choice(list(n)); d,x=n[k]; d=list(d); rng.shuffle(d); out.append((k,'{\n'+''.join(f'    {y};\n' for y in d)+x))
        return out
    with Pool(10,init,(('src/main/drawbsp.c',F,'BSP_PlaceObjects_',0x40bddc),)) as p:
        while time.time()-t0<300:
            for rs in p.imap_unordered(run,[batch() for _ in range(40)]):
                for sc,nb,k,b,_ in rs:
                    if k not in best or sc<best[k][0]: best[k]=(sc,b)
                    if sc==0: ex.setdefault(k,[]).append(b)
    for k,v in sorted(best.items(),key=lambda x:x[1][0])[:14]: print(v[0],len(ex.get(k,[])),k)
    import json; json.dump(ex,open('build/p4/w6/bsp_exact.json','w'))
