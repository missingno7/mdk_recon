"""Find accepted C functions whose original code contains the same instruction pattern: their source shows a spelling that gives it.

  python tools/like.py --at 0042b4b4 4             the 4 instructions at that address, anywhere in accepted C functions
  python tools/like.py "mov r32, dword ptr \\[r32\\]; inc r32; mov r32"   a regular expression over the normal form
  python tools/like.py --show 0042b4b4 12          print the normal form of 12 instructions

Normal form: registers become r32/r16/r8, stack homes slot, fixed addresses mem, branch targets L, large numbers imm.
Options: --max N results (12), --ctx N instructions of context (2). Diagnostic only, it proves nothing.
"""
import argparse
import re

import capstone

import pe
from common import load_json

R32 = re.compile(r'\b(e[abcd]x|e[sd]i)\b')
R16 = re.compile(r'\b([abcd]x|[sd]i)\b')
R8 = re.compile(r'\b[abcd][lh]\b')


def normal(i, sites):
    op = i.op_str
    if i.mnemonic[0] == 'j' or i.mnemonic.startswith('loop'):
        return i.mnemonic+' L'
    if i.mnemonic == 'call' and op.startswith('0x'):
        return 'call f'
    if any(i.address+k in sites for k in range(1, i.size)):
        op = re.sub(r'0x[0-9a-f]{6,8}', 'mem', op)
    op = re.sub(r'\[ebp [-+] (0x)?[0-9a-f]+\]', '[slot]', op)
    op = re.sub(r'0x[0-9a-f]{4,8}', 'imm', op)
    return (i.mnemonic+' '+R8.sub('r8', R16.sub('r16', R32.sub('r32', op)))).strip()


class Corpus:
    """The original code of every accepted function, as one line of normalised instructions each."""
    def __init__(self):
        self.img = pe.load()
        self.sites = set(self.img.reloc_sites())
        self.md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
        self.rows = [(row['size'], tu, name, int(row['va'], 16)) for tu, t in load_json('recovery.json')['tus'].items()
                     if t.get('profile') == 'base' and tu.endswith('.c') for name, row in t['functions'].items()]
        self.text = {}

    def decode(self, va, size):
        ins = list(self.md.disasm(bytes(self.img.read_va(va, size)), va))
        return ins, [normal(i, self.sites) for i in ins]

    def search(self, want, whole=True):
        """[(size, tu, name, va, instructions, first, last)] of the functions that contain the pattern, shortest first."""
        rx, hits = re.compile(r'(?<![^ ])'+want+r'(?![^;])' if whole else want), []
        for size, tu, name, va in self.rows:
            if va not in self.text:
                self.text[va] = self.decode(va, size)
            ins, text = self.text[va]
            m = rx.search('; '.join(text))
            if m:
                starts, o = [], 0
                for x in text:
                    starts.append(o)
                    o += len(x)+2
                hits.append((size, tu, name, va, ins, max(j for j, s in enumerate(starts) if s <= m.start()),
                             max(j for j, s in enumerate(starts) if s < m.end())))
        return sorted(hits, key=lambda h: h[:3])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pattern', nargs='?')
    ap.add_argument('--at', nargs=2)
    ap.add_argument('--show', nargs=2)
    ap.add_argument('--max', type=int, default=12)
    ap.add_argument('--ctx', type=int, default=2)
    a = ap.parse_args()
    c = Corpus()
    if a.at or a.show:
        seq = c.decode(int((a.at or a.show)[0], 16), 16*int((a.at or a.show)[1]))[1][:int((a.at or a.show)[1])]
        print('; '.join(seq))
        if a.show:
            return
        want = re.escape('; '.join(seq))
    elif a.pattern:
        want = a.pattern
    else:
        ap.error('give a pattern, --at or --show')
    hits = c.search(want, bool(a.at))
    print(len(hits), 'accepted functions contain it (shortest first)')
    for size, tu, name, va, ins, k, e in hits[:a.max]:
        print(f'\n{tu} {name} {size} B')
        for i in ins[max(0, k-a.ctx):e+a.ctx+1]:
            print(f'  {i.address:08x} {i.mnemonic} {i.op_str}')


if __name__ == '__main__':
    main()
