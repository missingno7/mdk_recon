"""Write research tables, including the same solver with all explicit pairs withheld."""
from collections import Counter,defaultdict
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from features import SYMBOLS
from cross import (P,M,REVIEW,OUT,anchors,bounds,db,mac,names,pc,ps,psfiles,
                   result,rows,sha,spell,table,tus,units)


def inversions(seq):
    return sum(a>b for k,a in enumerate(seq) for b in seq[k+1:])


def run():
    pins = anchors()
    out,blind = result(pins),result({})
    rev = {j:i for i,(j,_,_) in out.items()}
    assert len(out)==len(rev) and all(rev[j]==i for i,j in pins.items())
    pairs,conflicts,checks,ablation = [],[],[],[]
    for i,(j,level,why) in out.items():
        name = names[j]
        sig = name+'('+(rows[j][4] or '?')+')'
        pairs.append([pc.addr[i],name,sig,level,why])
        for old,status in db[i]:
            if old!=name:
                conflicts.append([pc.addr[i],old,status,name,sig,level,tus[i],ps.get(i,{}).get('c_name',''),why])
    for i,(j,level,why) in blind.items():
        ablation.append([pc.addr[i],mac.addr[j],names[j],level,ps.get(i,{}).get('c_name',''),why])
    for i,r in sorted(ps.items()):
        j,level,_ = out[i]
        h,k,_ = blind.get(i,(None,'',''))
        state = ('exact mangling' if r['ps1_name_mangled']==rows[j][2][1:] else
                 'same spelling' if spell(i,j) else 'different spelling')
        checks.append([pc.addr[i],r['ps1_name_mangled'],r['confidence'],r['ps1_file'],mac.addr[j],
                       rows[j][2],state,level,names[h] if h is not None else '',k])
    table('pc_names.csv','pc_va mac_name signature confidence evidence',pairs)
    table('conflicts.csv','pc_va db_name db_status mac_name signature confidence tu ps1_name evidence',conflicts)
    table('ps1_check.csv','pc_va ps1_mangled ps1_confidence ps1_file mac_addr mac_mangled comparison confidence withheld_name withheld_confidence',checks)
    table('withheld.csv','pc_va mac_addr mac_name confidence ps1_name evidence',ablation)
    from pef import demangle
    type_rows = defaultdict(list)
    for i,(j,level,_) in out.items():
        for label in sorted(set(demangle(rows[j][2])[2])):
            type_rows[label].append((pc.addr[i],names[j],level))
    table('pc_types.csv','type pc_va mac_name confidence',
          ((label,*hit) for label in sorted(type_rows) for hit in type_rows[label]))
    for label,g in [('pc',pc),('mac',mac)]:
        table(label+'_features.csv','function site kind value',sorted(g.evidence))
    groups,order,by_tu = [],[],[]
    rank = {t:i for i,t in enumerate(units,1)}
    for (lo,t),(hi,_) in zip(bounds,bounds[1:]):
        cohort = [j for j in range(lo,hi) if j in rev]
        stems = Counter(f for n in names[lo:hi] for f in psfiles[n])
        for j in range(lo,hi):
            i = rev.get(j)
            order.append([j,mac.addr[j],names[j],t,' '.join(sorted(psfiles[names[j]])),
                          pc.addr.get(i,''),out[i][1] if i is not None else ''])
        groups.append([lo,hi-1,mac.addr[lo],names[lo],names[hi-1],hi-lo,t,rank.get(t,''),
                       units.get(t,{}).get('path',''),len(cohort),sum(spell(rev[j],j) for j in cohort),
                       inversions([rev[j] for j in cohort]),' '.join(f'{k}={n}' for k,n in sorted(stems.items()))])
    for t,u in units.items():
        assert int(u['n_functions'])==len(P[t]) and u['first_va']==pc.addr[P[t][0]]
        hits = [i for i in P[t] if i in out]
        levels = Counter(out[i][1] for i in hits)
        by_tu.append([rank[t],t,u['path'],u['confidence'],u['first_va'],len(P[t]),
                      ' '.join(str(lo) for lo,x in bounds[:-1] if t==x),len(M[t]),len(hits),
                      levels['high'],levels['medium'],levels['low'],inversions([out[i][0] for i in hits])])
    table('order.csv','mac_index mac_addr name proposed_tu ps1_files pc_va confidence',order)
    table('groups.csv','first_index last_index mac_addr first_name last_name count proposed_tu pc_tu_rank pc_path mapped same_ps1_name inversions ps1_stems',groups)
    table('tu_compare.csv','pc_rank tu_name pc_path tu_confidence first_va pc_count mac_first_indices mac_count mapped high medium low inversions',by_tu)
    table('unmapped_pc.csv','pc_va tu_name existing_name',((pc.addr[i],tus[i],' '.join(n for n,_ in db[i])) for i in pc.addr if i not in out))
    mapped_tus = [t for t in units if any(i in out for i in P[t])]
    seq = [rank[t] for t in sorted(mapped_tus,key=lambda t:M[t][0])]
    # Pure spelling test without the order solver, performed on the existing PC TU map.
    unique = {i:names.index(r['c_name']) for i,r in ps.items() if names.count(r['c_name'])==1}
    per_file = [[unique[i] for i in pp if i in unique] for pp in P.values()]
    summary = dict(mapped=len(out),pc_inventory=len(pc.addr),mac_inventory=len(rows),
                   ps1_unique=len(unique),ps1_within_pairs=sum(len(s)*(len(s)-1)//2 for s in per_file),
                   ps1_within_inversions=sum(inversions(s) for s in per_file),
                   ps1_group_disagreements=sum(j not in M[tus[i]] for i,j in unique.items()),
                   confidence=Counter(x[1] for x in out.values()),ps1=Counter(x[6] for x in checks),
                   anchors=len(pins),reviewed=len(REVIEW),distinct_pc_tus=len(mapped_tus),
                   total_tus=len(units),between_tu_inversions=inversions(seq),
                   between_tu_pairs=len(seq)*(len(seq)-1)//2,within_tu_inversions=sum(r[-1] for r in by_tu),
                   within_tu_pairs=sum(r[8]*(r[8]-1)//2 for r in by_tu),
                   conflicts=Counter(r[2] for r in conflicts),unlabelled=Counter(out[i][1] for i in out if not db[i]),
                   matched_spellings=sum(any(n==names[j] for n,_ in db[i]) for i,(j,_,_) in out.items()),
                   no_ps1=Counter(l for i,(j,l,e) in out.items() if i not in ps),
                   withheld=Counter('unmapped' if i not in blind else 'agree' if spell(i,blind[i][0])
                                    else 'disagree' for i in ps),
                   withheld_all=len(blind),withheld_same=sum(i in blind and blind[i][0]==r[0] for i,r in out.items()),
                   strings=sum(' | strings ' in r[2] for r in out.values()),
                   constants=sum(' | FP ' in r[2] for r in out.values()),
                   order_only=sum('order/shape only' in r[2] for r in out.values()),
                   mapped_bytes=sum(pc.size[i] for i in out),pc_bytes=sum(pc.size.values()))
    print(json.dumps(summary,indent=2))
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    sources = ['config/functions.json','config/symbols.json','config/asset_hashes.json',
               'research/crosswalk/names.csv','research/ps1/functions.json',
               'research/tumap/tus.csv','research/tumap/functions.csv']
    for entry in json.loads(Path('config/asset_hashes.json').read_bytes()):
        if entry['path'] in ('assets/gog/MDKD3D.EXE','assets/MDK.toast_.sit','assets/MDK_1.0.1_Update.sit'):
            assert sha(Path(entry['path']).read_bytes())==entry['sha256']
            sources.append(entry['path'])
    assert len(sources)==10
    table('db_snapshot.csv','pc_va name status',((pc.addr[i],n,s) for i in pc.addr for n,s in db[i]))
    table('inputs.csv','file sha256',((path,sha(SYMBOLS if path=='config/symbols.json'
          else Path(path).read_bytes())) for path in sources))


if __name__=='__main__':
    run()
