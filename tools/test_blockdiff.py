"""Integration controls. Requires repository oracle and pinned WCC386. No verifier changes."""
from dataclasses import replace
import os
from pathlib import Path
import tempfile
import unittest

import blockdiff as bd
import cc


class SwitchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        img = bd.pe.load()
        funcs = bd.funcmap.inventory(img)
        db = bd.symbols.bindings(img, funcs)
        cls.image = bd.oracle(img, 0x433aec, funcs[0x433aec])
        cls.left = bd.Graph(cls.image)
        cls.vm = bd.oracle(img, 0x440bc8, funcs[0x440bc8])
        tu = 'src/main/state_scale.c'
        src = Path(tu).read_text()
        assert src.count('15.0f') == 1
        scratch = Path('build/vm')
        scratch.mkdir(exist_ok=True, parents=True)
        old = os.environ.get('MDK_SCRATCH')
        os.environ['MDK_SCRATCH'] = str(scratch)
        try:
            with tempfile.TemporaryDirectory(dir=scratch) as work:
                source, obj = Path(work)/'state_scale.c', Path(work)/'state.obj'
                for label, body in [('good', src), ('bad', src.replace('15.0f', '16.0f'))]:
                    source.write_text(body)
                    rc, log = cc.compile_one(source, obj, as_name='main/state_scale.c')
                    if rc:
                        raise RuntimeError(log)
                    m = bd.compare.object_module(obj)
                    ctx = bd.compare.Comparison(m, img, funcs, db, {}, tu)
                    public = 'set_stereo_distance_'
                    setattr(cls, label, bd.Graph(bd.candidate(m, public, ctx)))
                    statuses = [r['status'] for r in ctx.reports() if r['name'] == public]
                    setattr(cls, label+'_status', statuses)
        finally:
            if old is None:
                del os.environ['MDK_SCRATCH']
            else:
                os.environ['MDK_SCRATCH'] = old

    def test_control(self):
        self.assertEqual(self.good_status, ['STRICT'])
        self.assertEqual(len(self.left.cases), 4)
        self.assertEqual(self.left.cases[1], self.left.cases[3])
        self.assertEqual(bd.summary(self.left, self.good)['summary']['matched'], 5)

    def test_loss_and_gain(self):
        self.assertEqual(self.bad_status, ['DIFF'])
        x = bd.summary(self.left, self.bad, self.good)['summary']
        y = bd.summary(self.left, self.good, self.bad)['summary']
        self.assertEqual(x['matched'], 4)
        self.assertEqual(x['same_shape'], 4)
        self.assertEqual(x['lost'], [self.left.cases[2]])
        self.assertEqual(x['gained'], [])
        self.assertEqual(y['gained'], x['lost'])
        self.assertEqual(y['lost'], [])

    def remap(self, *indices):
        [(address, entries)] = self.image.tables.items()
        return bd.Graph(replace(self.image, tables={address: tuple(entries[i] for i in indices)}))

    def test_merge_ambiguity(self):
        result = bd.summary(self.left, self.remap(0, 1, 0, 3))
        self.assertEqual(result['summary']['reasons']['ambiguous'], 2)
        self.assertEqual(result['summary']['reasons']['flow'], 1)

    def test_swapped_targets(self):
        rows = bd.summary(self.left, self.remap(2, 1, 0, 3))['blocks']
        self.assertEqual([r['cases'] for r in rows if r['result'] != 'matched'], [[0], [2]])

    def test_reference_identity(self):
        refs = self.image.refs.copy()
        addr = self.left.cases[2] + 2
        refs[addr] += 4
        wrong = bd.Graph(replace(self.image, refs=refs))
        refs[addr] = None
        unknown = bd.Graph(replace(self.image, refs=refs))
        for g, reason in [(wrong, 'instructions'), (unknown, 'unknown-reference')]:
            s = bd.summary(self.left, g)['summary']
            self.assertEqual(s['reasons'][reason], 1)
            self.assertEqual(s['matched'], 4)
            self.assertEqual(s['same_shape'], 5)

    def test_vm_traversal(self):
        g = bd.Graph(self.vm, 1)
        self.assertEqual(len(g.cases), 253)
        self.assertEqual(len(g.switches), 6)
        self.assertEqual(len(set(g.cases.values())), 251)
        self.assertEqual(bd.summary(g, g)['summary']['unmatched'], 0)


if __name__ == '__main__':
    unittest.main()
