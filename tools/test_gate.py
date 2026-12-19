"""Positive and adversarial controls against the locked primary, with no publication."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import asm
import cc
import coff
import compare
import funcmap
import gate
import idata
import libscan
import objcert
import object_data
import omf
import pe
import progress
import probecheck
import review_inventory
import tumap
import xref
import promote
import symbols
import verify
from common import CONFIG, INFRA, ROOT, TOOLS_DIR, dump_json, load_json, scratch

LEAF = 0x421128
PADDED = 0x4040e0
GET = 0x409674
CALL = 0x414210
TU = "src/probe/idle.c"
IDLE = "void idle(void) {}"
GETTER = "extern int count; int get(void) { return count; }"
VGA = """.386
_TEXT segment para public use32 'CODE'
assume cs:_TEXT
public vga_
vga_:
    mov edx, 03d4h
    mov al, 9
    out dx, al
    mov edx, 03d5h
    in al, dx
    test al, 80h
    mov cl, al
    jnz short done
    mov edx, 03d4h
    mov al, 9
    out dx, al
    or cl, 80h
    mov edx, 03d5h
    mov al, cl
    out dx, al
done:
    ret
_TEXT ends
end
"""


class Proof(unittest.TestCase):
    pilots = set()

    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory(dir=scratch())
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

    def test_coff_promotion_replay(self):
        src = self.source("""
        extern void *allocate_cb, *free_cb;
        void callbacks(void *a, void *b) { allocate_cb = a; free_cb = b; }
        void finish(void), input(void), audio(void), surfaces(void);
        void close_player(void) { finish(); input(); audio(); surfaces(); }
        """)
        at = {"_callbacks":0x485b80, "_close_player":0x4875f0}
        catalog = symbols.load()
        proposed,rows = promote.proposal(symbols.ledger(),src,TU,"msvc42",at,True,catalog)
        self.assertEqual(set(gate.accepted(rows)),set(at))
        self.assertEqual(catalog["finish"]["va"],"004874e0")
        self.assertEqual(catalog["allocate_cb"]["va"],"0059a580")
        self.assertEqual(catalog["callbacks"]["external"],"_callbacks")
        proposed["tus"][TU]["coff"]["key_files"].clear()
        with self.assertRaisesRegex(ValueError,"build inputs changed"):
            gate.verify(proposed,{TU:src},catalog)

    def test_coff_wrong_target_and_malformed_relocations(self):
        import struct
        src = self.source("extern void a(void), b(void), c(void), d(void); "
                          "void close_player(void) { a(); b(); c(); d(); }")
        obj = self.root/"calls.obj"
        prof = cc.profile("msvc42")
        rc,log = cc.compile_one(src,obj,prof["flags"],prof["install"],prof["tool"])
        self.assertEqual(rc,0,log)
        data = bytearray(obj.read_bytes())
        db = dict(_a=0x4874e0,_b=0x487610,_c=0x487620,_d=0x487630)
        mod = coff.parse(data)
        self.assertEqual(self.compare(mod,0x4875f0,db)["status"],"STRICT")
        first = mod.fixups[0]
        self.assertTrue(first.self_rel)
        seg = mod.segments[first.seg]
        struct.pack_into("<i",seg.data,first.off,-1)
        self.assertEqual(self.compare(mod,0x4875f0,db)["status"],"DIFF")
        rel = struct.unpack_from("<I",data,20+40*(first.seg-1)+24)[0]
        for offset,fmt,value in [(rel+10,"<I",first.off+1),(rel+8,"<H",7)]:
            broken = data.copy()
            struct.pack_into(fmt,broken,offset,value)
            with self.assertRaisesRegex(ValueError,"relocation"):
                coff.parse(broken)
        with self.assertRaises(ValueError):
            coff.parse(data[:-1])

    def test_coff_sections_and_policy(self):
        src = self.source("static int z; int d=5; const int c=6; extern int g(int); "
                          "int *f(void){z=g(c); return &z;} int *p=&d;")
        mod,_ = gate.compile_checked(src,TU,"msvc42")
        sections = {s.name:s for s in mod.segments if s}
        self.assertEqual(set(sections),{".data",".text",".rdata",".bss"})
        self.assertFalse(any(sections[".bss"].covered))
        self.assertTrue(all(sections[".rdata"].covered))
        self.assertTrue(any(mod.segments[f.seg].name==".data" and not f.self_rel
                            for f in mod.fixups))
        (self.root/"hidden.h").write_text("void f(void) { __asm nop }")
        with self.assertRaisesRegex(ValueError,"after preprocessing"):
            gate.compile_checked(self.source('#include "hidden.h"'),TU,"msvc42")

    def test_coff_bss_addends(self):
        # Isolated layout control only. Two distinct HIGHLOWs locate this contribution.
        src = self.source("""
        static struct { void *allocate; unsigned other[6]; void *release; } cb;
        void callbacks(void *a, void *b) { cb.allocate = a; cb.release = b; }
        """)
        mod,_ = gate.compile_checked(src,TU,"msvc42")
        def proof():
            return next(gate.GateComparison(mod,self.img,self.funcs,{},{"callbacks":0x485b80},TU).reports())
        row = proof()
        self.assertEqual(row["status"],"STRICT")
        self.assertEqual(row["data"][".bss"],dict(va="0059a580",size=32,section=".bss",
                                                  sites=["00485b89","00485b8f"]))
        mod.segments[mod.fixups[1].seg].data[mod.fixups[1].off] ^= 4
        self.assertEqual(proof()["status"],"RELOC_NORMALIZED")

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

    def asm_config(self):
        cfg = load_json(CONFIG/"toolchain.json")
        cfg["asm_default"] = "probe-asm"
        cfg["profiles"]["probe-asm"] = dict(install="probe",tool="tasm32",flags=["-ml","-m5"])
        rel = "expanded/tasm32.exe"
        cfg["installs"]["probe"] = dict(dir="tasm-5.0",tools=dict(tasm32=rel),key_files={rel:asm.SHA256})
        return patch.object(cc,"load_json",return_value=cfg)

    def test_asm_policy(self):
        src = self.root/"blob.asm"
        tu = "src/probe/blob.asm"
        with self.asm_config():
            for body in ("DB 90h, 90h, 0c3h","vga_: db 90h,0c3h","dw 9090h",
                         "incbin 'copy.bin'", "include x.inc", "x equ <db>", "foo macro"):
                src.write_text(".386\n.model flat\n.code\npublic vga_\n"+body+"\nend\n")
                self.assertTrue(gate.policy(src),body)
                with self.assertRaises(ValueError), patch.object(asm,"run",side_effect=AssertionError):
                    gate.compile_checked(src,tu,None)
            src.write_text(".386\n.model flat\n.data\ndb 1,2,3\n.code\npublic f_\nf_: ret\ntbl db 1,2\nend\n")
            self.assertFalse(gate.policy(src))
            mod,_ = gate.compile_checked(src,tu,None)
            self.assertEqual(mod.asm_tables,[(1,3)])
            self.assertEqual(bytes(mod.segments[2].data),bytes([1,2,3]))

    def test_masm611d(self):
        tu = "src/asm/mve_decode.asm"
        self.assertEqual(cc.default_profile("src/asm/mve_vga.asm"), "tasm32-50")
        src = self.root / "probe.asm"
        source = (".386\n.model flat\n.code\npublic Probe_\nProbe_:\nret\nalign 4\n"
                  "cmp al, ah\nret\n.data\ntbl dd offset FLAT:Probe_\nend\n")
        src.write_text(source)
        mod, stamp = gate.compile_checked(src, tu, "masm611d")
        self.assertEqual(stamp["assembler"]["sha256"], asm.ML_SHA256)
        self.assertEqual(mod.publics, [("Probe_", 1, 0, False)])
        self.assertEqual(bytes(mod.segments[1].data).hex(), "c32e8bc038e0c3")
        self.assertEqual(len(mod.fixups), 1)
        prof = cc.profile("masm611d")
        with patch.object(asm, "run", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                asm.checked(source.encode(), self.root, dict(prof, flags=["/c"]))
            for body in ("align 8", "align 4,90h", "tbl2 db 90h", "dd offset FLAT:Probe_"):
                with self.assertRaises(ValueError):
                    asm.checked(source.replace("align 4", body).encode(), self.root, prof)
            ent, base = cc.install("masm611d")
            for key in ent["key_files"]:
                bad = copy.deepcopy(ent)
                bad["key_files"][key] = "0"*64
                with patch.object(cc, "install", return_value=(bad, base)), self.assertRaises(ValueError):
                    asm.checked(source.encode(), self.root, prof)

    def test_masm600b(self):
        tu = "src/asm/mve_decode.asm"
        self.assertEqual(cc.default_profile(tu), "masm600b")
        src = self.root / "probe.asm"
        source = (b".386\r\n.model flat\r\n.code\r\npublic Probe_\r\nProbe_:\r\nret\r\nalign 4\r\n"
                  b"cmp al, ah\r\nret\r\n.data\r\ntbl dd offset FLAT:Probe_\r\nend\r\n")
        src.write_bytes(source)
        with patch.object(asm, "run", side_effect=AssertionError):
            mod, stamp = gate.compile_checked(src, tu, None)
        self.assertEqual(mod.publics, [("Probe_", 1, 0, False)])
        self.assertEqual(bytes(mod.segments[1].data).hex(), "c32e8bc03ac4c3")
        self.assertEqual(len(mod.fixups), 1)
        self.assertEqual(mod.asm_tables, [])
        ent, base = cc.install("masm600b")
        lock = stamp["assembler"]
        self.assertEqual(lock["sha256"], ent["key_files"]["BIN/ML.EXE"])
        self.assertEqual(lock["error_sha256"], ent["key_files"]["BIN/ML.ERR"])
        self.assertEqual(lock["dosbox_sha256"], asm.dos_ml.INPUTS[asm.dos_ml.DOSBOX])
        self.assertEqual(lock["invocation"], "ml /c /Cp unit.asm")
        prof = cc.profile("masm600b")
        with patch.object(asm.dos_ml, "dos", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                asm.checked(source, self.root, dict(prof, flags=["/c"]))
            for body in (b"align 8", b"align 4,90h", b"tbl2 db 90h", b"dd offset FLAT:Probe_"):
                with self.assertRaises(ValueError):
                    asm.checked(source.replace(b"align 4", body), self.root, prof)
            for key in ("BIN/ML.EXE", "BIN/ML.ERR"):
                bad = copy.deepcopy(ent)
                bad["key_files"][key] = "0"*64
                with patch.object(cc, "install", return_value=(bad, base)), self.assertRaisesRegex(
                        ValueError, "unlocked DOS ML"):
                    asm.checked(source, self.root, prof)
            with patch.object(asm, "sha256_file", return_value="0"*64), self.assertRaisesRegex(
                    ValueError, "DOSBox-X hash mismatch"):
                asm.checked(source, self.root, prof)

    def test_asm_proof(self):
        tu, va = "src/probe/vga.asm", 0x485e40
        self.assertEqual(gate.tu_path(tu), ROOT/tu)
        src = self.root/"vga.asm"
        src.write_text(VGA)
        at = {"vga_":va}
        funcs = dict(self.funcs)
        funcs[va] = dict(funcs[va],kind="asm-candidate",eligible=False)
        state = dict(version=1,oracle=self.img.name,tus={})
        with self.asm_config(), patch.object(funcmap,"inventory",return_value=funcs):
            self.assertEqual(cc.default_profile(tu),"probe-asm")
            for target,profile in ((TU,"probe-asm"),(tu,"base")):
                with self.assertRaises(ValueError):
                    gate.compile_checked(src,target,profile)
            with patch.object(cc,"sha256_file",return_value="wrong"), self.assertRaisesRegex(ValueError,"hash"):
                gate.compile_checked(src,tu,None)
            def propose():
                return promote.proposal(state,src,tu,None,at,catalog=db)
            db = {}
            with self.assertRaisesRegex(ValueError,"boundary needs review"):
                propose()
            funcs[va].update(kind="function",eligible=True)
            with self.assertRaisesRegex(ValueError,"reviewed assembly"):
                propose()
            funcs[va]["kind"] = "asm"
            for change,why in (("nop\n    ret","extent"), ("decoy db 0c3h","overlaps instructions"),
                               ("inc eax","byte mismatch")):
                src.write_text(VGA.replace("    ret","    "+change))
                with self.assertRaisesRegex(ValueError,why):
                    propose()
            src.write_text(VGA)
            proposed,rows = propose()
            self.assertEqual(rows[0]["status"],"STRICT")
            entry = proposed["tus"][tu]
            self.assertEqual(entry["assembler"]["sha256"],asm.SHA256)
            self.assertEqual(entry["options"]["flags"],["-ml","-m5"])
            self.assertEqual(entry["functions"]["vga_"]["size"],40)
            entry["assembler"]["sha256"] = "stale"
            with self.assertRaisesRegex(ValueError,"inputs changed"):
                gate.verify(proposed,{tu:src},db)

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
        self.assertEqual(idx.funcs[0x487c2c]["end"],"00487c5d")
        self.assertIn("emu387/386inite",idx.funcs[0x4793d8]["members"])
        self.assertEqual(idx.funcs[0x48d902]["end"],"0048da19")
        self.assertGreater(funcmap.validate(idx.img,idx.data)["runtime-library"],45000)
        result = review_inventory.dispatch(idx)
        self.assertEqual(result["remaining"],["00452136","00453d57"])
        self.assertEqual(result["exits"],[])
        self.assertEqual(len(result["tables"]),6)
        self.assertEqual(result["external_pointers"],[])
        self.assertFalse(any(x["at_start"] for x in result["raw_interior_calls"]))

    def test_asm_reviews(self):
        reviews = load_json(CONFIG/"asm_reviewed.json")
        data = load_json(funcmap.SNAPSHOT)
        installed = {f["va"]:f["end"] for f in data["functions"] if f["kind"]=="asm" and f["eligible"]}
        self.assertEqual(installed,{va:r["end"] for va,r in reviews.items()})
        self.assertEqual(installed["00487c2c"],"00487c5d")
        for start, key in (("00488609", "range_conflicts"), ("00488754", "padding")):
            row = dict(self.funcs[int(start,16)], kind="asm-candidate", eligible=False)
            parts = [dict(s, kind="asm-candidate" if s["kind"]=="asm" else s["kind"])
                     for s in data["spans"] if s.get("owner")==start]
            with self.assertRaisesRegex(ValueError, "stale assembly review"):
                funcmap.apply_asm_reviews([row],parts,{start:dict(reviews[start], **{key:[]})})
            funcmap.apply_asm_reviews([row],parts,{start:reviews[start]})
            self.assertTrue(all(s["kind"] in ("asm","padding") for s in parts))
        va = "00401010"
        f = dict(self.funcs[int(va,16)],kind="asm-candidate",eligible=False)
        s = dict(va=va,owner=va,end=f["end"],kind=f["kind"])
        for bad in (dict(s,end="00401315"),dict(s,owner="00401011"),dict(s,kind="function")):
            with self.assertRaisesRegex(ValueError,"stale assembly review"):
                funcmap.apply_asm_reviews([f],[bad],{va:reviews[va]})
        funcmap.apply_asm_reviews([f],[s],{va:reviews[va]})
        self.assertEqual((f["kind"],s["kind"],f["eligible"]),("asm","asm",True))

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
        # The first record holds the random scratch path. Its checksum can be 0, which OMF defines as not computed, so use one that is
        # wrong and never 0.
        last = 2 + int.from_bytes(data[1:3],"little")
        with self.assertRaises(ValueError):
            omf.parse_module(data[:last] + bytes([data[last]%255+1]) + data[last+1:])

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

    def test_object_unresolved_target(self):
        mod = self.compile(GETTER)
        i = mod.fixups[0].seg
        db = symbols.Bindings()
        with self.assertRaisesRegex(objcert.Unresolved,"unresolved relocation target"):
            objcert.relocate(mod,{i:GET},db,self.img,TU)
        db["_count"] = 0x4d4e60
        db.status["_count"] = "hypothesis"
        with self.assertRaisesRegex(objcert.Unresolved,"unresolved relocation target"):
            objcert.relocate(mod,{i:GET},db,self.img,TU)
        db.status["_count"] = "confirmed"
        data,sites = objcert.relocate(mod,{i:GET},db,self.img,TU)
        objcert.extent(self.img,GET,GET+len(data[i]),data[i],sites[i])
        db["_count"] += 4
        data,sites = objcert.relocate(mod,{i:GET},db,self.img,TU)
        with self.assertRaisesRegex(objcert.Unresolved,"byte mismatch"):
            objcert.extent(self.img,GET,GET+len(data[i]),data[i],sites[i])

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

    def test_d45_inline_routines(self):
        """Only the pinned header's exact statements pass, and only after preprocessing."""
        pins = gate.load_json(gate.INLINE)["headers"]
        headers = [gate.ROOT/p["header"] for p in pins]
        header = headers[0]
        text = header.read_text(encoding="latin-1")
        allowed = gate.inline_routines()
        self.assertEqual(list(allowed),[r for p in pins for r in p["routines"]])
        self.assertEqual(len(allowed),18)
        self.assertEqual([p["decision"] for p in pins],["D45","D49","D50"])
        for path in headers:
            self.assertFalse(gate.policy(path))
            self.assertTrue(gate.violations(path.read_text(encoding="latin-1")))
        # each header is held to its own routines
        self.assertTrue(gate.violations(text,gate.inline_routines(headers[1]).values()))
        # a source file may not define one, not even with the reviewed text
        self.assertTrue(gate.violations(text))
        self.assertTrue(gate.policy(self.source(text)))
        src = self.source('#include "inasm.h"\nint f(float a) { return inasm_fistp(a); }')
        self.assertFalse(gate.policy(src))
        gate.rebuild(src,TU,"base",(self.img,self.funcs,{}),{})
        # changed instructions, registers, names, extra routines and every other construct stay forbidden
        for old,new in [('"faddp st(1),st"','"faddp st(2),st"'),("parm [eax] [edx]","parm [edx] [eax]"),
                        ("aux inasm_MAT_dot","aux inasm_MAT_dot2"),('"fxch st(1)"','0xd9 0xc9')]:
            self.assertIn(old,text)
            self.assertTrue(gate.violations(text.replace(old,new,1),allowed.values()),new)
        pc = headers[1].read_text(encoding="latin-1")
        for old,new in [('"next: xor ebx,ebx"','"next: xor edx,edx"'),('"dec   dword ptr 4[esp]"','"db 0FFh"'),
                        ("parm [] value [eax];","parm [] value [eax] modify [edx];"),
                        ('"mov   fp_control,eax"','"mov   fp_control,ax"'),("parm [eax];","parm [edx];"),
                        ("aux inasm_fldcw","aux inasm_fldcw2")]:
            self.assertIn(old,pc)
            self.assertTrue(gate.violations(pc.replace(old,new,1),allowed.values()),new)
        cpu = headers[2].read_text(encoding="latin-1")
        for old,new in [('"rdtsc"','"rdtsc" "nop"'),("value [eax] modify [edx]","value [eax]"),
                        ('"cpuid"','"db 0Fh,0A2h"'),("aux inasm_cyrix_read","aux inasm_cyrix_read2"),
                        ('"out   22h,al"','"out   23h,al"')]:
            self.assertIn(old,cpu)
            self.assertTrue(gate.violations(cpu.replace(old,new,1),allowed.values()),new)
        self.assertTrue(gate.violations(cpu,gate.inline_routines(headers[0]).values()))
        for more in ['#pragma aux g = "nop" parm [eax];',"__asm { nop }","#pragma aux g = 0x90 parm [eax];"]:
            self.assertTrue(gate.violations(text+"\n"+more,allowed.values()),more)
        # hidden in another header: caught after preprocessing
        (src.parent/"hidden.h").write_text('void g(int);\n#pragma aux g = "nop" parm [eax] modify exact [];\n')
        src = self.source('#include "hidden.h"\nvoid f(void) { g(1); }')
        with self.assertRaisesRegex(ValueError,"after preprocessing"):
            gate.rebuild(src,TU,"base",(self.img,self.funcs,{}),{})
        with patch.object(gate,"sha256_file",return_value="0"*64):
            with self.assertRaisesRegex(ValueError,"D45 pin"):
                gate.inline_routines()
        # no other file in the tree defines an inline routine
        for path in gate.SRC.rglob("*.[ch]"):
            if path not in headers:
                self.assertNotIn("pragma aux body",gate.violations(path.read_text(encoding="latin-1")),path)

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
            # D42: WC11 compiler work stays in INFRA/cc, independent of the output scratch.
            self.assertFalse((lane/"cc").is_dir())
            self.assertTrue((INFRA/"cc").is_dir())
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

    def vector(self, tu, first, last):
        mod,_ = gate.compile_checked(ROOT/tu,tu,cc.default_profile(tu))
        starts = sorted(v for v in self.funcs if first<=v<=last)
        names = [n for n,i,o,l in mod.publics if i==1]
        return mod,dict(zip(names,starts,strict=True))

    def test_diff_peer(self):
        mod,at = self.vector("src/main/muse5.c",0x4779b0,0x478be8)
        def trial(claims=None):
            return compare.Comparison(mod,self.img,self.funcs,{},at,claims=claims)
        # Every function of muse5.c matches now. Give this copy a peer that differs: change one opcode byte of muse_draw_arena_ and
        # the addend of its first literal reference. The pool proof has to leave out its seven literal references.
        c = trial()
        self.assertNotIn("excluded",c.obligations[2])
        lo,hi = next((lo,hi) for name,_,lo,hi in c.extents if name=="muse_draw_arena_")
        literal = min(f.off for f in c.fx[1] if f.target==(4,2) and lo<=f.off<hi)
        mod.segments[1].data[literal] ^= 1
        self.assertFalse(trial().data_proven(2))
        mod.segments[1].data[lo] ^= 1
        c = trial()
        self.assertTrue(c.data_proven(2))
        self.assertEqual(len(c.obligations[2]["excluded"]),7)
        self.assertFalse(trial(set()).data_proven(2))
        db = symbols.Bindings()
        db["_pool"] = c.data_bases[2]
        db.status["_pool"] = "confirmed"
        mod.publics.append(("_pool",2,0,False))
        self.assertTrue(compare.Comparison(mod,self.img,self.funcs,db,at,TU,claims=set()).data_proven(2))
        db[TU+"::_pool"] = c.data_bases[2]
        db.status[TU+"::_pool"] = "hypothesis"
        self.assertFalse(compare.Comparison(mod,self.img,self.funcs,db,at,TU,claims=set()).data_proven(2))
        mod.publics.pop()
        # The doubled section is a fault of the data proof only. With the D14 record installed (D58) the patch review
        # would read the same mock as code and refuse it first, so it is held out of this one comparison.
        with patch.object(self.img,"section_bytes",return_value=self.img.section_bytes("DGROUP")*2), \
                patch.object(compare.oracle_patches,"reviewed",return_value={}):
            self.assertFalse(trial().data_proven(2))
        self.assertTrue(all(r["status"]=="DIFF" for r in c.reports() if r.get("excluded_sites")))
        mod.segments[2].data[-1] ^= 1
        self.assertFalse(trial().data_proven(2))
        mod.segments[2].data[-1] ^= 1
        # A conflicting fixup alone cannot make its owner independently DIFF.
        f = next(f for f in c.fx[1] if f.target==(4,2) and
                 any(lo<=f.off<hi and name not in c.excluded for name,_,lo,hi in c.extents))
        mod.segments[1].data[f.off] ^= 1
        self.assertFalse(trial().data_proven(2))

    def test_literal_pointer_checks(self):
        # A conflicting pointer owner cannot place the literal pool. All
        # its pointers still have to agree at its observed array origin.
        mod,at = self.vector("src/main/stats.c",0x431b00,0x43390c)
        def trial():
            return compare.Comparison(mod,self.img,self.funcs,{},at)
        c = trial()
        f = next(f for f in c.fx[1] if (t:=object_data.target(c,f)) and t[0]==4
                 and t[1]>0 and f.off>0x500)
        mod.segments[1].data[f.off] ^= 1
        c = trial()
        self.assertFalse(c.data_proven(4))
        self.assertTrue(c.data_proven(2))
        self.assertIn("pointer_checks",c.obligations[2])
        mod.segments[4].data[0] ^= 1
        self.assertFalse(trial().data_proven(2))

    def test_self_pointer(self):
        mod,at = self.vector("src/main/keys.c",0x421900,0x421d90)
        def trial():
            return compare.Comparison(mod,self.img,self.funcs,{},at)
        c = trial()
        self.assertTrue(c.data_proven(4))
        self.assertEqual(c.obligations[4]["self"],{"00491174":324})
        self.assertEqual(sum(len(x["sites"]) for x in c.obligations.values()),114)
        for pos in (356,355):
            mod.segments[4].data[pos] ^= 1
            self.assertFalse(trial().data_proven(4))
            mod.segments[4].data[pos] ^= 1
        f = next(f for f in c.fx[4] if f.off==356)
        mod.fixups.remove(f)
        self.assertFalse(trial().data_proven(4))
        mod.fixups.extend([f,f])
        self.assertFalse(trial().data_proven(4))
        mod.fixups.pop()
        mod.fixups = [x for x in mod.fixups if x.seg!=1]
        self.assertFalse(trial().data_proven(4))

    def test_indexed_stores(self):
        for tu,a,b,site,stride in [("src/share/gifwrite.c",0x420040,0x420730,0x42013e,1),
                                   ("src/main/stats.c",0x431b00,0x43390c,0x431dbb,4)]:
            mod,at = self.vector(tu,a,b)
            def trial():
                return compare.Comparison(mod,self.img,self.funcs,{},at)
            c = trial()
            (seg,off), = c.indexed
            self.assertEqual(c.indexed[seg,off],(5,-stride))
            self.assertTrue(c.data_proven(5))
            self.assertTrue(any(p==site and t==self.img.u32_va(site)
                                for r in c.reports() for p,_,t in r["resolved"]))
            mod.segments[seg].data[off] ^= 2
            self.assertFalse(trial().data_proven(5))
            mod.segments[seg].data[off] ^= 2
            field = next(x for x in mod.fixups if x.seg==seg and x.off==off)
            field.off += 1
            self.assertFalse(trial().data_proven(5))

    def test_scaled_switch(self):
        mod,at = self.vector("src/main/stats.c",0x431b00,0x43390c)
        def reader():
            return compare.Comparison(mod,self.img,self.funcs,{},at)
        c = reader()
        name,si,lo,hi = next(x for x in c.extents if x[0]=="draw_stats_item_")
        self.assertEqual(c.prefixes[si,lo][1],lo-20)
        self.assertNotIn(name,c.table_errors)
        self.assertEqual(next(b-a for n,_,a,b in c.extents if n=="stats_draw_bar_"),140)
        # A wrong guard leaves the topology intact but invalidates the reader.
        key = lo+0x432ed6-0x432de0
        mod.segments[si].data[key] ^= 1
        wrong = next(r for r in reader().reports() if r["name"]==name)
        self.assertEqual(wrong["status"],"DIFF")
        mod.segments[si].data[key] ^= 1
        dispatch = lo+0x432ede-0x432de0
        mod.segments[si].data[dispatch] ^= 4
        self.assertNotIn((si,lo),reader().prefixes)
        mod.segments[si].data[dispatch] ^= 4
        f = next(f for f in c.fx[si] if f.off==lo-20)
        mod.segments[si].data[f.off] ^= 1
        self.assertIn(name,reader().table_errors)
        mod.segments[si].data[f.off] ^= 1
        mod.fixups.remove(f)
        self.assertNotIn((si,lo),reader().prefixes)
        mod.fixups.extend([f,f])
        self.assertNotIn((si,lo),reader().prefixes)
        mod.fixups.pop()
        at[name] += 4
        self.assertNotIn((si,lo),reader().prefixes)

    def test_shared_tail(self):
        mod,at = self.vector("src/share/flic.c",0x4149b0,0x4154dc)
        def reader(claims=None):
            c = compare.Comparison(mod,self.img,self.funcs,{},at,claims=claims)
            return next(r for r in c.reports() if r["va"]==0x4153ec)
        self.assertEqual(reader()["status"],"STRICT")
        self.assertEqual(reader({"flic_delta_"})["status"],"DIFF")
        off = next(o for n,i,o,l in mod.publics if n=="flic_byte_run_")
        mod.segments[1].data[off+0x6a] ^= 1
        self.assertEqual(reader()["status"],"DIFF")
        # No automatic boundary rule covers these uncalled functions; only their D51 review does.
        for va in (0x4082f0,0x479160,0x420040,0x4217a0,0x4232b0):
            self.assertTrue(self.funcs[va].get("held_evidence","D51 ").startswith("D51 "))

    def test_d46_held_reviews(self):
        review = load_json(funcmap.HELD_REVIEWS)
        names = {va for va,f in self.funcs.items() if f.get("held_evidence","").startswith("D46")}
        self.assertEqual(names,{0x485be0,0x485d40,0x485e80,0x485eb0,0x485ec0,0x485ed0,0x485ef0,0x487520,0x487590,
                                0x487670,0x487720,0x487970})   # D46 ten, D46a two
        self.assertEqual(names,{int(va,16) for va in review["entries"]})
        self.assertTrue(all(not self.funcs[va]["eligible"] for va in names))
        # 00485ba0 has no public counterpart: D46 cannot review it; only its own D60 entry admits it.
        self.assertEqual(self.funcs[0x485ba0].get("held_evidence"),"D60 named review _movie_timer_elapsed")
        self.assertEqual((self.funcs[0x485ba0]["review_tu"],self.funcs[0x485ba0]["review_public"]),
                         ("src/movie/mve_setup.c","_movie_timer_elapsed"))   # the gate grants it to this public only
        clean = {k:{n:v for n,v in f.items() if n not in ("held_evidence","review_tu","review_public")}
                 for k,f in self.funcs.items()}
        for change in ({"end":"00485bba"},{"tu":"src/movie/mve_player.c"},{"public":"_x"},{"neighbours":["00485b80","00485c00"]},
                       {"decision":"D46"}):
            bad = dict(review,entries={},named={"00485ba0":dict(review["named"]["00485ba0"],**change)})
            with self.assertRaisesRegex(ValueError,"stale held review"):
                funcmap.apply_held_reviews({k:dict(f) for k,f in clean.items()},bad)
        with self.assertRaisesRegex(ValueError,"exactly one"):
            funcmap.apply_held_reviews({k:dict(f) for k,f in clean.items()},
                                       dict(review,entries={},named={**review["named"],"00485bc0":{}}))
        for va,change in (("00485e80",{"end":"00485e96"}),("004082f0",{}),("00485be0",{"public":""})):
            bad = dict(review,entries={va:dict(dict(end=self.funcs[int(va,16)]["end"],public="x",evidence="x"),**change)})
            with self.assertRaisesRegex(ValueError,"stale held review"):
                funcmap.apply_held_reviews({k:{n:v for n,v in f.items() if n!="held_evidence"}
                                            for k,f in self.funcs.items()},bad)

    def test_d51_uncalled_reviews(self):
        review = load_json(funcmap.UNCALLED_REVIEWS)
        names = {va for va,f in self.funcs.items() if f.get("held_evidence","").startswith("D51")}
        self.assertEqual(names,{0x4082f0,0x420040,0x4217a0,0x4232b0,0x424540,0x46ec70,0x479160})
        self.assertEqual(names,{int(va,16) for va in review["entries"]})
        self.assertTrue(all(not self.funcs[va]["eligible"] and not self.funcs[va]["callers"] for va in names))
        clean = lambda: {k:{n:v for n,v in f.items() if n not in ("held_evidence","review_tu","review_public")}
                         for k,f in self.funcs.items()}
        good = review["entries"]["004232b0"]
        bad_entries = [
            ("004232b0",dict(good,end="004232bd")),          # wrong end
            ("004232b4",dict(good,end="004232bc")),          # inside a function: not an inventory start
            ("00424550",dict(good,end="00424558")),          # an ordinary called function
            ("00485e80",dict(good,end="00485e95")),          # a D46 third-party entry
            ("00415540",dict(good,end="00415614")),          # D54 is not a D51 boundary
            ("004232b0",dict(good,tu="")),                   # no unit
            ("004232b0",dict(good,siblings="")),             # no independent evidence
        ]
        for va,row in bad_entries:
            funcs = clean()
            with self.assertRaisesRegex(ValueError,"stale uncalled review"):
                funcmap.apply_uncalled_reviews(self.img,funcs,dict(review,entries={va:row}))
        with self.assertRaisesRegex(ValueError,"incomplete uncalled review"):
            funcmap.apply_uncalled_reviews(self.img,clean(),dict(review,decision="D46"))
        # The review binds its unit and public: the same bytes in another unit stay held.
        mod,at = self.vector("src/main/loadmto.c",0x4232b0,0x4235b4)
        row = lambda funcs: next(r for r in compare.Comparison(mod,self.img,funcs,{},at,tu="src/main/loadmto.c").reports()
                                 if r["va"]==0x4232b0)
        self.assertTrue(row(self.funcs)["held-boundary"].startswith("D51"))
        for key,value in (("review_tu","src/main/loadmats.c"),("review_public","mto_open_")):
            funcs = dict(self.funcs)
            funcs[0x4232b0] = dict(self.funcs[0x4232b0],**{key:value})
            self.assertNotIn("held-boundary",row(funcs))

    def test_d54_uncalled_units(self):
        entries = load_json(funcmap.UNCALLED_REVIEWS)["D54"]
        edges = {"00415540": (0x415609,0x415613),
                 "00416d00": (0x416dac,0x416ede,0x416de3,0x416de9,0x416f76)}
        self.assertEqual(entries.keys(),edges.keys())
        clean = dict(self.funcs)
        for key in entries:
            a = int(key,16)
            clean[a] = {k:v for k,v in clean[a].items() if k not in ("held_evidence","review_tu","review_public")}
        def trial(img, records, changes):
            funcs = {k:dict(v) for k,v in clean.items()}
            funcs[a].update(changes)
            with self.assertRaisesRegex(ValueError,"stale D54"):
                funcmap.review_d54(img,funcs,records)
        for key,row in entries.items():
            a = int(key,16)
            for field,value in (("end","00415615"),("previous_end","00415535"),("successor","00415621"),
                                ("tu","src/main/gfx_rle.c"),("public","other_")):
                trial(self.img,{**entries,key:dict(row,**{field:value})},{})
            for change in (dict(end=row["successor"]),dict(code_end=row["successor"]),
                           dict(callers=["00401010"]),dict(ptr_refs=["00492e00"]),dict(range_conflicts=[key])):
                trial(self.img,entries,change)
            for site in (a-1,int(row["end"],16),*edges[key]):
                data = bytearray(self.img.data)
                data[self.img.rva_to_off(site-self.img.image_base)] ^= 1
                trial(pe.PE(bytes(data)),entries,{})
            mod,at = self.vector(row["tu"],a,a)
            def result(tu,funcs):
                return next(r for r in compare.Comparison(mod,self.img,funcs,{},at,tu=tu).reports()
                            if r["va"]==a)
            self.assertTrue(result(row["tu"],self.funcs)["held-boundary"].startswith("D54"))
            self.assertNotIn("held-boundary",result("src/main/gfx_rle.c",self.funcs))
            wrong = dict(self.funcs)
            wrong[a] = dict(wrong[a],review_public="other_")
            self.assertNotIn("held-boundary",result(row["tu"],wrong))

    def test_d54_order(self):
        sources = load_json(idata.RESEARCH/"inputs.json")["sources"]
        ordered = sorted(sources,key=lambda t:sources[t]["first"])
        for rank,tu,va in ((17,"src/main/draw_effect.c","0040d6c0"),
                           (27,"src/main/gamevars.c","004148a8"),
                           (30,"src/share/float_raster_wrap.c","00415540"),
                           (35,"src/main/gfx_span.c","00416d00"),
                           (46,"src/share/loadbsp.c","00422900"),
                           (71,"src/main/processor.c","0042db70"),
                           (73,"src/main/password_shift.c","0042e060"),
                           (78,"src/share/setupob.c","00430cf0"),
                           (84,"src/main/strikean.c","004398f0")):
            self.assertEqual(ordered[rank],tu)
            self.assertEqual((sources[tu]["first"],sources[tu]["profile"]),(va,"wcc386"))
        self.assertEqual(len(ordered),121)
        self.assertTrue(sources[object_data.GAMEVARS]["storage_only"])
        self.assertEqual(ordered[26:29],["src/share/findhit.c",object_data.GAMEVARS,"src/main/fade.c"])

    def test_inventory_replacement(self):
        base = promote.baseline()
        for pins in ({"previous":"0"*64,"new":base["inventory"]},{"previous":base["inventory"],"new":"0"*64},{}):
            with self.assertRaisesRegex(ValueError,"stale inventory replacement"):
                promote.batch(dict(base=base,tus=[{"tu":TU,"at":{"x_":"00401000"}}],inventory=pins))
        row = dict(va="00474494",size=8,local=False)
        state = dict(tus={"a":dict(functions={"f_":row,"g_":dict(va="0047449c",size=176,local=False)})})
        promote.extend_owned_data(state,self.funcs)
        self.assertEqual(row["owned_data"],[0x474490,0x474494])
        self.assertNotIn("owned_data",state["tus"]["a"]["functions"]["g_"])

    def test_restoration(self):
        import oracle_patches
        path = self.root/"patches.json"
        entry = dict(site="00402945",patched="b8",original="e8",evidence="tumap:00479160")
        doc = dict(version=1,oracle="mdkd3d",reviewed_by="test",patches=[entry])
        dump_json(path,doc)
        patches = oracle_patches.reviewed(self.img,path)
        site = 0x402945
        want = self.img.read_va(site,5)
        row = dict(status="DIFF",diff_base=site,want=want,got=b"\xe8"+want[1:],
                   fields=[1,2,3,4],fields_valid=True,problems=["byte mismatch at +0"],
                   missing=[],resolved=[(site+1,"check_cd_",0x479160)])
        self.assertEqual(oracle_patches.restored(row,patches),[site])
        self.assertFalse(gate.accepted([dict(row,status="STRICT_RESTORED")]))
        for bad in (dict(missing=["x"]),dict(resolved=[]),dict(fields_valid=False),
                    dict(got=row["got"][:-1]),dict(fields=[0])):
            self.assertFalse(oracle_patches.restored(dict(row,**bad),patches))
        for bad in (dict(patched="90"),dict(evidence="candidate"),dict(site="00402946")):
            dump_json(path,dict(doc,patches=[dict(entry,**bad)]))
            with self.assertRaises(ValueError):
                oracle_patches.reviewed(self.img,path)

    def test_movie_abi(self):
        mod,at = self.vector("src/main/finish.c",0x476ff0,0x477870)
        self.assertIn("_movie_memory",mod.externs)
        self.assertEqual(self.img.read_va(0x4778a9,3).hex(),"83c408")
        self.assertEqual(self.img.read_va(0x485b80,8).hex(),"8b4424048b4c2408")
        self.assertEqual(self.img.read_va(0x485b93,1).hex(),"c3")
        self.assertIn("_show_movie_frame",at)
        rec = dict(kind="func",va="00485b80",aliases=[],status="label",
                   provenance="test",evidence="caller cleanup",external="_movie_memory",
                   abi_evidence="cdecl")
        def bind(row):
            return symbols.record({"movie_memory":row},self.img,self.funcs,"_movie_memory",
                                  0x485b80,"func","hypothesis",TU,"test")
        self.assertEqual(bind(rec),"movie_memory")
        for bad in (dict(external="movie_memory_"),dict(scope=TU),dict(va="00485bd0")):
            with self.assertRaises(ValueError):
                bind(dict(rec,**bad))

    def test_repin_inventory(self):
        folder = self.root/"repin"
        folder.mkdir()
        paths = {TU:folder/"idle.c", "src/probe/get.c":folder/"get.c"}
        a,b = paths.values()
        a.write_text(IDLE)
        b.write_text(GETTER)
        db,ledger = folder/"db.json",folder/"ledger.json"
        symbols.save({},db)
        with patch.multiple(symbols,DATABASE=db,LEDGER=ledger,LOCK=self.root/"repin.lock",
                            JOURNAL=folder/"journal"),patch.object(promote,"SRC",folder), \
                patch.object(gate,"tu_path",side_effect=paths.__getitem__):
            items = [dict(tu=TU,at={"idle_":"00421128"}),
                     dict(tu="src/probe/get.c",at={"get_":"00409674"},imply=True)]
            promote.batch(dict(base=promote.baseline(),tus=items),True)
            before = symbols.hashes()
            state = symbols.ledger()
            # A different snapshot digest with identical extents.
            new = folder/"inventory.json"
            new.write_bytes(funcmap.SNAPSHOT.read_bytes()+b"\n")
            inventory = funcmap.inventory
            with patch.object(funcmap,"SNAPSHOT",new), \
                    patch.object(funcmap,"inventory",side_effect=lambda img:inventory(img,new)):
                with self.assertRaisesRegex(ValueError,"inventory changed"):
                    gate.verify(state)
                b.write_text(GETTER+" /* changed */")
                with self.assertRaisesRegex(ValueError,"inputs changed"):
                    promote.repin_inventory(True)
                self.assertEqual(symbols.hashes(),before)
                b.write_text(GETTER)
                self.assertEqual(promote.repin_inventory()["strict"],2)
                self.assertEqual(symbols.hashes(),before)
                self.assertTrue(promote.repin_inventory(True)["published"])
                self.assertEqual(symbols.ledger(),dict(state,inventory_sha256=promote.baseline()["inventory"]))
                self.assertEqual(symbols.hashes()["symbols"],before["symbols"])

    def test_batch(self):
        folder = self.root/"batch"
        folder.mkdir()
        a,b = folder/"a.c",folder/"b.c"
        a.write_text(IDLE)
        b.write_text(GETTER)
        db,ledger = folder/"db.json",folder/"ledger.json"
        symbols.save({},db)
        one,two = "src/probe/a.c","src/probe/b.c"
        with patch.multiple(symbols,DATABASE=db,LEDGER=ledger,LOCK=folder/"lock",
                            JOURNAL=folder/"journal"),patch.object(promote,"SRC",folder), \
                patch.object(gate,"tu_path",side_effect={one:a,two:b}.__getitem__):
            # Keep lock and journal out of the source snapshot.
            with patch.object(symbols,"LOCK",self.root/"batch.lock"):
                items = [dict(tu=one,at={"idle_":"00421128"}),dict(tu=two,at={"get_":"00409674"},imply=True)]
                doc = dict(base=promote.baseline(),tus=items)
                before = symbols.hashes()
                with self.assertRaisesRegex(ValueError,"stale"):
                    promote.batch(dict(doc,base={}),True)
                with self.assertRaisesRegex(ValueError,"conflicting"):
                    promote.batch(dict(doc,tus=[dict(items[0],reviewed={"idle_":"00409674"})]),True)
                with self.assertRaises(ValueError):
                    promote.batch(dict(doc,tus=[items[0],dict(items[1],at={"get_":"00421128"})]),True)
                self.assertEqual(before,symbols.hashes())
                with patch.object(gate,"verify",wraps=gate.verify) as check:
                    self.assertEqual(promote.batch(doc)["strict"],2)
                    check.assert_called_once()
                self.assertEqual(before,symbols.hashes())
                real = symbols.dump_json
                def interrupt(path,data):
                    if path==ledger:
                        raise KeyboardInterrupt
                    real(path,data)
                with patch.object(symbols,"dump_json",side_effect=interrupt),self.assertRaises(KeyboardInterrupt):
                    promote.batch(doc,True)
                self.assertEqual(before,symbols.hashes())
                with patch.object(symbols,"dump_json",side_effect=interrupt), \
                        patch.object(symbols,"rollback",side_effect=KeyboardInterrupt),self.assertRaises(KeyboardInterrupt):
                    promote.batch(doc,True)
                with self.assertRaisesRegex(ValueError,"interrupted"):
                    symbols.load()
                promote.batch(None)
                self.assertEqual(before,symbols.hashes())
                self.assertTrue(promote.batch(doc,True)["published"])
                self.assertEqual(len(symbols.ledger()["tus"]),2)
                with self.assertRaisesRegex(ValueError,"stale"):
                    promote.batch(doc,True)

    def test_interior_switch(self):
        path = ROOT/"tools/fixtures/options.c"
        mod = self.compile(path.read_text(encoding="ascii"))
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
        field = next(f for f in mod.fixups if f.seg==1 and f.off==80)
        mod.segments[1].data[field.off]^=1
        self.assertEqual(results()[-1]["status"],"DIFF")
        self.assertEqual(results()[-1]["table_errors"][0]["site"],0x429888)
        mod.segments[1].data[field.off]^=1
        mod.fixups.remove(field)
        self.assertEqual(results()[-1]["status"],"DIFF")
        self.pilots.add("switch")

    def test_text_aggregate(self):
        src = ROOT/"tools/fixtures/aggregate.c"
        mod = self.compile(src.read_text(encoding="ascii"))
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
        self.pilots.add("aggregate")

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

    def test_initialized_transition(self):
        # Two adjacent trig literals. Add the earlier one so the contribution
        # grows backwards and the old reader's local addend must change.
        header = "#include <math.h>\n"
        sine = "float sine(float a){return sin(a * 0.01745329251994328);}\n"
        cosine = "float cosine(float a){return cos(a * 0.01745329251994328);}\n"
        state = dict(version=1,oracle=self.img.name,tus={})
        db = {}
        src = self.source(header+cosine+IDLE)
        state,_ = promote.proposal(state,src,TU,"base",{"cosine_":0x4402cc,"idle_":LEAF},catalog=db)
        old = state["tus"][TU]
        self.assertEqual(old["data"]["CONST"]["sites"],["004402d5"])
        draft = dict(db)
        def grow(body, infer=False, diagnostics=None):
            return promote.proposal(state,self.source(header+body),TU,"base",{"sine_":0x4402b4},
                                    infer,catalog=draft,diagnostics=diagnostics)

        with self.assertRaisesRegex(ValueError,"lost or changed STRICT extent idle_"):
            grow(sine+cosine+"int idle(void){return 1;}")
        for infer in (False,True):
            with self.assertRaisesRegex(ValueError,r"CONST .*00496bfc byte mismatch at \+"):
                grow(sine.replace("0.017","0.018")+cosine+IDLE,infer)
        with self.assertRaisesRegex(ValueError,"conflicting bases at 004402bd"):
            grow(cosine+sine+IDLE)

        self.assertEqual(draft,db)
        receipt = {}
        proposed,_ = grow(sine+cosine+IDLE,diagnostics=receipt)
        entry = proposed["tus"][TU]
        self.assertEqual(receipt["superseded_data"],old["data"])
        self.assertEqual(set(entry["functions"]),{"sine_","cosine_","idle_"})
        gate.protect(old["functions"],entry["functions"])
        record = entry["data"]["CONST"]
        self.assertEqual((record["va"],record["size"]),("00496bfc",16))
        self.assertEqual(record["sites"],["004402bd","004402d5"])
        self.assertEqual(old["data"]["CONST"]["size"],8)
        with self.assertRaisesRegex(ValueError,"lost proven sites.*004402d5"):
            object_data.superseded(self.img,old["data"],{"CONST":dict(record,sites=["004402bd"])})
        with self.assertRaisesRegex(ValueError,"does not cover"):
            object_data.superseded(self.img,entry["data"],old["data"])
        with self.assertRaisesRegex(ValueError,"lost or changed data obligation CONST"):
            object_data.superseded(self.img,old["data"],{})
        with self.assertRaisesRegex(ValueError,"prior digest mismatch"):
            object_data.superseded(self.img,{"CONST":dict(record,sha256="wrong")},entry["data"])
        # A stale pin still fails ordinary replay, even when supersedable.
        entry["data"] = old["data"]
        with self.assertRaisesRegex(ValueError,"obligations changed CONST.*004402bd"):
            gate.verify(proposed,{TU:src},draft)

    def test_bss_transition(self):
        state = dict(version=1,oracle=self.img.name,tus={})
        db = {}
        def grow(count, receipt=None):
            src = self.source("int count[%d]; int get(void){return count[0];}" % count)
            return promote.proposal(state,src,TU,"base",{"get_":GET},
                                    catalog=db,diagnostics=receipt)[0]
        state = grow(1)
        old = state["tus"][TU]
        receipt = {}
        state = grow(2,receipt)
        new = state["tus"][TU]
        self.assertEqual(receipt["superseded_data"],old["data"])
        self.assertEqual(old["functions"],new["functions"])
        self.assertEqual(new["data"]["_BSS"],dict(old["data"]["_BSS"],size=8))
        with self.assertRaisesRegex(ValueError,"does not cover"):
            grow(1)
        with self.assertRaisesRegex(ValueError,"lost proven sites.*00409678"):
            object_data.superseded(self.img,old["data"],{"_BSS":dict(new["data"]["_BSS"],sites=[])})
        spans = []
        object_data.reserve(spans,"neighbor",{"_BSS":dict(va="004d4e64",size=4)})
        object_data.reserve(list(spans),TU,old["data"])
        with self.assertRaisesRegex(ValueError,"data overlap"):
            object_data.reserve(spans,TU,new["data"])

    def test_bss_transition_layout(self):
        m = self.compile("int count; int get(void){return count;}")
        old = dict(va="004d4e60",size=4,section=".bss",sites=[])
        new = dict(old,sites=["00409678"])
        prior = {"_BSS":old}
        self.assertEqual(object_data.superseded(self.img,prior,{"_BSS":new},m),prior)
        sec = self.img.section(".bss")
        tail = self.img.image_base+sec.rva+sec.rawsize
        for base in (0x4d4e62,0x491184,tail):
            with self.assertRaisesRegex(ValueError,"invalid _BSS layout"):
                object_data.check_bss_layout(self.img,m,base,4)
        with self.assertRaisesRegex(ValueError,"invalid _BSS layout"):
            object_data.check_bss_layout(self.img,m,0x4d4e60,8)
        with patch.object(sec,"rawoff",512), self.assertRaisesRegex(ValueError,"invalid _BSS layout"):
            object_data.superseded(self.img,prior,{"_BSS":new},m)
        with patch.object(m,"groups",[]), self.assertRaisesRegex(ValueError,"ambiguous DGROUP"):
            object_data.superseded(self.img,prior,{"_BSS":new},m)

    def test_d39_external_identity(self):
        source = self.compile(GETTER)
        owner = self.compile("int count; int local_get(void) { return count; }")
        objects = {"reader":(source,None),"owner":(owner,None)}
        db = symbols.Bindings()
        db["_count"] = 0x4d4e60
        db.status["_count"],db.kinds["_count"] = "confirmed","data"
        row = self.compare(source,GET,db)
        self.assertEqual(row["status"],"STRICT")
        def fields():
            return object_data.bss_fields(objects,{GET:("reader",row)},db)["owner"]
        refs = fields()
        self.assertEqual(len(refs),1)
        self.assertTrue(refs[0]["external"])
        object_data.bss_agreement(self.img,owner,dict(va="004d4e60",sites=[],size=4),refs)
        with patch.dict(db.status,_count="hypothesis"):
            self.assertFalse(fields())
        with patch.dict(db,{"reader::_count":db["_count"]}):
            self.assertFalse(fields())
        with patch.dict(objects,duplicate=(owner,None)):
            self.assertFalse(fields())

    def test_inferred_bss_and_obligations(self):
        src = self.source("int count; int get(void){return count;}")
        db = {}
        accepted,rows = promote.proposal(dict(version=1,oracle=self.img.name,tus={}),src,TU,
                                          "base",{"get_":GET},catalog=db)
        record = accepted["tus"][TU]["data"]["_BSS"]
        with self.assertRaisesRegex(ValueError,"lost or changed data obligation _BSS"):
            object_data.superseded(self.img,{"_BSS":record},{"_BSS":dict(record,excluded=["00409678"])})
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

    def test_dwarf_is_neither_witness_nor_veto(self):
        mod = self.compile("int count; int get(void){return count;}")
        field, = mod.fixups
        debug = omf.Segment(".debug_info","DWARF",1,0,4,True,
                            data=bytearray(4),covered=bytearray([1]*4))
        mod.segments.append(debug)
        ref = copy.copy(field)
        ref.seg,ref.off = len(mod.segments)-1,0
        mod.fixups.append(ref)
        def proof(db=None):
            return compare.Comparison(mod,self.img,self.funcs,db or {},{"get_":GET},TU)
        # A non-image field does not veto the one real HIGHLOW.
        for debug.name in (".debug_info",".debug_aranges"):
            row = next(proof().reports())
            self.assertEqual(row["status"],"STRICT")
            self.assertEqual(row["data"]["_BSS"]["sites"],["00409678"])
        # Neither the name nor the class alone is sufficient.
        for debug.name,debug.cls in ((".debug_info","DATA"),(".debug_other","DWARF")):
            self.assertIn("unplaced contributing",proof().data_errors["_BSS"])
        # Even with an apparent image address the field cannot override a
        # conflicting placement, or provide the only site for a contribution.
        debug.name,debug.cls = ".debug_info","DWARF"
        # A different getter's HIGHLOW would imply a valid but wrong BSS.
        self.assertEqual(self.img.u32_va(0x421790),0x57ebb4)
        db = {TU+"::segment:.debug_info":0x421790}
        self.assertEqual(next(proof(db).reports())["status"],"STRICT")
        db["_count"] = 0x57ebb4
        wrong = proof(db)
        self.assertIn("conflicting",wrong.data_errors["_BSS"])
        self.assertNotEqual(next(wrong.reports())["status"],"STRICT")
        mod.fixups.remove(field)
        self.assertFalse(proof(db).obligations)
        del db["_count"]
        self.assertFalse(proof(db).obligations)

    def test_data_overlap_and_sections(self):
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


