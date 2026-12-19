"""python research/f1_stream/probes/ircount.py : IR instructions that wcc386 11.0 generates per statement, measured with
the block-cut rule: the code generator starts a new block at the end of the statement that brings the block to 76 or
more instructions.  Each probe = the statements under test followed by 100 fillers `x[k] = k;` (one instruction each);
the number of fillers in the first block gives 76 - (instructions of the statements)."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
HEAD = '''typedef unsigned char byte;
typedef struct ColourTree ColourTree;
typedef struct { byte rgba[4]; } StreamColour;
typedef union { StreamColour stream[6 * 64]; int other[400]; } GlassColours;
extern ColourTree tree;
extern byte *light_luts;
extern GlassColours glass;
extern int x[];
void COL_GenerateTransparencyLUT(ColourTree *, byte *, int, byte *);
void get(int *);
'''
CH = '    glass.stream[i].rgba[%d] = glass.stream[i + 64].rgba[%d] = glass.stream[i + 128].rgba[%d] = glass.stream[i + 192].rgba[%d] = glass.stream[i + 256].rgba[%d] = glass.stream[i + 320].rgba[%d] = lut[%d];'
TESTS = {
    'nothing': [],
    'interp x1': ['    lut[6] = (lut[0] * (n - j) + lut[3] * j) / n;'],
    'interp x3': ['    lut[%d] = (lut[%d] * (n - j) + lut[%d] * j) / n;' % (6+c, c, c+3) for c in range(3)],
    'a = n - j': ['    a = n - j;'],
    'interp with a x3': ['    lut[%d] = (lut[%d] * a + lut[%d] * j) / n;' % (6+c, c, c+3) for c in range(3)],
    'chain x1': [CH % (0, 0, 0, 0, 0, 0, 6)],
    'chain x3': [CH % (c, c, c, c, c, c, 6+c) for c in range(3)],
    'alpha x1': ['    glass.stream[i + 64].rgba[3] = 85;'],
    'alpha x6': ['    glass.stream[i + %d].rgba[3] = %d;' % (64*k, a) for k, a in enumerate((90, 85, 80, 60, 40, 15))],
    'call 1': ['    COL_GenerateTransparencyLUT(&tree, lut + 6, 90, light_luts + i * 256);'],
    'call 2': ['    COL_GenerateTransparencyLUT(&tree, lut + 6, 85, light_luts + (i + 64) * 256);'],
    'i++': ['    i++;'],
}
def measure(stmts, F=100):
    body = '\n'.join(stmts+['    x[%d] = %d;' % (k, k+1000) for k in range(F)])
    src = ROOT/'build/f1_stream/probe/irc.c'
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(HEAD+'void probe(int n, int j)\n{\n    byte lut[9];\n    int i, a;\n    get(&i); get((int *)lut);\n'+body+'\n}\n')
    out = ROOT/'build/f1_stream/probe/irc.json'
    r = subprocess.run([sys.executable, str(ROOT/'tools/wcctrace.py'), str(src), 'probe_', '--full', '--scratch',
                        'build/f1_stream', '--out', str(out)], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        return None
    d = json.load(open(out))
    sizes = []
    for b in d['events']['sched']:
        ids = {row[4] for step in b for row in step['ready']}
        if ids:
            sizes.append(len(ids))
    return sizes
if __name__ == '__main__':
    base = None
    for name, st in TESTS.items():
        s = measure(st)
        if not s or len(s) != 2:
            print(f'{name:18} blocks {s}')
            continue
        fill2 = s[1]
        if base is None:
            base = (s[1], )   # fillers in block 2 for the empty test, with the prologue calls counted in block 1
            pre = 0
        print(f'{name:18} blocks {s}  -> instructions {(base[0]-fill2)//-2 if False else (fill2-base[0])//2}')
