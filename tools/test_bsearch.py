"""Tests of the parts of tools/bsearch.py that need no compiler. Run: python tools/test_bsearch.py"""
import collections, sys, types, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bsearch as B, bsearch_ops, bsearch_undo

BODY = '{\n    int a;\n    Point3D *p;\n    a = f(1);\n    b = g(a);\n    c = h(a, b);\n}'

class Merge(unittest.TestCase):
    def test_two_new_locals_with_one_name(self):
        x = BODY.replace('    a = f(1);', '    { int value; value = 1; a = f(value); }').replace('int a;', 'int a;\n    int value;'); y = BODY.replace('int a;', 'int a;\n    float value;').replace('    c = h(a, b);', '    value = b;\n    c = h(a, value);')
        m = B.merge(BODY, x, y); self.assertIn('value2 = b;', m); self.assertIn('h(a, value2)', m); self.assertIn('f(value)', m)
    def test_neighbouring_lines(self):
        m = B.merge(BODY, BODY.replace('f(1)', 'f(2)'), BODY.replace('g(a)', 'g(a+1)')); self.assertIn('f(2)', m); self.assertIn('g(a+1)', m)
    def test_one_line_by_tokens(self): self.assertIn('c = h(a+1, b+2);', B.merge(BODY, BODY.replace('h(a, b)', 'h(a+1, b)'), BODY.replace('h(a, b)', 'h(a, b+2)')))
    def test_no_statement_twice(self):
        l = BODY.split('\n'); x = '\n'.join(l[:3]+[l[4], l[3]]+l[5:]); y = '\n'.join(l[:4]+[l[5], l[4]]+l[6:]); m = B.merge(BODY, x, y); self.assertEqual([m.count(s) for s in ('f(1)', 'g(a)', 'h(a, b)')], [1, 1, 1])

class Edits(unittest.TestCase):
    def labels(self, body): return {l for l, _ in bsearch_ops.edits('void f(Alien *q)\n'+body, 'f', body)}
    def test_multiplication_is_no_pointer_type(self):
        l = self.labels('{\n    float x, y, z;\n    Matrix *m;\n    x = y * z;\n    x = g(x * y * z, m->a);\n}'); self.assertFalse([s for s in l if s.endswith((' x *', ' y *', ' z *'))]); self.assertTrue([s for s in l if s.endswith('Matrix *')]); self.assertTrue([s for s in l if s.endswith('Alien *')])
    def test_undo_gives_the_original_back(self):
        x = '{\n    int a;\n    {\n        int t = p->x;\n        a = t;\n    }\n}'; self.assertTrue(any('a = p->x;' in b and 't' not in b.replace('int', '') for _, b in bsearch_undo.edits(x)))

class Unset(unittest.TestCase):
    def test_write_through_an_unset_pointer(self):
        self.assertEqual(B.unset('{\n    char *p;\n    *p = 1;\n}'), {'p'}); self.assertEqual(B.unset('{\n    int *p;\n    p[0] = 1;\n}'), {'p'})
    def test_proper_writes(self):
        self.assertEqual(B.unset('{\n    char *p, b[4];\n    int i;\n    p = q;\n    *p = 1;\n    b[0] = 2;\n    i = 3;\n    f(i);\n}'), set())
    def test_declarations_on_one_line(self):                             # found by the port in ai_decomp, 2026-12-17
        self.assertEqual(B.unset('{ int x; f(x); }'), {'x'}); self.assertEqual(B.unset('{\n    int x; int y;\n    x = 1;\n    f(y);\n}'), {'y'})
        self.assertEqual(B.unset('{ int x; x = 1; f(x); }'), set())
    def test_read_of_a_scalar(self): self.assertEqual(B.unset('{\n    int i;\n    f(i);\n}'), {'i'})

class Turns(unittest.TestCase):
    def setUp(self):
        self.keep = B.children, B.compile_batch, B.BATCH; B.DEAD.clear(); self.asked = collections.Counter(); B.BATCH = 50
        B.children = lambda body: {f'{body}\nsame\nline {i} {"broken" if i % 4 == 0 else "fine"}': 'edit' for i in range(1000)}
        def batch(bodies): self.asked.update(bodies); return {i: ('key', 1, 1, 1, 1, 1, False) for i, b in enumerate(bodies) if 'broken' not in b}
        B.compile_batch = batch
    def tearDown(self): B.children, B.compile_batch, B.BATCH = self.keep
    def test_every_child_once(self):
        turn = 0
        while True:
            _, res, n, more = B.expand(('body', 300, turn, False, turn)); turn += 1
            if not more: break
        self.assertEqual((turn, len(self.asked), max(self.asked.values())), (4, 1000, 1))
    def test_an_edit_that_never_compiles_is_dropped(self):
        for body in ('x1', 'x2', 'x3', 'x4'): B.expand((body, 2000, 1, False, 0))
        n = collections.Counter(b.split('\n')[0] for b in self.asked); self.assertEqual([n[k] for k in ('x1', 'x2', 'x3', 'x4')], [1000, 1000, 750, 750])

class Keys(unittest.TestCase):
    OLD = 'a;\nb;\nc;\nd;'
    def key(self, body): return B.edit_key((set(self.OLD.split('\n')), {'a', 'b', 'c', 'd'}), body, 'capture')
    def test_same_edit_elsewhere_is_another_edit(self): self.assertNotEqual(self.key('a;\nint value;\nb;\nc;\nd;'), self.key('a;\nb;\nc;\nint value;\nd;'))
    def test_invented_names_do_not_matter(self): self.assertEqual(self.key('a;\nint value;\nb;\nc;\nd;'), self.key('a;\nint temp;\nb;\nc;\nd;'))
    def test_a_move_has_no_key(self): self.assertIsNone(self.key('b;\na;\nc;\nd;'))

class Score(unittest.TestCase):
    """The flag `only stack homes differ` and the price of a register."""
    def score(self, want, got):
        u = B.Unit.__new__(B.Unit); u.want, u.goal = bytes.fromhex(want), {}; u.size = len(u.want); return u.score(bytes.fromhex(got))
    def test_home_only(self): s = self.score('8b45f0c3', '8b45ecc3'); self.assertTrue(s[4]); self.assertEqual(s[2], 1)
    def test_home_and_register(self): s = self.score('8b45f0c3', '8b5decc3'); self.assertFalse(s[4]); self.assertEqual(s[2], 2)
    def test_one_home_for_two(self): self.assertEqual(self.score('8945f08945ecc3', '8945f08945f0c3')[2], 1+B.MERGED)
    def test_two_homes_exchanged(self): self.assertEqual(self.score('8945f0894decc3', '8945ec894df0c3')[2], 2)
    def test_pointer_offset(self): self.assertFalse(self.score('8846fdc3', '8846fec3')[4])
    def test_equal(self): self.assertEqual(self.score('8b45f0c3', '8b45f0c3')[:3], (0, 0, 0))

if __name__ == '__main__': unittest.main()
