import json,statistics as S,sys
R=[json.loads(l) for l in open(sys.argv[1])]; M=['pool','grid','slots','gslots']; D={(r['case'],r['seed'],r['mode']):r for r in R if 'n' in r}
keys=sorted({k[:2] for k in D}); full=[k for k in keys if all((*k,m) in D for m in M)]; print(len(R),'runs, paired in all modes:',len(full),'errors',sum('error' in r for r in R))
cost=lambda r:r['n'] if r['hit'] else 24000*2
for m in M: print(f'{m:7s} solved {sum(D[(*k,m)]["hit"] for k in full)}/{len(full)}  median versions of solved {S.median([D[(*k,m)]["n"] for k in full if D[(*k,m)]["hit"]]) if full else 0:.0f}  mean cost (unsolved = 2x budget) {sum(cost(D[(*k,m)]) for k in full)/len(full):.0f}')
for m in M[1:]:
    w=sum(cost(D[(*k,m)])<cost(D[(*k,'pool')])*.8 for k in full); l=sum(cost(D[(*k,m)])>cost(D[(*k,'pool')])*1.25 for k in full); print(m,'against pool: clearly better',w,'clearly worse',l,'about equal',len(full)-w-l)
for c in sorted({k[0] for k in keys}): print(c,next(r['name'] for r in R if r['case']==c),' | '.join(m+' '+' '.join((str(D[(c,s,m)]['n']) if D[(c,s,m)]['hit'] else '-') if (c,s,m) in D else '?' for s in (1,2,3)) for m in M))
