"""Score candidate files for one function in well under a second, and show what is still wrong.

  python tools/bsearch_try.py src/main/x.c func_=00401234 CAND.c [CAND2.c ...] [--diff [N]]
  python tools/bsearch_try.py src/main/x.c func_=00401234 CAND.c --spec SPEC.py

Each CAND is a full TU copy. SPEC.py defines V = [[(old, new), ...], ...]: text replacements inside the function
body of CAND, tested together. Output: score, differing bytes, aligned distance, size, share of original
instructions reproduced. 0 bytes is exact with relocation fields masked; only promote.py proves STRICT.
--diff lists the original and compiled instructions of every region that does not align.
"""
import argparse
import difflib
import runpy
from pathlib import Path

import bsearch as B
import capstone
import permute

MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)


def listing(code, base):
    return [(i.address, bytes(i.bytes), f'{i.mnemonic} {i.op_str}'.strip()) for i in MD.disasm(code, base)]


def differences(u, got, limit=10**9):
    """Lines that show the original and compiled instructions of every region that does not align."""
    a, b, out = listing(u.want, u.va), listing(got, u.va), []
    shown = 0
    for op, l, r, x, y in difflib.SequenceMatcher(None, [i[1] for i in a], [i[1] for i in b], autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        shown += 1
        if shown > limit:
            return out+['... more regions']
        out.append(f'-- {a[l][0] if l < len(a) else u.va+u.size:08x} original {r-l} compiled {y-x}')
        for k in range(min(max(r-l, y-x), 40)):
            p = a[l+k][2] if l+k < r else ''
            q = b[x+k][2] if x+k < y else ''
            out.append(f'  {p:46.46}| {q}')
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu')
    ap.add_argument('target')
    ap.add_argument('files', nargs='+')
    ap.add_argument('--spec')
    ap.add_argument('--diff', nargs='?', type=int, const=30)
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1)
    for f in a.files:
        B.start((a.tu, f, name, int(va, 16)))
        u = B.UNIT
        root = u.src[u.h+len(u.head):u.b]
        bodies, notes = [root], [Path(f).as_posix()]
        if a.spec:
            for v in runpy.run_path(a.spec)['V']:
                t = root
                for old, new in v:
                    if t.count(old) != 1:
                        print(f'warning: {t.count(old)} occurrences of {old[:60]!r}')
                    t = t.replace(old, new, 1)
                bodies.append(t)
                notes.append(' ; '.join(n for _, n in v).replace('\n', ' ')[:110])
        res = {}
        for i in range(0, len(bodies), B.BATCH):
            for j, r in B.compile_batch(bodies[i:i+B.BATCH], code=bool(a.diff)).items():
                res[i+j] = r
        width = len(permute.instructions(u.want))
        rows = sorted(range(len(bodies)), key=lambda i: res[i][2] if i in res else 10**9)
        for i in rows:
            if i in res:
                r = res[i]
                print(f'{i:4} score {r[2]:6} bytes {r[3]:5} dist {r[4]:5} size {r[1]}/{u.size} '
                      f'same {100*r[5].bit_count()//max(1, width)}%  {notes[i]}')
            else:
                print(f'{i:4} does not compile: {notes[i]}')
        if a.diff and rows and rows[0] in res:
            print('\n'.join(differences(u, B.CODE[res[rows[0]][0]], a.diff)))


if __name__ == '__main__':
    main()
