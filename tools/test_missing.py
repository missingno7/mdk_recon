"""Tests of tools/missing.py: python tools/test_missing.py"""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bsearch as B  # noqa: E402
import missing as M  # noqa: E402

TU, NAME, VA = 'src/main/main.c', 'parse_command_line_', 0x4026d0


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        B.start((TU, TU, NAME, VA))
        cls.u, cls.want = B.UNIT, bytes(B.UNIT.want)
        cls.call = 0x402716-VA+1
        cls.names = ((cls.call, cls.u.goal[cls.call]),)

    def cover(self, *codes, names=None):
        c = M.Cover(self.u)
        for code in codes:
            c.add(code, self.names if names is None else names, 0, 'test')
        return c

    def at(self, c, va):
        return c.at.index(va-VA)

    def change(self, va, new):
        o = va-VA
        return self.want[:o]+new+self.want[o+len(new):]

    def test_original_is_complete(self):
        c = self.cover(self.want)
        self.assertEqual(set(c.level), {3})
        self.assertTrue(all(c.pair[1:]))

    def test_one_other_instruction_is_missing(self):
        c = self.cover(self.change(0x4026ea, b'\x90'))                   # nop for inc eax
        self.assertEqual([i for i, x in enumerate(c.level) if not x], [self.at(c, 0x4026ea)])

    def test_other_register(self):
        c = self.cover(self.change(0x4026ea, b'\x41'))                   # inc ecx
        self.assertEqual(M.LEVELS[c.level[self.at(c, 0x4026ea)]], 'register')

    def test_two_versions_complete_each_other(self):
        c = self.cover(self.change(0x4026ea, b'\x90'), self.change(0x40270c, b'\x90'))
        self.assertEqual(set(c.level), {3})

    def test_excludes(self):
        a, b = self.change(0x4026ea, b'\x90'), self.change(0x40270c, b'\x90')
        c = self.cover(); c.add(a, self.names, 5, ''); c.add(b, self.names, 9, '')
        self.assertEqual([x[:5] for x in c.excludes()], [([self.at(c, 0x4026ea)], [self.at(c, 0x40270c)], 1, 9, [self.at(c, 0x40270c)])])
        c.add(self.want[:-3]+b'\x90\x90\x90', self.names, 20, '')          # a third version has both
        self.assertNotIn(self.at(c, 0x40270c), c.excludes()[0][1])

    def test_call_of_another_function_does_not_count(self):
        c = self.cover(self.want, names=((self.call, 0x401000),))
        self.assertEqual(M.LEVELS[c.level[self.at(c, 0x402716)]], 'never')

    def test_target_without_a_known_name_is_not_held_against_it(self):     # the rule of bsearch.score
        c = self.cover(self.want, names=())
        self.assertEqual(M.LEVELS[c.level[self.at(c, 0x402716)]], 'exact')

    def test_order(self):
        o = 0x402709-VA                                                  # mov bh, [edx+1]; inc edx
        c = self.cover(self.want[:o]+self.want[o+3:o+4]+self.want[o:o+3]+self.want[o+4:])
        self.assertFalse(c.pair[self.at(c, 0x40270c)])

    def test_regions(self):
        self.assertEqual(M.regions(dict(level=[3, 0, 3, 3, 0, 3, 3, 3, 0]), 'never'), [[1, 4], [8, 8]])


class Renames(unittest.TestCase):
    def test_old_names_mean_one_thing(self):
        r = M.renames()
        self.assertEqual(r.get('blow_off_parts'), 'ALIEN_BlowPartOff')
        self.assertFalse(set(r) & {n.split('::')[-1] for n in M.symbols.load()})


if __name__ == '__main__':
    unittest.main()
