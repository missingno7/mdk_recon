import sys,json,itertools; sys.path[:0]=['build/p4/w6','build/p4/w4']; from orders import *
from act_t import ap,F
def forms():
    x=ap(['level','no byte casts']); D=[l.strip()[:-1] for l in x.split('\n')[1:10]]; assert D[-1]=='int component',D
    r='\n'.join(x.split('\n')[11:])
    f='stream.fadepalettein'; dt='g_timing.g_frame_dt'
    G=[('out',f'{f} = {f} - (double){dt};',[f'{f} -= {dt};',f'{f} = {f} - {dt};',f'{f} = -{dt} + {f};']),
       ('in',f'{f} = (double){f} + {dt};',[f'{f} += {dt};',f'{f} = {f} + {dt};',f'{f} = {dt} + {f};']),
       ('red',f'red = (int)(((float)(2.0 - {f})) * 255.0);',[f'red = (2.0 - {f}) * 255.0;',f'red = (int)((2.0 - {f}) * 255.0);',f'red = 255.0 * (2.0 - {f});',f'red = 510.0 - {f} * 255.0;',f'red = (2 - {f}) * 255.0;',f'red = (1.0 - ({f} - 1.0)) * 255.0;']),
       ('white',f'(byte)((float)(stream.lut[i] * {f} +\n                                        (1.0 - {f}) * 255.0));',[f'stream.lut[i] * {f} + (1.0 - {f}) * 255.0;',f'(1.0 - {f}) * 255.0 + stream.lut[i] * {f};',f'(int)(stream.lut[i] * {f} + (1.0 - {f}) * 255.0);',f'(byte)(stream.lut[i] * {f} + 255.0 * (1.0 - {f}));']),
       ('eye','&eye, stream.kurt->flooroff - 0.75',['&eye, stream.kurt->flooroff - 0.75','&eye, stream.kurt->flooroff + -0.75','&eye, stream.kurt->flooroff - 0.75f']),
       ('target','&target, stream.kurt->flooroff + 2.0',['&target, stream.kurt->flooroff + 2.0','&target, stream.kurt->flooroff + 2.0f','&target, stream.kurt->flooroff + 2']),
       ('one',f'if ({f} != 1.0 ||',[f'if ({f} != 1.0 ||',f'if ({f} != 1.0f ||',f'if ({f} != 1 ||']),
       ('clamp','component = stream.lut[i] + red;\n                    if (component > 255)\n                        palette[i] = 255;\n                    else\n                        palette[i] = component;',['component = stream.lut[i] + red;\n                    if (component > 255)\n                        palette[i] = 255;\n                    else\n                        palette[i] = component;','component = stream.lut[i] + red;\n                    palette[i] = component > 255 ? 255 : component;','component = red + stream.lut[i];\n                    if (component > 255)\n                        palette[i] = 255;\n                    else\n                        palette[i] = component;'])]
    o={}
    for n,q,_ in G: assert r.count(q)==1,(n,r.count(q))
    for c in itertools.product(*[range(len(g[2])) for g in G]):
        y=r
        for (n,q,a),i in zip(G,c): y=y.replace(q,a[i])
        o[' '.join(f'{g[0]}{i}' for g,i in zip(G,c))]=(D,y)
    return o
if __name__=='__main__':
    o=forms(); print(len(o)); ks=list(o); rng=random.Random(int(sys.argv[1])); best={}; ex={}; t0=time.time(); n=0; objs=set()
    def batch():
        out=[]
        for _ in range(60):
            k=rng.choice(ks); d,x=o[k]; d=list(d)
            if rng.random()<.8: rng.shuffle(d)
            out.append((k,'{\n'+''.join(f'    {y};\n' for y in d)+'\n'+x))
        return out
    with Pool(10,init,(('src/main/stream.c',F,'STREAM_action_',0x4352ac),)) as p:
        while time.time()-t0<float(sys.argv[2]):
            for rs in p.imap_unordered(run,[batch() for _ in range(40)]):
                for sc,nb,k,b,h in rs:
                    n+=1; objs.add(h)
                    if k not in best or sc<best[k][0]: best[k]=(sc,b)
                    if sc==0: ex.setdefault(k,[]).append(b)
    print(n,len(objs)); 
    for k,v in sorted(best.items(),key=lambda x:x[1][0])[:8]: print(v[0],len(ex.get(k,[])),k)
    json.dump(ex,open('build/p4/w6/act_exact.json','w'))
