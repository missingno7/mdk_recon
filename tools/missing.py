"""Which original instructions has no version of a function ever produced?

  python tools/missing.py [VA,VA..] [--work build/p4/work.json] [--edits 2] [--jobs 10] [--out build/missing]

Compiles every stored version of each open function (best_bodies.scan, the pools of bsearch) and all single edits of the best few, and keeps for every original instruction what any version ever gave:
  never    no version has this instruction at this place, in any register: the source lacks something, spelling edits of these versions do not give it
  register the instruction is there, never with the right registers
  home     only the stack home was never right
  price    produced, but the best version that has it scores so much worse than the best version of all: it excludes something else
  excludes for an instruction that the best version has wrong: the others that were wrong in every version that has it right. Both sides have one cause, look for source that gives both.
  other    the best version that has these right, with what is wrong there; its source is OUT/VA_other*.c. Compare it with the best version.
A pair of neighbours that never occurred together is marked 'order'. Names that were renamed since a version was stored are translated with the aliases of the symbol database.
Diagnostic only. A version counts by its bytes, so a wrong program can produce an instruction too.
"""
import argparse
import difflib
import hashlib
import json
import re
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import capstone

import best_bodies
import bsearch as B
import common
import symbols
from permute_edits import bounds

LEVELS = 'never', 'register', 'home', 'exact'


def same_part(a, b):
    """Matching stretches [(i, j, n)] of two sequences, equal ends first."""
    lo = hi = 0
    while lo < min(len(a), len(b)) and a[lo] == b[lo]:
        lo += 1
    while hi < min(len(a), len(b))-lo and a[-1-hi] == b[-1-hi]:
        hi += 1
    mid = difflib.SequenceMatcher(None, a[lo:len(a)-hi], b[lo:len(b)-hi], autojunk=False).get_matching_blocks()
    return [(0, 0, lo), *((lo+i, lo+j, n) for i, j, n in mid), (len(a)-hi, len(b)-hi, hi)]


class Cover:
    """What all versions together gave of one function."""
    def __init__(self, unit):
        self.u = unit
        self.ins, self.at = B.decode(unit.want)
        n = len(self.ins)
        self.form = [p[1:3] for p in self.ins]
        self.level, self.pair, self.price, self.seen, self.source = [0]*n, [False]*n, [None]*n, set(), [None]*n
        self.masks = []                                                # (score, bits of the instructions that are right, key), one per version

    def add(self, got, names, score, where):
        key = got, tuple(names)
        if key in self.seen:
            return
        self.seen.add(key)
        u, names = self.u, dict(names)
        ins, bt = B.decode(got)
        mask = 0
        for i, j, n in same_part(self.form, [p[1:3] for p in ins]):
            last = False
            for a, b in ((i+k, j+k) for k in range(n)):
                p, q, here = self.ins[a], ins[b], self.at[a]
                ok = all(u.same(names.get(x-here+bt[b], u.goal[x]), u.goal[x], p[2]) for x in range(here, self.at[a+1]) if x in u.goal)
                if not ok:                                             # a load or call of something else
                    last = False
                    continue
                level = 3 if p[0] == q[0] and p[3] == q[3] else 2 if p[4] == q[4] else 1
                if level > self.level[a]:
                    self.level[a], self.source[a] = level, where
                if self.price[a] is None or score < self.price[a]:
                    self.price[a] = score
                self.pair[a] |= last
                last = True
                mask |= (level == 3) << a
        self.masks.append((score, mask, hashlib.sha1(got+repr(key[1]).encode()).digest()[:10]))      # the key of bsearch.compile_batch

    def excludes(self):
        """[(instructions, what is wrong whenever they are right, number of versions)] for those that the best version has wrong."""
        out, n = {}, len(self.ins)
        best = min(self.masks, key=lambda x: (x[0], -x[1].bit_count()))[1]
        for i in range(n):
            if best >> i & 1:
                continue
            have = [m for _, m, _ in self.masks if m >> i & 1]
            if have:
                union = 0
                for m in have:
                    union |= m
                lost = tuple(k for k in range(n) if not union >> k & 1)
                row = out.setdefault(lost, [[], 0])
                row[0].append(i)
                row[1] = max(row[1], len(have))
        rows = []
        for lost, (w, count) in out.items():
            bits = sum(1 << i for i in w)
            most = max((m & bits).bit_count() for _, m, _ in self.masks)
            score, m, key = min((x for x in self.masks if (x[1] & bits).bit_count() == most), key=lambda x: (x[0], -x[1].bit_count()))
            rows.append((w, list(lost), count, score, [k for k in range(n) if not m >> k & 1], key))
        return rows


