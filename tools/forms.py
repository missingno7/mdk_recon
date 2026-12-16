"""Sample natural forms of one function from a template.

  python tools/forms.py TU func_=VA FILE.c TEMPLATE.txt [--minutes 5] [--jobs 8] [--out DIR]

TEMPLATE.txt is the function body. `[[a||b||c]]` is a choice between texts (may be nested or empty; the C operator || needs a space in front, and `~~` separates too). `[[name=a||b]]` names a choice; `[[name?x||y]]` elsewhere follows it. `<<` and `>>` on their own lines
enclose declarations: their order and joining are sampled too. Good versions are kept and changed in a few places. FILE.c is a full copy of the file with the headers and externs the template needs.
Prints the best choices and, when there are exact versions, how often each choice occurs among them: a choice that all exact versions share is evidence, one that varies is not.
"""
import argparse, collections, json, random, re, sys, time
from multiprocessing import Pool
from pathlib import Path
import bsearch as B

def parse(text, i=0, depth=0):
    """A sequence of strings and choices (name, kind, [sequence])."""
    seq, buf, alts = [], '', []
    while i < len(text):
        if text.startswith('[[', i):
            seq.append(buf); buf = ''
            m = re.compile(r'(\w+)([=?])(?!=)').match(text, i+2)
            j = m.end() if m else i+2
            a, i = parse(text, j, depth+1)
            seq.append((m[1] if m else None, m[2] if m else '=', a))
        elif depth and (text.startswith('~~', i) or text.startswith('||', i) and text[i-1] != ' '):
            seq.append(buf); buf = ''; alts.append(seq); seq = []; i += 2
        elif depth and text.startswith(']]', i):
            seq.append(buf); alts.append(seq)
            return alts, i+2
        else:
            buf += text[i]; i += 1
    return seq+[buf], i

def number(seq, c):
    out = []
    for x in seq:
        if isinstance(x, str):
            out.append(x)
        else:
            n, k, alts = x
            if n is None:
                c[0] += 1; n = f'c{c[0]}'
            out.append((n, k, [number(a, c) for a in alts]))
    return out

def render(seq, rng, pick, keep):
    out = ''
    for x in seq:
        if isinstance(x, str):
            out += x; continue
        n, k, alts = x
        if n not in pick:
            pick[n] = keep[n] if n in keep and rng.random() < KEEP else rng.randrange(len(alts))
        out += render(alts[pick[n] % len(alts)], rng, pick, keep)
    return out

def declarations(text, rng, pick, keep):
    """Order and joining of the declarations in each << >> block; a good order is kept or changed in one place."""
    count = [0]
    def one(m):
        items = []
        for l in re.split(r';', m[1]):
            l = l.strip()
            if l:
                q = re.match(r'((?:const |unsigned |signed |struct )*\w+)\s+(.*)$', l, re.S)
                items += [(q[1], p.strip()) for p in re.split(r',\s*(?![^()\[]*[)\]])', q[2])]
        key = f'decl{count[0]}'; count[0] += 1
        rows, old = None, keep.get(key)
        if old and sorted((t, n) for t, ns in old for n in ns) == sorted(items) and rng.random() < .85:
            rows = [(t, list(ns)) for t, ns in old]
            for _ in range(rng.choice((0, 0, 1, 1, 1, 2, 3)) if rows else 0):
                k = rng.random()
                if k < .4 and len(rows) > 1:
                    x = rows.pop(rng.randrange(len(rows))); rows.insert(rng.randint(0, len(rows)), x)
                elif k < .55 and len(rows) > 1:
                    a, b = rng.sample(range(len(rows)), 2); rows[a], rows[b] = rows[b], rows[a]
                elif k < .7:
                    rng.shuffle(rng.choice(rows)[1])
                elif k < .85:
                    many = [r for r in rows if len(r[1]) > 1]
                    if many:
                        r = rng.choice(many); n = r[1].pop(rng.randrange(len(r[1]))); rows.insert(rng.randint(0, len(rows)), (r[0], [n]))
                else:
                    r = rng.choice(rows); same = [q for q in rows if q is not r and q[0] == r[0]]
                    if same:
                        rng.choice(same)[1].extend(r[1]); rows.remove(r)
        if rows is None:
            g = {}
            for t, n in items:
                g.setdefault(t if rng.random() < .6 else (t, n), (t, []))[1].append(n)
            rows = list(g.values()); rng.shuffle(rows)
            for r in rows:
                rng.shuffle(r[1])
        pick[key] = rows
        return ''.join(f'    {t} {", ".join(ns)};\n' for t, ns in rows)
    return re.sub(r'(?ms)^\s*<<\s*\n(.*?)^\s*>>\s*\n', one, text)

