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
import probecheck
import review_inventory
import tumap
import xref
import promote
import symbols
from common import CONFIG, INFRA, ROOT, dump_json, load_json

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
        cls.dbfile = cls.root/"fixture_db.json"
        def entry(va,status,aliases=None,**extra):
            return dict(va=va,status=status,aliases=aliases or [],kind="func",
                        evidence="isolated fixture",provenance="test_gate",**extra)
        symbols.save({
            "fan_remove":entry("00413fa0","label"),
            "conveyor_remove":entry("00414210","label"),
            "CHUNK_GetNewChunk":entry("00405138","original-candidate",["effect_alloc"]),
            "fread":entry("0047a40f","lib"), "sprintf":entry("00479511","lib"),
            "memset":entry("004793c0","lib"),
            "CreateFontA":entry("0048f270","import",external="__imp__CreateFontA",abi_evidence="IAT"),
        },cls.dbfile)
        for key,path in (("LEDGER",cls.root/"empty.json"),("DATABASE",cls.dbfile)):
            patcher = patch.object(symbols,key,path)
            patcher.start()
            cls.addClassCleanup(patcher.stop)

    def source(self, text):
        path = self.root / "idle.c"
        path.write_text(text,encoding="ascii")
        return path

    def compile(self, text):
        path = self.root / "unit.obj"
        prof = cc.profile("base")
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

    def test_profiles_and_headers(self):
        self.assertEqual(cc.default_profile(),"base")
        self.assertEqual(cc.profile()["flags"],"-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi".split())
        self.assertEqual(cc.profile()["install"],"wc110")
        self.assertEqual(cc.profile("wc106-frame")["install"],"wc106")
        config = load_json(CONFIG/"toolchain.json")
        config["tu_profiles"][TU] = "debug"
        with patch.object(cc,"load_json",return_value=config):
            self.assertEqual(cc.default_profile(TU),"debug")
            self.assertEqual(cc.default_profile("src/main/other.c"),"base")
        with patch.object(cc,"include_digest",return_value="bad"), self.assertRaises(ValueError):
            cc.install("wc110")

    def test_switch_prefix_and_nine_probes(self):
        parts = (ROOT/"research/toolchain/probes.c").read_text().strip().split("\n\n")
        mod = self.compile(probecheck.grouped_source(parts))
        at = {k:int(v,16) for k,v in probecheck.PROBES}
        db = {k:int(v,16) for k,v in probecheck.FIXTURES.items()}

        def results(bindings):
            rows = compare.Comparison(mod,self.img,self.funcs,bindings,at).reports()
            return {r["name"]:r["status"] for r in rows}

        self.assertEqual(results({}),{n:"STRICT" if i<4 else "RELOC_NORMALIZED"
                                     for i,n in enumerate(at)})
        self.assertEqual(results(db),dict.fromkeys(at,"STRICT"))
        self.assertEqual(results(dict(db,putByte_=db["putByte_"]+1))["putBuffer_"],"DIFF")
        self.assertEqual(self.funcs[0x433aec]["leading_table"],16)
        mod.segments[1].data[0] ^= 1
        self.assertEqual(results(db)["selectScale_"],"DIFF")
        mod.segments[1].data[0] ^= 1
        mod.fixups.pop(0)
        self.assertEqual(results(db)["selectScale_"],"DIFF")
        fixture = self.root / "fixture.json"
        dump_json(fixture,dict(test_only=True, symbols={"_scale":dict(va="00491cc4",status="unproven")}))
        self.assertEqual(symbols.bindings(self.img,self.funcs,dict(tus={}),fixture),{})

    def test_xref_and_tumap(self):
        idx = xref.Index()
        f = idx.describe(0x4240a0)
        self.assertIn("0040a51c",[r["function"] for r in f["callers"]])
        self.assertEqual([r["target"] for r in f["callees"]],["00424194","00424224","00431b00"])
        self.assertEqual(idx.describe(0x403cf8)["paths"][0]["target"],"004931a4")
        self.assertIn("wb",[r["text"] for r in idx.describe(0x42ebdc)["strings"]])
        runs = tumap.group(idx)["runs"]
        self.assertEqual(len({r["path"] for r in runs}),25)
        self.assertEqual(len([r for r in runs if r["path"]=="src/main/savegame.c"]),2)
        for run in runs:
            cursor = run["start"]
            for f in run["functions"]:
                self.assertEqual(cursor,f["va"])
                self.assertTrue(f["refs"])
                cursor = f["end"]
            self.assertEqual(cursor,run["end"])

    @unittest.skipUnless(funcmap.PROPOSED.exists() and funcmap.EXPORT.exists(),
                         "optional scratch inventory review")
    def test_proposed_inventory(self):
        idx = xref.Index(True)
        self.assertEqual(idx.funcs[0x401010]["kind"],"asm-candidate")
        self.assertFalse(idx.funcs[0x401010]["eligible"])
        self.assertIn("emu387/386inite",idx.funcs[0x4793d8]["members"])
        self.assertEqual(idx.funcs[0x48d902]["end"],"0048da19")
        self.assertGreater(funcmap.validate(idx.img,idx.data)["runtime-library"],45000)
        result = review_inventory.dispatch(idx)
        self.assertEqual(result["remaining"],["00452136","00453d57"])
        self.assertEqual(result["exits"],[])
        self.assertEqual(len(result["tables"]),6)
        self.assertEqual(result["external_pointers"],[])
        self.assertFalse(any(x["at_start"] for x in result["raw_interior_calls"]))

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
            symbols.save({"count":dict(va=va,kind="data",status="confirmed",aliases=[],provenance="test",
                                                          evidence="fixture binding for test only")},symfile)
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
            gate.rebuild(src,TU,"base",(self.img,self.funcs,{}),{})

    def test_v2_scope_decoration_and_conflicts(self):
        rows = symbols.load()
        db = symbols.bindings(self.img,self.funcs,dict(tus={}),catalog=rows)
        self.assertNotIn("fan_remove_",db)
        self.assertEqual(db["fread_"],0x47a40f)
        self.assertEqual(db["sprintf_"],0x479511)
        self.assertEqual(db["memset_"],0x4793c0)
        self.assertEqual(symbols.spelling("player","data"),"_player")
        self.assertEqual(symbols.spelling("cb","func"),"cb_")
        self.assertEqual(symbols.import_va(self.img,"__imp__CreateFontA@56"),db["__imp__CreateFontA"])
        self.assertIsNone(symbols.import_va(self.img,"__imp__FakeFunction@8"))
        self.assertIn("effect_alloc",rows["CHUNK_GetNewChunk"]["aliases"])
        sample = dict(kind="func",status="confirmed",scope=TU,aliases=[],va="00421128",
                      provenance="test",evidence="probe",external="_cb@16")
        with self.assertRaises(ValueError):
            symbols.check({"cb":sample},self.img,self.funcs)
        sample["abi_evidence"]="stdcall callback PUBDEF"
        db = symbols.bindings(self.img,self.funcs,dict(tus={}),catalog={"cb":sample})
        self.assertEqual(db[TU+"::_cb@16"],LEAF)
        self.assertNotIn("_cb@16",db)
        for bad in (dict(scope="../bad"),dict(status="unproven"),dict(aliases=["cb"]),dict(size=-1)):
            with self.assertRaises(ValueError):
                symbols.check({"cb":dict(sample,**bad)},self.img,self.funcs)
        with self.assertRaises(ValueError):
            symbols.check({"cb":sample,"other":dict(sample)},self.img,self.funcs)
        with self.assertRaises(ValueError):
            symbols.check({"fread":dict(rows["fread"],va="00421128")},self.img,self.funcs)
        with self.assertRaises(ValueError):
            symbols.check({"CreateFontA":dict(rows["CreateFontA"],va="00421128")},self.img,self.funcs)

    def test_imply_constraints(self):
        state = dict(version=1,oracle=self.img.name,tus={})
        src = self.source(GETTER)
        with self.assertRaises(ValueError):
            promote.proposal(state,src,TU,"base",{"get_":GET})
        draft = {}
        accepted,results = promote.proposal(state,src,TU,"base",{"get_":GET},True,draft)
        self.assertEqual(draft["count"]["status"],"hypothesis")
        self.assertEqual(draft["count"]["va"],"004d4e60")
        self.assertEqual(draft["count"]["tu"],TU)
        self.assertEqual(results[0]["closure"],"pending-binding")
        fs,strict,normalized = gate.verify(accepted,{TU:src},draft)
        self.assertEqual(strict.pending,{GET})
        self.assertEqual(progress.metrics(fs,strict,normalized)["game"]["pending-binding"]["bytes"],12)
        draft["count"]["witness"]["site"]+=1
        with self.assertRaisesRegex(ValueError,"without accepted reference"):
            gate.verify(accepted,{TU:src},draft)
        draft["count"]["status"]="confirmed"
        self.assertFalse(gate.verify(accepted,{TU:src},draft)[1].pending)
        self.source("extern int count; int get(void){return count+1;}")
        db = {}
        with self.assertRaises(ValueError):
            promote.proposal(state,src,TU,"base",{"get_":GET},True,db)
        self.assertFalse(db)

    def test_implied_call_and_rejection(self):
        db = symbols.load()
        def infer(ext,va,kind="func"):
            return symbols.record(db,self.img,self.funcs,ext,va,kind,"hypothesis",TU,"test")
        for name,va,kind in [("tick_",0x413fa0,"func"),("fan_remove_",LEAF,"func"),
                             ("tick_",LEAF+1,"func"),("_count",LEAF+1,"data"),
                             ("effect_alloc_",0x405138,"func"),("alternate_",0x405138,"func")]:
            with self.assertRaises(ValueError):
                infer(name,va,kind)
        src = self.source("extern void fan_remove(void); void conveyor_remove(void) {fan_remove();}")
        state = dict(version=1,oracle=self.img.name,tus={})
        accepted,rows = promote.proposal(state,src,TU,"base",{"conveyor_remove_":CALL},True,db)
        self.assertEqual(rows[0]["closure"],"pending-binding")
        self.assertEqual(db["fan_remove"]["previous"]["status"],"label")
        symbols.record(db,self.img,self.funcs,"fan_remove_",0x413fa0,"func","matched",TU,"test")
        self.assertEqual(db["fan_remove"]["status"],"matched")
        with self.assertRaisesRegex(ValueError,"unbacked match"):
            symbols.bindings(self.img,self.funcs,accepted,catalog=db)
        m = self.compile(GETTER)
        row = self.compare(m,GET)
        conflict = copy.deepcopy(row["unbound"][0])
        conflict["va"]+=4
        row["unbound"].append(conflict)
        row["missing"].append("conflict")
        with self.assertRaises(ValueError):
            promote.imply([row],{},(self.img,self.funcs,{}),TU,{"get_"})

    def test_two_tu_closure(self):
        # The second real wrapper gives the first its compiler alignment.
        user = self.root/"consumer.c"
        provider = self.root/"provider.c"
        user.write_text("extern int *lookup(int key);"
                        "void consume(int key, int **dst) {*dst=lookup(key);}"
                        "void next_entry(int key, int **dst) {*dst=lookup(key)+1;}")
        provider.write_text("extern int *search(int key); extern void fail(int key);"
                            "int *lookup(int key){int *p=search(key); if(p) return p; fail(key);return 0;}")
        tu1,tu2 = "src/probe/consumer.c","src/probe/provider.c"
        db = {}
        state = dict(version=1,oracle=self.img.name,tus={})
        with patch.object(gate,"tu_path",side_effect={tu1:user,tu2:provider}.__getitem__):
            state,_ = promote.proposal(state,user,tu1,"base",{"consume_":0x404618},True,db)
            self.assertEqual(db["lookup"]["status"],"hypothesis")
            self.assertEqual(gate.verify(state,catalog=db)[1].pending,{0x404618})
            state,_ = promote.proposal(state,provider,tu2,"base",{"lookup_":0x4045f4},True,db)
            self.assertEqual(db["lookup"]["status"],"matched")
            fs,claims,norm = gate.verify(state,catalog=db)
            self.assertEqual(claims.pending,{0x4045f4})
            self.assertEqual(progress.metrics(fs,claims,norm)["game"]["closed"]["bytes"],16)
            db["search"]["va"]="004045a9"
            with self.assertRaises(ValueError):
                gate.verify(state,catalog=db)

    def test_held(self):
        src = self.source(IDLE+" void next(void){}")
        state = dict(version=1,oracle=self.img.name,tus={})
        va = 0x40830c
        proposed,rows = promote.proposal(state,src,TU,"base",{"idle_":va},False,{})
        self.assertIn("held-boundary",proposed["tus"][TU]["functions"]["idle_"])
        self.assertEqual(rows[0]["closure"],"closed")
        m = self.compile(src.read_text())
        fs = dict(self.funcs)
        fs[va] = dict(fs[va])
        del fs[va]["held_evidence"]
        result = next(compare.Comparison(m,self.img,fs,{},{"idle_":va}).reports())
        self.assertEqual(result["status"],"DIFF")
        self.assertNotIn("held_evidence",fs[0x40b438])
        self.assertIn("HIGHLOW",fs[0x424f68]["held_evidence"])
        self.assertEqual(self.compare(self.compile(IDLE),va)["status"],"DIFF")

    def test_lane_receipts_and_manifest(self):
        import os
        from common import scratch
        lane = self.root/"lane"
        manifest = self.root/"places.json"
        dump_json(manifest,{TU:["idle_=00421128"]})
        at = compare.placements([],manifest,TU)
        self.assertEqual(at,{"idle_":LEAF})
        with self.assertRaises(ValueError):
            compare.placements(["idle_=00421129"],manifest,TU)
        with self.assertRaises(ValueError):
            compare.placements([],manifest,"src/other/x.c")
        manifest.write_text('{"idle_":"00421128","idle_":"00421129"}')
        with self.assertRaises(ValueError):
            compare.placements([],manifest)
        with self.assertRaises(ValueError):
            scratch(ROOT/"assets")
        with patch.dict(os.environ,MDK_SCRATCH=str(lane)):
            self.assertEqual(scratch(),lane)
            self.assertEqual(scratch(self.root),self.root)
            (self.root/"local.h").write_text("#define DEF "+IDLE)
            src = self.source('#include "local.h"\nDEF\n')
            rows,stamp = gate.rebuild(src,TU,"base",(self.img,self.funcs,{}),at,segments=True)
            self.assertEqual(rows[0]["status"],"STRICT")
            self.assertEqual(stamp["segments"][0]["hex"],self.img.read_va(LEAF,7).hex())
            self.assertTrue((lane/"cc").is_dir())
            (self.root/"local.h").write_text("#define DEF invalid invalid")
            with self.assertRaises(ValueError):
                gate.rebuild(src,TU,"base",(self.img,self.funcs,{}),at)

    def test_notes_and_diagnostics(self):
        import notes, parked
        path = self.root/"attempts.jsonl"
        trial = dict(va="00421128",date="2026-01-01",lane="test",hyp="layout",result="unchanged",verdict="invariant")
        self.assertEqual(notes.append(path,[trial]),1)
        old = path.read_bytes()
        self.assertEqual(notes.append(path,[trial,dict(trial,result="changed")]),1)
        with self.assertRaises(ValueError):
            notes.append(path,[dict(trial,verdict="bad")])
        self.assertTrue(path.read_bytes().startswith(old))
        row = dict(status="DIFF",va=LEAF,want=bytes.fromhex("8b45fc"),got=bytes.fromhex("8b45f8"),problems=[])
        self.assertEqual(parked.diagnose(row)[0],"STACK-SLOTS")
        self.assertEqual(parked.diagnose(dict(row,got=bytes.fromhex("8b4dfc")))[0],"HOMES")
        self.assertEqual(parked.diagnose(dict(row,got=bytes.fromhex("8945fc")))[0],"SAME-SIZE")
        self.assertEqual(parked.diagnose(dict(row,got=b""))[0],"SHAPE")
        self.assertEqual(parked.classify(dict(row,va=None)),"UNPLACED")
        self.assertEqual(parked.classify(dict(row,held=True)),"HELD")
        r = self.compare(self.compile(GETTER),GET)
        before = copy.deepcopy(r)
        self.assertEqual(parked.masked(r),r["want"])
        self.assertEqual(compare.receipt([r])[0]["residue"],"RELOC")
        self.assertEqual(r,before)

    @unittest.skipUnless((ROOT/"candidates/popt/optmenu.c").exists(),"optional pilot")
    def test_interior_switch(self):
        path = ROOT/"candidates/popt/optmenu.c"
        mod = self.compile(path.read_text(encoding="latin-1").encode("ascii","replace").decode())
        at = {"option_row_":0x429838,"options_menu_":0x4298f8}
        def results():
            return list(compare.Comparison(mod,self.img,self.funcs,{},at).reports())
        before,reader = results()[-2:]
        self.assertEqual(before["size"],80)
        self.assertEqual(reader["leading_table"],112)
        self.assertEqual(reader["status"],"RELOC_NORMALIZED")
        self.assertIn("options_menu_",before["provisional_placements"])
        partial = list(compare.Comparison(mod,self.img,self.funcs,{},{"option_row_":0x429838}).reports())
        self.assertIsNone(partial[-1]["va"])
        self.assertFalse(partial[-2]["provisional_placements"])
        self.assertEqual(partial[-2]["size"],80)
        self.assertIn("inventory-table",[d["source"] for d in partial[-2]["dependencies"]])
        field = next(f for f in mod.fixups if f.seg==1 and f.off==344)
        mod.segments[1].data[field.off]^=1
        self.assertEqual(results()[-1]["status"],"DIFF")
        self.assertEqual(results()[-1]["table_errors"][0]["site"],0x429888)
        mod.segments[1].data[field.off]^=1
        mod.fixups.remove(field)
        self.assertEqual(results()[-1]["status"],"DIFF")

    @unittest.skipUnless((ROOT/"candidates/palloc/chunks.c").exists(),"optional pilot")
    def test_text_aggregate(self):
        src = ROOT/"candidates/palloc/chunks.c"
        mod = self.compile(src.read_text(encoding="latin-1").encode("ascii","replace").decode())
        at = {"CHUNK_FindBitmap_":0x404b30}
        def first():
            return next(compare.Comparison(mod,self.img,self.funcs,{"find_material_":0x422ff4},at).reports())
        self.assertEqual(first()["status"],"STRICT")
        self.assertEqual(first()["owned_data"],[0x404b00,0x404b30])
        mod.segments[1].data[0]^=1
        self.assertEqual(first()["status"],"DIFF")
        mod.segments[1].data[0]^=1
        mod.segments[1].covered[0]=0
        self.assertEqual(first()["status"],"DIFF")

    def test_publication_guard(self):
        import subprocess,sys
        src = self.source(IDLE)
        run = subprocess.run([sys.executable,"-B","tools/promote.py",str(src),"--tu",TU,"--publish"],
                             cwd=ROOT,capture_output=True,text=True)
        self.assertNotEqual(run.returncode,0)
        self.assertIn("publish from the reviewed source",run.stderr)
        path = self.root/"testdb.json"
        symbols.save({},path)
        with patch.object(symbols,"DATABASE",path),patch.object(symbols,"LEDGER",self.root/"state.json"):
            with patch.object(promote,"dump_json",side_effect=OSError),self.assertRaises(OSError):
                promote.publish({},{"test":{}})
            self.assertEqual(symbols.load(),{})
            promote.publish(dict(version=1,oracle=self.img.name,tus={}),{})
            self.assertEqual(symbols.ledger()["tus"],{})

    def test_inferred_bss_and_obligations(self):
        src = self.source("int count; int get(void){return count;}")
        db = {}
        accepted,rows = promote.proposal(dict(version=1,oracle=self.img.name,tus={}),src,TU,
                                          "base",{"get_":GET},catalog=db)
        record = accepted["tus"][TU]["data"]["_BSS"]
        self.assertEqual(record,dict(va="004d4e60",size=4,section=".bss",sites=["00409678"]))
        self.assertEqual(rows[0]["closure"],"pending-binding")
        self.assertEqual(gate.verify(accepted,{TU:src},db)[1].pending,{GET})
        for key,bad in (("va","004d4e64"),("size",8),("sites",[])):
            changed = copy.deepcopy(accepted)
            changed["tus"][TU]["data"]["_BSS"][key] = bad
            with self.assertRaisesRegex(ValueError,"obligations changed"):
                gate.verify(changed,{TU:src},db)
        m = self.compile("int count; int get(void){return count;} int get2(void){return count;}")
        def check(at):
            return list(compare.Comparison(m,self.img,self.funcs,{},at,TU).reports())[0]
        self.assertNotEqual(check({"get_":GET})["status"],"STRICT")
        mismatch = check({"get_":GET,"get2_":0x42178c})
        self.assertNotEqual(mismatch["status"],"STRICT")
        self.assertIn("conflicting",mismatch["data_errors"]["_BSS"])

    def test_data_overlap_and_sections(self):
        import object_data
        m = self.compile("int count; int get(void){return count;}")
        bss = next(s for s in m.segments if s and s.name=="_BSS")
        self.assertTrue(object_data.inside(self.img,bss,0x4d4e60))
        self.assertFalse(object_data.inside(self.img,bss,0x491184))
        bss.name,bss.cls = "CONST2","DATA"
        self.assertTrue(object_data.inside(self.img,bss,0x491184))
        self.assertFalse(object_data.inside(self.img,bss,0x4d4e60))
        sec = self.img.section("DGROUP")
        self.assertFalse(object_data.inside(self.img,bss,self.img.image_base+sec.rva+sec.rawsize-1))
        spans = []
        object_data.reserve(spans,TU,{"CONST":dict(va="00491184",size=12)})
        object_data.reserve(spans,"other",{"_DATA":dict(va="00491190",size=4)})
        with self.assertRaisesRegex(ValueError,"overlap"):
            object_data.reserve(spans,"other",{"CONST2":dict(va="0049118f",size=2)})

    def test_initialized_contribution_chain(self):
        # Live C as a test vector only. All placements and identities are isolated.
        tu = "src/main/mem.c"
        mod,_ = gate.compile_checked(ROOT/tu,tu,"base")
        starts = [0x424540,0x424550,0x424558,0x4246a4,0x424748,0x424780,0x4247b8,
                  0x424844,0x4248e4,0x424a54,0x424af0,0x424c68,0x424de0,0x424e7c,
                  0x424e90,0x424efc,0x424f68,0x424f78]
        at = dict(zip([n for n,i,o,l in mod.publics if i==1],starts,strict=True))
        def placed():
            return compare.Comparison(mod,self.img,self.funcs,{},at,tu)
        c = placed()
        self.assertTrue(c.data_proven(4))
        self.assertEqual(c.data_bases[4],0x491184)
        self.assertEqual(c.data_bases[2],0x494b8c)
        self.assertIn("0049118c",c.obligations[2]["sites"])
        self.assertIn("sha256",c.obligations[4])
        # Mutation anywhere in the target pool breaks the pointer owner too.
        mod.segments[2].data[-1]^=1
        self.assertFalse(placed().data_proven(4))
        mod.segments[2].data[-1]^=1
        mod.segments[4].data[8]^=1
        self.assertFalse(placed().data_proven(4))
        mod.segments[4].data[8]^=1
        mod.fixups.remove(next(f for f in mod.fixups if f.seg==4))
        self.assertFalse(placed().data_proven(4))

    def test_reviewed_same_object_peer(self):
        consumer = ("int *lookup(int key); void consume(int key, int **dst) {*dst=lookup(key);}")
        src = self.source(consumer+"int *lookup(int key){return 0;}")
        state = dict(version=1,oracle=self.img.name,tus={})
        db = {}
        request = {"consume_":0x404618}
        for reviewed in ({},{"lookup_":0x4045f5},{"lookup_":0x4045a8}):
            with self.assertRaises(ValueError):
                promote.proposal(state,src,TU,"base",request,True,db,reviewed=reviewed)
        approved = {"lookup_":0x4045f4}
        first,rows = promote.proposal(state,src,TU,"base",request,True,db,reviewed=approved)
        self.assertEqual(first["tus"][TU]["peers"],{"lookup_":"004045f4"})
        self.assertEqual(db["lookup"]["status"],"hypothesis")
        self.assertEqual(rows[0]["closure"],"pending-binding")
        self.assertEqual(rows[1]["status"],"DIFF")
        bad = copy.deepcopy(first)
        bad["tus"][TU]["peers"].clear()
        with self.assertRaisesRegex(ValueError,"without accepted reference"):
            gate.verify(bad,{TU:src},db)
        self.source(consumer+"extern int *search(int key); extern void fail(int key);"
                    "int *lookup(int key){int *p=search(key); if(p) return p; fail(key);return 0;}")
        second,updated = promote.proposal(first,src,TU,"base",approved,True,db)
        self.assertEqual(updated[0]["closure"],"closed")
        self.assertFalse(second["tus"][TU]["peers"])
        self.assertEqual(db["lookup"]["status"],"matched")
        self.assertEqual(gate.verify(second,{TU:src},db)[1].pending,{0x4045f4})

    def test_helper_amendment(self):
        change = dict(name="round",rename="__CHP",expect="label",va="004797c0",kind="func",
                      status="lib",external="__CHP",abi_evidence="literal PUBDEF",
                      evidence="fchop",provenance="test")
        prior = {"round":dict(va="004797c0",kind="func",status="label",aliases=[],
                              evidence="prior label",provenance="test")}
        state = dict(tus={})
        rows = symbols.amend(prior,[change],self.img,self.funcs,state)
        self.assertEqual(rows["__CHP"]["previous"],prior["round"])
        self.assertEqual(rows["__CHP"]["aliases"],["round"])
        db = symbols.bindings(self.img,self.funcs,state,catalog=rows)
        self.assertEqual(db["__CHP"],0x4797c0)
        self.assertNotIn("round_",db)
        for bad in (dict(va="004797c1"),dict(external="__CHK"),dict(abi_evidence=""),
                    dict(status="matched"),dict(abi_aliases=["__U8D"])):
            with self.assertRaises(ValueError):
                symbols.amend(prior,[dict(change,**bad)],self.img,self.funcs,state)
        self.assertEqual(set(prior),{"round"})

    def test_ledger_roundtrip_and_peer_protection(self):
        state = dict(version=1,oracle=self.img.name,tus={})
        src = self.source(IDLE)
        db = {}
        proposal, _ = promote.proposal(state,src,TU,"base",{"idle_":LEAF},catalog=db)
        path = self.root/"recovery.json"
        dump_json(path,proposal)
        with patch.object(symbols,"LEDGER",path):
            funcs, strict, norm = gate.verify(symbols.ledger(),{TU:src},db)
        with self.assertRaisesRegex(ValueError,"lacks matched"):
            symbols.bindings(self.img,self.funcs,proposal,catalog={})
        self.assertEqual(strict,{LEAF})
        self.assertEqual(progress.metrics(funcs,strict,norm)["game"]["STRICT"],dict(functions=1,bytes=7))
        for key, value in (("size",6),("va","00421129")):
            changed = copy.deepcopy(proposal)
            changed["tus"][TU]["functions"]["idle_"][key] = value
            with self.assertRaises(ValueError):
                gate.verify(changed,{TU:src},db)
        self.source("int idle(void) {return 1;}")
        with self.assertRaises(ValueError):
            promote.proposal(proposal,src,TU,"base",{},catalog=db)
        self.assertFalse(state["tus"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
