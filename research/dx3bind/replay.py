"""From repo root: python -I -B research/dx3bind/replay.py"""
from contextlib import contextmanager
import importlib.util
import os
from pathlib import Path
import secrets
import shutil
import site
import struct
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = ROOT/"build/dx3bind"
TOOLS = WORK/"tools"
TU, READER, VA = "src/share/wininput.c", "init_direct_input_", 0x46ea04
AT = {READER: VA}

# -I omits the user-installed Capstone dependency. Load just this package.
if not importlib.util.find_spec("capstone"):
    path = Path(site.getusersitepackages())/"capstone/__init__.py"
    spec = importlib.util.spec_from_file_location("capstone", path)
    sys.modules["capstone"] = module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
sys.path.insert(0, str(ROOT/"tools"))
import cc
import gate
import idata
import object_data
import symbols
from common import sha256_bytes, sha256_file


@contextmanager
def private_dir(prefix, dir):
    # D42 checks 42 ASCII characters. Shorten only the temporary leaf.
    path = dir / (prefix + secrets.token_hex(3))
    path.mkdir()
    try:
        yield str(path)
    finally:
        shutil.rmtree(path)


def setup():
    TOOLS.mkdir(parents=True, exist_ok=True)
    cc.INFRA = idata.BUILD_DIR = WORK
    os.environ["MDK_SCRATCH"] = str(WORK)
    cc.tempfile = SimpleNamespace(TemporaryDirectory=private_dir)


def compile_tu(state):
    entry = state["tus"][TU]
    mod, stamp = gate.compile_checked(ROOT/TU, TU, entry["profile"])
    if any(entry.get(k) != v for k,v in stamp.items()):
        raise ValueError("stock stamp changed")
    return mod