class DataTables(unittest.TestCase):
    """Use the actual emitted tables, oracle and protected readers."""
    @classmethod
    def setUpClass(cls):
        ledger = symbols.ledger()
        ctx = gate.context(ledger)
        cls.img = ctx[0]
        cls.objects, cls.rows = {}, {}
        cls.state = {"tus":{}}
        tables = gate.data_tables.TABLES
        for tu in sorted({tu for t in tables.values() for tu in (t.owner,t.reader)}):
            e = ledger["tus"][tu]
            rows,_ = gate.rebuild(gate.tu_path(tu),tu,e["profile"],ctx,{},objects=cls.objects)
            gate.protect(e["functions"],gate.accepted(rows),rows)
            records = object_data.obligations(rows,e["functions"])
            cls.state["tus"][tu] = dict(data=records)
            cls.rows.update({r["va"]:(tu,r) for r in rows if r["name"] in e["functions"]})

    def test_reviewed_definitions(self):
        for name in ("level_order","haze_blend","mortar_frames"):
            with self.subTest(name=name):
                t = gate.data_tables.TABLES[name]
                extra = {"level_order":{"game_version"}, "haze_blend":{"named_parts"}, "mortar_frames":set()}
                self.assertEqual(self.objects[t.owner][0].reviewed_tables,{name}|extra[name])
                self.assertTrue(gate.data_tables.read_operand(self.img,t,t.entry,t.site,t.va))
        gate.data_tables.prove(self.img,self.state,self.objects,self.rows)

    def test_scope_and_initializer(self):
        tu = "src/main/main.c"
        good = "int level_order[8] = { 7, 6, 3, 4, 8, 5, 2, 1 };"
        self.assertFalse(gate.violations(good,tu=tu,tables=set()))
        self.assertTrue(gate.violations(good,tu=TU,tables=set()))
        for text in ("void f(void) {\n"+good+"\n}", "static "+good, good+"\n"+good,
                     good.replace("int","byte"), good.replace("[8]","[9]"),
                     good.replace("7,","6,"), good.replace("7,","x,"),
                     good.replace(", 1 }"," }"), good.replace("level_order","opcodes"),
                     good+"\nint payload[] = {144,144,144,195};",
                     good+"\nunsigned char code[1] = {195};", good+"\n__asm nop"):
            with self.subTest(text=text):
                self.assertTrue(gate.violations(text,tu=tu,tables=set()))
        with tempfile.TemporaryDirectory(dir=scratch()) as work:
            src = Path(work)/"fake.c"
            for text in ("#if 0\n"+good+"\n#endif\nvoid f(void){}",
                         "#define SCOPE void f(void) {\n#define END }\nSCOPE\n"+good+"\nEND",
                         "#define int const int\n"+good):
                src.write_text(text)
                with self.assertRaisesRegex(ValueError,"preprocessing"):
                    gate.compile_checked(src,tu,"base")

    def test_object_and_section(self):
        name = "haze_blend"
        tu = gate.data_tables.TABLES[name].owner
        original = self.objects[tu][0]
        si,off = next((i,o) for n,i,o,_ in original.publics if n=="_"+name)
        for change in ("code","class","gap","value","fixup","extent","public"):
            mod = copy.deepcopy(original)
            seg = mod.segments[si]
            if change=="code":
                seg.name,seg.cls = "_TEXT","CODE"
            if change=="class":
                seg.cls = "CODE"
            if change=="gap":
                seg.covered[off+1] = 0
            if change=="value":
                seg.data[off+1] ^= 1
            if change=="fixup":
                f = next(f for f in mod.fixups if f.seg==si)
                f.off = off-1
            if change=="extent":
                seg.size = off+23
            if change=="public":
                mod.publics.append(("_other",si,off+1,False))
            with self.subTest(change=change), self.assertRaisesRegex(ValueError,"DGROUP"):
                gate.data_tables.definition(self.img,mod,tu,name)
        with patch.object(self.img.section("DGROUP"),"chars",0xe0000040):
            with self.assertRaisesRegex(ValueError,"DGROUP"):
                gate.data_tables.definition(self.img,original,tu,name)

    def test_missing_data_or_reader(self):
        for name,t in gate.data_tables.TABLES.items():
            state = copy.deepcopy(self.state)
            data = state["tus"][t.owner]["data"]["_DATA"]
            for field in ("sha256","size","va"):
                with self.subTest(name=name,field=field), patch.dict(data,{field:None}):
                    with self.assertRaisesRegex(ValueError,"whole _DATA"):
                        gate.data_tables.prove(self.img,state,self.objects,self.rows)
            rows = dict(self.rows)
            reader,row = rows.pop(t.entry)
            for change in (None,dict(status="RELOC_NORMALIZED"),dict(resolved=[])):
                if change:
                    rows[t.entry] = reader,dict(row,**change)
                with self.subTest(name=name,change=change), self.assertRaisesRegex(ValueError,"STRICT reader"):
                    gate.data_tables.prove(self.img,state,self.objects,rows)
            other = t._replace(ctype="int" if t.width==1 else "byte")
            self.assertFalse(gate.data_tables.read_operand(self.img,other,t.entry,t.site,t.va))

    def test_code_or_unclaimed_use(self):
        t = gate.data_tables.TABLES["mortar_frames"]
        objects = self.objects.copy()
        mod = copy.deepcopy(objects[t.owner][0])
        objects[t.owner] = mod,None
        use = copy.copy(next(f for f in mod.fixups if mod.target_name(f)=="_mortar_frames"))
        mod.fixups.append(use)
        use.self_rel = True
        with self.assertRaisesRegex(ValueError,"non-reader"):
            gate.data_tables.prove(self.img,self.state,objects,self.rows)
        use.self_rel = False
        with self.assertRaisesRegex(ValueError,"without STRICT reader"):
            gate.data_tables.prove(self.img,self.state,objects,self.rows)


