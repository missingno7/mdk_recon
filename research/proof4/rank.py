import csv,json,collections,symbols
from pathlib import Path
out=Path('research/proof4')
b=Path('build/proof4')
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def rows(p):
    with open(p,encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def write(file,data):
    with (out/file).open('w',encoding='utf-8',newline='') as h:
        w=csv.DictWriter(h,data[0]);w.writeheader();w.writerows(data)
db=symbols.load()
s={int(r['va'],16):n for n,r in db.items() if r['status']=='hypothesis'}
before=read(b/'before.json')
d39=read(b/'before-d39.json')['placements']
needs={}
for v,r in before.items():
    u=set()
    for dep in r['deps']:
        if dep['source']=='hypothesis':u.add(s[dep['va']])
        if dep['source']=='object-bss':u.add(r['tu'])
    assert bool(u)==(r['closure']=='pending-binding')
    if u:needs[v]=u
def make(blockers):
    ranks=[]
    for n in set.union(*blockers.values()):
        vs=[v for v,x in blockers.items() if n in x]
        sole=[v for v in vs if len(blockers[v])==1]
        r=db.get(n)
        ranks.append(dict(symbol=n,kind=r['kind'] if r else 'BSS',va=r['va'] if r else '%08x'%d39[n]['base'],
             unlock=len(sole),sole_bytes=sum(before[v]['size'] for v in sole),total=len(vs),total_bytes=sum(before[v]['size'] for v in vs),
             sole='|'.join(sole),functions='|'.join(vs)))
    return sorted(ranks,key=lambda r:(-r['unlock'],-r['sole_bytes'],-r['total'],r['symbol']))
ranked=make(needs)
if __name__=='__main__':
    assert set(s.values())=={r['symbol'] for r in ranked if r['kind']!='BSS'}
    write('ranked.csv',ranked)
    write('pending.csv',[dict(va=v,name=before[v]['name'],tu=before[v]['tu'],size=before[v]['size'],count=len(u),needs='|'.join(sorted(u))) for v,u in needs.items()])
    print(len(needs),len(ranked),collections.Counter(r['kind'] for r in ranked))
    for r in ranked:
        if r['unlock']:print(r['symbol'],r['unlock'],r['sole_bytes'],r['total'])
