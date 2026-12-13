import json,csv
r=json.load(open('recovery.json'))
acc={}
for tu in r['tus'].values():
    for f in tu['functions'].values(): acc[int(f['va'],16)]=f['size']
inv=json.load(open('config/functions.json')); inv=inv.get('functions',inv) if isinstance(inv,dict) else inv
elig=[(int(e['va'],16),int(e['end'],16)) for e in inv if e.get('eligible')]
out=[]
for row in csv.DictReader(open('research/tumap/tus.csv')):
    a,b=int(row['first_va'],16),int(row['end_va'],16)
    fs=[(s,e) for s,e in elig if a<=s<b]
    tot=sum(e-s for s,e in fs); ab=sum(acc[s] for s,e in fs if s in acc)
    out.append((tot-ab,row['tu_name'],row['lane'],sum(1 for s,e in fs if s in acc),len(fs),ab,tot))
out.sort(reverse=True)
w=csv.writer(open('build/tu_coverage.csv','w',newline=''));w.writerow('remaining,tu,lane,acc_fn,fn,acc_b,bytes'.split(','));w.writerows(out)
for o in out[:25]: print(*o)
print('total remaining',sum(o[0] for o in out))
