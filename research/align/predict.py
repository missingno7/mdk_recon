"""Replay compiler allocation history. Predict the rare -1 BEFORE looking at +b8 or label input.
Trace addresses are run-local. W is a possible source, R propagates the full copied record.
Other data structures may overwrite a field, so measure false hits as well as misses.
"""
from experiment import *
groups=['99','lf','explicit','tiny80','sm_ab','sm_ba','sm_stmt1','tinylong',
        'sm_pairs79','sm_pairs81','sm_stmt3','sm_subdir']
fmt=lambda x:hex(x) if x is not None else ''
def replay(n):
 key={'lf':'reallf','explicit':'wide_explicit'}.get(n,n)
 base=archive if n in ('99','tiny80') else out
 data=code(base/(key+'.obj'))
 assert data==code(out/('trace'+n+'.obj'))
 memory,active,emitted={},{},{}
 stats=Counter()
 rows=[]
 writes=set()
 for line in (out/('trace'+n+'.log')).read_text().splitlines():
  f=line.split()
  if not f:continue
  t=f[0]
  if t not in ('A','R','W','E','P','Q'):continue
  stats[t]+=1
  ptr=int(f[1],16)
  if t=='A':
   pred=memory.get(ptr+0xb8)
   seen=int(f[3])
   stats['plus4_only']+=(ptr+0xb8 in writes)
   stats['predicted']+=bool(pred)
   stats['seen']+=seen==-1
   stats['false_positive']+=bool(pred) and seen!=-1
   stats['missed']+=not pred and seen==-1
   block=dict(orig=ptr,label=int(f[2],16),b8=seen,pred=pred,ordinal=stats[t])
   active[ptr]=block
   assert int(f[5])==1
   # Known constructor writes and initial source-line and flag stores.
   for i in [*range(0,0x68,4),0xa8,0xb0,0xc4,0xc8,0xcc,0xd4,0xdc,0xe8]:
    memory.pop(ptr+i,None)
  elif t=='R':
   dest=int(f[2],16)
   active[dest]=active.pop(ptr)
   assert abs(dest-ptr)>=0xec
   for i in range(0,0xec,4):
    if ptr+i in memory:
     origin,chain=memory[ptr+i]
     memory[dest+i]=(origin,chain+[(ptr,dest,i)])
    else:memory.pop(dest+i,None)
  elif t=='W':
   block=active[ptr]
   block.update(writer=stats[t],wptr=ptr)
   memory[ptr+0xb4]=(block,[])
   writes.add(ptr+0xb4)
  elif t=='E':
   block=active[ptr]
   assert block['label']==int(f[2],16) and block['wptr']==ptr
   stats['changed']+=block['b8']!=int(f[3])
   block.update(value=int(f[3]))
   emitted[block['label']]=block
  elif t=='Q':
   # 67952 builds several kinds of record. The first Q after E is its label.
   if ptr in emitted and 'queued' not in emitted[ptr]:emitted[ptr]['queued']=int(f[2],16)
  else:
   mask=int(f[3],16)
   block=emitted.pop(int(f[2],16),None)
   if block is None:
    stats['separate']+=1
    if n in ('99','lf','explicit') and ptr in (0x135d8,0x135d9):
     assert mask==3
     stats['table_pc']=ptr
     stats['table_pad']=(-ptr&mask)
    continue
   block.update(pc=ptr,mask=mask)
   expected=3 if block['value']==-1 else 0
   if n=='sm_pairs81':assert block['queued']==expected
   fill=(-ptr&expected)
   assert fill==(-ptr&mask) and data[ptr:ptr+fill].hex()==('','90','8bc0','8d4000')[fill],(n,hex(ptr),mask,expected,data[ptr:ptr+fill].hex(),f)
   stats['pad_errors']+=fill!=(-ptr&(3 if block['pred'] else 0))
   stats['aligned']+=mask!=0
   stats['padded']+=fill!=0
   stats['paired']+=1
   stats['mask_errors']+=(mask!=0)!=bool(block['pred'])
   rows.append(block)
 picked=[]
 for r in rows:
  if not (r['pred'] or r['mask'] or r['value']==-1 or (n in ('99','lf','explicit') and r['pc'] in (0xf0a9,0x104eb))):continue
  w,chain=r['pred'] or ({},[])
  fill=-r['pc']&r['mask']
  picked.append(dict(name=n,pc=fmt(r['pc']),constructor_no=r['ordinal'],original=fmt(r['orig']),
                final=fmt(r['wptr']),word=fmt(r['orig']+0xb8),donor_pc=fmt(w.get('pc')),
                donor_block=fmt(w.get('wptr')),write_no=w.get('writer',''),
                copy_path=' '.join(f'{hex(a)}->{hex(b)}+{hex(i)}' for a,b,i in chain),
                predicted_minus_one=bool(w),b8=r['b8'],input=r['value'],queued=r.get('queued',''),mask=r['mask'],pad=fill,
                emitted=data[r['pc']:r['pc']+fill].hex()))
 columns='A R W E P plus4_only predicted seen false_positive missed changed paired aligned padded separate mask_errors pad_errors table_pc table_pad'
 return dict(name=n,**{k:stats[k] for k in columns.split()}),picked
def watch_summary():
 events=[]
 for key in ['lf','tiny','origin']:
  assert code(out/('watch'+key+'.obj'))==code(out/('trace'+('lf' if key=='lf' else 'tiny80')+'.obj'))
  for line in (out/('watch'+key+'.log')).read_text().splitlines():
   p=line.split()
   if p and p[0]=='START':
    addr=p[2]
   if p and p[0]=='ACCESS':
    if key=='lf' and len(events)==3:break
    events.append(dict(name=key,word=addr,next_pc=p[1],eax=p[2],ebx=p[3],ecx=p[4],edx=p[5],value=p[6]))
    if (key=='tiny' and p[1]=='694764f4') or (key=='origin' and p[5].endswith('266c') and p[3]=='ec' and p[4]=='54'):break
 assert [r['next_pc'] for r in events[:3]]==['6947349b','694764f4','69446d2c']
 save('access.csv',events)
if __name__=='__main__':
 results,events=zip(*(replay(n) for n in groups))
 save('traces.csv',results)
 save('events.csv',sum(events,[]))
 watch_summary()
 print(Counter({k:sum(r[k] for r in results) for k in results[0] if k!='name' and not k.startswith('table')}))
