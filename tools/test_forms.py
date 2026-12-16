"""Tests of the template search, each part alone. Run: python tools/test_forms.py [--sabotage]

An evolutionary search still finds things when a part of it is broken, so a found solution is no test. --sabotage plants known bugs one by one and checks that some test fails for each."""
import collections, random, re, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bsearch as B, forms as F

TEXT = '''{
<<
    int a, b, c;
    float x, y = 1.0f;
[[S=    Point3D p;
~~]]    char *s, t[4];
>>
    [[one~~two~~three]];
    [[K=a = q[r[0]];~~a = q[r[1]];[[ up~~ down]]]];
    if (a || b) [[S?in~~out]];
    [[S?{
<<
        int a, z;
>>
    }~~{
<<
        int z, a;
        double d;
>>
    }]]
}'''
def genome(T, rng):
    g = {k: rng.randrange(n) for k, n in T.size.items()}; T.express(g, rng); return g

class Parsing(unittest.TestCase):
    def test_index_brackets_do_not_end_a_choice(self):
        T = F.Template('[[a = q[r[0]];||b]]'); self.assertEqual([T.express({'c1': i}, random)[0] for i in (0, 1)], ['a = q[r[0]];', 'b'])
    def test_or_operator(self): self.assertEqual(F.Template('[[a || b||c]]').size, {'c1': 2})
    def test_follower_with_other_count(self):
        with self.assertRaises(ValueError): F.Template('[[A=a||b]] [[A?x||y||z]]')
    def test_unclosed(self):
        with self.assertRaises(ValueError): F.Template('[[a||b')
    def test_items(self):
        self.assertEqual([x[2] for x in F.items('    struct { int u, v; } w;\n    int (*f)(int, int), n[2];\n    float m[2] = { 1, 2 };\n')], ['w', 'f', 'n', 'm'])

    def test_plain_unsigned(self): self.assertEqual([x[:2] for x in F.items('    unsigned y, *z;\n    unsigned char c;\n    const byte *p;\n')], [('unsigned', 'y'), ('unsigned', '*z'), ('unsigned char', 'c'), ('const byte', '*p')])

class Genomes(unittest.TestCase):
    def setUp(self): self.T, self.rng = F.Template(TEXT), random.Random(5)
    def order(self, text, k=0):
        out = []
        for l in text.split('\n'):
            if re.match(r'    +(int|float|Point3D|char|double) ', l): out += [x[2] for x in F.items(l+'\n')]
        return out
    def test_marker_inside_a_line_is_refused(self):
        for t in ('{\n[[a=~~]]<<\n    int x;\n>>\n}', '{\n[[a=~~<<\n    int x;\n>>\n]]}'): self.assertRaises(ValueError, F.Template, t)

    def test_same_genome_same_text(self):
        for _ in range(200):
            g = genome(self.T, self.rng); t = self.T.express(g, self.rng)[0]; self.assertEqual(t, self.T.express(dict(g), random.Random(9))[0])
    def test_structure_change_keeps_order_and_comes_back(self):
        for _ in range(200):
            g = genome(self.T, self.rng); t = self.T.express(g, self.rng)[0]; h = {**g, 'S': 1-g['S']}; u = self.T.express(h, self.rng)[0]
            top = lambda x: [n for n in self.order(x.split('one')[0].split('two')[0].split('three')[0]) if n != 'p']
            self.assertEqual(top(t), top(u)); self.assertEqual(self.T.express({**h, 'S': g['S']}, self.rng)[0], t)
    def test_every_name_once(self):
        for _ in range(100): self.assertEqual(sorted(self.order(self.T.express(genome(self.T, self.rng), self.rng)[0]))[:2], ['a', 'a'])
    def test_crossover_only_mixes(self):
        for kind in ('one', 'keys'):
            S = F.Search(self.T, 1, order=kind); a, b = genome(self.T, self.rng), genome(self.T, self.rng); self.assertEqual(S.cross(a, a), a); took = collections.Counter()
            for _ in range(400):
                g = S.cross(a, b); self.assertTrue(all(g[k] in (a.get(k), b.get(k)) for k in g)); self.assertEqual(set(g), set(a) | set(b))
                took.update((k, g[k] == a.get(k)) for k in g if a.get(k) != b.get(k))
            for k in {k for k, _ in took}:
                if k in a and k in b: self.assertTrue(.35 < took[k, True]/400 < .65, (kind, k))
    def test_order_of_one_parent(self):
        S = F.Search(self.T, 1, order='one'); a, b = genome(self.T, self.rng), genome(self.T, self.rng)
        for _ in range(50):
            g = S.cross(a, b); keys = [k for k in a if isinstance(k, tuple) and k[0] == '1' and k in b]; self.assertTrue(all(g[k] == a[k] for k in keys) or all(g[k] == b[k] for k in keys))

