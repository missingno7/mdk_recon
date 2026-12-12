"""Run from root with python -B tools/test_permute.py [-v]."""
import json
import os
import subprocess
import sys
import unittest
import uuid
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import permute
from permute_edits import catalogue, bounds
from permute_trace import arrangements


class Edits(unittest.TestCase):
    def variants(self,src):
        variants={}
        for edit in catalogue(src,'f'):
            s=edit.apply(src)
            self.assertNotEqual(src,s,edit.label)
            self.assertFalse(permute.gate.violations(s))
            bounds(s,'f')
            variants.setdefault(edit.label,[]).append(s)
        return variants

    def test_bounds_and_refusals(self):
        src='void f(void);\n/* f() { */\nvoid f(void) { puts("}"); }\n'
        a,b=bounds(src,'f')
        self.assertEqual(src[a:b],'{ puts("}"); }')
        for s in ('void f(void){volatile int a;}','void f(void){\n#ifdef F\n#endif\n}',
                  src+src,'int f(void);'):
            with self.assertRaises(ValueError):
                bounds(s,'f')

    def test_counted_loop(self):
        s='''void f(void)
{
    int i;
    for (i = 0; i < 10; i++)
        dst[i] = src[i];
}
'''
        variants=self.variants(s)
        for label in ('while','guarded do','counted bound','pointer','loop scope'):
            self.assertIn(label,variants)
        self.assertNotIn('counted bound',self.variants(s.replace('10','limit')))
        self.assertNotIn('while',self.variants(s.replace('dst[i] = src[i];','{\n            continue;\n        }')))

    def test_declaration_and_pair(self):
        variants=self.variants('''int f(void)
{
    float a, b;
    int i;
    a = 0;
    b = 1;
    return a < b;
}
''')
        for label in ('declaration order','declarators','statement order','group a b','real zero','operand order'):
            self.assertIn(label,variants)
        self.assertIn('return pair.a < pair.b;',variants['group a b'][0])

    def test_dependency_barriers(self):
        for s in ('a = 1;\n    b = a;', 'a = read();\n    b = 1;',
                  'a = 1;\n    a = 2;', 'if (a)\n        b = 2;\n    c = 1;'):
            self.assertNotIn('statement order',self.variants('void f(void)\n{\n    '+s+'\n}'))

    def test_array_is_not_pointer_edit(self):
        self.assertNotIn('pointer',self.variants('void f(void)\n{\n    Point vertices[4];\n}'))

    def test_fields(self):
        variants=self.variants('''typedef struct { int x, y; } P;
void f(void)
{
    P a, b;
    a.x = b.x;
    a.y = b.y;
}
''')
        self.assertIn('a = b;',variants['combine fields'][0])

    def test_temporaries_cast_and_inversion(self):
        s='''int f(int x)
{
    int y;
    int t = x;
    y = t;
    if (y) {
        y = (int)(x + 1);
    } else {
        y = x;
    }
    return y;
}
'''
        v=self.variants(s)
        for k in ('inline local','capture value','invert arms','cast operand'):
            self.assertIn(k,v)
        self.assertIn('if (!(y)) {\n        y = x;',v['invert arms'][0])

    def test_helper_requires_single_use(self):
        f='int f(void)\n{\n    int a, b;\n    return sum(a,b);\n}\n'
        src='static __inline int sum(int x, int y) { return x + y; }\n'+f
        self.assertIn('inline to macro',self.variants(src))
        self.assertNotIn('inline to macro',self.variants(src.replace('x + y','x + x + y')))
        self.assertIn('macro to inline',self.variants('#define sum(x,y) ((x) + (y))\n'+f))

    def test_trace_declarators(self):
        src='int f(void)\n{\n    int a, b;\n    char *p;\n    return __LINE__;\n}'
        edit,=arrangements(src,'f',dict(a=3,p=5),[(1,0,(5,3))])
        out=edit.apply(src)
        self.assertIn('char *p; int b;',out)
        self.assertEqual(out.count('\n'),src.count('\n'))


