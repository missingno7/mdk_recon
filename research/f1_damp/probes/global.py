"""Trace both compilations and check the same source operation with one more scalar name."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from global_trace import trace,wcctrace,summary,signature,D
def probe(name,source):
    out=D/name
    out.mkdir(exist_ok=True,parents=True)
    src=out/'adjust.c'
    src.write_text(source)
    raw=trace.observe(src,out,'main/adjust.c')
    meta,reg=wcctrace.collect(src,'main/adjust.c','adjust_',out,['sort'])
    assert raw['sha256']==meta['sha256']
    rr=next(x['before'] for x in reg['sort'] if 'before' in x)
    a=raw['passes'][0]
    rough=summary(a['rough'][0])
    layout=[(v['id'],v['offset'],v['size'],v['loc']) for v in a['after'] if v['loc']<0 and not v['flags']&2]
    count=sum(x['name']=='class1' for x in rr)
    print(name,len(rr),'conflicts,',count,'class1,',len(rough),'early,',len(a['before']),'final,',signature(rough),layout)
    return count,rough,layout
source=Path(__file__).with_suffix('.c').read_text()
a=probe('member',source)
b=probe('scalar',source.replace('timing.seconds','seconds'))
assert b[0]==a[0]+1 and b[1:]==a[1:]
