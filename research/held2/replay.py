"""Run from repo root with python -B research/held2/replay.py. No publication."""
from copy import deepcopy
from pathlib import Path
import importlib.util
import os
import shutil
import struct
import subprocess
import sys
import unittest
from unittest.mock import patch

import sdk
import cc
import gate
import oracle_patches
import symbols
import object_data
from common import ROOT, load_json, sha256_bytes

HERE = Path(__file__).resolve().parent
WORK = ROOT / "build/held2"
E, W, M = "src/main/endlev.c", "src/share/wininput.c", "src/main/main.c"
READER, INPUT, MAIN = "ENDLEV_PlacePolys_", "init_direct_input_", "_WinMain@16"
AT = {E: {READER: 0x40b438}, W: {INPUT: 0x46ea04}, M: {MAIN: 0x40272c}}


def stage(path, diff):
    dest = WORK/path
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT/path, dest)
    subprocess.run(["git", "apply", "--directory=build/held2", str(diff)], check=True)
    return dest


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compile_tu(tu, src=None):
    entry = state["tus"][tu]
    mod, stamp = gate.compile_checked(src or ROOT/tu, tu, entry["profile"])
    if not src and any(entry.get(k) != v for k, v in stamp.items()):
        raise ValueError("stock build stamp changed")
    return mod


def comparison(tu, mod, db=None, cls=gate.GateComparison, place=True):
    return cls(mod, img, funcs, stock if db is None else db, AT[tu] if place else {}, tu)


def protect(c):
    entry = state["tus"][c.tu]
    rows = list(c.reports())
    gate.protect(entry["functions"], gate.accepted(rows), rows)
    gate.check_records(c.tu, entry["data"], object_data.obligations(rows, entry["functions"]), rows)
    return {r["name"]: r for r in rows}


def show(key, r):
    print(key, r["status"], r.get("closure", ""), r["size"], len(r["resolved"]),
          r["missing"], r["problems"], sha256_bytes(r["got"]) if "got" in r else "-", flush=True)


def setUpModule():
    global state, img, funcs, stock
    WORK.mkdir(exist_ok=True, parents=True)
    # D42 private cwd still has 42 ASCII characters, the wrapper enforces this.
    cc.INFRA = WORK
    os.environ["MDK_SCRATCH"] = str(WORK)
    state = symbols.ledger()
    img, funcs, stock = gate.context(state)


