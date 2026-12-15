import shutil
"""Real WLINK replay and candidate-only negative controls. Run with python -B."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idata
import pe
from common import TOOLS_DIR, dump_json, load_json


class ImportSection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.w, cls.work = idata.setup()
        order = load_json(idata.RESEARCH / "order.json")
        cls.seq = [(x["symbol"], x["dll"]) for x in order["resolution"]]
        cls.libs = [TOOLS_DIR / p for p in order["libraries"]]
        cls.start = order["transfer"]
        cls.candidate = idata.clean_link(cls.w, cls.work, cls.seq, cls.libs, cls.start)
        cls.primary = pe.load("mdkd3d")
        cls.controls = {}
        print("Controls in", cls.work)

    @classmethod
    def tearDownClass(cls):
        dump_json(cls.work / "controls.json", cls.controls)
        if all(v.get("match") is not None for v in cls.controls.values()):
            shutil.rmtree(cls.work, ignore_errors=True)

    def check(self, image, expected=False):
        result = idata.compare(image, self.primary, self.start)
        self.controls[self._testMethodName] = {
            k: result[k] for k in ("match", "idata_equal", "thunks_equal", "targets_verified",
                                   "auto_equal", "errors")}
        self.assertEqual(result["match"], expected)
        return result

    def flip(self, off):
        data = bytearray(self.candidate.data)
        data[off] ^= 1
        return pe.PE(bytes(data))

    def test_positive(self):
        r = self.check(self.candidate, True)
        self.assertEqual((r["idata_equal"], r["auto_equal"], r["targets_verified"]), (3584, 654, 109))

    def test_trace_drift(self):
        order = load_json(idata.RESEARCH / "order.json")
        for delta in (-16, 1, 32):  # D34a: the diagnostic trace transfer may move
            dump_json(self.work / "order.json", dict(order, trace_transfer=order["trace_transfer"]+delta))
            self.assertTrue(idata.reviewed_order(self.work))
        live = dict(order, trace_transfer=order["trace_transfer"]+16)
        dump_json(self.work / "order.json", dict(live, trace_undefined=live["trace_undefined"]-1))
        self.assertTrue(idata.reviewed_order(self.work))  # D34b: the trace census may move
        dump_json(self.work / "order.json", dict(live, transfer=live["transfer"]+1))
        self.assertFalse(idata.reviewed_order(self.work))  # the clean link transfer may not
        dump_json(self.work / "order.json", dict(live, resolution=live["resolution"][::-1]))
        self.assertFalse(idata.reviewed_order(self.work))
        dump_json(self.work / "order.json", dict(live, libraries=live["libraries"][::-1]))
        self.assertFalse(idata.reviewed_order(self.work))
        moved = [dict(r, first=dict(r["first"], sites=[[s, o + 1] for s, o in r["first"]["sites"]]))
                 for r in live["resolution"]]
        dump_json(self.work / "order.json", dict(live, resolution=moved))
        self.assertTrue(idata.reviewed_order(self.work))  # D34d: site offsets inside a module may move
        ranked = [dict(r, first=dict(r["first"], module_rank=r["first"]["module_rank"] + 1))
                  for r in live["resolution"]]
        dump_json(self.work / "order.json", dict(live, resolution=ranked))
        self.assertFalse(idata.reviewed_order(self.work))  # the first module may not

    def test_reorder(self):
        seq = self.seq.copy()
        seq[0], seq[1] = seq[1], seq[0]
        changed = idata.clean_link(self.w, self.work, seq, self.libs, self.start, "reorder")
        self.assertTrue(self.check(changed)["byte_diffs"])

    def test_wrong_hint(self):
        _, rows = idata.import_table(self.candidate)
        off = self.candidate.rva_to_off(next(iter(rows.values()))["name_rva"])
        r = self.check(self.flip(off))
        self.assertEqual(r["regions"]["hints_and_names"]["equal"], 1939)
        self.assertIn("hint", r["errors"][0])

    def test_missing_fill(self):
        # Exclude the fill from SizeOfRawData. Zeros beyond the section must earn nothing.
        img = self.candidate
        index = img.sections.index(img.section(".idata"))
        data = bytearray(img.data)
        struct.pack_into("<I", data, img.sec_table_off+40*index+16, img.dirs[1][1])
        r = self.check(pe.PE(bytes(data)))
        self.assertEqual(r["idata_equal"], 3103)
        self.assertEqual(r["regions"]["fill"]["equal"], 0)
        self.assertTrue(all(d["actual"] is None for d in r["byte_diffs"]))

    def test_bad_iat(self):
        _, rows = idata.import_table(self.candidate)
        off = self.candidate.rva_to_off(next(iter(rows.values()))["iat_va"] - self.candidate.image_base)
        self.assertIn("ILT/IAT", self.check(self.flip(off))["errors"][0])

    def test_wrong_target(self):
        off = self.candidate.rva_to_off(self.start+2-self.candidate.image_base)
        r = self.check(self.flip(off))
        self.assertEqual((r["idata_equal"], r["targets_verified"], r["auto_equal"]), (3584, 108, 653))

    def test_relocation(self):
        img = self.candidate
        pos = img.rva_to_off(img.dirs[5][0])
        page, = struct.unpack_from("<I", img.data, pos)
        self.assertEqual(page, (self.start-img.image_base) & ~4095)
        self.assertIn("HIGHLOW", self.check(self.flip(pos+8))["errors"][0])


if __name__ == "__main__":
    unittest.main(verbosity=2)

