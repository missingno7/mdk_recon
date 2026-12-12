"""Positive and adversarial controls against the locked primary, with no publication."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cc
import compare
import funcmap
import gate
import libscan
import omf
import pe
import progress
import promote
import symbols
from common import CONFIG, INFRA, dump_json, load_json

LEAF = 0x421128
PADDED = 0x4040e0
GET = 0x409674
CALL = 0x414210
TU = "src/probe/idle.c"
IDLE = "void idle(void) {}"
GETTER = "extern int count; int get(void) { return count; }"


class Proof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        INFRA.mkdir(parents=True,exist_ok=True)
        cls.work = tempfile.TemporaryDirectory(dir=INFRA)
        cls.addClassCleanup(cls.work.cleanup)
        cls.root = Path(cls.work.name)
        cls.img = pe.load()
        cls.funcs = funcmap.inventory(cls.img)

    def source(self, text):
        path = self.root / "idle.c"
        path.write_text(text,encoding="ascii")
        return path

    def compile(self, text):
        path = self.root / "unit.obj"
        prof = cc.profile("frame")
        rc, log = cc.compile_one(self.source(text),path,**dict(flags=prof["flags"], inst=prof["install"], tool=prof["tool"]))
        self.assertEqual(rc,0,log)
        return compare.object_module(path)

    def compare(self, mod, va, db=None):
        at = {mod.publics[0][0]:va}
        return next(compare.Comparison(mod,self.img,self.funcs,db or {},at,TU).reports())

    def test_oracle_lock_and_census(self):
        for name in load_json(CONFIG/"oracles.json")["oracles"]:
            img = pe.load(name)
            self.assertFalse(pe.census(img)[1])
            self.assertEqual(len(img.reloc_sites()),sum(t==3 for v,t in img.relocs()))
            self.assertEqual(img.section_bytes(".bss"),b"")
            self.assertEqual(img.read_va(img.image_base+img.section(".bss").rva,4),bytes(4))
        for field in ("file","section","sites"):
            lock = pe.lock_record(self.img)
            if field == "file":
                lock["file_sha256"] = "bad"
            elif field == "section":
                lock["sections"][0]["sha256"] = "bad"
            else:
                lock["relocs"]["set_sha256"] = "bad"
            with patch.object(pe,"oracle_entry",return_value={"lock":lock}), self.assertRaises(ValueError):
                pe.load()

    def test_inventory(self):
        data = load_json(funcmap.SNAPSHOT)
        self.assertEqual(sum(funcmap.validate(self.img,data).values()),len(self.img.section_bytes("AUTO")))
        self.assertEqual(len(self.img.imports()),sum(f["kind"]=="import thunk" for f in self.funcs.values()))
        self.assertIn("library-public",self.funcs[0x47974c]["evidence"])
        data["spans"][1]["va"] = data["spans"][0]["va"]
        with self.assertRaises(ValueError):
            funcmap.validate(self.img,data)

    def test_library_normalization(self):
        hits = libscan.normalized_functions(self.img,self.funcs)
        self.assertTrue(hits)
        groups = progress.metrics(self.funcs,set(),hits)
        self.assertEqual(groups["library"]["RELOC_NORMALIZED"]["functions"],len(hits))
        self.assertEqual(groups["library"]["STRICT"]["functions"],0)

    def test_compiler_hash_and_framing(self):
        with patch.object(cc,"sha256_file",return_value="bad"), self.assertRaises(ValueError):
            cc.install(cc.profile()["install"])
        self.compile(IDLE)
        data = (self.root/"unit.obj").read_bytes()
        with self.assertRaises(ValueError):
            omf.parse_module(data[:-1])
        with self.assertRaises(ValueError):
            omf.parse_module(data[:4] + bytes([data[4]^1]) + data[5:])

    def test_wrong_byte_and_mid_function(self):
        m = self.compile(IDLE)
        self.assertEqual(self.compare(m,LEAF)["status"],"STRICT")
        self.assertEqual(self.compare(m,LEAF+1)["status"],"DIFF")
        m.segments[1].data[0] ^= 1
        self.assertEqual(self.compare(m,LEAF)["status"],"DIFF")

    def test_truncation_and_owned_padding(self):
        m = self.compile(IDLE+" void second(void) {}")
        self.assertEqual(self.compare(m,PADDED)["status"],"STRICT")
        m.segments[1].data[7] ^= 1
        self.assertEqual(self.compare(m,PADDED)["status"],"DIFF")
        short = self.compile(IDLE)
        self.assertEqual(self.compare(short,PADDED)["status"],"DIFF")
        short.segments[1].size -= 1
        self.assertEqual(self.compare(short,LEAF)["status"],"DIFF")

    def test_wrong_absolute_target_and_site(self):
        m = self.compile(GETTER)
        self.assertEqual(self.compare(m,GET)["status"],"RELOC_NORMALIZED")
        symfile = self.root/"symbols.json"
        def binding(va):
            dump_json(symfile,dict(symbols={"_count":dict(va=va,kind="data",status="confirmed",
                                                          evidence="fixture binding for test only")}))
            return symbols.bindings(self.img,self.funcs,dict(tus={}),symfile)
        db = binding("004d4e60")
        self.assertEqual(self.compare(m,GET,db)["status"],"STRICT")
        self.assertEqual(self.compare(m,GET,binding("004d4e64"))["status"],"DIFF")
        m.fixups.clear()
        row = self.compare(m,GET,db)
        self.assertEqual(row["status"],"DIFF")
        self.assertIn("HIGHLOW",row["problems"][0])

    def test_addend_and_own_data(self):
        m = self.compile("extern int count[8]; int get(void) {return count[1];}")
        self.assertEqual(self.compare(m,GET,{"_count":0x4d4e5c})["status"],"STRICT")
        self.assertEqual(self.compare(m,GET,{"_count":0x4d4e60})["status"],"DIFF")
        m = self.compile("int count = 5; int get(void) {return count;}")
        self.assertNotEqual(self.compare(m,GET,{"_count":0x4d4e60})["status"],"STRICT")

    def test_wrong_relative_target(self):
        m = self.compile("extern void tick(void); void call_tick(void) { tick(); }")
        self.assertEqual(self.compare(m,CALL)["status"],"RELOC_NORMALIZED")
        self.assertEqual(self.compare(m,CALL,{"tick_":0x413fa0})["status"],"STRICT")
        self.assertEqual(self.compare(m,CALL,{"tick_":LEAF})["status"],"DIFF")
        m.fixups[0].self_rel = False
        self.assertEqual(self.compare(m,CALL)["status"],"DIFF")

    def test_authenticity(self):
        for sample in ["__asm { nop }", "_asm mov ax,bx", "asm(0)", "_emit 0x90",
                       "#pragma aux f = \\\n 0x90", "unsigned char c[]={1,2};",
                       "const BYTE b[1] = {0};", "/*x*/__as\\\nm { nop }"]:
            self.assertTrue(gate.violations(sample),sample)
        self.assertTrue(gate.violations("typedef unsigned char u8; u8 b[]={0,1};"))
        self.assertFalse(gate.violations("/* __asm */ "+IDLE))

    def test_preprocessor_policy(self):
        src = self.source("#define JOIN(x,y) x##y\nvoid idle(void){ JOIN(__as,m) { nop } }")
        self.assertFalse(gate.policy(src))
        with self.assertRaisesRegex(ValueError,"after preprocessing"):
            gate.rebuild(src,TU,"frame",(self.img,self.funcs,{}),{})

    def test_ledger_roundtrip_and_peer_protection(self):
        state = dict(version=1,oracle=self.img.name,tus={})
        src = self.source(IDLE)
        proposal, _ = promote.proposal(state,src,TU,"frame",{"idle_":LEAF})
        path = self.root/"recovery.json"
        dump_json(path,proposal)
        with patch.object(symbols,"LEDGER",path):
            funcs, strict, norm = gate.verify(symbols.ledger(),{TU:src})
        self.assertEqual(strict,{LEAF})
        self.assertEqual(progress.metrics(funcs,strict,norm)["game"]["STRICT"],dict(functions=1,bytes=7))
        for key, value in (("size",6),("va","00421129")):
            changed = copy.deepcopy(proposal)
            changed["tus"][TU]["functions"]["idle_"][key] = value
            with self.assertRaises(ValueError):
                gate.verify(changed,{TU:src})
        self.source("int idle(void) {return 1;}")
        with self.assertRaises(ValueError):
            promote.proposal(proposal,src,TU,"frame",{})
        self.assertFalse(state["tus"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