class Tests(unittest.TestCase):
    def test_endlev(self):
        mod = compile_tu(E)
        r = protect(comparison(E, mod))[READER]
        show("endlev stock", r)
        self.assertEqual(r["size"], 172)
        for off in (0x17, 0x24, 0x2f):
            self.assertEqual(r["got"][off:off+6], struct.pack("<BBi", 15, 132, 0x40b18d-r["va"]-off-6))
        src = stage(E, ROOT/"research/round6/r6bind/endlev.patch")
        mod = compile_tu(E, src)
        before = protect(comparison(E, mod))[READER]
        show("endlev r6", before)
        self.assertEqual(before["problems"], ["boundary needs review"])
        self.assertEqual(before["got"], before["want"])
        self.assertTrue(before["fields_valid"] and not before["missing"])
        changed = load("held_compare", stage("tools/compare.py", HERE/"gate.patch"))
        with patch.dict(sys.modules, compare=changed):
            cls = load("held_gate", ROOT/"tools/gate.py").GateComparison

        def trial():
            return comparison(E, mod, cls=cls)

        rows = protect(trial())
        owner, r = rows["splitPoly_"], rows[READER]
        show("endlev proposed", r)
        self.assertEqual((r["status"], r["size"], len(r["resolved"])), ("STRICT", 176, 6))
        self.assertEqual(r["got"], before["want"])
        self.assertTrue(all(d in r["dependencies"] for d in owner["dependencies"]))
        self.assertEqual((owner["offset"], r["offset"]), (1468, 2648))
        si = trial().publics[READER][0]
        data = mod.segments[si].data
        for p in (0x40b44f, 0x40b45c, 0x40b467):
            off = r["offset"] + p - r["va"]
            self.assertEqual(data[off:off+2], b"\x0f\x84")
            self.assertEqual(off+6+struct.unpack_from("<i", data, off+2)[0],
                             owner["offset"] + 0x40b18d-owner["va"])
        def refused(c):
            row = next(x for x in c.reports() if x["name"] == READER)
            self.assertEqual(row["status"], "DIFF")
            self.assertIn("boundary needs review", row["problems"])
        for off in (r["offset"]+0x19, r["offset"]+0x26, r["offset"]+0x31, 1965):
            data[off] ^= 1
            refused(trial())
            data[off] ^= 1
        c = trial()
        c.claims.remove("splitPoly_")
        refused(c)
        c = trial()
        c.tu = "src/main/main.c"
        refused(c)
        c = trial()
        c.funcs = {**funcs, r["va"]: dict(funcs[r["va"]], range_conflicts=["0040b18e"])}
        refused(c)
        self.assertEqual(protect(comparison(E, compile_tu(E, src), cls=cls))[READER]["status"], "STRICT")

    def test_sdk(self):
        keyboard = sdk.build(sdk.KEYS)
        mouse = sdk.build(sdk.MOUSE)
        for label, p in ((sdk.KEYS, keyboard), (sdk.MOUSE, mouse)):
            print(label, hex(p.header), len(p.payload), len(p.sites), sha256_bytes(p.payload))
        self.assertEqual(sdk.verify(img, funcs, sdk.KEYS), 0x485b60)
        with self.assertRaisesRegex(ValueError, r"differences \[10, 26, 42, 58, 74, 90, 106\]"):
            sdk.verify(img, funcs, sdk.MOUSE)
        self.assertEqual([(mouse.payload[i], img.read_va(mouse.base+i, 1)[0])
                          for i in range(10, 112, 16)], [(255, 0)]*7)
        for lib in sdk.PINS:
            with self.assertRaisesRegex(ValueError, "archive pin"):
                sdk.archive(lib, (sdk.LIB/lib).read_bytes()[:-1])
        with patch.object(img, "relocs", return_value=img.relocs()+[(0x46eb62, 3)]):
            with self.assertRaisesRegex(ValueError, "incoming"):
                sdk.verify(img, funcs, sdk.KEYS)
        # Parser controls beneath the archive pin. Alter a relocation, its
        # symbol, an addend or the PUBLIC offset independently.
        unpack = sdk.archive
        for offset in (4180+10, 4180+4, 4180+8, 60, 6750+4*18+8):
            def corrupted(name, blob):
                result = unpack(name, blob)
                if name == "dinput.lib":
                    data = bytearray(result["dilib2.obj"])
                    data[offset] ^= 16 if offset == 4190 else 1
                    result["dilib2.obj"] = bytes(data)
                return result
            with patch.object(sdk, "archive", corrupted), self.assertRaises((ValueError, KeyError)):
                sdk.build(sdk.KEYS)

        def bad_span(payload, sites=keyboard.sites):
            with self.assertRaises(ValueError):
                sdk.check_span(img, "AUTO", keyboard.base, payload, sites)
        for off in (0, 1000, 4096, 4116):
            b = bytearray(keyboard.payload)
            b[off] ^= 1
            bad_span(b)
        for bad in (keyboard.sites[1:], keyboard.sites+(keyboard.base,),
                    keyboard.sites+(keyboard.base-1,)):
            bad_span(keyboard.payload, bad)
        # Test duplicate, missing, crossing and extra entries in observations.
        reloc = img.relocs()
        for bad in (reloc+[(keyboard.base, 3)], reloc+[(keyboard.base-1, 3)],
                    reloc+[(keyboard.base+5, 3)], [r for r in reloc if r[0] != keyboard.base]):
            with patch.object(img, "relocs", return_value=bad):
                bad_span(keyboard.payload)
        for va, raw in {**keyboard.guids, **mouse.guids}.values():
            with self.assertRaises(ValueError):
                sdk.check_span(img, "DGROUP", va, bytes([raw[0]^1])+raw[1:], ())
        with self.assertRaisesRegex(ValueError, "competing owner"):
            sdk.verify(img, {**funcs, keyboard.base: {"end": "00484b64"}}, sdk.KEYS)

    def test_input(self):
        mod = compile_tu(W)
        r = protect(comparison(W, mod))[INPUT]
        show("input stock", r)
        self.assertEqual(r["status"], "RELOC_NORMALIZED")
        self.assertEqual(r["missing"], ["0046eb28 _c_dfDIMouse", "0046eb62 _c_dfDIKeyboard"])
        self.assertTrue(r["fields_valid"])
        self.assertEqual([(u["name"],u["relative"],u["addend"]) for u in r["unbound"]],
                         [(sdk.MOUSE,False,0), (sdk.KEYS,False,0)])
        # Only the successful proof may supply a binding to the scratch comparator.
        db = deepcopy(stock)
        db[sdk.KEYS] = sdk.verify(img, funcs, sdk.KEYS)
        db.kinds[sdk.KEYS] = "data"
        db.status[sdk.KEYS] = "lib"
        key_only = protect(comparison(W, mod, db))[INPUT]
        show("input keyboard only", key_only)
        self.assertEqual(key_only["status"], "RELOC_NORMALIZED")
        self.assertEqual(key_only["missing"], ["0046eb28 _c_dfDIMouse"])
        # Conditional byte diagnostic only. Never return an unproven mouse binding.
        predicted = bytearray(key_only["got"])
        struct.pack_into("<I", predicted, 0x46eb28-r["va"], sdk.build(sdk.MOUSE).header)
        self.assertEqual(predicted, r["want"])
        print("input conditional code only", sha256_bytes(predicted))
        db[sdk.KEYS] += 4
        self.assertEqual(protect(comparison(W, mod, db))[INPUT]["status"], "DIFF")

    def test_main(self):
        mod = compile_tu(M)
        patches = oracle_patches.reviewed(img, HERE/"oracle_patches.json")
        self.assertEqual(patches, {0x402945: b"\xe8"})
        self.assertIsNone(protect(comparison(M, mod, place=False))[MAIN]["va"])
        c = comparison(M, mod)
        r = protect(c)[MAIN]
        show("main stock placed", r)
        self.assertEqual(len(r["missing"]), 6)
        c = comparison(M, mod)
        c.patches = patches
        self.assertEqual(protect(c)[MAIN]["status"], "DIFF")

        catalog = symbols.amend(symbols.load(), load_json(HERE/"main.amend.json"), img, funcs, state)
        db = symbols.bindings(img, funcs, state, catalog=catalog)
        # Compare today's actual object under the three proposed spelling correspondences.
        aliases = deepcopy(db)
        for old, new in (("gfx_init_", "alloc_screen_"), ("load_archive_", "options_init_binfile_"),
                         ("_hardware_missing", "_is_software_device")):
            symbols.bind(aliases, old, db[new])
            aliases.kinds[old], aliases.status[old] = db.kinds[new], db.status[new]
        raw = protect(comparison(M, mod, aliases, place=False))[MAIN]
        show("main current object with diagnostic names", raw)
        self.assertFalse(raw["missing"])
        self.assertEqual([(i, x, y) for i, (x, y) in enumerate(zip(raw["got"], raw["want"])) if x != y],
                         [(0x219, 0xe8, 0xb8)])
        src = stage(M, HERE/"main.patch")
        staged = compile_tu(M, src)
        c = comparison(M, staged, db, place=False)
        self.assertEqual(protect(c)[MAIN]["status"], "DIFF")
        c = comparison(M, staged, db, place=False)
        c.patches = patches
        result = protect(c)[MAIN]
        show("main proposed", result)
        self.assertEqual(result["got"], raw["got"])
        self.assertEqual((result["status"], result["restored_sites"]), ("STRICT_RESTORED", [0x402945]))
        self.assertFalse(gate.accepted([result]))
        self.assertIn((0x402946, "check_cd_", 0x479160), result["resolved"])
        self.assertEqual(len(result["resolved"]), 111)
        self.assertEqual(result["want"], img.read_va(0x40272c, 856))
        for bad in (dict(missing=["x"]), dict(got=raw["got"][:-1]+bytes([raw["got"][-1]^1])),
                    dict(resolved=[(0x402946,"check_cd_",0x479161)]),
                    dict(fields=raw["fields"]+[0x219])):
            self.assertFalse(oracle_patches.restored(dict(raw, **bad), patches))


if __name__ == "__main__":
    unittest.main(verbosity=2)
