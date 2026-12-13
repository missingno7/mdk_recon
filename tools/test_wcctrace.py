"""Run from repo root with python -B -m unittest discover -s tools -p test_wcctrace.py."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asmshapes
import semdiff

HERE = Path(__file__).resolve().parents[1]/'research/wcctrace1'


class OperandTests(unittest.TestCase):
    def changes(self, left, right, **metadata):
        return list(semdiff.differences(dict(va=0x400000, want=bytes.fromhex(left),
                                             got=bytes.fromhex(right), **metadata)))

    def test_injected_field_and_register_swap(self):
        # mov eax,[ecx+4] -> mov edx,[ebx+4], then change the field too.
        self.assertEqual(self.changes('8b4104','8b5304'), [])
        change, = self.changes('8b4104','8b5308')
        self.assertEqual((change['kind'],change['expected'],change['actual']), ('field','0x4','0x8'))

    def test_stack_and_constants(self):
        for a,b,kind in [('8b45fc','8b55f8','stack'), ('8b442404','8b442408','stack'),
                         ('83c001','83c202','immediate'), ('a100104000','a104104000','global'),
                         ('e801000000','e805000000','call')]:
            self.assertEqual([x['kind'] for x in self.changes(a,b)], [kind])
        self.assertEqual(self.changes('e801000000','e805000000',unknown=range(1,5)), [])
        self.assertEqual(self.changes('7501','7502'), [])


class ShapeTests(unittest.TestCase):
    def test_cartesian(self):
        slots = {k:dict(match=k, choices={'same':k,'alt':k.upper()}) for k in 'ab'}
        self.assertEqual([s for _,s in asmshapes.variants('a b',slots)],['a b','a B','A b','A B'])
        with self.assertRaises(ValueError):
            list(asmshapes.variants('ab a', slots))

    def test_window(self):
        shape = asmshapes.shape(bytes.fromhex('558bc3c3'),0,['push ebp','ret'])
        self.assertEqual(shape, ('8bc3 mov eax, ebx',))
        self.assertNotEqual(shape, asmshapes.shape(bytes.fromhex('89d8'),0))

    def test_full_tu_grouping(self):
        spec = json.loads((HERE/'palette.json').read_text())
        spec['slots']['plain']['choices']['alias'] = spec['slots']['plain']['match']
        with patch.dict(os.environ, MDK_SCRATCH='build/wt1'):
            data = asmshapes.collect(spec)
        self.assertFalse(data['failures'])
        self.assertTrue(data['groups'][-1]['original'])
        self.assertEqual(sum(len(g['variants']) for g in data['groups']), 6)
        self.assertTrue(any(len(g['variants']) >= 2 for g in data['groups']))


@unittest.skipUnless(sys.platform == 'win32' and sys.maxsize > 2**32, 'Win64 debug API')
class TraceTests(unittest.TestCase):
    def test_live_control(self):
        import wcctrace
        with patch.dict(os.environ, MDK_SCRATCH='build/wt1'):
            data = wcctrace.capture(HERE/'tiny.c', 'tiny_', full=True)
        self.assertEqual(data['validation']['colours'],[6,6])
        self.assertTrue({'left','right','sum'} <= {r['source'] for r in data['events']['reg']})
        self.assertTrue(all(a == b for a,b in data['validation'].values()))

    def test_independent_replay(self):
        import wcctrace
        data = json.loads((HERE/'jump.json').read_text())
        self.assertEqual(data['status'],'STRICT')
        events = data['events']
        self.assertEqual(wcctrace.replay(events), data['validation'])
        self.assertTrue(all(a == b > 0 for a,b in data['validation'].values()))
        # Change only a measured outcome. The prediction must stay put.
        r = events['reg'][0]
        before = r['predicted']
        r['actual'] ^= 1
        self.assertEqual(wcctrace.replay(events)['colours'],[74,75])
        self.assertEqual(r['predicted'],before)

    def test_anchor(self):
        import wcctrace
        data = json.loads((HERE/'camera.json').read_text())
        anchor = wcctrace.annotate(data['anchor'],data['events'])
        self.assertIn(('ticks',7,'reuse'), [(r['source'],r['decision'],r['reason'])
                                             for r in anchor['leaves']])


if __name__ == '__main__':
    unittest.main()
