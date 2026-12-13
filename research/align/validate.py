"""Independent placed and unplaced block checks and full-extent loop receipt checks."""
from experiment import *
import blockdiff as bd
from difflib import unified_diff
img=bd.pe.load()
funcs=bd.funcmap.inventory(img)
db=bd.symbols.bindings(img,funcs)
at=compare.placements([],vm/'tr_alcmd.placements.json',tu)
public='tcmd_alien_'
va=at[public]=0x440bc8
oracle=bd.Graph(bd.oracle(img,va,funcs[va]),1)
def obj(path):
 m=compare.object_module(path)
 ctx=compare.Comparison(m,img,funcs,db,at,tu)
 return bd.Graph(bd.candidate(m,public,ctx),1)
def read(p):return json.loads(p.read_bytes())
def write(p,d):p.write_text(json.dumps(d,indent=1)+'\n')
def rows(r):return {x['name']:x for x in r['rows']}
def matched(d):return {x['oracle'] for x in d['blocks'] if x['result']=='matched'}
def cells(image):return {k-image.start:[x-image.start for x in v] for k,v in image.tables.items()}
old=obj(archive/'99.obj')
before=read(archive/'receipt99.json')
assert before['source_sha256']==sha(src)==sha((archive/'99.c').read_bytes())
peers=read(archive/'99.peers.json')
assert len(peers)==26 and peers==read(archive/'0.peers.json')
sites=(0xfc21,0x12d11)
slices=lambda im:[im.read(im.start+i,n).hex() for i,n in zip(sites,(5,3))]
def check(n,receipt):
 g=obj(out/(n+'.obj'))
 co=code(out/(n+'.obj'))
 rec=read(out/(receipt+'.json'))
 assert rec['source_sha256']==sha((out/(n+'.c')).read_bytes())
 if n=='reallf':assert rec['preprocessed_sha256']==before['preprocessed_sha256']
 assert rec['segments'][0]['hex']==co.hex()
 assert {k:x['status'] for k,x in rows(rec).items() if k!=public}==peers
 peerrows=[]
 for k,s in peers.items():
  a,b=rows(before)[k],rows(rec)[k]
  assert all(a[t]==b[t] for t in ('va','size','status','got','want','unknown','missing'))
  peerrows.append(dict(name=k,va=hex(a['va']),size=a['size'],status=s,old_off=hex(a['offset']),new_off=hex(b['offset']),got_sha256=b['got']))
 save(receipt+'.peers.csv',peerrows)
 r=rows(rec)[public]
 assert r['status']=='RELOC_NORMALIZED' and len(r['missing'])==270
 assert g.image.end-g.image.start==r['size']==oracle.image.end-va==103868
 assert g.image.start==0x8c8
 assert slices(g.image)==slices(oracle.image)==['740d908b85','8d4000']
 assert cells(g.image)==cells(oracle.image)
 d=bd.summary(oracle,g,old)
 write(out/(n+'.diff.json'),d)
 assert all(x['candidate']-g.image.start==x['oracle']-va and x['size']==x['candidate_size'] for x in d['blocks'])
 assert d['summary']['matched']==3304 and d['summary']['reasons']==dict(matched=3304,**{'unknown-reference':163})
 cli=read(out/(n+'.cli.json'))
 for view,res in [('cli',cli),('diff',d)]:
  baseline=read(archive/('99.'+view+'.json'))
  assert matched(res)==matched(baseline)|{va+0xfc23}
  assert res['summary']['gained']==[va+0xfc23] and not res['summary']['lost']
  assert res['summary']['same_shape']==3467
 assert g.owners[0x104eb]=={74}
 assert g.owners[0xf0a9]=={49}
 tables={hex(k):len(v) for k,v in cells(oracle.image).items()}
 return dict(source_sha256=rec['source_sha256'],preprocessed_sha256=rec['preprocessed_sha256'],
             baseline_preprocessed_sha256=before['preprocessed_sha256'],code_sha256=sha(co),profile=rec['profile'],
             code_bytes=len(co),extent=r['size'],status=r['status'],missing=len(r['missing']),
             peer_counts=Counter(peers.values()),cli=cli['summary'],placed=d['summary'],
             equal_offset_and_size_blocks=len(d['blocks']),table_entries_checked=tables,
             at_fc21_and_12d11=dict(oracle=slices(oracle.image),build99=slices(old.image),candidate=slices(g.image)))
if __name__=='__main__':
 assert code(out/'wide_explicit.obj')==code(out/'reallf.obj')
 patch=unified_diff(src.decode().replace('\r\n','\n').splitlines(True),(out/'wide_explicit.c').read_text().splitlines(True),
                    fromfile='a/candidates/vm02/tr_alcmd.c',tofile='b/candidates/vm02/tr_alcmd.c')
 # Keep this a review artifact. Recreate with isolate.wider() to preserve the CRLF bytes.
 (lane/'action.diff').write_bytes(''.join(patch).replace('\r\n','\n').encode())
 summary={n:check(n,r) for n,r in [('wide_explicit','explicit'),('reallf','lf')]}
 write(lane/'validation.json',summary)
 print(json.dumps(summary['wide_explicit'],indent=1))
