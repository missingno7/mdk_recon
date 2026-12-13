"""Print selected oracle and reconstructed instructions. Review unmatched constants by multiset."""
import os, sys, csv, collections, json
from pathlib import Path
import capstone
sys.path.insert(0,'tools')
import semdiff, symbols, gate
here = Path(__file__).parent

def run():
    os.environ['MDK_SCRATCH']='build/wt1'
    state = symbols.ledger()
    ctx = gate.context(state)
    md = capstone.Cs(3,4)
    md.detail = md.skipdata = True
    targets = collections.defaultdict(list)
    with (here/'semdiff.csv').open() as source:
        for r in csv.DictReader(source):
            if r['tu'] and (r['kind'] not in ('none','stack') or r['name'] in sys.argv[1:]):
                targets[r['tu']].append(r)
    results = []
    for tu, changes in targets.items():
        names = {r['name'] for r in changes}
        if sys.argv[1:] and not names.intersection(sys.argv[1:]):
            continue
        rows, _ = semdiff.rebuild(Path(tu),tu,state,ctx)
        for row in rows:
            name = row['name']
            if sys.argv[1:] and name not in sys.argv[1:]: continue
            if not sys.argv[1:] and name not in names:continue
            base = row['va']
            d = row.get('diagnostic',row)
            seqs = [list(md.disasm(b[base-row['diff_base']:],base)) for b in (row['want'],d['got'])]
            if sys.argv[1:]:
                print(name)
                for x,y in zip(*seqs):
                    print(f'{x.address-base:03x} {x.mnemonic:6} {x.op_str:34} | {y.address-base:03x} {y.mnemonic:6} {y.op_str}')
                continue
            def values(seq):
                return collections.Counter((x.mnemonic,op.type,op.imm if op.type==2 else op.mem.disp)
                    for x in seq if x.id for op in x.operands if op.type in (2,3))
            a,b = map(values,seqs)
            for c in changes:
                if c['name'] != name: continue
                x,y = (next(i for i in seq if i.address==int(c[k],16))
                       for seq,k in zip(seqs,('oracle_va','candidate_va')))
                idx = int(c['operand'])
                op = x.operands[idx]
                if 'esp' in x.op_str or 'esp' in y.op_str:continue
                l,r = [(x.mnemonic,op.type,int(c[k],16)) for k in ('expected','actual')]
                if a[l]>b[l] and b[r]>a[r]:
                    results.append(dict(c,expected_counts=[a[l],b[l]],actual_counts=[a[r],b[r]]))
    if not sys.argv[1:]:
        (here/'leads.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__ == '__main__':run()
