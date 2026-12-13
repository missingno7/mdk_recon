"""Join the human review with independent observations, preserving every field and the seed."""
from index_pc import *
cross={r['symbol']:r for r in rows(out/'cross.csv')}
anchor={r['symbol']:r for r in rows(out/'anchors.csv')}
reviews={}
for filename in ('reviews.txt','more.txt','movie.txt'):
    for line in (out/filename).read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('#') or not line:continue
        grade,group,note=line.split(' ',2)
        for n in group.split(','):
            assert n not in reviews
            reviews[n]=grade,note
import sys
if '--first' not in sys.argv:
    for line in (out/'followup.txt').read_text(encoding='utf-8-sig').splitlines():
        if not line:continue
        grade,group,note=line.split(' ',2)
        for n in group.split(','):
            assert reviews[n][0]=='H'
            reviews[n]=grade,note
imports={v:d+'!'+n for d,n,v in img.imports() if n}
for x,n in s.items():
    if n.startswith('anim_'):
        seq=records[0x4671bc]
        a,l,c=next(seq[j:j+3] for j,i in enumerate(seq) if i[1]=='mov edx, '+hex(x))
        assert l[1].startswith('mov eax, ') and l[2]=="'K_"+n[5:].upper()+"'" and c[3] in (0x40463c,0x4312a0)
        reviews[n]='A','ABB destination and exact literal. '+' / '.join(map(show,[a,l,c]))
    if n.endswith('_thunk'):
        assert img.read_va(x,2)==bytes.fromhex('ff25')
        name=imports[img.u32_va(x+2)]
        assert name.split('!')[1].lower()==n[:-6].replace('_','').lower()
        reviews[n]='A',reviews[n][1]+' '+name+' through '+hx(img.u32_va(x+2))+'.'
assert len(reviews)==281 and set(reviews)==set(s.values())
for x,raw in [(0x499c58,'8000ba3b2124cf11a31a00aa00b93356'),(0x499c78,'e0d9dc2ca025cf11a31a00aa00b93356')]:
    assert img.read_va(x,16).hex()==raw
for k,m in [('0047adcb','clib3r/nmalloc'),('0047aeb8','clib3r/nfree')]:
    assert symbols.ledger()['runtime-library']['STRICT'][k]['member']==m
approved={n for n,(grade,_) in reviews.items() if grade!='H'}
ids=[];uses=[];changes=[]
for z in ranked:
    if z['kind']=='BSS':continue
    n=z['symbol'];r=db[n];x=int(r['va'],16);seed=r['witness']['site']
    grade,note=reviews[n]
    c=cross[n];an=anchor.get(n,{})
    observations=[]
    def record(direction,a,p,j):
        i=records[a][j] if a else None
        context=' | '.join(show(k) for k in records[a][max(j-3,0):j+4]) if i else ''
        uses.append(dict(symbol=n,va=hx(x),direction=direction,reader=hx(a) if a else '',label=nm(a) if a else '',site=hx(p),
            seed=p==seed,instruction=show(i) if i else '',context=context))
        if i:observations.append((p==seed,a,nm(a)+' '+show(i)))
    for p in refs[x]:
        a,j=fields.get(p,(0,0));record('HIGHLOW',a,p,j)
    if seed in targets and targets[seed]!=x:
        a,j=fields.get(seed,(0,0));record('seed+addend',a,seed,j)
    if r['kind']=='func':
        for a,v in calls.get(x,[]):record('incoming',a,v+1,next(j for j,i in enumerate(records[a]) if i[0]==v))
        for j,i in enumerate(records[x]):
            if i[3] in f or '!' in i[2] or i[2].startswith("'") or i[1]=='rdtsc ':
                record('body',x,i[0],j)
    evidence=[note]
    if r['kind']=='func':
        edges=[show(i) for i in records[x] if i[3] in f or '!' in i[2]]
        if edges:evidence.append('PC body '+', '.join(edges[:4]))
    else:
        if x<0x4a0000:evidence.append('PC bytes at target '+img.read_va(x,16 if x in (0x499c58,0x499c78) else 8).hex())
    other=[(a,t) for seedsite,a,t in observations if not seedsite and a!=x]
    sel=list(dict(other).values())[:3]
    if len(sel)==1 and len(other)>1:sel.insert(0,other[0][1])
    if sel:evidence.append('PC use beyond seed '+', '.join(sel))
    elif observations:evidence.append('PC site '+observations[0][2])
    if c['mac']:evidence.append('Mac '+c['mac'].split(' | ')[0])
    if c['ps1']:evidence.append('PS '+c['ps1'].split(' | ')[0])
    if an and (an['left'] or an['right']):evidence.append('MDK95 and MDK3DFX deltas agree with '+' and '.join(filter(None,[an['left'],an['right']])))
    ev=' / '.join(evidence)
    new='confirmed' if n in approved else 'hypothesis'
    if n in approved:
        changes.append(dict(name=n,va=r['va'],kind=r['kind'],expect='hypothesis',status=new,
            provenance=r['provenance'] if r.get('name_class')=='original' else 'Independent PC review proof4',evidence=ev))
    ids.append(dict(symbol=n,current_status=r['status'],proposed_status=new,evidence=ev,functions_unblocked=z['sole'] if n in approved else '',
        strength=grade,va=hx(x),kind=r['kind'],seed=hx(seed),seed_target=hx(r['witness']['target']),other_direct_sites=len(other),
        other_reader_count=len(set(a for a,t in other)),potential_alone=z['unlock'],sole_bytes=z['sole_bytes'],all_users=z['functions'],
        in_batch='|'.join(v for v in z['functions'].split('|') if needs[v]<=approved),
        flag='conflict' if n in ('damp_jumping','previous_anim','traversal_timer') else 'type or extent' if n in ('movement_or_cursor','on_floor','verticalSpeed','viewAngle') else 'alias' if n in ('atoi','_stricmp') else 'semantics limited' if n in ('movie_frames_shown','movie_decoder_unprotected','enable_motion','exit_alarm_ticks') else ''))
write('identities.csv',ids);write('uses.csv',uses)
(out/'amend.json').write_text(json.dumps(changes,indent=2)+'\n')
print(len(changes),len(uses),collections.Counter(r['strength'] for r in ids))
print('add',sum(u<=approved for u in needs.values()),'no other field', [r['symbol'] for r in ids if not r['other_direct_sites'] and r['strength']!='H' and not r['symbol'].startswith('anim_')])