class Mutation(unittest.TestCase):
    def setUp(self): self.T, self.rng = F.Template(TEXT), random.Random(6)
    def test_child_differs(self):
        S, same = F.Search(self.T, 1), 0
        for _ in range(1000):
            g = genome(self.T, self.rng); t, used, blocks = self.T.express(g, self.rng); same += self.T.express(S.mutate(dict(g), used, blocks), S.rng)[0] == t
        self.assertLess(same, 60)
    def test_every_alternative_and_every_exchange_is_one_step_away(self):
        S, g = F.Search(self.T, 1), genome(self.T, self.rng); g['K'] = 1; t, used, blocks = self.T.express(g, self.rng); seen = set(); pairs = set()
        for _ in range(6000):
            h = S.mutate(dict(g), used, blocks); d = [k for k in self.T.size if h[k] != g[k]]
            if len(d) == 1: seen.add((d[0], h[d[0]]))
            if not d:
                o, n = (sorted(blocks[0], key=lambda k: x[k]) for x in (g, h)); q = [i for i in range(len(o)) if o[i] != n[i]]
                if len(q) == 2: pairs.add(tuple(q))
        self.assertEqual(seen, {(k, v) for k in used for v in range(self.T.size[k]) if v != g[k]}); n = len(blocks[0]); self.assertEqual(len(pairs), n*(n-1)//2)
    def test_a_name_moves_to_every_place_equally_often(self):
        S, g = F.Search(self.T, 1, choices=0.), genome(self.T, self.rng); _, used, blocks = self.T.express(g, self.rng); b = blocks[0]; o = sorted(b, key=lambda k: g[k]); n, seen = len(o), collections.Counter()
        for _ in range(20000):
            h = S.mutate(dict(g), used, blocks); q = sorted(b, key=lambda k: h[k])
            for x in o:
                if q != o and [k for k in q if k != x] == [k for k in o if k != x]: seen[o.index(x), q.index(x)] += 1
        far = [seen[i, j] for i in range(n) for j in range(n) if abs(i-j) > 1]; self.assertGreater(min(far), max(far)/2)     # a step to the next place has two names that can make it
    def test_only_live_choices_count(self):
        S, g = F.Search(self.T, 1), genome(self.T, self.rng); g['K'] = 0; _, used, blocks = self.T.express(g, self.rng); self.assertNotIn('c2', used)
        for _ in range(500): self.assertEqual(S.mutate(dict(g), used, blocks)['c2'], g['c2'])
    def test_mean_number_of_changes(self):
        S = F.Search(self.T, 1)
        for m in (.5, 1, 2): self.assertAlmostEqual(sum(S.count(m) for _ in range(20000))/20000, m, delta=.1*m)
    def test_random_start_is_even(self):
        S = F.Search(self.T, 1); n = collections.Counter(S.random()['c1'] for _ in range(3000)); self.assertTrue(all(850 < n[i] < 1150 for i in range(3)))

class Population(unittest.TestCase):
    def setUp(self): self.T = F.Template(TEXT)
    def test_neighbours(self):
        for grid, hood, want in (('12x8', 'cross', 5), ('96x1', 'cross', 3), ('12x8', 'square', 9), ('4x4', 'all', 16), ('2x2', 'cross', 3)):
            S = F.Search(self.T, 1, grid=grid, hood=hood); self.assertTrue(all(len(h) == want and i in h and all(i in S.hood[j] for j in h) for i, h in enumerate(S.hood)), grid)
    def test_parents_are_neighbours_and_the_better_wins(self):
        S = F.Search(self.T, 1, grid='7x5')
        for i in range(35): S.cells[i] = (i, {'id': i})
        for i in (0, 17, 34):
            n = collections.Counter(S.parent(i)['id'] for _ in range(4000)); self.assertEqual(set(n), set(S.hood[i])); o = sorted(S.hood[i]); self.assertGreater(n[o[0]], n[o[-1]]*4)
    def test_replacement(self):
        S = F.Search(self.T, 1); S.tell([(3, 'a', 5)]); S.tell([(3, 'b', 6)]); self.assertEqual(S.cells[3], (5, 'a')); S.tell([(3, 'c', 5)]); self.assertEqual(S.cells[3], (5, 'c')); S.tell([(3, 'd', 4)]); self.assertEqual(S.cells[3], (4, 'd')); self.assertEqual(sum(c is not None for c in S.cells), 1)
    def test_nothing_twice_and_every_cell_gets_its_turn(self):
        S = F.Search(self.T, 1, grid='12x8'); n = collections.Counter(); seen = set()
        for _ in range(20):
            for i, g, t in S.ask(96): self.assertNotIn(t, seen); seen.add(t); n[i] += 1; self.assertEqual(self.T.express(dict(g), S.rng)[0], t); S.tell([(i, g, len(t))])
        self.assertTrue(len(n) == 96 and max(n.values())-min(n.values()) <= 2, n)
    def test_small_space_ends(self):
        S = F.Search(F.Template('[[a~~b]][[c~~d~~e]]'), 1); got = []
        while batch := S.ask(10): got += [t for *_, t in batch]; S.tell([(i, g, 1) for i, g, _ in batch])
        self.assertEqual(sorted(got), ['ac', 'ad', 'ae', 'bc', 'bd', 'be'])

class Restarts(unittest.TestCase):
    def play(self, score, rounds, **k):
        S = F.Growing(F.Template(TEXT), 3, **k)
        for _ in range(rounds):
            rows = S.ask(48)
            if not rows: break
            S.tell([(i, g, score(t)) for i, g, t in rows])
        return S
    def test_grows_when_stuck(self): self.assertEqual(self.play(lambda t: 1, 60).sizes[:3], [1, 4, 16])
    def test_stays_while_it_improves(self):
        n = iter(range(10**9, 0, -1)); self.assertEqual(self.play(lambda t: next(n), 60).sizes, [1])
    def test_keeps_the_best(self):
        S = self.play(lambda t: len(t), 80); self.assertEqual(S.best[0], min(c[0] for c in S.S.cells if c)); self.assertGreater(len(S.sizes), 1)
    def test_late_results_of_an_ended_run(self):
        S = F.Growing(F.Template(TEXT), 3); rows = S.ask(5); S.idle = 10**9; S.ask(5); S.tell([(i, g, 7) for i, g, _ in rows]); self.assertEqual((S.best[0], S.low), (7, None)); self.assertTrue(all(c is None for c in S.S.cells))
    def test_small_space_is_searched_completely(self):
        S, got = F.Growing(F.Template('[[a~~b]][[c~~d~~e]]'), 1), []
        while batch := S.ask(10): got += [t for *_, t in batch]; S.tell([(i, g, 1) for i, g, _ in batch])
        self.assertEqual(sorted(got), ['ac', 'ad', 'ae', 'bc', 'bd', 'be'])
    def test_never_the_same_text(self):
        S, seen = F.Growing(F.Template(TEXT), 3), set()
        for _ in range(60):
            for i, g, t in (rows := S.ask(48)): self.assertNotIn(t, seen); seen.add(t)
            S.tell([(i, g, 1) for i, g, _ in rows])

class Guided(unittest.TestCase):
    """A made-up problem with a known distance: 20 choices of 4 and the order of 10 names."""
    def solve(self, guide=True, limit=20000, **p):
        T = F.Template('<<\n'+''.join(f'    int n{i};\n' for i in range(10))+'>>\n'+''.join('[['+'~~'.join('abcd')+']]' for _ in range(20))); out = []
        for seed in range(4):
            S, n, rng = F.Search(T, seed, **p), 0, random.Random(seed)
            while n < limit:
                hit = False; rows = []
                for i, g, t in S.ask(48):
                    d, c = t.split(';\n') if ';\n' in t else ('', t); o = [int(x) for x in re.findall(r'n(\d)', t)]; bad = sum(ch != 'a' for ch in c.strip())
                    s = 2*bad+F.out_of_order({(k, o.index(k)): 1 for k in range(10)}); hit |= s == 0; rows.append((i, g, s if guide else rng.random())); n += 1
                S.tell(rows)
                if hit: break
            out.append(n)
        return out
    def test_fitness_steers(self): self.assertLess(max(self.solve()), 9000)
    def test_without_fitness_nothing_is_found(self): self.assertEqual(min(self.solve(False, 4000)), 4032)
    def test_crossover_helps_here(self): self.assertLess(sum(self.solve(cross=.6)), sum(self.solve(cross=0.)))

class Fitness(unittest.TestCase):
    def grade(self, a, b, **k): return F.grade(bytes.fromhex(a), bytes.fromhex(b), **k)
    MOVES = '8945f0 8945ec 8945e8 8945e4 8945e0 c3'
    def test_equal(self): self.assertEqual(self.grade(self.MOVES, self.MOVES), (0, 0))
    def test_one_early_name_is_one_name(self): self.assertEqual(self.grade(self.MOVES, '8945ec 8945e8 8945e4 8945e0 8945f0 c3'), (0, 1))
    def test_two_names_in_one_home(self): self.assertEqual(self.grade('8945f0 8945ec c3', '8945f0 8945f0 c3')[0], F.MERGED)
    def test_register_is_not_right(self):
        self.assertIsNone(F.displaced(bytes.fromhex('8b4810c3'), bytes.fromhex('8b5810c3'))); self.assertGreater(self.grade('8b4810c3', '8b5810c3')[0], 0)
    def test_one_exchanged_register_is_one_cause(self):
        a, b = '8b48108b48148b48188b481cc3', '8b58108b58148b58188b581cc3'; self.assertEqual(self.grade(a, b)[0], 2.75); self.assertEqual(self.grade(a, b, regs=False)[0], 4)
    def test_pointer_offset_is_no_home(self): self.assertEqual(self.grade('8846fdc3', '8846fec3')[1], 0); self.assertGreater(self.grade('8846fdc3', '8846fec3')[0], 0)
    def test_homes_do_not_hide_an_inserted_instruction(self):
        a = self.grade(self.MOVES, '8945ec 8945e8 8945e4 8945e0 8945dc c3'); b = self.grade(self.MOVES, '8945ec 8945e8 90 8945e4 8945e0 8945dc c3'); self.assertEqual((a[0], b[0]), (0, 6))

BUGS = [("crossover ignores one parent", "s = side.setdefault(k[0], rng.random() < .5) if isinstance(k, tuple) and self.p['order'] == 'one' else rng.random() < .5", "s = True"),
        ("worst neighbour wins", "return min(self.rng.choices(hood, k=2)", "return max(self.rng.choices(hood, k=2)"),
        ("no selection among parents", "return min(self.rng.choices(hood, k=2), key=lambda r: r[0])[1]", "return self.rng.choice(hood)[1]"),
        ("worse versions replace better ones", "s <= self.cells[i][0]", "True"),
        ("equal versions do not replace", "s <= self.cells[i][0]", "s < self.cells[i][0]"),
        ("neighbours across the whole row", "(x+a) % w for a, b in d", "(x+a+i % 2) % w for a, b in d"),
        ("mutation may pick the same alternative", "(g[k]+rng.randrange(1, self.T.size[k])) % self.T.size[k]", "rng.randrange(self.T.size[k])"),
        ("the last alternative is never reached", "(g[k]+rng.randrange(1, self.T.size[k])) % self.T.size[k]", "(g[k]+rng.randrange(1, self.T.size[k])) % max(1, self.T.size[k]-1)"),
        ("a moved name never reaches the end", "j = rng.randrange(n-1); o.insert(j+(j >= i), x)", "j = rng.randrange(n-1); o.insert(j, x)"),
        ("exchange touches neighbours only", "j = (i+rng.randrange(1, n)) % n; o[i], o[j]", "j = (i+1) % n; o[i], o[j]"),
        ("mutation is lost", "g.update(zip(o, keys))", "dict(g).update(zip(o, keys))"),
        ("structure change scrambles the order", "if (b, n) not in g:", "if len(it) % 2 or (b, n) not in g:\n                    g.pop((b, n), None)"),
        ("switched-off choices mutate too", "for k in used if self.T.size[k] > 1", "for k in self.T.size if self.T.size[k] > 1"),
        ("registers are ignored", "if p[4] != q[4]:", "if False:"),
        ("registers are ignored in displaced", "(p[1], p[4]) != (q[1], q[4])", "p[1:3] != q[1:3]"),
        ("longest run from the wrong side", "bisect.bisect_left(tails, x)", "bisect.bisect_left(tails, -x)"),
        ("index brackets end a choice", "elif depth and not index and text.startswith(']]', i):", "elif depth and text.startswith(']]', i):"),
        ("texts are compiled twice", "if h not in self.seen:", "if True:"),
        ("some cells never get a turn", "self.rng.sample(range(len(self.cells)), len(self.cells))", "self.rng.sample(range(len(self.cells)), len(self.cells)//2)")]

def sabotage():
    import types
    src = Path(F.__file__).read_text('utf-8'); missed = 0
    for label, old, new in BUGS:
        if src.count(old) < 1: print('STALE  ', label); missed += 1; continue
        m = types.ModuleType('forms'); m.__file__ = F.__file__; exec(compile(src.replace(old, new), 'forms', 'exec'), m.__dict__); globals()['F'] = m
        r = unittest.TestResult(); r.failfast = True; unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]).run(r); bad = r.failures+r.errors
        print('caught ' if bad else 'MISSED ', label, '<-', bad[0][0].id().split('.', 1)[1] if bad else '', flush=True); missed += not bad
    print(f'{len(BUGS)-missed} of {len(BUGS)} planted bugs caught'); return missed

if __name__ == '__main__':
    if '--sabotage' in sys.argv: sys.exit(sabotage())
    unittest.main()
