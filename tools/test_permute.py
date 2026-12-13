"""Run from root with python -B tools/test_permute.py [-v]."""
import json
import os
import re
import tempfile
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


class Decisions(unittest.TestCase):
    def setUp(self):
        import permute_model
        self.pm = permute_model

    def test_alignment_and_order(self):
        compare = self.pm.divergence
        self.assertEqual(compare(b'\x90',b'\x90')['kind'],'equal')
        # A local reorder precedes a later change to a register.
        d = compare(bytes.fromhex('40 42 43'),bytes.fromhex('42 40 41'))
        self.assertEqual((d['kind'],d['position']),('schedule',0))
        d = compare(bytes.fromhex('90 8b45fc'),bytes.fromhex('90 8b45f8'))
        self.assertEqual((d['kind'],d['position']),('home',1))
        d = compare(bytes.fromhex('90 40 41'),bytes.fromhex('90 40 43'))
        self.assertEqual((d['kind'],d['position']),('register',2))
        d = compare(bytes.fromhex('90 c3 41'),bytes.fromhex('90 40 43'))
        self.assertTrue(d['unaligned'])
        self.assertEqual(d['position'],1)
        d = compare(bytes.fromhex('90'),bytes.fromhex('90 41'))
        self.assertEqual((d['kind'],d['position']),('unknown',1))

    def test_rank(self):
        def rank(position,distance):
            return permute.Entry('',[],dict(status='DIFF',decision=dict(position=position),
                                           bytes_off=distance,penalty=0,id=0)).rank()
        self.assertLess(rank(10,55),rank(9,1))
        self.assertLess(rank(10,1),rank(10,2))

    def test_save_order_is_not_a_scheduler_tie(self):
        g,w = bytes.fromhex('5589e553568b45f4'),bytes.fromhex('5589e556538b45f0')
        d = self.pm.divergence(g,w)
        self.assertEqual((d['kind'],d['position'],d['unaligned']),('home',3,True))
        self.assertEqual(self.pm.frame_end(self.pm.assembly(g,0)),4)
        self.assertFalse(self.pm.frame_end(self.pm.assembly(g,3)))

    def test_subregister(self):
        # A conflicting full register is not evidence that the leaf uses CL.
        d = dict(kind='register',old='cl',new='bh')
        event = dict(name='t1',choices=[32,4],given=0,actual=32,
                     exclude=0,ir=[],width=1,savings=1)
        self.assertEqual(self.pm.forecast(d,[event])['flips'][0]['action'],'extend')
        self.assertFalse(self.pm.forecast(d,[dict(event,actual=self.pm.MASK['ecx'])])['flips'])
        leaf = dict(event,exclude=4)
        other = dict(event,name='t2',exclude=32,actual=4)
        self.assertEqual(self.pm.forecast(d,[leaf,other])['ties'],[['t1','t2']])
        blocked = self.pm.forecast(d,[dict(leaf,reserved=4),other])
        self.assertFalse(blocked['ties'] or blocked['flips'])

    def test_rover_and_lifetimes(self):
        d = self.pm.divergence(bytes.fromhex('bb0000803f'),bytes.fromhex('be0000803f'))
        self.assertEqual(d['kind'],'scratch')
        regs = [self.pm.MASK[n] for n in ('eax','edx','ecx','ebx','esi')]
        forecast = self.pm.forecast(d,[dict(choices=regs,exclude=regs[1]|regs[2],ins=40)])
        self.assertIn('extend',[r['action'] for r in forecast['flips']])
        src = ('void f(void)\n{\n    int count, i;\n    float val;\n    i = 0;\n'
               '    val = 1;\n    for (count = obj->len, i = 1; i < count; ++i) {}\n}\n')
        d['extent'] = 8
        proposals = self.pm.proposals
        e, = next(proposals(src,'f',d,forecast,[]))
        self.assertIn('count = obj->len;\n    val = 1;\n    for (i',e.apply(src))
        self.assertEqual(forecast['mapping'],'literal')
        self.assertFalse(list(proposals(src,'f',d,{},[])))
        self.assertFalse(list(proposals(src.replace('obj->','val->'),'f',d,forecast,[])))
        lines = [(0,'','{'),(6,'    ','n = p->len;'),(22,'    ','x = 0;')]
        self.assertEqual(next(self.pm.lifetimes(lines,{'x','n'},{'shorten'})).label,'shorten read')

    def test_choices_constrained_by_trace(self):
        src = 'void f(void)\n{\n    int a, b;\n    a = 1;\n    b = 2;\n}\n'
        span = dict(text='a = 1;\n    b = 2;',alternatives=['b = 2;\n    a = 1;','a = 2;\n    b = 2;'])
        plan = permute.Choices(src,'abc',{'abc':dict(spans={'swap':span})},[])
        d = dict(kind='register',got=(1,'inc eax'),want=(1,'inc edx'),extent=2)
        def products(pred):
            return [p[0] for p in self.pm.proposals(src,'f',d,pred,[],plan)]
        self.assertFalse(products({}))
        self.assertFalse(products(dict(flips=[dict(action='remove')])))
        edits = products(dict(ties=[['t1','t2']]))
        self.assertEqual([e.names for e in edits if e.label.startswith('choice')],[('swap',1)])
        self.assertTrue(any(e.label=='enumerate declarations' for e in edits))

    def test_live_exclusion(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('PERMUTE_TEST_ROOT',permute.BUILD)) as td:
            path = Path(td)/'results.csv'
            self.assertFalse(self.pm.listed('new_',path))
            path.write_text('name,va\nold_,004abcd0\n')
            self.assertTrue(self.pm.listed('new_',path,alias='old_'))
            self.assertTrue(self.pm.listed('new_',path,va='004ABCD0'))
            self.assertFalse(self.pm.listed('other_',path))

    def test_schedule_and_first_use_product(self):
        events = [[dict(ready=[[1,1,1,0,10,4,0,0,0],[2,1,1,0,20,5,0,0,0]])]]
        d = dict(kind='schedule',got=(1,'inc eax'),want=(1,'inc edx'),extent=2)
        p = self.pm.forecast(d,events)
        src = 'void f(void)\n{\n    int x, y;\n    x = a->x;\n    y = a->y;\n}\n'
        (edit,), = self.pm.proposals(src,'f',d,p,[])
        self.assertIn('y = a->y;\n    x = a->x;',edit.apply(src))
        self.assertEqual(p['mapping'],'scheduler line')
        self.assertFalse(list(self.pm.proposals(src.replace('a->y','x'),'f',d,p,[])))
        self.assertFalse(list(self.pm.proposals(src.replace('a->x;','a->x; \\'),'f',d,p,[])))

    def test_home_counterfactual(self):
        rows = [dict(id=i,offset=0,size=4,usage=136,flags=0) for i in [3,4]]
        events = dict(before=rows,references=[2,2],flip=False,initial=0,bias=0,
                      intervals={},single={})
        d = dict(kind='home',old='ebp - 8',new='ebp - 0xc',saved=4)
        self.assertEqual(self.pm.forecast(d,events)['swaps'],[[3,4]])
        self.assertEqual([r['id'] for r in rows],[3,4])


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

    def test_expansion(self):
        src = 'int f(void) {\n    int a;\n    int b;\n    return VALUE;\n}\n'
        expanded = src.replace('VALUE','42')
        lane = SimpleNamespace(src=src,name='f')
        cache = permute.Expanded(lane,expanded)
        swap = src.replace('a;','t;').replace('b;','a;').replace('t;','b;')
        self.assertEqual(cache.apply(swap),swap.replace('VALUE','42'))
        self.assertIsNone(cache.apply(src.replace('VALUE','43')))
        self.assertIsNone(cache.apply(src.replace('int b','int c')))
        with self.assertRaises(ValueError):
            permute.Expanded(lane,expanded.replace('int b','int c'))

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

    def test_scope_and_initialized_declarations(self):
        src = 'void f(int a)\n{\n    int x;\n    if (a) {\n        x = a;\n        use(x);\n    }\n}'
        narrow, = self.variants(src)['narrow scope']
        self.assertIn('if (a) {\n        int x;',narrow)
        self.assertIn(src,self.variants(narrow)['lift scope'])
        self.assertNotIn('narrow scope',self.variants(src.replace('x = a;','x += a;')))
        split = 'void f(void)\n{\n    int x;\n    int y = 2;\n}'
        merged, = self.variants(split)['merge declarations']
        self.assertIn(split,self.variants(merged)['split declarations'])

    def test_statement_forms(self):
        src = ('void f(int x, int y)\n{\n    x += y;\n    y = y + 1;\n'
               '    if (x + 1 < y)\n        x++;\n    else\n        --y;\n}')
        variants = self.variants(src)
        for k in ('expanded update','compound update','comparison order','invert arms','increment'):
            self.assertIn(k,variants)
        self.assertNotIn('swap updates',variants)
        self.assertIn('swap updates',self.variants(src.replace('x += y','x += 2')))
        self.assertNotIn('increment',self.variants('int f(int x)\n{\n    return x++;\n}'))

    def test_reuse_and_copy(self):
        src = 'void f(int x)\n{\n    use(x + 1);\n    use(x + 1);\n}'
        variant, = self.variants(src)['reuse expression']
        self.assertEqual(variant.count('use(offset)'),2)
        self.assertIn('remove temporary',self.variants(variant))
        self.assertNotIn('reuse expression',self.variants(src.replace(';',';\n    ++x;',1)))
        src = 'int f(int x)\n{\n    int local = x;\n    return local;\n}'
        self.assertIn('return x;',self.variants(src)['remove parameter copy'][0])
        for change in ('x++;','local = 0;','escape(&x);'):
            self.assertNotIn('remove parameter copy',self.variants(src.replace('return',change+'\n    return')))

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

    def test_opportunities(self):
        rows = [self.row(n,'STRICT') for n in ('target','old','claimed','new','held')]
        rows[-1]['held'] = True
        rows.append(self.row('unknown','RELOC_NORMALIZED'))
        self.assertEqual(set(permute.opportunities(rows,'target',{'claimed'},{'old'})),{'new'})
        self.assertEqual(permute.c_name('_window_proc@16'),'window_proc')

    def test_cap(self):
        with patch('permute.os.cpu_count',return_value=1):
            self.assertEqual(permute.workers(100)[0],1)
        with patch('permute.os.cpu_count',return_value=32), patch('permute.cpu_load',return_value=0):
            self.assertEqual(permute.workers()[0],24)
            self.assertEqual(permute.workers(3)[0],3)
        with patch('permute.os.cpu_count',return_value=32), patch('permute.cpu_load',return_value=.875):
            self.assertEqual(permute.workers()[0],2)


