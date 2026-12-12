"""Consistency checks for the research tables. Only tools/try.py supplies verdicts."""
from census import *
def verify():
    by=table(R/'before_after.csv')
    plain=[x for x in by if x['fixture']=='False']
    gain=[r for r in plain if r['before']!=r['after']]
    assert len({r['va'] for r in plain})==len(plain)==259
    assert len(gain)==5 and sum(int(r['oracle'])for r in gain)==320
    assert all(r['stem']=='xform3d' and r['before']=='RELOC_NORMALIZED' and r['after']=='STRICT' for r in gain)
    proof={}
    for phase in ('base','after','isolate'):
        p=load_json(B/phase/'xform3d.json')
        assert not p['test_only']
        body=bytes.fromhex(p['segments'][0]['hex'])
        code=next(r for r in p['rows'] if r['name']=='project_point_')
        off=code['offset']
        insns=decode(body[off:off+code['size']],code['va'])
        sites=[va(a+2)for a,l,m,o in insns if (m=='fcomp' and 'qword' in o) or (m=='call' and 'ptr' in o)]
        pc=decode(img.read_va(code['va'],inventory[code['va']]['size']),code['va'])
        real=[va(a+2)for a,l,m,o in pc if (m=='fcomp' and 'qword' in o) or (m=='call' and 'ptr' in o)]
        peers=p['rows'][:5]
        if phase!='base':
            assert all(r['status']=='STRICT' for r in peers)
            c=peers[0]['data']['CONST']
            assert sites[0]==real[0] and sites[1]!=real[1]
            assert len(c['sites'])==23 and c['size']==184 and c['va']=='00497d18'
            assert c['sha256']==hashlib.sha256(img.read_va(int(c['va'],16),c['size'])).hexdigest()
        proof[phase]=dict(oracle_fields=real,object_fields=sites,failures=code['data_errors'],const=peers[0]['data'],
            verdicts={x['name']:x['status'] for x in p['rows']},peer_hashes={r['name']:r['got'] for r in peers})
    assert proof['after']['peer_hashes']==proof['isolate']['peer_hashes']
    (R/'viewport.json').write_text(json.dumps(proof,indent=2)+'\n')
    p=load_json(B/'after/xform3d.json')
    r=next(r for r in p['rows']if r['va']==0x46dd38)
    raw=bytes.fromhex(p['segments'][0]['hex'])[r['offset']:][:r['size']]
    assert raw[6:82]==img.read_va(*seeds['vecmult34_nt'])
    assert r['status']=='DIFF'
    assert all(r['same_object_code']=='True' for r in plain if r['va'] in ('00476afc','004398f0','004779e0','0040e770'))
    controls=table(R/'trials.csv')
    air=next(r for r in controls if r['phase']=='pause' and r['fixture']=='False' and r['name']=='airstrike_anim_')
    assert len(json.loads(air['stack_changes']))==7
    tri=next(r for r in controls if r['phase']=='after' and r['fixture']=='True' and r['name']=='draw_tri_')
    assert tri['raw_nonfield_delta_if_equal_size'].split()==[va(v) for v in range(0x40f16f,0x40f193)]
    mac=table(R/'mac_bl.csv')
    for k in ('cross','dot','planedist'):
        a=Counter(r['name'] for r in table(R/'sites.csv') if r['image']=='mdkd3d' and r['kernel']==k and r['tu']!='optd3d')
        b=Counter(r['owner'] for r in mac if r['kernel']==k)
        assert a==b
    print('Verified',len(plain),'paired addresses, five viewport improvements, full rotation window, controls and Mac caller multiplicities.')
    print('Tools, headers and config snapshot')
    snapshot={str(p):sha256_file(p) for p in (list(Path('config').glob('*.json'))+list(Path('tools').glob('*.py'))+
                list(Path('research/stackslots').glob('*.py'))+list(Path('src/include').rglob('*.h')))}
    (R/'environment.json').write_text(json.dumps(dict(profile=cc.profile('base'),inputs=snapshot),indent=2)+'\n')
if __name__=='__main__':verify()
