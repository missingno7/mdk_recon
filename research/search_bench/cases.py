"""Benchmark cases: accepted functions with nine or more locals; the sampler gets the declarations without their order. Writes build/search_bench/cases.json."""
import json,re,sys; sys.path.insert(0,'tools'); from permute_edits import bounds
R=json.load(open('recovery.json')); out=[]
DECL=re.compile(r'(?:const |unsigned |signed |struct )*[A-Za-z_]\w* [^;(){}=]+;$')
size={f['va']:f['size'] for f in json.load(open('config/functions.json'))['functions']}
import symbols as S
rows=S.load(); rows=rows.get('symbols',rows) if isinstance(rows,dict) else rows
for tu,r in R['tus'].items():
    if not tu.endswith('.c'): continue
    try: src=open(tu,encoding='latin1',newline='').read().replace('\r\n','\n')
    except OSError: continue
    for pub,va in re.findall(r'"([\w]+_)": \{[^{}]*?"va": "(\w+)"',json.dumps(r)) or []:
        out.append((tu,pub,va))

cases=[]
for tu,pub,va in out:
    src=open(tu,encoding='latin1',newline='').read().replace('\r\n','\n')
    try: a,e=bounds(src,pub.strip('_'))
    except Exception: continue
    b=src[a:e]; L=b.split('\n')[1:]; k=0
    while k<len(L) and DECL.match(L[k].strip()) and not L[k].strip().startswith(('return','extern','static')): k+=1
    names=sum(l.count(',')+1 for l in L[:k])
    if names<9 or size[va]>3200: continue
    cases.append((names,size[va],tu,pub,va,'{\n<<\n'+'\n'.join(L[:k])+'\n>>\n'+'\n'.join(L[k:])))
cases.sort(reverse=True); J=[]
for n,z,tu,pub,va,t in cases[:40]:
    f=f'build/search_bench/{va}.txt'; open(f,'w',encoding='latin1').write(t); J.append([tu,pub,va,tu,f,n,z])
json.dump(J,open('build/search_bench/cases.json','w'),indent=0); print(len(J)); [print(*x[1:3],*x[5:]) for x in J]
