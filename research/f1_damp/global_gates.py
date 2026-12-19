"""Gate all competitive probes. Keep checks accepted neighbours. try checks the target too."""
from globals_test import *
from concurrent.futures import ThreadPoolExecutor

def one(job):
    label,i=job
    f=path(label,i)
    cmd=[sys.executable,'research/f1_damp/local.py','tools/keep.py','gate',TU,'--file',str(f),'--jobs','1']
    p=subprocess.run(cmd,capture_output=True,text=True)
    (D/(f.stem+'.keep')).write_text(p.stdout+p.stderr)
    return dict(body=label,id=i,kept=int(p.returncode==0 and 'every accepted function STRICT' in p.stdout))

def main():
    data=list(csv.DictReader((D/'scores.csv').open()))
    tasks=[]
    for r in data:
        label=r['body']
        i=int(r['id'])
        if (label in ('near','ps') or label=='src' and (not i or int(r['score'])<7616) or
            label in ('roll','bank') and int(r['score'])<500):
            tasks.append((label,i))
    out=[]
    if 'extend' in sys.argv:
        out=[dict(body=r['body'],id=int(r['id']),kept=int(r['kept'])) for r in csv.DictReader((D/'kept.csv').open())]
        done={(r['body'],r['id']) for r in out}
        tasks=[k for k in tasks if k not in done]
    with ThreadPoolExecutor(4) as pool:
        for j,r in enumerate(pool.map(one,tasks)):
            out.append(r)
            if j%10==0 or not r['kept']:print(j,r,flush=True)
            dump(D/'kept.csv',out)
    print('kept',sum(r['kept'] for r in out),'of',len(out))
if __name__=='__main__':main()