class BSSProof(unittest.TestCase):
    """D39 controls use actual fresh object offsets and locked HIGHLOW fields."""
    @classmethod
    def setUpClass(cls):
        cls.state = symbols.ledger()
        cls.ctx = gate.context(cls.state)
        cls.img = cls.ctx[0]
        cls.tu = "src/main/soundset.c"
        cls.mod,cls.record,cls.fields,cls.rows = cls.fixture(cls.tu)

    @classmethod
    def fixture(cls,tu):
        entry = cls.state["tus"][tu]
        objects = {}
        rows,_ = gate.rebuild(gate.tu_path(tu),tu,entry["profile"],cls.ctx,{},objects=objects)
        gate.protect(entry["functions"],gate.accepted(rows),rows)
        records = object_data.obligations(rows,entry["functions"])
        gate.check_records(tu,entry["data"],records,rows)
        strict = {r["va"]:(tu,r) for r in rows if r["name"] in entry["functions"]}
        mod = objects[tu][0]
        fields = object_data.bss_fields(objects,strict,cls.ctx[2])[tu]
        object_data.bss_agreement(cls.img,mod,records["_BSS"],fields)
        return mod,records["_BSS"],fields,strict

    def test_message_store(self):
        tu = "src/main/message.c"
        mod,_ = gate.compile_checked(gate.tu_path(tu),tu,self.state["tus"][tu]["profile"])
        at = {"GenerateMessage_":0x425400,"HandleMessages_":0x425474,"FlushMessageQueue_":0x42587c}
        si, = [i for n,i,x,l in mod.publics if n=="HandleMessages_"]
        d, = [i for n,i,x,l in mod.publics if n=="_msg"]
        def trial(m,owner=tu):
            return compare.Comparison(m,self.img,self.ctx[1],{},at,owner)
        c = trial(mod)
        self.assertEqual(c.indexed,{(si,0x406):(d,-1)})
        self.assertEqual(c.data_bases[d],0x57ec90)
        self.assertTrue(c.data_proven(d))
        bases = {si:0x425400,d:0x57ec90}
        bases.update({i:0x494f14 for i,s in enumerate(mod.segments) if s and s.name=="CONST"})
        objcert.relocate(mod,bases,self.ctx[2],self.img,tu)
        self.assertFalse(trial(mod,"src/main/mem.c").data_proven(d))
        for case in ("site","minus two","other PUBLIC","missing INC","only negative","missing zero","extent"):
            m = copy.deepcopy(mod)
            f, = [x for x in m.fixups if x.seg==si and x.off==0x406]
            if case=="site":
                f.off += 1
            elif case=="minus two":
                m.segments[si].data[f.off] = 0xfe
            elif case=="other PUBLIC":
                m.publics = [("_other" if n=="_msg" else n,i,x,l) for n,i,x,l in m.publics]
                m.externs[f.target[1]] = "_other"
            elif case=="missing INC":
                m.segments[si].data[0x402] = 0x90
            elif case=="only negative":
                m.fixups = [x for x in m.fixups if x==f or x.target!=f.target]
                self.assertNotIn(d,trial(m).data_bases)
            elif case=="missing zero":
                m.fixups = [x for x in m.fixups if x.off!=0x429]
            else:
                m.segments[d].size += 4
            with self.subTest(case=case):
                self.assertFalse(trial(m).data_proven(d))
                self.assertFalse(object_data.message_store(self.img,tu,m,d))
        rows = {r["va"]:(tu,r) for r in compare.Comparison(mod,*self.ctx,at,tu).reports()}
        refs = object_data.bss_fields({tu:(mod,None)},rows,self.ctx[2])[tu]
        rec = c.obligations[d]
        object_data.bss_agreement(self.img,mod,rec,refs,tu)
        signed, = [q for q in refs if q["site"]==0x425806]
        self.assertEqual((signed["offset"],signed["anchor"]),(-1,False))
        for change in (dict(external=True),dict(reader=0x425400),dict(symbol="_other"),dict(offset=-2)):
            with self.assertRaises(ValueError):
                object_data.bss_agreement(self.img,mod,rec,[dict(q,**change) if q is signed else q for q in refs],tu)
        with self.assertRaises(ValueError):
            object_data.bss_agreement(self.img,mod,rec,[signed],tu)
        with self.assertRaises(ValueError):
            object_data.bss_witness(refs)

    def test_message_binding_peers(self):
        state = copy.deepcopy(self.state)
        strict,objects = gate.Claims(),{}
        for n in ("mem","memblock","message","optdispl","opthelp","options"):
            tu = f"src/main/{n}.c"
            entry = state["tus"][tu]
            at = {"MemError_":0x424540} if n=="mem" else {}
            rows,_ = gate.rebuild(gate.tu_path(tu),tu,entry["profile"],self.ctx,at,objects=objects)
            gate.protect(entry["functions"],gate.accepted(rows),rows)
            entry["data"] = object_data.obligations(rows,gate.accepted(rows))
            strict.rows.update({r["va"]:(tu,r) for r in rows if r["status"]=="STRICT"})
        strict.update(strict.rows)
        strict.pending = {v for v,(_,r) in strict.rows.items() if r["closure"]=="pending-binding"}
        groups = objcert.membership(self.ctx[1],strict)
        def proof():
            return objcert.message_bindings(self.img,state,strict,objects,groups,self.ctx[2])
        for name in ("_msg","_display_row","_previous_mode"):
            with patch.dict(self.ctx[2].status,{name:"hypothesis"}),self.assertRaises(ValueError):
                proof()
        for n in ("optdispl","opthelp"):
            tu = f"src/main/{n}.c"
            m = objects[tu][0]
            rec = state["tus"][tu]["data"]["_BSS"]
            with patch.dict(rec,size=8),self.assertRaises(ValueError):
                proof()
            # Remove the initializer's only field. No consumer may witness itself.
            with patch.object(m,"fixups",[f for f in m.fixups if f.off!=(0xc4 if n=="optdispl" else 0x2c)]), \
                    self.assertRaises(ValueError):
                proof()
        strict.rows[0x425474][1]["dependencies"].append(dict(name="other",source="hypothesis"))
        prior = set(strict.pending)
        peers = proof()
        self.assertEqual(len(peers),7)
        self.assertEqual(prior-strict.pending,{0x425400,0x42587c,0x425940,0x425b08,0x425e70,0x425eac})
        self.assertIn(0x425474,strict.pending)
        for reader,item in peers.items():
            v,p = int(reader,16),int(item["site"],16)
            self.assertFalse(v<=p<v+strict.rows[v][1]["size"])
            self.assertGreaterEqual(item["offset"],0)

    def test_d39_layout(self):
        rec = self.record
        base = int(rec["va"],16)
        def check(record=rec,used=()):
            return object_data.bss_shape(self.img,self.mod,record,used)
        self.assertEqual(check(),4)
        with self.assertRaisesRegex(ValueError,"invalid _BSS layout"):
            check(dict(rec,va=f"{base+2:08x}"))
        with self.assertRaisesRegex(ValueError,"invalid _BSS layout"):
            check(dict(rec,size=rec["size"]+4))
        with self.assertRaisesRegex(ValueError,"overlap"):
            check(used=[(base-4,base+1,"library")])
        check(used=[(base-4,base,"adjacent")])
        with patch.object(self.img.section(".bss"),"rawoff",512), self.assertRaisesRegex(
                ValueError,"invalid _BSS layout"):
            check()
        seg = next(s for s in self.mod.segments if s and s.name=="_BSS")
        for key,bad in [("name","_DATA"),("cls","DATA"),("use32",False),("combine",0),
                        ("align",3),("covered",bytes([1])*seg.size)]:
            with self.subTest(key=key), patch.object(seg,key,bad), self.assertRaises(ValueError):
                check()

    def test_d39_agreement(self):
        base = int(self.record["va"],16)
        shifted = dict(self.record,va=f"{base+4:08x}")
        # Still aligned, still unbacked. Falsify it solely by the incoming fields.
        object_data.bss_shape(self.img,self.mod,shifted,[])
        with self.assertRaisesRegex(ValueError,"conflicting offset"):
            object_data.bss_agreement(self.img,self.mod,shifted,self.fields)
        bad = copy.deepcopy(self.fields)
        bad[-1]["offset"] ^= 4
        with self.assertRaisesRegex(ValueError,"conflicting offset"):
            object_data.bss_agreement(self.img,self.mod,self.record,bad)
        with self.assertRaisesRegex(ValueError,"unproven HIGHLOW"):
            object_data.bss_agreement(self.img,self.mod,self.record,self.fields+self.fields[:1])

    def test_d39_independence(self):
        zeros = [f for f in self.fields if f["offset"]==0]
        first = zeros[0]["reader"]
        same = [f for f in self.fields if f["reader"]==first]
        self.assertEqual(object_data.bss_witness(same),"distinct PUBDEF offsets")
        with self.assertRaisesRegex(ValueError,"self-witness"):
            object_data.bss_witness(same,omit=first)
        with self.assertRaisesRegex(ValueError,"single site"):
            object_data.bss_witness(zeros[:1])
        with self.assertRaisesRegex(ValueError,"second PUBDEF"):
            object_data.bss_witness(zeros)
        self.assertTrue(object_data.bss_witness(self.fields,omit=first))

    def test_d39_span(self):
        tu = "src/main/3d_sound.c"
        _,rec,fields,rows = self.fixture(tu)
        def span(record):
            return object_data.sound_span(self.img,tu,record,fields,rows,self.state["runtime-library"])
        init = span(rec)
        self.assertEqual(init,0x402b40)
        self.assertIsNone(span(dict(rec,size=rec["size"]+4)))
        self.assertTrue(object_data.bss_witness(fields,init))
        with self.assertRaisesRegex(ValueError,"full span"):
            object_data.bss_witness(fields,init,omit=init)
        with self.assertRaisesRegex(ValueError,"full span"):
            object_data.bss_witness([f for f in fields if f["reader"]==init],init)

    def test_d39a_winsound_span(self):
        tu = "src/share/winsound.c"
        _,rec,fields,rows = self.fixture(tu)
        init = 0x46eeb0
        def span(record=rec, readers=rows, runtime=self.state["runtime-library"]):
            return object_data.sound_span(self.img,tu,record,fields,readers,runtime)
        self.assertEqual(span(),init)
        self.assertIsNone(span(dict(rec,size=rec["size"]-4)))
        self.assertIsNone(span(runtime={"STRICT":{}}))
        wrong = dict(rows)
        wrong[init] = (tu,dict(rows[init][1],name="OtherInit_"))
        self.assertIsNone(span(readers=wrong))
        wrong[init] = (tu,dict(rows[init][1],resolved=[]))
        self.assertIsNone(span(readers=wrong))
        # Change only the EBX immediate in the observation, never the oracle.
        bad = bytearray(self.img.read_va(0x46ef2b,17))
        bad[1] ^= 4
        with patch.object(self.img,"read_va",return_value=bytes(bad)):
            self.assertIsNone(span())
        peers = {f["reader"] for f in fields}-{init}
        self.assertEqual(peers,{0x46ec98,0x46ed58,0x46edb8,0x46ee28})
        for omit in peers:
            pair = []
            self.assertEqual(object_data.bss_witness(fields,init,omit,pair),
                             "full-buffer clear and second reader")
            self.assertEqual(pair[0]["site"],0x46ef31)
            self.assertIn(pair[1]["reader"],peers-{omit})
        with self.assertRaisesRegex(ValueError,"full span"):
            object_data.bss_witness(fields,init,omit=init)
        with self.assertRaisesRegex(ValueError,"single site"):
            object_data.bss_witness([f for f in fields if f["reader"]==init],init)

    def test_d39_publication_guards(self):
        doc = {"rule":"D39","base":{}}
        with self.assertRaisesRegex(ValueError,"stale D39"):
            promote.batch(doc,True)
        with self.assertRaisesRegex(ValueError,"whole-ledger"):
            promote.batch(dict(doc,tus=[]))
        with self.assertRaisesRegex(ValueError,"missing D39"):
            gate.verify({k:v for k,v in self.state.items() if k!="D39"})

    def test_d39_stale_source_and_loss(self):
        # A comment changes the source stamp while all STRICT fields still match.
        tu = self.tu
        entry = self.state["tus"][tu]
        def replay(src):
            objects = {}
            rows,stamp = gate.rebuild(src,tu,entry["profile"],self.ctx,{},objects=objects)
            gate.protect(entry["functions"],gate.accepted(rows),rows)
            gate.check_records(tu,entry["data"],object_data.obligations(rows,entry["functions"]),rows)
            strict = gate.Claims()
            strict.rows = {r["va"]:(tu,r) for r in rows if r["name"] in entry["functions"]}
            strict.update(strict.rows)
            strict.pending = {v for v,(_,r) in strict.rows.items() if r["closure"]=="pending-binding"}
            strict.runtime = self.state["runtime-library"]
            state = {"tus":{tu:dict(entry,**stamp)}}
            result = object_data.d39(self.img,self.ctx[2],state,objects,strict,{"soundset":sorted(strict)})
            return result["records"]
        src = gate.tu_path(tu)
        saved = replay(src)
        self.assertTrue(saved)
        object_data.protect_d39(saved,replay(src))
        with tempfile.TemporaryDirectory(dir=scratch()) as work:
            changed = Path(work)/src.name
            changed.write_bytes(src.read_bytes()+b"\n/* D39 source control */\n")
            fresh = replay(changed)
        self.assertEqual(saved.keys(),fresh.keys())
        for va,r in saved.items():
            self.assertNotEqual(r["source_sha256"],fresh[va]["source_sha256"])
            self.assertEqual(r["witnesses"],fresh[va]["witnesses"])
            self.assertNotIn(va,{f["reader"] for f in r["witnesses"]})
        with self.assertRaisesRegex(ValueError,"stale"):
            object_data.protect_d39(saved,fresh)
        object_data.protect_d39(saved,fresh,refresh=True)
        fresh.popitem()
        with self.assertRaisesRegex(ValueError,"lost D39 consumer"):
            object_data.protect_d39(saved,fresh,refresh=True)
        with self.assertRaisesRegex(ValueError,"missing D39 evidence"):
            object_data.protect_d39(fresh,saved)

    def test_gamevars(self):
        db = self.ctx[2]
        used = []
        (mod,_),rec = object_data.shared_storage(self.img,db,{},used)
        self.assertEqual((rec["va"],rec["size"]),("00501474",470943))
        self.assertEqual(used,[(0x501474,0x574413,object_data.GAMEVARS+"/_BSS")])
        self.assertEqual(len(mod.publics),20)
        # Reject either of the two former reservations, even in isolation.
        for start,size in ((0x501574,101632),(0x573f90,36)):
            with self.assertRaisesRegex(ValueError,"data overlap"):
                object_data.shared_storage(self.img,db,{},[(start,start+size,"old")])
        with patch.dict(db,{"_streamers":0x501578}):
            with self.assertRaisesRegex(ValueError,"unconfirmed GAMEVARS"):
                object_data.shared_storage(self.img,db,{},[])
        with self.assertRaisesRegex(ValueError,"duplicate GAMEVARS"):
            object_data.shared_storage(self.img,db,{"other":(mod,None)},[])

    def test_d39_order(self):
        a,b = "src/main/optsave.c","src/main/optsound.c"
        def check(base,claims):
            parts = {a:dict(base=0x1000,size=5,alignment=4,errors=[]),
                     b:dict(base=base,size=4,alignment=4,errors=[])}
            object_data.bss_order(parts,{"optsave":[1],"optsound":[2]},claims,parts)
            self.assertEqual(parts[a]["errors"],parts[b]["errors"])
            return parts[b]["errors"]
        self.assertFalse(check(0x1008,{1,2}))
        self.assertTrue(check(0x100c,{1,2}))
        self.assertFalse(check(0x100c,{1}))
        self.assertTrue(check(0xffc,{1}))


