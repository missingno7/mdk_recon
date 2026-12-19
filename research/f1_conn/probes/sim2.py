"""Full pipeline simulation from the temp-name list: rough sort -> conflict list -> conflict sort -> S/E pattern -> homes.
   python build/f1_conn/sim2.py SSDIR WCCTRACE.json"""
import sys, json, re, copy
sys.path.insert(0,'research'); sys.path.insert(0,'build/f1_conn'); sys.path.insert(0,'research/f1_conn/probes')
from stackslots.predict import shell, rough
import an
ARMS=[('p0',39,4),('p1',34,4),('p2',29,4),('p3',24,4),('p6',19,4),('p7',14,4),('p5',7,6),('el',0,6)]
TARGET_F='di ax di ax  di ax di di  di di di di  ax ax ax di  di di ax ax  ax di ax ax  ax di di di di di  di di di di ax di'.split()
TARGET_S='28 88 24 60  4c 2c 40 34  20 3c 38 44  48 50 80 18  5c 6c 64 54  14 30 98 90  1c 10 70 68 78 74  9c 94 8c 84 58 7c'.split()
TARGET_S=[int(x,16) for x in TARGET_S]
class Sim:
    def __init__(s, ssdir, wt, public='check_connect_'):
        d=json.load(open(ssdir+'/trace.json'))
        i=[i for i,n in enumerate(d['publics']) if n[1]==public][0]
        s.p=d['passes'][i]
        s.names=s.p['rough'][0]
        s.later=[n for n in s.p['before'] if n['id']>max(x['id'] for x in s.names)]
        dd,ev,leaves,groups=an.load(wt)
        s.g=groups[0]
        r,pairs=an.roles(ev)
        tid=lambda name:int(re.match(r't(\d+)@',name).group(1))
        s.E={};s.S={}
        for l in ev['reg']:
            if l['id'] in r:
                k,w=r[l['id']]
                (s.E if w=='E' else s.S)[k]=tid(l['name'])
        s.order=[]
        for n,first,cnt in ARMS: s.order+=list(range(first,first+cnt))
        multi={n['id'] for n in s.names if n['savings'] is not None}
        s.single=[]; s.final={}
        for b in s.g['before']:
            t=tid(b['name'])
            if t in multi: s.final[t]=b['savings']
            else: s.single.append((('s',t,len(s.single)),b['savings']))
        s.nz=7
        s.dbl=[n['id'] for n in s.p['after'] if n['loc']!=2147483647 and n['size']==8]
    def run(s, names=None, single=None, later=None, final=None):
        names=names if names is not None else s.names
        single=single if single is not None else s.single
        later=later if later is not None else s.later
        final=final or s.final
        r0=shell(names,rough)
        conf=list(single)+[(n['id'],final.get(n['id'],1521)) for n in reversed(r0) if n['savings'] is not None]
        srt=shell(conf,lambda a,b:a[1]>b[1])
        pos={x[0]:i for i,x in enumerate(srt)}
        forms=['di' if pos[s.E[k]]<pos[s.S[k]] else 'ax' for k in s.order]
        spilled={ (s.S[k] if f=='di' else s.E[k]):j for j,(k,f) in enumerate(zip(s.order,forms))}
        def earlier(x,y):
            if x['size']!=y['size']:return x['size']<y['size']
            return x['id']==y['id'] and x['offset']>y['offset']
        hs=shell(list(later)+r0,earlier)
        off=0xc; slots=[None]*len(s.order); extra={}
        for n in hs:
            i=n['id']
            if i in spilled: off+=4; slots[spilled[i]]=off
            elif i==s.nz: off+=4; extra['nz']=off
            elif i in s.dbl: off+=8; extra[i]=off
        return forms,slots,extra,srt,hs
    def score(s,forms,slots):
        return sum(a!=b for a,b in zip(forms,TARGET_F)), sum(a!=b for a,b in zip(slots,TARGET_S))
if __name__=='__main__':
    S=Sim(sys.argv[1],sys.argv[2])
    f,sl,ex,srt,hs=S.run()
    print(' '.join(f)); print(' '.join('%x'%x for x in sl)); print({k:hex(v) for k,v in ex.items()})
    print('score vs target',S.score(f,sl))
    print('final-sort reproduced', [x[0] for x in srt][:8])
