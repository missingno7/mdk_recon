"""Everything needed to reason about one open function, in one compact text. Read it once, then work with tools/round.py.

  python tools/packet.py VA [--src COPY.c] [--no-code] [--max-code 260]
  python tools/packet.py --type alien_data [--type Damp]      only print these structure definitions

Best known body (build/best), declarations it uses, original locals from the PS1 symbols, original code with symbol names, aligned
differences, accepted functions with the same code at the first difference, causes already tried and earlier notes. Diagnostic only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capstone
import bsearch as B
from bsearch_try import differences
from like import Corpus
from members import closure

BEST = Path('build/best')


def entry(va):
    for r in json.loads((BEST/'index.json').read_text()):
        if r['va'] == va:
            return r
    raise SystemExit(f'{va} is not in build/best/index.json: run tools/best_bodies.py')


def definition(name):
    """The source text of a structure, union or enum from the project headers or files."""
    for p in [*sorted(Path('src/include').glob('*.h')), *sorted(Path('src').rglob('*.c'))]:
        t = p.read_text('latin1')
        for m in re.finditer(r'\b(?:typedef\s+)?(?:struct|union|enum)\b\s*(\w*)\s*\{', t):
            depth, i = 1, m.end()
            while depth and i < len(t):
                depth += (t[i] == '{')-(t[i] == '}')
                i += 1
            e = t.find(';', i)
            if m[1] == name or m[0].startswith('typedef') and name in re.findall(r'\w+', t[i:e]):
                return f'/* {p.as_posix()} */\n'+t[m.start():e+1].replace('\r', '')
    return f'{name}: not found'


def ps1(name):
    """Original parameters and locals. Locals of inlined class methods (this, and repeats) are left out."""
    p = Path('research/ps1/functions.json')
    rows = json.loads(p.read_text()) if p.exists() else []
    rows = rows if isinstance(rows, list) else rows.get('functions', [])
    for f in rows:
        if re.split(r'__[FG\d]', f['name'])[0].lower() == name.rstrip('_').lower() and len(f['locals'])+len(f['params']):
            par = ', '.join(f"{x['type']} {x['name']}" for x in f['params'])
            seen, out = set(), []
            for x in f['locals']:
                key = x['name'], x['type']
                if x['name'] != 'this' and not x['name'].startswith('_') and key not in seen:
                    seen.add(key)
                    out.append(f"{x['type']} {x['name']}@{x['block']}")
            return f"({par}) in {f['source_file']}:{f['start_line']}\n"+'; '.join(out[:70])+(f' ... {len(out)-70} more' if len(out) > 70 else '')
    return ''


def code(u):
    """The original instructions with symbol names for addresses."""
    names = {}
    for n, va in u.names.items():
        names.setdefault(va, n.strip('_'))
    order = sorted(names)
    import bisect

    def sym(m):
        v = int(m[0], 16)
        if u.va <= v < u.va+u.size:
            return f'+{v-u.va:x}'
        i = bisect.bisect(order, v)-1
        if i >= 0 and 0 <= v-order[i] < 0x400 and v >= 0x401000:
            return names[order[i]]+(f'+{v-order[i]:x}' if v > order[i] else '')
        if 0x490000 <= v < 0x49c000:                                       # a constant: show its value
            import struct
            raw = bytes(u.img.read_va(v, 8))
            return f'{v:x}{{f {struct.unpack("<f", raw[:4])[0]:.6g}, d {struct.unpack("<d", raw)[0]:.6g}}}'
        return m[0]
    out = []
    for i in capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32).disasm(bytes(u.img.read_va(u.va, u.size)), u.va):
        t = re.sub(r'0x[0-9a-f]{6}\b', sym, i.op_str)
        t = re.sub(r'(dword|qword|word|byte) ptr ', lambda k: k[1][0]+' ', t)
        out.append(f'+{i.address-u.va:04x} {i.mnemonic} {t}'.strip())
    return out


def tried(va):
    rows, searches = {}, []
    for d in Path('build/lanes').glob(f'*/state/{va}'):
        log = d/'tried.jsonl'
        for x in log.read_text('utf-8').splitlines() if log.exists() else []:
            x = json.loads(x)
            n = ' '.join(re.sub(r'\d+', '', x['label']).split())           # numbered variants of one cause count once
            if n not in rows or (x['score'] or 10**9) < (rows[n] or 10**9):
                rows[n] = x['score']
        for p in d.glob('r[0-9]*/report.json'):
            x = json.loads(p.read_text())
            searches.append((x['best'], f"{x['baseline'][0]} -> {x['best']} ({' | '.join(x['top'][0]['edits'])[:90]})"))
    return sorted(rows.items(), key=lambda kv: kv[1] if kv[1] is not None else 10**9), sorted(searches)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('va', nargs='?')
    ap.add_argument('--type', action='append', default=[])
    ap.add_argument('--src', type=Path)
    ap.add_argument('--no-code', action='store_true')
    ap.add_argument('--max-code', type=int, default=260)
    a = ap.parse_args()
    for n in a.type:
        print(definition(n))
    if not a.va:
        return
    va = f'{int(a.va, 16):08x}'
    e = entry(va)
    src = a.src or BEST/f'{va}.c'
    B.start((e['tu'], src, e['name'], int(va, 16)))
    u = B.UNIT
    body = u.src[u.h+len(u.head):u.b]
    r = B.compile_batch([body], code=True).get(0)
    if not r:
        raise SystemExit('the body does not compile in the batch')
    print(f"## {va} {e['name']} in {e['tu']}: score {r[2]}, differing bytes {r[3]}, distance {r[4]}, size {r[1]}/{u.size}\n\n### Best body ({Path(src).as_posix()})")
    print(u.head.strip(), body, sep='\n')
    words = set(re.findall(r'[A-Za-z_]\w*', re.sub(r'(?s)/\*.*?\*/', ' ', body)))
    seen, lines = set(), []
    for m in re.finditer(r'(?m)^(?:extern\s+|static\s+)?[A-Za-z_][\w \t*]*?\b(\w+)\s*(?:\([^;{}]*\)|(?:\[[^\]]*\])*)\s*(?:,[^;(){}]*)?;', closure(u)):
        for n in words & set(re.findall(r'\w+', m[0])):
            if m[0] not in seen and n != u.name and not m[0].startswith(('return', 'typedef')) and n not in ('int', 'float', 'void', 'char'):
                if re.search(r'\b'+n+r'\s*\(' if '(' in m[0] else r'\b'+n+r'\s*[\[,;]', m[0]):
                    seen.add(m[0])
                    at = u.names.get('_'+n) or u.names.get(n+'_')
                    lines.append(' '.join(m[0].split())+(f'  /* {at:08x} */' if at else ''))
    print('\n### Declarations used\n'+'\n'.join(dict.fromkeys(lines)))
    if (t := ps1(e['name'])):
        print('\n### PS1 version of this function: parameters and locals, type name@block (names and types are original, the body may differ)\n'+t)
    if not a.no_code:
        out = code(u)
        print(f'\n### Original code ({len(out)} instructions; d/q/w/b = operand size)\n'+'\n'.join(out[:a.max_code]))
        if len(out) > a.max_code:
            print(f'... {len(out)-a.max_code} more: --max-code {len(out)}')
    diff = differences(u, B.CODE[r[0]])
    print('\n### Differences (original | compiled)\n'+'\n'.join(diff[:80])+(f'\n... {len(diff)-80} more lines' if len(diff) > 80 else ''))
    first = next((int(m[1], 16) for x in diff if (m := re.match(r'-- ([0-9a-f]{8})', x))), None)
    if first is not None:
        c = Corpus()
        for n in (6, 5, 4, 3):
            seq = c.decode(first, 16*n)[1][:n]
            hits = [h for h in c.search(re.escape('; '.join(seq))) if h[2] != e['name']] if len(seq) == n else []
            if hits:
                print(f'\n### {len(hits)} accepted functions contain the {n} instructions at {first:08x} ({"; ".join(seq)})\n'
                      + ', '.join(f'{h[2]} in {h[1]} ({h[0]} B)' for h in hits[:6]))
                break
    rows, searches = tried(va)
    if rows or searches:
        print(f'\n### Already tried ({len(rows)} causes, score after the plain compile; do not repeat)\n'+'; '.join(f'{n}: {s}' for n, s in rows[:30])
              + f'\nBest searches of {len(searches)}: '+'; '.join(s for _, s in searches[:4]))
    notes = []
    for p in sorted([*Path('build/lanes').glob('*/REPORT.md'), *Path('research').glob('round*/**/*.md')], key=lambda p: -p.stat().st_mtime):
        for x in p.read_text('utf-8', 'replace').splitlines():
            if (va in x or re.search(r'\b'+re.escape(e['name'].rstrip('_'))+r'_?\b', x)) and len(x) > 60:
                notes.append(f'{p.parent.name}/{p.stem}: {x.strip()[:420]}')
    if notes:
        print('\n### Earlier notes (leads and negative results, check their scope)\n'+'\n'.join(notes[:7]))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