def renames():
    """Old name -> current name, for names that mean nothing else today."""
    rows = symbols.load()
    short = {n.split('::')[-1] for n in rows}
    out, twice = {}, set()
    for n, r in rows.items():
        for a in r.get('aliases', []):
            a, now = a.split('::')[-1], n.split('::')[-1]
            if a not in short and out.setdefault(a, now) != now:
                twice.add(a)
    return {a: n for a, n in out.items() if a not in twice}


def versions(va, name, paths, old):
    """[(body, file or None)]: the stored texts of the function, once as they are and once with today's names."""
    texts = {}
    fix = re.compile(r'\b(?:'+'|'.join(map(re.escape, sorted(old, key=len, reverse=True)))+r')\b') if old else None
    for p in paths:
        try:
            t = Path(p).read_bytes().decode('latin1').replace('\r\n', '\n')
            a, b = bounds(t, name)
        except Exception:
            continue
        texts.setdefault(t[a:b], p)
        if fix:
            texts.setdefault(fix.sub(lambda m: old[m[0]], t[a:b]), None)
    for p in Path('build/bsearch').glob(f'*/{va}*/pool.json'):
        try:
            for s in json.loads(p.read_text()).get('states', []):
                body = s if isinstance(s, str) else next((x for x in (s.values() if isinstance(s, dict) else s) if isinstance(x, str) and x.lstrip().startswith('{')), None)
                if body:
                    texts.setdefault(body, None)
        except Exception:
            continue
    return list(texts.items())


def one(job):
    va, tu, name, paths, edits, limit = job
    t0 = time.time()
    try:
        src = Path('build/best')/f'{va}.c'
        spec = (tu, src if src.is_file() else tu, name, int(va, 16))
        rows = []

        def listen():
            u, real = B.UNIT, B.UNIT.score
            u.score = lambda got, names=(): (rows.append((bytes(got), tuple(names), real(got, names))), rows[-1][2])[1]
            return u
        B.start(spec)
        if not B.baseline(B.UNIT.src[B.UNIT.h+len(B.UNIT.head):B.UNIT.b]):
            spec = (tu, tu, *spec[2:])
            B.start(spec)
        u = listen()
        cover, best, lost, short, text = Cover(u), {}, 0, u.name, {}

        def take(where):
            for got, names, s in rows:
                cover.add(got, names, s[0], where)
            rows.clear()
        stored = versions(va, short, paths, renames())
        own = [(b, p) for b, p in stored]
        stored = [(u.src[u.h+len(u.head):u.b], None)]+stored
        for k in range(0, len(stored), B.BATCH):
            part = stored[k:k+B.BATCH]
            r = B.compile_batch([b for b, _ in part])
            best.update({part[i][0]: v[2] for i, v in r.items()})
            for i, v in r.items():
                text.setdefault(v[0], part[i][0])
            take('stored')
        for body, p in own:                                            # with the declarations of its own file
            if body in best or not p:
                continue
            try:
                B.start((tu, p, name, int(va, 16)))
                listen()
                ok = B.compile_batch([body]).get(0)
            except Exception:
                ok = None
            lost += not ok
            if ok:
                text.setdefault(ok[0], f'/* {p} */\n{body}')
            take('stored')
        B.start(spec)
        listen()
        tried = 0
        for body in sorted(best, key=best.get)[:edits]:
            kids = list(B.children(body).items())
            B.random.Random(1).shuffle(kids)
            for k in range(0, min(limit, len(kids)), B.BATCH):
                part = kids[k:min(limit, k+B.BATCH)]
                tried += len(part)
                for i, v in B.compile_batch([b for b, _ in part]).items():
                    text.setdefault(v[0], f'/* {part[i][1]} */\n{part[i][0]}')
                take('edit')
        low = min(score for score, *_ in cover.masks)
        ex = cover.excludes()
        return dict(va=va, tu=tu, name=name, other=[text.get(x[5]) for x in ex], best=low, stored=len(stored), lost=lost, edits=tried, objects=len(cover.seen), secs=round(time.time()-t0), at=cover.at[:-1],
                    excludes=[x[:5] for x in ex], level=cover.level, pair=cover.pair, price=[None if p is None else p-low for p in cover.price], source=cover.source)
    except Exception:
        import traceback
        return dict(va=va, tu=tu, name=name, error=traceback.format_exc()[-600:])


def listing(va, size):
    import pe
    raw = bytes(pe.load().read_va(int(va, 16), size))
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    return [(i.address, f'{i.mnemonic} {i.op_str}'.strip()) for i in md.disasm(raw, int(va, 16))]


def regions(r, kind, gap=2):
    """[(first, last)] of the instructions of that level, with holes of up to `gap` instructions."""
    out = []
    for i, level in enumerate(r['level']):
        if LEVELS[level] == kind:
            if out and i-out[-1][1] <= gap+1:
                out[-1][1] = i
            else:
                out.append([i, i])
    return out


