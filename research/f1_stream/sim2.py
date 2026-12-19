"""python research/f1_stream/sim2.py D3D.trace.json M95.trace.json : which change of the number of conflicts before (dF)
and after (dB) the loop temporaries gives the original LUT patterns (CACACA in MDKD3D, CAAAAA in MDK95)?"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim

def variants(before, calls, first, dF, dB, where_back='end'):
    prot = {x for c in calls for x in c[1:]} | set(first or ())
    lo = min(i for i, b in enumerate(before) if b['name'] in prot)
    hi = max(i for i, b in enumerate(before) if b['name'] in prot)
    lst = list(before)
    # back first (indices after hi)
    if dB > 0:
        lst = lst[:hi+4]+[dict(name=f'NB{k}', savings=4844) for k in range(dB)]+lst[hi+4:]
    elif dB < 0:
        del lst[hi+4:hi+4-dB]
    if dF > 0:
        lst = [dict(name=f'NF{k}', savings=4843) for k in range(dF)]+lst
    elif dF < 0:
        lst = lst[-dF:]
    return lst

if __name__ == '__main__':
    A = sim.load(sys.argv[1])
    B = sim.load(sys.argv[2])
    print('rows dF -5..5, columns dB -5..5; cell = D3D pattern/M95 pattern, * where both are the originals')
    for dF in range(-5, 6):
        row = []
        for dB in range(-5, 6):
            pa = sim.pattern([b['name'] for b in sim.rank(variants(A[1], A[2], A[3], dF, dB))], A[2], A[3])
            pb = sim.pattern([b['name'] for b in sim.rank(variants(B[1], B[2], B[3], dF, dB))], B[2], B[3])
            ok = (pa == 'CACACA')+(pb == 'CAAAAA')
            row.append({0: '.', 1: 'd' if pa == 'CACACA' else 'm', 2: '*'}[ok])
        print(f'dF {dF:+d}  '+' '.join(row))
