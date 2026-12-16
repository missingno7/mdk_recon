"""cost.py LANE...: tokens, calls, mean context and exact functions per lane (from ~/.codex sessions, found by the lane's brief path). From rayman_recon."""
import collections,json,re,sys
from pathlib import Path
files=sorted((Path.home()/'.codex'/'sessions').rglob('rollout-*.jsonl'),key=lambda p:p.stat().st_mtime)[-400:]; tot=collections.Counter()
for lane in sys.argv[1:]:
    hit=None
    for p in reversed(files):
        with open(p,encoding='utf8',errors='replace') as f:
            if re.search(r'(?:build/lanes|candidates)/'+lane+r'\b',f.read(200000)): hit=p; break
    if not hit: print(lane,'no session'); continue
    u={}; calls=fail=0; ctx=[]
    for l in open(hit,encoding='utf8',errors='replace'):
        try: q=(json.loads(l).get('payload') or {})
        except ValueError: continue
        t=q.get('type')
        if t=='token_count':
            i=q.get('info') or {}; u=i.get('total_token_usage') or u; c=(i.get('last_token_usage') or {}).get('input_tokens')
            if c: ctx.append(c)
        elif t in('function_call_output','custom_tool_call_output'):
            s=str(q.get('output')); calls+=1; fail+='Traceback' in s or 'FullyQualifiedErrorId' in s
    d=Path('build/lanes',lane,'exact'); n=len(list(d.glob('*.c'))) if Path('build/lanes',lane).exists() else None       # only short-loop lanes keep exact/
    inp,cach,out=u.get('input_tokens',0),u.get('cached_input_tokens',0),u.get('output_tokens',0)
    w=(inp-cach)+cach*.1+out*8; tot['w']+=w; tot['n']+=n or 0
    print(f'{lane}: input {inp/1e6:.1f}M (cached {cach/1e6:.1f}M) output {out/1e3:.0f}k | weighted {w/1e6:.2f}M | calls {calls} failed {fail} | mean context {sum(ctx)//max(1,len(ctx))//1000}k | exact files {"unknown" if n is None else n}')
print(f"all: weighted {tot['w']/1e6:.2f}M")
