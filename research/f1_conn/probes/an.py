"""Analyse a wcctrace json: sort lists with roles."""
import json, sys
sys.path.insert(0,'research'); sys.path.insert(0,'tools')
def load(fn):
    d=json.load(open(fn)); ev=d['events']
    leaves={}
    for i,l in enumerate(ev['reg']):
        leaves.setdefault(l['id'],[]).append((i,l))
    groups=[g for g in ev['sort'] if isinstance(g,dict)]
    return d,ev,leaves,groups
def roles(ev):
    """pair up flag temps: E temp (long) contains S temp (short). returns {id:(pairindex,'E'|'S')} in IR order"""
    seen={}
    for l in ev['reg']:
        if l['name'].endswith('@0/4') and l['source'] is None and l['id'] not in seen:
            seen[l['id']]=l
    L=sorted(seen.values(), key=lambda l:(l['first'],-l['last']))
    out={}; k=0; i=0
    flags=[l for l in L if l['savings']==1521 or True]
    # an E temp: range len ~100-110 ; S temp: len 40, with same 'last'
    bylast={}
    for l in L: bylast.setdefault(l['last'],[]).append(l)
    pairs=[]
    for last,ls in sorted(bylast.items()):
        if len(ls)==2:
            a,b=sorted(ls,key=lambda l:l['first'])
            pairs.append((a,b))
    pairs.sort(key=lambda p:p[0]['first'])
    for k,(a,b) in enumerate(pairs):
        out[a['id']]=(k,'E'); out[b['id']]=(k,'S')
    return out,pairs
if __name__=='__main__':
    d,ev,leaves,groups=load(sys.argv[1])
    r,pairs=roles(ev)
    print('pairs',len(pairs))
    for gi,g in enumerate(groups):
        print('group',gi,len(g['before']))
        pos={x:i for i,x in enumerate(g['actual'])}
        for i,b in enumerate(g['before']):
            ro=r.get(b['id'])
            lf=leaves.get(b['id'])
            src=lf[0][1]['source'] if lf else None
            rng='%d..%d'%(lf[0][1]['first'],lf[0][1]['last']) if lf else ''
            print('%3d %-10s sav %5d fl %x -> pos %3d  %s %s %s'%(i,b['name'],b['savings'],b['flags'],pos[b['id']], ('%d%s'%ro) if ro else '', src or '', rng))
