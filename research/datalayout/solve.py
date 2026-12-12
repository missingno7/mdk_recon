"""Find witness orders for a closed item set in one segment. See REPORT.md."""
import json,sys
from collections import Counter
from layout_model import key, rank, group, bucket, align_up

class SearchLimit(Exception):
    pass

def orders(items, bss, tick):
    """Enumerate memory orders consistent with all known offsets and alignments."""
    def visit(rest,end,path):
        tick()
        if not rest:
            yield path
            return
        best=max(rank(d['size']) for d in rest) if bss else None
        for i,d in enumerate(rest):
            if bss and rank(d['size'])!=best:
                continue
            start=align_up(end,d.get('align',1 if bss else d['size'] if d['size'] in (2,4,8) else 1))
            if d.get('offset',start)!=start:
                continue
            remaining=rest[:i]+rest[i+1:]
            new_end=start+d['size']
            if any(x.get('offset',new_end)<new_end for x in remaining):
                continue
            yield from visit(remaining,new_end,path+[dict(d,offset=start)])
    yield from visit(items,0,[])

def need(order):
    runs={}
    for d in order:
        runs.setdefault(rank(d['size']),[]).append(bucket(d['name']))
    return {r:1+sum(a>b for a,b in zip(h,h[1:])) for r,h in runs.items()}

def assign(order,slots,alternatives,tick):
    """Fill later groups first within each rank. Reverse ties within a group.
    A group can be shared between ranks, subject to the supplied slot counts.
    """
    cap=Counter(map(group,slots))
    groups=sorted(cap,reverse=True)
    choice=[]
    def visit(i):
        tick()
        if i==len(order):
            return True
        d=order[i]
        same=i>0 and rank(d['size'])==rank(order[i-1]['size'])
        for g in groups:
            if not cap[g] or (same and g>choice[-1][0]):
                continue
            floor=choice[-1][1] if same and choice[-1][0]==g else 0
            name=d['name']
            for alias in [name]+alternatives.get(name,[]):
                h=bucket(alias)
                if h<floor or any(c[2]==alias for c in choice):
                    continue
                cap[g]-=1
                choice.append((g,h,alias))
                if visit(i+1):
                    return True
                choice.pop()
                cap[g]+=1
        return False
    if not alternatives and max(need(order).values(),default=0)>len(groups):
        return
    if not visit(0):
        return
    available={g:[i for i in slots if group(i)==g] for g in groups}
    rows=[]
    for d,(g,h,n) in zip(order,choice):
        rows.append(dict(d,spelling=n,index=available[g].pop(),bucket=h,group=g))
    assert rows==sorted(rows,key=lambda x:key(x['spelling'],x['size'],x['index']))
    return rows

def solve(items, segment='_BSS', first=None, slots=None, alternatives=None, limit=500000):
    """Fixed names first. Unknown phase scans all 25 possibilities.
    'slots' are available first-declaration indices, in ascending order.
    """
    remaining=limit
    def tick():
        nonlocal remaining
        remaining-=1
        if remaining<0:
            raise SearchLimit
    try:
        return search(items,segment,first,slots,alternatives,tick)
    except (SearchLimit,RecursionError):
        return dict(status='search_limit',nodes=limit-remaining)

def search(items,segment,first,slots,alternatives,tick):
    bss=segment=='_BSS'
    if segment not in ('_BSS','_DATA','CONST','_TEXT','CONST2','local'):
        raise ValueError(segment)
    if len(set(d['name'] for d in items))!=len(items) or any(d['size']<=0 for d in items):
        raise ValueError('unique item IDs and positive sizes required')
    if slots is not None and (len(slots)!=len(items) or sorted(set(slots))!=slots):
        raise ValueError('need one distinct ordered slot per item')
    if slots is None:
        options=[list(range(k,k+len(items))) for k in (range(25) if first is None else [first])]
    else:
        options=[slots]
    if segment=='CONST':
        items=[{'align':4,**d} for d in items]
    witness=None
    for order in orders(items,bss,tick):
        if not bss:
            return dict(status='ordered',memory=order,source=[x['name'] for x in order])
        if witness is None:
            witness=order
        for indexes in options:
            rows=assign(order,indexes,{},tick)
            if rows is not None:
                return dict(status='fixed_names',memory=rows,source=[x['name'] for x in sorted(rows,key=lambda x:x['index'])])
    if witness is None:
        return dict(status='incompatible_sizes_alignment_or_rank')
    out=dict(status='names_or_slots_must_change',memory=witness,groups_needed_by_rank=need(witness),
             available_groups=max(len(set(map(group,s))) for s in options))
    if alternatives:
        for order in orders(items,bss,tick):
            for indexes in options:
                rows=assign(order,indexes,alternatives,tick)
                if rows is not None:
                    out.update(status='alternative_names',memory=rows,
                               source=[x['spelling'] for x in sorted(rows,key=lambda x:x['index'])])
                    return out
    return out

if __name__=='__main__':
    data=json.load(open(sys.argv[1]))
    print(json.dumps(solve(data) if isinstance(data,list) else solve(**data),indent=2))

