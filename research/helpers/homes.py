"""Observe only the compiler. predict.evaluate must agree with every traced home and sort."""
from lanes import *
from tempfile import mkdtemp
sys.path.insert(0,'research/stackslots')
import predict
def trace(stem,phase):
    d,src,tu,_=paths(stem)
    if phase!='base':src=dest(stem,phase)
    if stem=='tr_bull':
        # Match lanes.replay's include depth for ../../src.
        for h in src.parent.glob('*.h'):shutil.copyfile(h,B/h.name)
        shutil.copyfile(src,B/src.name)
        src=B/src.name
    out=Path(mkdtemp(prefix='t',dir=B))
    # trace.py requires a fresh directory
    cmd=[sys.executable,'-B','research/stackslots/trace.py',str(src),'--as-name',tu[4:],'--out',str(out/'r')]
    run=subprocess.run(cmd,capture_output=True,text=True)
    if run.returncode:raise RuntimeError(run.stdout+run.stderr)
    file=out/'r/trace.json'
    rows=predict.evaluate(file)
    assert all(r['rough_sorts']==r['rough_correct'] and r['order_ok'] and r['frame']==r['observed_frame'] and not r['errors'] for r in rows)
    print(phase,stem,len(rows),[(r['public_hint'],r['names'],r['homes'],r['frame']) for r in rows
            if r['public_hint'] in ('transformPoint_','project_point_','mat3_mul_vec_','BSP_PlaceObjects_','draw_tri_','muse5_plane_','set_test_camera_','render_d3d_test_','airstrike_camera_','airstrike_anim_','bsp_sweep_node_')],flush=True)
    data=load_json(file)
    for r in rows:r.update(phase=phase,trace=str(file),sha256=data['sha256'])
    (out/'r/predict.json').write_text(json.dumps(rows,indent=2))
    return rows
if __name__=='__main__':
    result=[]
    for stem in ('xform3d','strikean','optd3d','drawbsp','cyl_coll','muse5','draw_tri','stream','traverse','tr_alien','tr_bull','fall_3d'):
        for phase in ('base','after'):
            result.extend(trace(stem,phase))
    (R/'homes.json').write_text(json.dumps(result,indent=1)+'\n')
