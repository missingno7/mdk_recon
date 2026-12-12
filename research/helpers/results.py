"""Audit receipts, regenerate the per-VA comparison, check patches in memory."""
from census import *
def patch_check(stem,phase):
    d,src,tu,pl=paths(stem)
    tag='-'+phase if phase!='after' else ''
    patch=R/f'patches/{d.name}-{stem}{tag}.patch'
    diff=patch.read_text(encoding='utf-8').splitlines(True)
    inp=src.read_text(encoding='utf-8').splitlines(True)
    result=[];i=0
    for line in diff[2:]:
        if line.startswith('@@'):
            idx=int(line.split()[1].split(',')[0][1:])-1
            assert idx>=i
            result+=inp[i:idx];i=idx
        else:
            if line[0] in (' ','-'):
                assert line[1:]==inp[i],(stem,i,line)
                i+=1
            if line[0] in (' ','+'):result.append(line[1:])
    assert ''.join(result+inp[i:])==dest(stem,phase).read_text(encoding='utf-8')
    if 'mat_inline.h' in ''.join(result):
        assert (dest(stem,phase).parent/'mat_inline.h').read_bytes()==(R/'patches/mat_inline.h').read_bytes()
def outcome():
    sites=table(R/'sites.csv')
    kernels=defaultdict(list)
    for r in sites:
        if r['image']=='mdkd3d':kernels[int(r['owner'],16)].append(r['kernel'])
    homes=load_json(R/'homes.json')+load_json(R/'extra_homes.json')
    tr={(r['phase'],Path(r['source']).stem,r['public_hint']):r for r in homes}
    plain=[];cases=[];changes=[];checks=[];seen=set()
    for stem,(lane,_,_) in jobs.items():
        d,src,tu,pl=paths(stem)
        patch_check(stem,'after')
        for p in (src,pl,*d.glob('*.h'),d/'bindings.json'):
            if p.exists():checks.append(dict(file='candidates/'+lane+'/'+p.name,sha256=sha256_file(p),live_at_audit=sha256_file(Path('candidates')/lane/p.name)==sha256_file(p)))
        fixtures=['','.fixture'] if (d/'bindings.json').exists() else ['']
        for phase in ('base','after','direct','inline','call','isolate','pause','verify'):
            if not (B/phase/(stem+'.json')).exists():continue
            if phase in ('pause','isolate'):patch_check(stem,phase)
            for fx in fixtures:
                p=B/phase/(stem+fx+'.json')
                r=load_json(p)
                assert r['tu']==tu and r['profile']=='base' and r['test_only']==bool(fx)
                assert r['source_sha256']==sha256_file(src if phase=='base' else dest(stem,phase))
                code=bytes.fromhex(next(x['hex'] for x in r['segments'] if x['name']=='_TEXT'))
                counts=Counter(x['status'] for x in r['rows'] if x['va'])
                cases.append(dict(phase=phase,stem=stem,fixture=bool(fx),tu=tu,sha256=r['source_sha256'],
                        preprocessed=r['preprocessed_sha256'],text_bytes=len(code),strict=counts['STRICT'],
                        normalized=counts['RELOC_NORMALIZED'],diff=counts['DIFF'],
                        extra_symbols=' '.join(x['name'] for x in r['rows'] if not x['va']),receipt=p.as_posix()))
                for x in r['rows']:
                    a=x['va'];n=x['name'];h=tr.get((phase,stem,n),{})
                    if a is not None:seen.add(a)
                    if h:assert h['sha256']==r['source_sha256']
                    c=code[x['offset']:x['offset']+x['size']]
                    token_hits=' '.join(k+'='+str(c.count(img.read_va(*seeds[k]))) for k in sorted(set(kernels[a])))
                    delta=''
                    if a and a in targets(stem) and x['size']==inventory[a]['size']:
                        raw=img.read_va(a,len(c))
                        delta=' '.join(va(a+i) for i in range(len(c))if c[i]!=raw[i] and i not in x['fields'])
                    plain.append(dict(phase=phase,stem=stem,lane=lane,fixture=bool(fx),name=n,va=va(a) if a else '',
                        target=a in targets(stem),oracle_bytes=inventory[a]['size'] if a else '',size=x['size'],status=x['status'],
                        residue=x.get('residue',''),frame=h.get('frame',''),homes=h.get('homes',''),names=h.get('names',''),
                        raw_hash=hashlib.sha256(c).hexdigest(),verifier_got=x.get('got',''),unresolved_count=len(x.get('missing',[])),
                        kernels=' '.join(kernels[a]),exact_windows=token_hits,problems=json.dumps(x.get('problems',[])),
                        data_errors=json.dumps(x.get('data_errors',{})),stack_changes=json.dumps(x.get('stack_changes',[])),
                        raw_nonfield_delta_if_equal_size=delta))
        for fx in fixtures:
            pair={p:{r['name']:r for r in plain if r['stem']==stem and r['phase']==p and r['fixture']==bool(fx)} for p in ('base','after')}
            for n in pair['base']:
                x=pair['base'][n]
                y=pair['after'].get(n,{})
                if not x['va']:continue
                changes.append(dict(lane=lane,stem=stem,fixture=bool(fx),va=x['va'],name=n,target=x['target'],
                    oracle=x['oracle_bytes'],before=x['status'],before_bytes=x['size'],after=y['status'],after_bytes=y['size'],
                    before_frame=x['frame'],after_frame=y['frame'],before_homes=x['homes'],after_homes=y['homes'],
                    same_object_code=x['raw_hash']==y['raw_hash'],kernels=x['kernels'],exact_windows_after=y['exact_windows']))
    csvwrite(R/'trials.csv',plain)
    csvwrite(R/'before_after.csv',changes)
    csvwrite(R/'runs.csv',cases)
    csvwrite(R/'inputs.csv',checks)
    primary=[r for r in changes if not r['fixture']]
    print('covered',len(primary),'changes',Counter((r['before'],r['after'])for r in primary))
    print('not covered',[va(k)for k in kernels if k and k not in seen])
    print('drift',[r['file']for r in checks if not r['live_at_audit']])
    for r in primary:
        if r['target'] or r['before']!=r['after']:
            print(r['va'],r['name'],r['oracle'],r['before_bytes'],r['after_bytes'],r['before_frame'],r['after_frame'],r['exact_windows_after'])
    print('changed peers',[(r['name'],r['before'],r['after']) for r in primary if not r['target'] and not r['same_object_code']])
    print('fixture changes',[(r['name'],r['before'],r['after'])for r in changes if r['fixture'] and r['before']!=r['after']])
    print('trace passes',len(homes),sum(r['rough_sorts'] for r in homes))
    print('trials',len(cases),len(plain))
    assert all(r['rough_correct']==r['rough_sorts'] and r['order_ok'] and r['frame']==r['observed_frame'] and not r['errors'] for r in homes)
if __name__=='__main__':outcome()