class Certificates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.img = pe.load()
        cls.objects = {}
        for tu in objcert.PAIR:
            gate.compile_checked(ROOT/tu,tu,cc.default_profile(tu),objects=cls.objects)
        cls.expected = [(objcert.PAIR[0],0,187),(objcert.PAIR[1],192,382)]
        a,b = (next(s.data for s in cls.objects[tu][0].segments if s and s.name=="_TEXT")
               for tu in objcert.PAIR)
        cls.payload = bytes(a)+bytes(5)+bytes(b)

    def check(self,rows,data):
        objcert.check_run(self.img,0x45d800,0x45da3e,self.expected,rows,data)

    def test_clean_link(self):
        self.check(self.expected,self.payload)
        run = objcert.pair(self.img,self.objects,{0x45d770,0x45da40})
        self.assertEqual(run["placed"],self.expected)

    def test_section_certificate(self):
        # Exercise the D34 gate with a real scoped link. test_idata.py covers
        # reordered imports, hints, missing fill, IAT, thunks and relocations.
        order = load_json(idata.RESEARCH/"order.json")
        seq = [(row["symbol"],row["dll"]) for row in order["resolution"]]
        libs = [TOOLS_DIR/path for path in order["libraries"]]
        _, w = cc.install("wc110")
        with tempfile.TemporaryDirectory(dir=scratch()) as directory:
            work = Path(directory)
            image = idata.clean_link(w,work,seq,libs,order["transfer"])
            dump_json(work/"order.json",order)
            with patch.object(idata,"derive",return_value=(work,image,order)) as derive:
                result = verify.section_certificate()
                self.assertEqual(result["certificates"],dict(SECTION_STRICT=1,SECTION_STRICT_file_bytes=3584))
                self.assertEqual(result["import_thunks"],dict(count=109,auto_bytes=654))
                dump_json(work/"order.json",dict(order,dlls=order["dlls"][::-1]))
                with self.assertRaisesRegex(objcert.Unresolved,"D34"):
                    verify.section_certificate()
                dump_json(work/"order.json",order)
                data = bytearray(image.data)
                data[image.section(".idata").rawoff+3583] ^= 1
                derive.return_value = work,pe.PE(bytes(data)),order
                with self.assertRaisesRegex(objcert.Unresolved,"D34"):
                    verify.section_certificate()
                self.assertEqual(derive.call_count,3)

    def test_missing_fill(self):
        with self.assertRaisesRegex(objcert.Unresolved,"missing or extra"):
            self.check(self.expected,self.payload[:187]+self.payload[188:])
        with self.assertRaisesRegex(objcert.Unresolved,"byte mismatch"):
            self.check(self.expected,self.payload[:187]+b"x"+self.payload[188:])

    def test_moved_contribution(self):
        with self.assertRaisesRegex(objcert.Unresolved,"moved"):
            self.check([self.expected[0],(objcert.PAIR[1],193,382)],self.payload)

    def test_wrong_order(self):
        with self.assertRaisesRegex(objcert.Unresolved,"wrong contribution order"):
            self.check(self.expected[::-1],self.payload)

    def test_external_placement_required(self):
        funcs = funcmap.inventory(self.img)
        v = 0x45d800
        witness = objcert.incoming_reference(self.img,funcs,[v],v,v+187)
        self.assertEqual(witness["target"],v)
        funcs[v].update(callers=[],ptr_refs=["0045d800","00410f3b"])
        with self.assertRaisesRegex(objcert.Unresolved,"no external reference"):
            objcert.incoming_reference(self.img,funcs,[v],v,v+187)

    def test_incoming_alignment(self):
        self.assertEqual(objcert.fill(self.img,0x45d7f7,0x45d800,16),9)
        with self.assertRaisesRegex(objcert.Unresolved,"excess fill"):
            objcert.fill(self.img,0x45d7f7,0x45d810,16)

    def test_published_scopes(self):
        tu = objcert.PAIR[0]
        part = dict(segment="_TEXT",va=0x45d800,size=187,fill_before=9)
        row = dict(functions=2,fixups=0,contributions=[part])
        segment = dict(start=0x499bac,end=0x499be8,sha256="fixture",
                       placed=[("hugeval",0,8),("timeutil",8,52)])
        result = dict(objects={tu:row,"unreviewed":row},blocked={},
                      segments={"CONST2":segment},segment_errors={})
        for name,(_,_,_,start,size,*_) in objcert.HEADS.items():
            result["segments"][name] = dict(start=start,end=start+size,sha256="fixture",
                                            placed=[("segdefns",0,size)])
        with patch.dict(objcert.REVIEWED,{tu:objcert.REVIEWED[tu]},clear=True):
            saved = copy.deepcopy(objcert.reviewed(result))
            self.assertEqual(objcert.protect(saved,result),dict(OBJECT_STRICT=1,SEGMENT_STRICT=3))
            for kind,key in [("OBJECT_STRICT",tu)]+[("SEGMENT_STRICT",k) for k in result["segments"]]:
                lost = copy.deepcopy(saved)
                del lost[kind][key]
                with self.assertRaises(objcert.Unresolved):
                    objcert.protect(lost,result)
            changed = copy.deepcopy(saved)
            changed["SEGMENT_STRICT"]["CONST2"]["members"].reverse()
            with self.assertRaises(objcert.Unresolved):
                objcert.protect(changed,result)
            part["va"] += 16
            with self.assertRaisesRegex(objcert.Unresolved,"changed D32 scope"):
                objcert.protect(saved,result)
            del result["objects"][tu]
            with self.assertRaisesRegex(objcert.Unresolved,"lost object"):
                objcert.protect(saved,result)

    def test_publication_requires_fresh_inputs(self):
        with tempfile.TemporaryDirectory(dir=scratch()) as work:
            ledger = Path(work)/"ledger.json"
            lock = Path(work)/"writer.lock"
            with patch.multiple(symbols,LEDGER=ledger,LOCK=lock), \
                    patch.object(promote,"baseline",side_effect=[{"symbols":"a"},{"symbols":"b"}]), \
                    patch.object(gate,"verify",return_value=({},gate.Claims(),set())), \
                    patch.object(objcert,"audit",return_value={}), \
                    patch.object(objcert,"reviewed",return_value={}):
                with self.assertRaisesRegex(objcert.Unresolved,"stale inputs"):
                    objcert.replay(publish=True)
                self.assertFalse(ledger.exists())
                self.assertFalse(lock.exists())

    def test_runtime_segment(self):
        proof = objcert.const2(self.img,{},dict(tus={}))
        self.assertEqual((proof["start"],proof["end"]),(0x499bac,0x499be8))
        with patch.dict(objcert.MEMBERS,hugeval=(0,"wrong")):
            with self.assertRaisesRegex(objcert.Unresolved,"changed pinned member"):
                objcert.const2(self.img,{},dict(tus={}))


if __name__ == "__main__":
    import sys
    result = unittest.main(verbosity=2,exit=False).result
    if len(sys.argv)==1 and Proof.pilots!={"switch","aggregate"}:
        raise SystemExit("mandatory fixture controls did not both run")
    raise SystemExit(not result.wasSuccessful())
