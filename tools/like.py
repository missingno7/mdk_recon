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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pattern', nargs='?')
    ap.add_argument('--at', nargs=2)
    ap.add_argument('--show', nargs=2)
    ap.add_argument('--max', type=int, default=12)
    ap.add_argument('--ctx', type=int, default=2)
    a = ap.parse_args()
    img = pe.load()
    sites = set(img.reloc_sites())
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)

    def code(va, size):
        return list(md.disasm(bytes(img.read_va(va, size)), va))

    if a.at or a.show:
        va, n = int((a.at or a.show)[0], 16), int((a.at or a.show)[1])
        seq = [normal(i, sites) for i in code(va, 16*n)[:n]]
        print('; '.join(seq))
        if a.show:
            return
        want = re.escape('; '.join(seq))
    elif a.pattern:
        want = a.pattern
    else:
        ap.error('give a pattern, --at or --show')
    rx, hits = re.compile(r'(?<![^ ])'+want+r'(?![^;])' if a.at else want), []
    for tu, t in load_json('recovery.json')['tus'].items():
        if t.get('profile') != 'base' or not tu.endswith('.c'):
            continue
        for name, row in t['functions'].items():
            ins = code(int(row['va'], 16), row['size'])
            text = [normal(i, sites) for i in ins]
            line, starts, o = '; '.join(text), [], 0
            for x in text:
                starts.append(o)
                o += len(x)+2
            for m in rx.finditer(line):
                k = max(j for j, s in enumerate(starts) if s <= m.start())
                e = max(j for j, s in enumerate(starts) if s < m.end())
                hits.append((row['size'], tu, name, ins[max(0, k-a.ctx):e+a.ctx+1]))
                break
    print(len(hits), 'accepted functions contain it (shortest first)')
    for size, tu, name, ins in sorted(hits, key=lambda h: h[:3])[:a.max]:
        print(f'\n{tu} {name} {size} B')
        for i in ins:
            print(f'  {i.address:08x} {i.mnemonic} {i.op_str}')


if __name__ == '__main__':
    main()
