"""Add an independent in-place score assuming the proposed aliases really bind at the PC VAs.
These assumptions live only in a diagnostic bsearch Unit. They have no effect on keep, try or the project.
Run after globals_test, global_gates and global_trace."""
import local
local.route()
from globals_test import *
def read(name):
    with (D/(name+'.csv')).open(newline='') as f:return {(r['body'],int(r['id'])):r for r in csv.DictReader(f)}
def main():
    batch,gate,traces=map(read,['scores','kept','full'])
    if 'merge' not in sys.argv:
        bsearch.start((TU,path('near',0),slots.PUB,VA))
        u=bsearch.UNIT
        for expr,typ,alias,a,*_ in rows:
            assert u.names.setdefault('_'+alias,int(a,16))==int(a,16)
        direct=[]
        for (body,i),r in batch.items():
            src=path(body,i).read_text('latin1')
            spelling=u.body(src)
            assert u.full(spelling)==src
            key,size,s,b,d,*_=bsearch.inplace(spelling)
            direct.append(dict(body=body,id=i,test_va_score=s,test_va_size=size,test_va_bytes=b,test_va_distance=d,
                               test_va_key=key.hex()))
            if i==37:
                print(body,collections.Counter(r['test_va_score'] for r in direct if r['body']==body),flush=True)
                dump(D/'bound.csv',direct)
    direct=read('bound')
    out=[]
    for k,r in batch.items():
        rec={**r,**direct[k],'keep_peers':gate.get(k,{}).get('kept','')}
        if k in traces:
            rec.update(traces[k])
            # In-place bsearch discards trailing zero fill past the reference extent.
            delta=int(rec['full_size'])-int(rec['test_va_size'])
            if delta:
                got=slots.function_code(D/('t'+path(*k).stem)/'plain.obj')
                assert len(got)>4684 and got.endswith(bytes(delta))
            assert int(rec['full_masked_bytes'])-int(rec['test_va_bytes'])==delta,k
        out.append(rec)
        if int(rec['test_va_score'])<int(direct[(k[0],0)]['test_va_score']):
            print('improved',k,rec['alias'],rec['test_va_score'])
    dump(HERE/'global_scores.csv',out)
    print(len(out),'rows',len(gate),'keep',len(traces),'traces')
if __name__=='__main__':main()
