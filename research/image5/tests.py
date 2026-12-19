"""Positive and adversarial checks against the staged files, no publication."""
import copy
import sys
import unittest
from unittest.mock import patch
import dry_run as dry
root = dry.setup(True)
sys.path.insert(0,str(root/"tools"))
import test_gate
import test_idata
import compare
import symbols
import gate
import object_data as data
import omf
import stable
import playbuild
import cc
from common import load_json


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = symbols.ledger()
        cls.ctx = gate.context(cls.ledger)
        cls.img = cls.ctx[0]

    def test_end(self):
        tu = "src/asm/mve_decode.asm"
        key = "_set_file_pointer_thunk"
        m,_ = gate.compile_checked(root/tu,tu,"masm600b")
        other,_ = gate.compile_checked(root/tu,tu,"masm600b")
        self.assertEqual(stable.whole(m),stable.whole(other))
        self.assertEqual(m.fixups,other.fixups)
        old,_ = gate.compile_checked(dry.base/tu,tu,"masm600b")
        self.assertEqual(stable.whole(m),stable.whole(old))
        keyfx = lambda v: sorted((f.seg,f.off,f.loc,f.self_rel,f.target,f.disp) for f in v.fixups)
        self.assertEqual(keyfx(m),keyfx(old))
        g = compare.Comparison(m,*self.ctx,{},tu)
        self.assertNotIn(key,g.placed)
        self.assertNotIn(key,g.publics)
        self.assertEqual(len([r for r in g.reports() if r["status"]=="STRICT"]),85)
        label = (key,1,0x6510,False)
        self.assertIn(label,m.publics)
        for bad in [(key,1,0x650f,False),(key,2,0x6510,False),(key,1,0x6510,True),
                    ("_unreviewed_end",1,0x6510,False)]:
            pubs = [bad if pub==label else pub for pub in m.publics]
            with patch.object(m,"publics",pubs), self.assertRaises(ValueError):
                compare.Comparison(m,*self.ctx,{},tu)
        with patch.object(m,"publics",m.publics+[label]), self.assertRaises(ValueError):
            compare.Comparison(m,*self.ctx,{},tu)
        with self.assertRaises(ValueError):
            compare.Comparison(m,*self.ctx,{key:0x48e13c},tu)
        with patch.dict(self.ctx[2],{key:0x48e13d}), self.assertRaises(ValueError):
            compare.Comparison(m,*self.ctx,{},tu)

    def test_save(self):
        tu = "src/main/optsave.c"
        m,_ = gate.compile_checked(root/tu,tu,"base")
        si, = [i for n,i,o,_ in m.publics if n=="_save_name"]
        self.assertTrue(data.save_store(self.img,tu,m,si))
        for site in [0x42b8ac,0x42b8af,0x42b5c4,0x42b8a3]:
            mod = copy.deepcopy(m)
            mod.segments[1].data[site-0x42b4d0] ^= 1
            self.assertFalse(data.save_store(self.img,tu,mod,si))
        for site in [0x42b8af,0x42b5d1,0x42b8a3]:
            mod = copy.deepcopy(m)
            mod.fixups = [f for f in mod.fixups if f.off!=site-0x42b4d0]
            self.assertFalse(data.save_store(self.img,tu,mod,si))
        m.segments[si].size += 1
        self.assertFalse(data.save_store(self.img,tu,m,si))

    def test_bytes(self):
        for name in ("game_version","english_keys","bsp_message","window_title","extended_scan_codes"):
            t = gate.data_tables.TABLES[name]
            m,_ = gate.compile_checked(root/t.owner,t.owner,"base")
            i,o, = next((i,o) for n,i,o,_ in m.publics if n=="_"+name)
            m.segments[i].data[o] ^= 1
            with self.assertRaisesRegex(ValueError,"DGROUP"):
                gate.data_tables.definition(self.img,m,t.owner,name)
            self.assertTrue(gate.violations((root/t.owner).read_text(),tu="src/other.c",tables=set()))

    def test_interval(self):
        # Use the actual ledger's selected triplets. The complete census,
        # record agreement and exclusion checks run in verify.replay.
        sources = load_json(root/"research/idata1/inputs.json")["sources"]
        paths = {dry.Path(t).stem:t for t in sources}
        count = 0
        for v,r in self.ledger["D39"].items():
            if "unique aligned fit" not in r["proof"]:
                continue
            count += 1
            tu = r["tu"]
            lo,hi,_,_,_ = data.BOUNDED[dry.Path(tu).stem]
            order = [paths[lo],tu,paths[hi]]
            parts = {}
            for owner,field in zip(order,r["witnesses"],strict=True):
                rec = self.ledger["tus"][owner]["data"]["_BSS"]
                base = int(rec["va"],16)
                site = int(field["site"],16)
                self.assertEqual(self.img.u32_va(site),base)
                parts[owner] = dict(base=base,size=rec["size"],errors=[],alignment=r["alignment"],
                                    open_interval=False,excess=0,fields=[dict(anchor=True,supported=True,
                                    offset=0,site=site,reader=int(field["reader"],16))])
            omit = int(v,16)
            evidence = []
            self.assertEqual(data.bounded_witness(parts,order,tu,omit,evidence),r["proof"])
            self.assertEqual(len(evidence),3)
            for tag in order:
                for change in (dict(errors=["conflict"]),dict(fields=[])):
                    with patch.dict(parts[tag],change), self.assertRaises(ValueError):
                        data.bounded_witness(parts,order,tu,omit,[])
                f, = parts[tag]["fields"]
                for change in (dict(reader=omit),dict(offset=1),dict(supported=False),dict(anchor=False)):
                    with patch.dict(f,change), self.assertRaises(ValueError):
                        data.bounded_witness(parts,order,tu,omit,[])
            for change in (dict(size=r["size"]+1),dict(alignment=1),dict(open_interval=True),
                           dict(base=parts[tu]["base"]+4),dict(excess=1)):
                with patch.dict(parts[tu],change), self.assertRaises(ValueError):
                    data.bounded_witness(parts,order,tu,omit,[])
            right = parts[order[-1]]
            with patch.dict(right,base=right["base"]+r["alignment"]), self.assertRaises(ValueError):
                data.bounded_witness(parts,order,tu,omit,[])
        self.assertEqual(count,26)

    def test_requests(self):
        m,_ = gate.compile_checked(root/"play/movie_members.asm","play/movie_members.asm","tasm32-50")
        self.assertFalse(m.publics or m.fixups or any(s.size for s in m.segments if s))
        self.assertEqual(len(m.externs[1:]),5)


if __name__=="__main__":
    loader = unittest.defaultTestLoader
    tests = unittest.TestSuite([loader.loadTestsFromTestCase(c) for c in
                                (Controls,test_gate.DataTables,test_gate.BSSProof,test_idata.ImportSection)])
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    if not result.wasSuccessful() or result.skipped:
        raise SystemExit(1)