SEQ, KEEP = None, .93
def start(spec, template):
    global SEQ
    B.start(spec)
    SEQ = number(parse(Path(template).read_text('latin1').replace('\r\n', '\n').strip()+'\n')[0], [0])

def job(item):
    seed, keeps, count = item
    rng, uniq = random.Random(seed), {}
    for _ in range(count):
        pick, keep = {}, rng.choice(keeps)
        t = declarations(render(SEQ, rng, pick, keep), rng, pick, keep).rstrip('\n')
        uniq.setdefault(t, pick)
    K, out = list(uniq), []
    for i in range(0, len(K), B.BATCH):
        part = K[i:i+B.BATCH]
        out += [(r[2], r[3], uniq[part[j]], part[j]) for j, r in B.compile_batch(part).items()]
    return len(K), sorted(out, key=lambda r: r[:2])[:25] if not any(r[0] == 0 for r in out) else [r for r in out if not r[0]]+sorted(out, key=lambda r: r[:2])[:10]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tu'); ap.add_argument('target'); ap.add_argument('file'); ap.add_argument('template')
    ap.add_argument('--minutes', type=float, default=5); ap.add_argument('--jobs', type=int, default=8); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out'); ap.add_argument('--free', action='store_true', help='always sample evenly, do not follow the best choices')
    a = ap.parse_args()
    name, va = a.target.rsplit('=', 1); spec = (a.tu, a.file, name, int(va, 16))
    start(spec, a.template); u = B.UNIT
    names, text = {}, {}
    def walk(seq):
        for x in seq:
            if not isinstance(x, str):
                names.setdefault(x[0], len(x[2])); text.setdefault(x[0], [''.join(y if isinstance(y, str) else '..' for y in s).strip()[:60] for s in x[2]])
                for s in x[2]: walk(s)
    walk(SEQ)
    best, hits, n, seed, t0, pending, last = [], [], 0, a.seed*1000003, time.time(), [], time.time()
    per = {c: collections.defaultdict(lambda: 1 << 30) for c in names}
    with Pool(a.jobs, start, (spec, a.template)) as pool:
        while time.time()-t0 < a.minutes*60:
            while len(pending) < a.jobs*2:
                keeps = [{}] if a.free or not best or random.random() < .4 else [r[2] for r in best[:60]]
                seed += 1; pending.append(pool.apply_async(job, ((seed, keeps, 240),)))
            done = [p for p in pending if p.ready()]
            if not done:
                time.sleep(.05); continue
            pending = [p for p in pending if not p.ready()]
            for p in done:
                k, rows = p.get(); n += k
                hits += [r for r in rows if not r[0]]; best += rows
                for r in rows:
                    for c, v in r[2].items():
                        if c in per: per[c][v] = min(per[c][v], r[0])
            seen, keep = set(), []
            for r in sorted(best, key=lambda r: r[:2]):
                k = json.dumps(sorted(r[2].items()))
                if k not in seen:
                    seen.add(k); keep.append(r)
            best = keep[:200]
            if len(hits) > 3000:
                break
        pool.terminate()
    print(f'{name}: {n} versions, best {best[0][0]} ({best[0][1]} bytes), {len(hits)} exact, {time.time()-t0:.0f}s, {len(names)} choices')
    if hits:
        for c in names:
            q = collections.Counter(r[2].get(c) for r in hits)
            print('  exact', c, ' | '.join(f'{v}x {text[c][k] or "(empty)" if k is not None else "unused"}' for k, v in q.most_common()))
    else:
        for c in names:
            print('  best score per choice', c, ' | '.join(f'{v}: {text[c][k] or "(empty)"}' for k, v in sorted(per[c].items(), key=lambda x: x[1])))
    if a.out:
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        rows = sorted(hits, key=lambda r: (r[3].count('\n'), len(r[3])))[:30] or best[:3]
        for i, r in enumerate(rows):
            (out/f'{"exact" if not r[0] else "best"}{i+1}.c').write_bytes(u.full(r[3]).encode('latin1'))

if __name__ == '__main__':
    main()