def report(r, sizes, like=None):
    if 'error' in r:
        return f"## {r['name']} {r['va']}\n{r['error']}\n"
    text = dict(listing(r['va'], sizes[r['va']]))
    base, count = int(r['va'], 16), {k: sum(LEVELS[x] == k for x in r['level']) for k in LEVELS}
    lines = [f"## {r['name']} {r['va']} {r['tu']}", f"best {r['best']}, {len(r['level'])} instructions: never {count['never']}, register {count['register']}, home {count['home']}, all right {count['exact']}; "
             f"{r['objects']} different objects from {r['stored']} stored versions ({r['lost']} no longer compile) and {r['edits']} edits"]
    for kind in LEVELS[:3]:
        for a, b in regions(r, kind):
            lines.append(f'{kind}:')
            for i in range(max(0, a-1), min(len(r['level']), b+2)):
                mark = LEVELS[r['level'][i]] if r['level'][i] < 3 else ''
                lines.append(f"  {base+r['at'][i]:08x} {text.get(base+r['at'][i], '?'):44s} {mark}")
            if like and kind == 'never':
                lines += like(base+r['at'][a], b-a+1)
    def some(index, most=10):
        return ', '.join(f"{base+r['at'][i]:08x} {text.get(base+r['at'][i], '?')}" for i in index[:most])+(f' and {len(index)-most} more' if len(index) > most else '')
    for wanted, lost, count, score, wrong in r['excludes']:
        lines.append(f'right in {count} versions, wrong in the best: {some(wanted)}')
        lines.append('  always wrong with it: '+(some(lost) if lost else 'nothing in common'))
        lines.append(f'  other: score {score}, wrong there: {some(wrong)}')
    steep = sorted(((p, i) for i, p in enumerate(r['price']) if p and p > 8 and r['level'][i] == 3), reverse=True)[:8]
    if steep:
        lines.append('price: '+'; '.join(f"{base+r['at'][i]:08x} {text.get(base+r['at'][i], '?')} +{p}" for p, i in steep))
    order = [i for i in range(1, len(r['level'])) if not r['pair'][i] and r['level'][i] and r['level'][i-1]]
    if order:
        lines.append('order, never next to the one before: '+', '.join(f"{base+r['at'][i]:08x}" for i in order[:12])+(' ...' if len(order) > 12 else ''))
    return '\n'.join(lines)+'\n'


def spellings():
    """Accepted functions whose original code contains the same stretch, shortest first."""
    import like
    corpus = like.Corpus()

    def find(va, n):
        for k in range(min(n, 6), 0, -1):
            ins, forms = corpus.decode(va, 16*k)
            hits = corpus.search(re.escape('; '.join(forms[:k])))
            if hits:
                return [f'  same {k} instructions in '+', '.join(f'{h[2]} {h[3]:08x} ({h[1][4:]})' for h in hits[:3])+(f' and {len(hits)-3} more' if len(hits) > 3 else '')]
        return ['  in no accepted function: '+(forms[0] if forms else '?')]
    return find


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('only', nargs='?', default='')
    ap.add_argument('--work', default='build/p4/work.json')
    ap.add_argument('--edits', type=int, default=3, help='how many of the best versions get all their single edits tried')
    ap.add_argument('--limit', type=int, default=1500, help='edits per version')
    ap.add_argument('--jobs', type=int, default=10)
    ap.add_argument('--out', type=Path, default=Path('build/missing'))
    a = ap.parse_args()
    only = set(filter(None, a.only.split(',')))
    accepted = {f['va'] for t in json.loads(Path('recovery.json').read_text())['tus'].values() for f in t['functions'].values()}
    work = {va: w for va, w in json.loads(Path(a.work).read_text()).items() if (va in only if only else va not in accepted)}
    sizes = {f['va']: f['size'] for f in common.load_json('config/functions.json')['functions']}
    found = best_bodies.scan([w['name'].rstrip('_') for w in work.values()])
    jobs = sorted(([va, w['tu'], w['name'], found[w['name'].rstrip('_')], a.edits, a.limit] for va, w in work.items()), key=lambda j: -sizes[j[0]])
    a.out.mkdir(parents=True, exist_ok=True)
    like, rows = spellings(), []
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(one, jobs, chunksize=1):
            rows.append(r)
            (a.out/f"{r['va']}.json").write_text(json.dumps(r))
            for k, t in enumerate(r.get('other', [])):
                if t:
                    (a.out/f"{r['va']}_other{k+1}.c").write_text(t, encoding='latin1', newline='\n')
            (a.out/f"{r['va']}.txt").write_text(report(r, sizes, like), encoding='utf-8')
            print(r['va'], r['name'], r.get('error') or f"best {r['best']} never {r['level'].count(0)} register {r['level'].count(1)} home {r['level'].count(2)} objects {r['objects']} lost {r['lost']} {r['secs']}s", flush=True)


if __name__ == '__main__':
    main()
