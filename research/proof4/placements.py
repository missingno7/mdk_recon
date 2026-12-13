from index_pc import *
from collections import defaultdict
pubs=read(b/'pubs.json')
matrix={r['va']:r for r in rows('research/evidence1/matrix.csv')}
old={r['tu']:r for r in rows('docs/integration/bss1/placements.csv')}
ledger=symbols.ledger()
details=[];leads=[];per=[];spans=[];summary=[]
for t,r in d39.items():
    blocked=[v for v,u in r['users'].items() if 'failure' in u]
    if not blocked and r['users']:continue
    z=int(old[t]['base'],16)
    assert r.get('base',z)==z and r['size']==int(old[t]['size'])
    starts={o for n,o,l in pubs[t]}
    current={q['site']:q for q in r['fields']}
    extra=defaultdict(list)
    byreader=defaultdict(set)
    for p,x in targets.items():
        if not (z<=x<z+r['size'] or p in current):continue
        off=x-z
        a,j=fields.get(p,(0,0));v=hx(a)
        q=current.get(p)
        if q:assert q['offset']==off and q['reader']==a
        u=before.get(v,{})
        m=matrix.get(v,{})
        label=u.get('name') or m.get('name') or ({0x479160:'check_cd_',0x473d20:'DD callback'}.get(a,nm(a)) if a else '')
        grade='external' if q and q['external'] else 'local' if q else 'STRICT outside D39' if u else 'unmatched' if a else 'data or unmapped'
        if q and q['anchor']:byreader[v].add(off)
        if not q and not u and a:extra[v].append((off,p,label,m))
        details.append(dict(tu=t,base=hx(z),site=hx(p),offset=off,public=' '.join(n for n,o,l in pubs[t] if o==off),
             reader=v if a else '',name=label,grade=grade,anchor=q['anchor'] if q else '',symbol=q['symbol'] if q else '',decoded=field(p)))
        if not a or off:continue
        ins=records[a]
        for k in range(max(j-12,0),min(j+18,len(ins))):
            i=ins[k]
            if i[3] in [0x4793c0,0x482524] or any(h in i[1] for h in ('movsd ','movsb ','stosd ','stosb ')):
                spans.append(dict(tu=t,reader=v,strict=bool(u),site=hx(p),operation=show(i),bytes=img.read_va(i[0],ins[k+1][0]-i[0]).hex(),window=' | '.join(show(l) for l in ins[max(0,min(k,j)-5):max(j,k)+1])))
    def fmt(xs):return ' '.join(map(str,sorted(xs)))
    opportunities=defaultdict(list)
    for a,l in extra.items():
        hits={x[0] for x in l}&starts
        vs=[]
        for v in blocked:
            remain=set().union(*(o for key,o in byreader.items() if key!=v))
            both=remain|hits
            if not r.get('previous') and 'inversion' in str(r['errors']):continue
            if 'order' in str(r['errors']):continue
            if 0 in both and len(both)>1 and hits-remain:
                vs.append(v);opportunities[v].append(a)
        leads.append(dict(tu=t,reader=a,name=l[0][2],matrix_result=l[0][3].get('result',''),offsets=fmt(set(x[0] for x in l)),possible_starts=fmt(hits),
            sites=' '.join(hx(p)+'+'+str(off) for off,p,_,_ in l),potential_users=' '.join(vs),requires='D15 claim first' if 'base' not in r else 'fresh STRICT and qualifying OMF fixups'))
    for v in blocked:
        u=r['users'][v]
        per.append(dict(tu=t,consumer=v,name=u['name'],failure=u['failure'],retained_starts=fmt(set().union(*(o for key,o in byreader.items() if key!=v))),possible_reader=' '.join(opportunities[v]),also=' '.join(sorted(needs[v]-{t}))))
    summary.append(dict(tu=t,base=hx(z),size=r['size'],claimed='base' in r,publics=' '.join(n+'+'+str(o)+(' local' if l else ' global') for n,o,l in pubs[t]),direct=len(current),external=sum(q['external'] for q in current.values()),starts=fmt(set().union(*byreader.values())),blocked=len(blocked),sole=sum(len(needs[v])==1 for v in blocked),
        reason=' | '.join(r['errors'] or sorted(set(r['users'][v]['failure'] for v in blocked))),potential_readers=' '.join(sorted(set().union(*opportunities.values())))))
write('fields.csv',details);write('leads.csv',leads);write('withheld.csv',per);write('placements.csv',summary);write('span-scan.csv',spans)
print(len(summary),len(per),len(details),len(leads))
for r in leads:
    if r['potential_users']:print(r['reader'],r['name'],r['possible_starts'],r['potential_users'])
for v,start,end in [(0x46eeb0,0x46ef2b,0x46ef3c),(0x439000,0x439006,0x439017),(0x433940,0x433946,0x433964),(0x433970,0x433976,0x433994)]:
    z=before[hx(v)]
    rec=d39[z['tu']]
    assert any(q['reader']==v and q['anchor'] and q['offset']==0 for q in rec['fields'])
    raw=img.read_va(start,end-start)
    print(z['name'],raw.hex())
    if raw[0]==187:
        assert img.u32_va(start+1)==rec['size'] and img.u32_va(start+6)==rec['base']
        assert raw[5]==184 and raw[10:13]==bytes.fromhex('31d2e8') and img.u32_va(start+13)+end==0x4793c0
        assert any(k['va']==0x4793c0 for k in z['deps']) and ledger['runtime-library']['STRICT']['004793c0']['member']=='clib3r/memset'
    else:
        assert raw[0]==185 and img.u32_va(start+1)==rec['size']==212
        assert sorted([img.u32_va(start+6),img.u32_va(start+11)])==[0x5738ec,rec['base']]
        assert raw[15:].hex()=='5789c8c1e902f2a58ac880e103f2a4'
