"""Replay each patch exclusively on scratch copies after lanes.py."""
from lanes import *
import hashlib

def summary(report):
    return {r['name']:dict(status=r['status'],bytes=r['size'],va=f"{r['va']:08x}",
                           residue=r.get('residue'),data_errors=r.get('data_errors'),unresolved_bytes=len(r.get('unknown',[])),changes=len(r.get('stack_changes',[])))
            for r in report['rows']}

def check(stem):
    lane,tu,places=configure(stem)
    patch=R/'patches'/(lanes[stem]+'-'+stem+'.diff')
    before=json.loads((B/(stem+'.before.json')).read_text())
    original=lane/(stem+'.c')
    assert hashlib.sha256(original.read_bytes()).hexdigest()==before['source_sha256']
    stages={'before':before}
    if patch.exists():
        subprocess.run(['git','apply','--check',str(patch)],check=True)
        dst=Path('build/ss/patched')/stem
        dst.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(original,dst/original.name)
        subprocess.run(['git','apply','-p3','--directory='+dst.as_posix(),str(patch)],check=True)
        src=B/stem/(stem+'.final.c')
        shutil.copyfile(dst/original.name,src)
        after=runtry(stem,src,stem+'.final')
        stages['patched']=after
        prev=summary(before)
        new=summary(after)
        for n in targets[stem]:
            assert new[n+'_']['status']=='STRICT'
        assert all(new[n]['status']=='STRICT' for n,r in prev.items() if r['status']=='STRICT')
        if stem=='fan':
            for key,source in [('motion',src.read_text().replace('targetstr) <= 0.0)', 'targetstr) <= 0)')),
                               ('real',original.read_text().replace('targetstr) <= 0)', 'targetstr) <= 0.0)'))]:
                path=B/stem/(key+'.c')
                path.write_text(source)
                stages[key]=runtry(stem,path,'fan.'+key)
    if stem=='strikean':
        stages['stack']=json.loads((B/'stack.before.json').read_text())
    results=[]
    for stage,t in stages.items():
        assert t['test_only'] and t['tu']==tu
        rows=summary(t)
        count=sum(row['status']=='STRICT' for row in rows.values())
        print(stem,stage,count,'/',len(rows),[(n,rows[n+'_']['status']) for n in targets[stem]])
        results.append(dict(lane=lanes[stem],tu=tu,stage=stage,placements=str(places),test_only=True,
                     sha256=t['source_sha256'],strict=count,rows=rows))
    return results

if __name__=='__main__':
    verdicts=[row for s in lanes for row in check(s)]
    (R/'verdicts.json').write_text(json.dumps(verdicts,indent=1))