class Planning(unittest.TestCase):
    def test_orders(self):
        from permute_plan import orders
        src='void f(void)\n{\n    int a, *b, c[4];\n    char *d, e;\n}'
        edits=orders(src,'f',{})
        self.assertEqual(len(edits),119)
        self.assertEqual(len({e.apply(src) for e,_ in edits}),119)
        for e,_ in edits:
            self.assertIn('*b',e.replacement)
            self.assertIn('c[4]',e.replacement)
            self.assertIn('*d',e.replacement)
        src='void f(void)\n{\n    int a = next(1, 2), b;\n    int c = a + b;\n}'
        (edit,_),=orders(src,'f',{})
        self.assertEqual(edit.names,('b','a','c'))
        self.assertIn('next(1, 2)',edit.replacement)
        self.assertFalse(orders(src.replace('b;','b = a;'),'f',{}))
        self.assertFalse(orders('void f(void)\n{\n    int a;\n    /* bind */\n    int b;\n}','f',{}))

    def test_residue(self):
        def classify(left,right,**kwargs):
            return permute.residue(Ranking.row(want=bytes.fromhex(left),got=bytes.fromhex(right),**kwargs))
        self.assertEqual(classify('89c1 41','89c2 42')['kind'],'effective match')
        self.assertNotEqual(classify('89c1 41','89c2 41')['kind'],'effective match')
        self.assertNotEqual(classify('89c1 48','89c2 4a')['kind'],'effective match')
        self.assertEqual(classify('8b45fc 8945f8','8b45f8 8945fc')['permutation'],True)
        self.assertEqual(classify('40 4b','4b 40')['kind'],'reorder')
        self.assertEqual(classify('40 4b','4b')['kind'],'insert/delete')
        self.assertEqual(classify('e800000000','e811112222',fields=list(range(1,5)))['kind'],'relocation')
        self.assertEqual(classify('e800000000','e811112222',status='RELOC_NORMALIZED',
                                  unknown=list(range(1,5)))['kind'],'relocation')

    def test_choices(self):
        from permute_plan import Choices
        plan={'spans':{'left':dict(text='aa',alternatives=['a','aaa']),
                       'right':dict(text='bb',alternatives=['b'])},
              'protected':['peer_'],'forbid':[{'left':2,'right':1}]}
        def choices():
            return Choices('aa bb','hash',{'hash':plan},['peer_'])
        c=choices()
        self.assertEqual(len(list(c.products(2))),2)
        results=[]
        for product in c.products(10):
            text=c.src
            for edit in product:
                text=edit.apply(text)
            results.append(text)
        self.assertEqual(results,['a bb','aaa bb','aa b','a b'])
        with self.assertRaises(ValueError):
            Choices('aa bb','stale',{'hash':plan},['peer_'])
        with self.assertRaises(ValueError):
            Choices('aa bb','hash',{'hash':plan},[])
        plan['spans']['right']['text']='aa b'
        with self.assertRaises(ValueError):
            choices()

    def test_filter_and_weight(self):
        from permute_plan import plausible,weight
        for bad in ['x = x;', 'y ^ 0', '(0,x)', 'if (1) x++;']:
            self.assertFalse(plausible('',bad))
        self.assertTrue(plausible('if (1) x++;','if (1) y++;'))
        self.assertTrue(plausible('','if (i) x++;'))
        self.assertGreater(weight('reorder','statement order'),weight('reorder','counter type'))
        self.assertGreater(weight('register','counter type'),weight('register','statement order'))

    def test_minimise_offsets(self):
        from permute_edits import Edit
        hist=((Edit('change',2,3,'FOO'),'c'),
              (Edit('earlier',0,1,'AB'),'a'),
              (Edit('later',7,8,'E'),'e'))
        result,kept=permute.drop_factor('abcde',hist,0)
        self.assertEqual(result,'ABbcdE')
        self.assertEqual(kept[1][0].start,5)
        self.assertIsNone(permute.drop_factor('abcde',hist[:1]+((Edit('inside',3,4,'U'),'O'),),0))

    def test_drain_smaller_hit(self):
        from permute_edits import Edit
        from collections import Counter
        search=permute.Search(SimpleNamespace(src='abc',encode=str.encode,counts=Counter()),
                              SimpleNamespace(seed=1))
        hist=((Edit('left',0,1,'AA'),'a'),(Edit('right',3,4,'C'),'c'))
        search.confirmed=permute.Entry('AAbC',['left','right'],dict(id=1),hist)
        digest=permute.sha256_bytes(b'abC')
        search.seen.add(digest)
        search.exact=[dict(id=2,source=digest)]
        result=search.reduce(None,None)
        self.assertEqual(result.record['id'],2)
        self.assertEqual(result.steps,['right'])

    def test_confirm_disagreement_is_rejected(self):
        from collections import Counter
        def disagree(entry):
            raise ValueError('replay changed')
        lane=SimpleNamespace(counts=Counter(),replay=disagree)
        search=permute.Search(lane,SimpleNamespace(seed=1))
        search.meta={}
        item=permute.Entry('candidate',[],dict(id=1,status='STRICT'))
        with permute.ThreadPoolExecutor(1) as pool:
            search.confirm(item,pool)
        search.accept(item)
        self.assertIsNone(search.confirmed)
        self.assertEqual(search.exact,[])
        self.assertEqual(search.meta['failed_confirmation'],[1])


    def test_cleanup(self):
        from permute_clean import clean_runs
        with tempfile.TemporaryDirectory(dir=os.environ.get('PERMUTE_TEST_ROOT',permute.BUILD)) as td:
            d=Path(td)
            (d/'summary.json').write_text('{"permuter":3}')
            for n in ('0','base','pp','wwwww3','review','unknown'):
                (d/n).mkdir()
                (d/n/'file.c').write_text('stale')
            for n in ('hit7.diff','hit7.receipt.json','review/receipt.json','best0.diff','trials.jsonl'):
                (d/n).write_text('keep')
            clean_runs(d)
            self.assertEqual(clean_runs(d),0)
            self.assertEqual({f.relative_to(d).as_posix() for f in d.rglob('*') if f.is_file()},
                             {'summary.json','unknown/file.c','hit7.diff','hit7.receipt.json',
                              'review/receipt.json','best0.diff','trials.jsonl'})
        with self.assertRaises(ValueError):
            clean_runs(permute.BUILD)

    def test_temporary_interrupt(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('PERMUTE_TEST_ROOT',permute.BUILD)) as td, patch.dict(os.environ,MDK_SCRATCH=td):
            lane=object.__new__(permute.Lane)
            with self.assertRaises(KeyboardInterrupt):
                with lane.temporary() as path:
                    (Path(path)/'unit.obj').write_bytes(b'temporary')
                    raise KeyboardInterrupt
            self.assertFalse(Path(path).exists())




