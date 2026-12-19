import sys, json, re
sys.path.insert(0,'build/f1_conn'); sys.path.insert(0,'research')
import an
def info(name):
    d=json.load(open('build/f1_conn/ss_%s/trace.json'%name))
    i=[i for i,n in enumerate(d['publics']) if n[1]=='check_connect_'][0]
    p=d['passes'][i]
    names=p['rough'][0]
    dd,ev,leaves,groups=an.load('build/f1_conn/tr_%s.json'%name)
    g=groups[0]
    multi={n['id'] for n in names if n['savings'] is not None}
    tid=lambda nm:int(re.match(r't(\d+)@',nm).group(1))
    single=[(b['name'],b['savings']) for b in g['before'] if tid(b['name']) not in multi]
    src={}
    for l in ev['reg']:
        if l['source']: src[tid(l['name'])]=l['source']
    return dict(N=len(names), maxid=max(n['id'] for n in names), pattern=''.join('c' if n['savings'] is not None else '.' for n in names),
                savs=[n['savings'] for n in names if n['savings'] is not None], nsingle=len(single), single=single, later=len(p['before'])-len(names), nconf=len(g['before']), frame=p['frame'], src=src,
                sizes=''.join(str(n['size']) if n['size']!=4 else '.' for n in names))
if __name__=='__main__':
    a=info('rebase'); b=info(sys.argv[1])
    for k in ('N','maxid','nsingle','later','nconf','frame'):
        print(k,a[k],b[k], '' if a[k]==b[k] else '<<')
    print('pattern same',a['pattern']==b['pattern'], 'savs same',a['savs']==b['savs'], 'sizes same', a['sizes']==b['sizes'])
    if a['pattern']!=b['pattern']:
        print(a['pattern']); print(b['pattern'])
    if a['savs']!=b['savs']:
        print(a['savs']); print(b['savs'])
    sa=[x[1] for x in a['single']]; sb=[x[1] for x in b['single']]
    print('single savings base',sa); print('single savings this',sb)
    print('named', b['src'])
