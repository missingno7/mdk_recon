"""Run python -I research/process/costs.py at root. Local, cutoff fixed. Sampled command prefixes in local scratch only."""
import csv, json, re
from datetime import datetime
from pathlib import Path
out=Path('research/process')
tmp=Path('build/process')
tmp.mkdir(exist_ok=True,parents=True)
cut='2026-12-12T22:26:29'
def table(file,rows):
    with (out/file).open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def first(p):
    return p['content'][0]['text']
def label(prompt):
    m=re.match(r'# (?:Pilot matching|Matching|Continue) lane .(\w+)',prompt)
    if m:return m[1]+('-pass2' if 'Continue' in prompt[:20] else '')
    m=re.match(r'# Integration round (\d)',prompt)
    if m:return 'integ'+m[1]
    return next((s for t,s in [('infrastructure','infra'),('Japanese','ps1'),('magazine','demo'),('external MDK','external'),('toolchain','toolchain'),('transfer','xwalk'),('consolidate','labels'),('data segment','datalayout'),('translation-unit','tumap'),('stack slots','stackslots'),('Macintosh','mac')] if t in prompt.splitlines()[0]),'?')
def price(model,u):
    i,c,o=u
    return {'astra':8,'sol':2,'terra':1,'luna':.5}[model]*(i-.95*c+5*o)/1e6
def trial(f):
    with f.open(encoding='utf8') as fp:
        meta=json.loads(next(fp))['payload']
        if meta['cwd'].lower()!=str(Path.cwd()).lower():return
        turns=[]; ticks=[]; cmd=''; output=''; prev=(0,0,0); prompts=[]
        for lineno,line in enumerate(fp,2):
            if line[:50].find('timestamp')<0:continue
            j=json.loads(line)
            if j['timestamp']>=cut:break
            p=j['payload']; typ=p.get('type')
            if typ=='task_started':
                turns.append([j['timestamp'],'open','','',len(ticks)])
            if j['type']=='turn_context':
                model=p['model'].split('-')[-1];effort=p.get('effort')
            if p.get('role')=='user' and not first(p).startswith('# AGENTS'):prompts.append(first(p))
            if typ=='task_complete':
                msg=p.get('last_agent_message') or ''
                turns[-1][1:4]=[j['timestamp'],msg[:45].splitlines()[0] if msg else '',len(ticks)]
            if typ=='custom_tool_call':cmd+=p['input']
            if typ=='function_call':cmd+=p['arguments']
            if typ in ['custom_tool_call_output','function_call_output']:output+=str(p.get('output'))
            if typ!='token_count' or not p.get('info'):continue
            u=p['info']['total_token_usage']
            cur=tuple(u[k] for k in ('input_tokens','cached_input_tokens','output_tokens'))
            if cur==prev:continue
            delta=tuple(a-b for a,b in zip(cur,prev));prev=cur
            assert min(delta)>=0
            ticks.append((cmd,output,delta,lineno)); cmd=output=''
    if not ticks or not prompts:return
    lane=label(prompts[0])
    if lane=='?':print('unknown',prompts[0][:65]);return
    return lane,model,effort,turns,ticks,prev,meta['id']
def signal(r):
    err=re.search(r'not recognized as|ParserError|CommandNotFoundException|cannot find path|Traceback \(most recent|SyntaxError:|InvalidOperation:|failed to find expected|failed to match|verification failed: Failed to find|TypeError:|unrecognized arguments|cannot bind argument|is not defined|FileNotFoundError|ModuleNotFoundError|could not find a part of',r,re.I)
    return "friction" if err else "none"
samples=['core06','core11','core21','render04','core28']
sessions=[];log=[];commands=[]
for f in sorted((Path.home()/'.codex/sessions/2026/12/12').glob('*.jsonl')):
    if f.name[8:27]>'2026-12-12T23-26-28':continue
    data=trial(f)
    if not data:continue
    lane,model,effort,turns,ticks,total,sid=data
    start=turns[0][0]; end=turns[-1][1]
    minutes=round((datetime.fromisoformat(end)-datetime.fromisoformat(start)).total_seconds()/60,2) if end!='open' else ''
    i,k,o=total
    sessions.append(dict(lane=lane,session=sid,model=model,effort=effort,start=start,end=end,minutes=minutes,tasks=len(turns),ticks=len(ticks),input=i,cached=k,output=o,usd=round(price(model,total),6),status=turns[-1][2]))
    if lane not in samples:continue
    for n,(cmd,r,u,lineno) in enumerate(ticks,1):
        cat=signal(r)
        c=re.sub(r'\s+',' ',cmd).replace("await eval(load(''))",'')[:110]
        commands.append(f'{lane} {n} {cat} {c}')
        log.append(dict(lane=lane,tick=n,token_event_line=lineno,signal=cat,input=u[0],cached=u[1],output=u[2],usd=round(price(model,u),8)))
table('sessions.csv',sessions);table('ticks.csv',log)
(tmp/'calls.txt').write_text('\n'.join(commands),encoding='utf8')
print(len(sessions),len(log))