@unittest.skipUnless(os.environ.get('PERMUTE_INTEGRATION')=='1',
                     'set PERMUTE_INTEGRATION=1 with the core14 fixture installed')
class Watcom(unittest.TestCase):
    def test_disk_bound_200(self):
        root=Path(os.environ.get('PERMUTE_TEST_ROOT',permute.BUILD/'perm'))
        root.mkdir(exist_ok=True,parents=True)
        with tempfile.TemporaryDirectory(dir=root) as td:
            command=[sys.executable,'-B','tools/permute.py','src/share/window.c','_window_proc@16',
                     '--tu','src/share/window.c','--root',td,'--out','bounded','--seed','5505',
                     '--iterations','200','--patience','256','--jobs','4']
            subprocess.run(command,check=True,stdout=subprocess.DEVNULL)
            d=Path(td)/'bounded'
            files=[p for p in d.rglob('*') if p.is_file()]
            self.assertEqual(len((d/'trials.jsonl').read_text().splitlines()),200)
            self.assertLessEqual(len(files),50)
            self.assertLessEqual(len(list(d.glob('best*.diff'))),3)
            self.assertFalse(any(p.suffix in ('.c','.i','.h','.obj') for p in files))
            print('200 trials',len(files),'files',sum(p.stat().st_size for p in files),'bytes',flush=True)


    def test_seed_and_fresh_gate(self):
        fixture=Path('candidates/core14')
        root=Path(os.environ.get('PERMUTE_TEST_ROOT',permute.BUILD/'perm'))
        # The old core14 candidate predates the complete hotspot_struct
        # definition in traverse.h. Remove only the redundant fixture body.
        root.mkdir(exist_ok=True,parents=True)
        scratch = tempfile.TemporaryDirectory(dir=root)
        self.addCleanup(scratch.cleanup)
        source = Path(scratch.name)/'fan.c'
        fan = (fixture/'fan.c').read_text('latin1')
        if 'struct hotspot_struct {' in Path('src/include/traverse.h').read_text('latin1'):
            fan = re.sub(r'typedef struct hotspot_struct [{][^}]+[}]', 'typedef struct hotspot_struct',fan)
        source.write_text(fan,'latin1')
        runs=[]
        for jobs in (1,4):
            name='t'+uuid.uuid4().hex[:8]
            command=[sys.executable,'-B','tools/permute.py',str(source),'FAN_CheckFan','--root',str(root),
                     '--tu','src/main/fan.c','--placements',str(fixture/'fan.placements.json'),
                     '--test-symbols',str(fixture/'bindings.json'),'--out',name,'--seed','27',
                     '--iterations','8','--jobs',str(jobs)]
            subprocess.run(command,check=True,stdout=subprocess.DEVNULL)
            output=root/name
            summary=permute.load_json(output/'summary.json')
            self.assertTrue(summary['fresh_review'] and summary['test_only'])
            self.assertEqual(summary['baseline']['status'],'DIFF')
            self.assertLessEqual(summary['counts']['compiles'],9)
            self.assertEqual(summary['stop_reason'],'confirmed')
            self.assertEqual(summary['best'][0]['status'],'STRICT')
            review=permute.load_json(output/f"hit{summary['minimal']}.receipt.json")
            permute.gate.protect(summary['protected'],
                                 permute.gate.accepted(review['rows']))
            self.assertTrue(review['test_only'])
            print(name,summary['workers'],'worker(s)',flush=True)
            runs.append([(r['source'],r.get('object'),r.get('score'),r.get('status'))
                         for r in map(json.loads,(output/'trials.jsonl').read_text().splitlines())])
        self.assertEqual(*runs)


if __name__=='__main__':
    unittest.main()