class Ranking(unittest.TestCase):
    @staticmethod
    def row(name='target_',status='DIFF',**attributes):
        r=dict(name=name,status=status,size=2,va=4096,local=False,missing=[],
               want=b'\x89\xc1',got=b'\x89\xc2')
        r.update(attributes)
        return r

    def test_unknown_remains_unknown(self):
        r=self.row(status='RELOC_NORMALIZED',unknown=[1],missing=['unbound'])
        result,_=permute.assess([r],r['name'])
        self.assertEqual(result['score'],0)
        self.assertEqual(result['strict'],0)
        self.assertEqual(result['status'],'RELOC_NORMALIZED')
        self.assertGreater(permute.metric(self.row())['instructions'],0)

    def test_protects_peers_by_identity(self):
        a,b=self.row(),self.row('peer_','STRICT',got=b'\x89\xc1')
        _,control=permute.assess([a,b],a['name'])
        for changed in (dict(b,status='DIFF'),dict(b,va=4112),dict(b,size=3)):
            with self.assertRaisesRegex(ValueError,'STRICT'):
                permute.assess([a,changed],a['name'],control)

    def test_peer_regression_penalty(self):
        a,b=self.row(),self.row('peer_')
        _,control=permute.assess([a,b],a['name'])
        result,_=permute.assess([a,dict(b,got=b'\x90\x90')],a['name'],control)
        self.assertGreater(result['penalty'],0)

    def test_omf_key_keeps_fixups(self):
        def record(kind,body):
            return bytes([kind])+(len(body)+1).to_bytes(2,'little')+body+b'\0'
        fix=record(0x9d,b'X')
        a=record(0x80,b'path')+record(0x88,b'\x80\xe9time')+fix
        self.assertEqual(permute.object_key(a),permute.object_key(fix))
        self.assertNotEqual(permute.object_key(a),permute.object_key(record(0x9d,b'Y')))

    def test_reproducible_coupled_moves(self):
        def propose():
            lane=SimpleNamespace(name='f',src='void f(void)\n{\n    int a, b, c;\n    a = 1;\n    b = 2;\n    c = 3;\n}')
            s=permute.Search(lane,SimpleNamespace(seed=12))
            s.root=permute.Entry(lane.src,[],{})
            s.reserve=s.beam=[s.root]
            return s.propose(8)
        batch=propose()
        self.assertEqual(batch,propose())
        self.assertTrue(any(len(steps)==2 for _,steps in batch))
        self.assertEqual(8,len(set(s for s,_ in batch)))

    def test_cap(self):
        with patch('permute.os.cpu_count',return_value=1):
            self.assertEqual(permute.workers(100)[0],1)
        self.assertLessEqual(permute.workers(100)[0],4)


@unittest.skipUnless(os.environ.get('PERMUTE_INTEGRATION')=='1',
                     'set PERMUTE_INTEGRATION=1 with the core14 fixture installed')
class Watcom(unittest.TestCase):
    def test_seed_and_fresh_gate(self):
        fixture=Path('candidates/core14')
        runs=[]
        for jobs in (1,4):
            name='t'+uuid.uuid4().hex[:8]
            command=[sys.executable,'-B','tools/permute.py',str(fixture/'fan.c'),'FAN_CheckFan',
                     '--tu','src/main/fan.c','--placements',str(fixture/'fan.placements.json'),
                     '--test-symbols',str(fixture/'bindings.json'),'--out',name,'--seed','27',
                     '--iterations','8','--jobs',str(jobs)]
            subprocess.run(command,check=True,stdout=subprocess.DEVNULL)
            output=permute.BUILD/'perm'/name
            summary=permute.load_json(output/'summary.json')
            self.assertTrue(summary['fresh_review'] and summary['test_only'])
            self.assertEqual(summary['baseline']['status'],'DIFF')
            self.assertEqual(summary['counts']['compiles'],9)
            self.assertGreater(summary['counts']['duplicates'],0)
            self.assertEqual(summary['best'][0]['status'],'STRICT')
            review=permute.load_json(output/'review/receipt.json')
            permute.gate.protect(permute.load_json(output/'peers.json')[1],
                                 permute.gate.accepted(review['rows']))
            self.assertTrue(review['test_only'])
            print(name,summary['workers'],'worker(s)',flush=True)
            runs.append([(r['source'],r.get('object'),r.get('score'),r.get('status'))
                         for r in map(json.loads,(output/'trials.jsonl').read_text().splitlines())])
        self.assertEqual(*runs)


if __name__=='__main__':
    unittest.main()
