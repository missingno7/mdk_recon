"""Replay the WCC386 11.0 final allocator from compiler events. No oracle input."""
import sys,json
from pathlib import Path
def shell(items,earlier):
    a=list(items)
    gap=len(a)
    up=0
    while gap:
        gap=gap//2+up
        up^=1
        if gap==0:gap=1
        while True:
            changed=False
            for i in range(len(a)-gap):
                j=i+gap
                if earlier(a[j],a[i]):
                    a[i],a[j]=a[j],a[i]
                    changed=True
            if not changed:break
        if gap==1:break
    return a

def rough(x,y):
    if (x['flags']^y['flags'])&256:return not x['flags']&256
    if x['savings'] is None:
        return y['savings'] is None and x['id']>y['id']
    return y['savings'] is None or x['savings']>y['savings']

def homes(r):
    def earlier(x,y):
        if (x['flags']^y['flags'])&512:return bool(x['flags']&512)!=r['flip']
        if x['size']!=y['size']:return x['size']<y['size']
        return x['id']==y['id'] and x['offset']>y['offset']
    return shell(r['before'],earlier)

def key(n):
    return f"{n['id']}@{n['offset']}/{n['size']}"

def predict(r):
    intervals={int(i):v for i,v in r['intervals'].items()}
    keep={int(i):v for i,v in r['single'].items()}
    frame=r['initial']
    order=homes(r)
    slots=[]
    alloc={}
    for n,refs in zip(order,r['references'],strict=True):
        num=n['id']
        if n['flags']&2 or n['usage']&0xc0!=0x80:continue
        size=n['size']
        if n['usage']&10 or n['block']==65535:
            if not n['usage']&8 and (not refs or (refs==1 and not keep.get(num,True))):continue
            local=False
        else:
            local=True
            start,end=intervals[num]
            if start==end:continue
            for capacity,loc,ranges in slots:
                if size<=capacity and all(start>b or end<a for a,b in ranges):
                    ranges.append((start,end))
                    alloc[key(n)]=loc
                    break
            if key(n) in alloc:continue
        frame+=(size+3)&~3
        alloc[key(n)]=-frame-r['bias']
        if local:slots.insert(0,(size,alloc[key(n)],[(start,end)]))
    return order,frame,alloc

def evaluate(path):
    t=json.loads(Path(path).read_text())
    rows=[]
    for i,r in enumerate(t['passes']):
        order,frame,locations=predict(r)
        actual={key(n):n['loc'] for n in r['after'] if n['loc']<0 and not n['flags']&2}
        keys=actual.keys()|locations.keys()
        errors={n:[locations.get(n),actual.get(n)] for n in keys if locations.get(n)!=actual.get(n)}
        name=t['publics'][i][1] if len(t['publics'])==len(t['passes']) else None
        rows.append(dict(source=t['source'],index=i,public_hint=name,names=len(order),
            rough_sorts=len(r['rough']),rough_correct=sum(shell(l,rough)==actual_order
            for l,actual_order in zip(r['rough'],r['rough_sorted'],strict=True)),
            order_ok=order==r['sorted'],frame=frame,observed_frame=r['frame'],homes=len(actual),
            errors=errors,locations=locations,control=t['omf']))
    return rows

if __name__=='__main__':
    rows=[r for p in sys.argv[1:] for r in evaluate(p)]
    print(json.dumps(rows,indent=2))
    sys.exit(int(any(r['rough_sorts']!=r['rough_correct'] or not r['order_ok'] or r['frame']!=r['observed_frame'] or r['errors'] for r in rows)))
