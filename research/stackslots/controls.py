"""Two falsifiers and constrained inferences. Run after lanes.py and measure.py."""
from lanes import *
from predict import homes, predict
from trace import observe

def control(stem,tag,s):
    src=B/stem/(tag+'.c')
    src.write_text(s)
    r=runtry(stem,src,tag)
    name=targets[stem][0]+'_'
    row=next(x for x in r['rows'] if x['name']==name)
    dest=B/('ctrl_'+tag)
    t=observe(src,dest,'main/'+stem+'.c')
    (dest/'trace.json').write_text(json.dumps(t))
    i=next(i for i,(_,n) in enumerate(t['publics']) if n==name)
    a=t['passes'][i]
    order,frame,alloc=predict(a)
    assert frame==a['frame'] and order==a['sorted']
    return dict(control=tag,public=name,sha256=r['source_sha256'],status=row['status'],
                issues=row['problems'],unresolved_bytes=len(row['unknown']),data_errors=row.get('data_errors'),
                residue=row.get('residue'),changes=row.get('stack_changes'),frame=frame,homes=alloc,
                names=len(order))

def sound(split):
    src=(B/'3d_sound/3d_sound.c').read_text()
    i=src.rindex('static void SOUND_ProcessConicSound')
    a=src[i:]
    a=a.replace('Point3D q, world;\n    float dist, factor;',
        'float dist, radial;\n    Point3D q;\n    float factor, reduction, gain;\n    Point3D world;\n    float volume;')
    a=a.replace('        float gain;\n        float radial =','        radial =')
    a=a.replace('radial = 2.0 / sqrt(radial);','reduction = 2.0 / sqrt(radial);').replace('* radial;', '* reduction;')
    a=a.replace('gain *= me->volume;\n            if (gain > 32767.0)\n                gain = 32767;\n            me->currentvolume = gain;',
        'volume = gain * me->volume;\n            if (volume > 32767.0)\n                volume = 32767;\n            me->currentvolume = volume;')
    if split:
        a=a.replace('float dist, radial;', 'float radius_squared, dist, radial;').replace(
            'radial = q.x*q.x + q.y*q.y;', 'radius_squared = q.x*q.x + q.y*q.y;\n        radial = radius_squared;')
    return src[:i]+a

def read_pass(label,i):
    return json.loads((B/('m_'+label)/'trace.json').read_text())['passes'][i]

def counterfactual():
    # Operate solely on name records. These are sensitivity tests, never C fixes.
    r=read_pass('stack',0)
    def sequence(l):
        return [n['id'] for n in homes(dict(r,before=l)) if n['usage']&0xc0==0x80 and not n['flags']&2]
    base=r['before']
    goal=sequence(base)
    assert goal[4:6]==[1,11]
    goal[4:6]=[11,1]
    add=[i for i in range(len(base)+1) if sequence(base[:i]+[dict(base[0],id=999)]+base[i:])==goal]
    remove=[i for i,n in enumerate(base) if n['size']==4 and not n['usage']&128 and sequence(base[:i]+base[i+1:])==goal]
    sound=read_pass('3d_sound',26)
    _,frame,loc=predict(sound)
    return dict(airstrike=dict(base=sequence(base),target=goal,add_nonhome_dword_before=add,
                      remove_nonhome_dword_at=remove),
                sound=dict(frame=frame,unchanged_requests_no_sharing=sum((int(k.split('/')[1])+3)&~3 for k in loc),
                           distinct=len(set(loc.values())),requests=len(loc)))
if __name__=='__main__':
    data=counterfactual()
    stack=(B/'strikean/stack.c').read_text()
    data['controls']=[control('strikean','single',stack.replace('1.75)*5.0);','1.75)*5);')),
                      control('3d_sound','volume',sound(False)),control('3d_sound','split',sound(True))]
    (R/'controls.json').write_text(json.dumps(data,indent=1))
    print(data['airstrike'],data['sound'])
    for c in data['controls']:print(c['control'],c['status'],c['issues'],c['data_errors'],len(c['changes']))