def stage():
    for name in ("gate.py", "compare.py"):
        shutil.copyfile(ROOT/"tools"/name, TOOLS/name)
    shutil.copyfile(HERE/"sdk.py", TOOLS/"dx3sdk.py")
    subprocess.run(["git", "apply", "--directory=build/dx3bind", str(HERE/"gate.patch")],
                   cwd=ROOT, check=True)
    def load(name):
        spec = importlib.util.spec_from_file_location(name, TOOLS/(name+".py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod
    sdk = load("dx3sdk")
    with patch.dict(sys.modules):
        load("compare")
        staged = load("gate")
    return sdk, staged


def setUpModule():
    global sdk, staged, state, img, funcs, db, mod
    setup()
    sdk, staged = stage()
    state = symbols.ledger()
    img, funcs, db = gate.context(state)
    mod = compile_tu(state)
    print("ledger", sha256_file(ROOT/"recovery.json"))


def comparison(engine=None, obj=None):
    return (engine or staged).GateComparison(obj or mod, img, funcs, db, AT, TU)


def checked(engine, obj):
    entry = state["tus"][TU]
    rows = list(comparison(engine, obj).reports())
    engine.protect(entry["functions"], engine.accepted(rows), rows)
    engine.check_records(TU, entry["data"], object_data.obligations(rows, entry["functions"]), rows)
    row = next(r for r in rows if r["name"] == READER)
    print(row["status"], row.get("closure"), row["size"], len(row["resolved"]),
          row["missing"], row["problems"], sha256_bytes(row["got"]), flush=True)
    return row


def reader(c=None):
    return next(r for r in (c or comparison()).reports() if r["name"] == READER)


class Tests(unittest.TestCase):
    def test_gate(self):
        before = checked(gate, mod)
        self.assertEqual(before["status"], "RELOC_NORMALIZED")
        self.assertEqual(before["missing"], ["0046eb28 _c_dfDIMouse", "0046eb62 _c_dfDIKeyboard"])
        self.assertEqual([(u["name"],u["relative"],u["addend"]) for u in before["unbound"]],
                         [(sdk.MOUSE,False,0), (sdk.KEYS,False,0)])
        for obj in (mod, compile_tu(state)):
            r = checked(staged, obj)
            self.assertEqual((r["status"], r["size"], len(r["resolved"])), ("STRICT", 484, 38))
            self.assertEqual(r["got"], before["want"])
            self.assertTrue(r["fields_valid"] and not r["missing"])
            self.assertEqual(set(r["resolved"]) - set(before["resolved"]),
                             {(0x46eb28, sdk.MOUSE, 0x484b40), (0x46eb62, sdk.KEYS, 0x485b60)})
            self.assertEqual([d["name"] for d in r["dependencies"] if d["source"] == "dx3-format"],
                             [sdk.MOUSE, sdk.KEYS])
        print("pending", [d for d in r["dependencies"] if d["source"] in ("hypothesis","object-bss")])

    def test_scope(self):
        c = comparison()
        c.tu = "src/main/main.c"
        self.assertEqual(len(reader(c)["missing"]), 2)
        other = "other_reader_"
        renamed = [(other if n == READER else n, i, o, local) for n,i,o,local in mod.publics]
        with patch.object(mod, "publics", renamed):
            c = staged.GateComparison(mod, img, funcs, db, {other: VA}, TU)
            self.assertEqual(len(next(r for r in c.reports() if r["name"] == other)["missing"]), 2)
        verify = sdk.verify
        fixes = [f for f in mod.fixups if mod.target_name(f) in sdk.FORMATS]
        self.assertEqual(len(fixes), 2)
        for f in fixes:
            name = mod.target_name(f)
            with self.subTest(name=name):
                def shifted(image, inventory, label):
                    return verify(image, inventory, label) + (4 if label == name else 0)
                with patch.object(sdk, "verify", shifted):
                    self.assertEqual(reader()["status"], "DIFF")
                with patch.object(f, "self_rel", True):
                    self.assertEqual(reader()["status"], "DIFF")
                with patch.object(f, "loc", 13):
                    self.assertEqual(reader()["status"], "RELOC_NORMALIZED")
                data = mod.segments[f.seg].data
                try:
                    data[f.off] ^= 1
                    self.assertEqual(reader()["status"], "RELOC_NORMALIZED")
                finally:
                    data[f.off] ^= 1
                print(name, "refused wrong address, relative, LOC, addend")
        with patch.object(fixes[0], "target", fixes[1].target):
            self.assertEqual(reader()["missing"], ["0046eb28 "+sdk.KEYS])

    def test_archives(self):
        for lib in sdk.PINS:
            with patch.dict(sdk.PINS, {lib:"0"*64}), self.assertRaisesRegex(ValueError, "archive pin"):
                reader()
            with self.assertRaisesRegex(ValueError, "archive pin"):
                sdk.archive(lib, (sdk.LIB/lib).read_bytes()[:-1])
        unpack = sdk.archive
        for label in sdk.FORMATS:
            member = sdk.FORMATS[label][0]
            raw = unpack("dinput.lib", (sdk.LIB/"dinput.lib").read_bytes())[member]
            sym = struct.unpack_from("<I", raw, 8)[0]
            data, rel = struct.unpack_from("<II", raw, 80)
            # Retarget the first DIR32 to another valid symbol (Y axis or private array).
            swap = 10 ^ 9 if label == sdk.MOUSE else 8 ^ 7
            for offset, mask, why in [(sym+6*18+8,1,"COFF public"), (rel+10,16,"DIR32 offset"),
                                      (rel+4,swap,"DIR32 offset"), (rel+8,1,"DIR32 offset"),
                                      (data,1,"addend"), (data+10,1,"byte differences")]:
                def corrupt(name, blob):
                    result = unpack(name, blob)
                    if name == "dinput.lib":
                        obj = bytearray(result[member])
                        obj[offset] ^= mask
                        result[member] = bytes(obj)
                    return result
                with self.subTest(label=label, offset=offset), patch.object(sdk, "archive", corrupt):
                    with self.assertRaisesRegex(ValueError, why):
                        reader()
            print(label, "refused PUBLIC, duplicate DIR32, target, type, addend, payload")

    def test_placement(self):
        reloc = img.relocs()
        for label, (_, base, rows, site, _) in sdk.FORMATS.items():
            placed = sdk.build(label)
            print(label, hex(sdk.verify(img, funcs, label)), len(placed.payload),
                  len(placed.sites), sha256_bytes(placed.payload))
            for bad in (reloc+[(base,3)], reloc+[(base-1,3)], reloc+[(base+5,3)],
                        [r for r in reloc if r[0] != base], reloc+[(site,3)],
                        [r for r in reloc if r[0] != site]):
                with patch.object(img, "relocs", return_value=bad):
                    with self.assertRaisesRegex(ValueError, "HIGHLOW|incoming"):
                        reader()
            c = comparison()
            c.funcs = {**funcs, base: {"end": f"{base+4:08x}"}}
            with self.assertRaisesRegex(ValueError, "competing owner"):
                reader(c)
            member, _, count, field, device = sdk.FORMATS[label]
            with patch.dict(sdk.FORMATS, {label:(member,base+4,count,field,device)}):
                with self.assertRaisesRegex(ValueError, "incoming"):
                    reader()
            original = img.section_bytes
            with patch.object(img, "section_bytes", lambda s: original(s) + placed.payload):
                with self.assertRaisesRegex(ValueError, "nonunique placement"):
                    reader()
            for va, raw in placed.guids.values():
                with self.assertRaisesRegex(ValueError, "byte differences"):
                    sdk.check_span(img, "DGROUP", va, bytes([raw[0]^1])+raw[1:], ())
            for off in (0, rows*8, rows*16, rows*16+20):
                b = bytearray(placed.payload)
                b[off] ^= 1
                with self.assertRaisesRegex(ValueError, "byte differences"):
                    sdk.check_span(img, "AUTO", base, b, placed.sites)
            for sites in (placed.sites[1:], placed.sites+(base,), placed.sites+(base-1,)):
                with self.assertRaisesRegex(ValueError, "HIGHLOW"):
                    sdk.check_span(img, "AUTO", base, placed.payload, sites)
            print(label, "refused HIGHLOW controls, overlap, duplicate placement, GUIDs and spans")


if __name__ == "__main__":
    unittest.main(verbosity=2)
