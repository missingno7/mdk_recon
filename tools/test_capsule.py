"""Run with python -B tools/test_capsule.py from the repository root."""
import contextlib
import io
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import capsule
import compare
import loop
import parked


class CapsuleTests(unittest.TestCase):
    def test_determinism(self):
        by_name = capsule.generate("tr_pick")
        self.assertEqual(by_name, capsule.generate("0x46c440"))
        self.assertIn("switch 0046d448..0046d478 12 HIGHLOW", by_name)
        self.assertIn(' "DANT_2"', by_name)
        self.assertIn("0x46c448 ~ 0x3a830 low", by_name)
        self.assertNotIn("0046d448..0046d478 48 function", by_name)
        self.assertEqual(by_name.count("\n### "), 15)
        self.assertIn("DAMP_HandlePickups(void)/high", by_name)

    def test_real_input_staleness(self):
        folder = capsule.ROOT / "build/capsule"
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as temp, patch.dict(os.environ, MDK_SCRATCH=temp):
            path = Path(temp)/"packet.md"
            path.write_bytes(capsule.generate("draw_tri").encode())
            with patch.object(sys, "argv", ["capsule", "0040e770", "--check", str(path)]), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(capsule.main(), 0)
                attempt = Path(temp)/"attempts.jsonl"
                attempt.write_text('{"va":"0040e770","lane":"test","hyp":"control",'
                                   '"verdict":"open","result":"changed"}\n', encoding="utf-8")
                self.assertEqual(capsule.main(), 1)
                new = capsule.generate("draw_tri")
                self.assertIn("control -> changed", new)
                self.assertNotEqual(path.read_bytes().split(b"-->")[0], new.encode().split(b"-->")[0])

    def test_scope_and_sites(self):
        for name in ("keys", "draw_tri", "tr_pick"):
            c = capsule.Capsule(capsule.select(name))
            for v in c.vas:
                text = "\n".join(c.assembly(v))
                refs = [int(r["site"],16)-v for r in c.x.references(v)]
                self.assertEqual(refs, [int(s,16) for s in re.findall(r"@([a-f0-9]+)[:=]", text)])
                self.assertTrue(set(re.findall(r"\bL[\da-f]+\b", text))
                                <= set(re.findall(r"\b(L[\da-f]+):", text)))
            if name == "keys":
                self.assertIn("*491174->491154", "\n".join(c.data()))
            if name == "draw_tri":
                types = "\n".join(c.types_and_prototypes())
                self.assertIn("PS1 Point3D2D[24]", types)
                self.assertIn("PS1 TexUV[8]", types)
                self.assertNotIn("KeyInfo", types)
                self.assertNotIn("FLIC", types)
        with self.assertRaises(ValueError):
            capsule.select("0046c448")  # not the first entry
        self.assertIn("HELD", "\n".join(capsule.Capsule(capsule.select("pixel_remap")).inventory()))


class LoopTests(unittest.TestCase):
    def test_diagnostic_only(self):
        for want, got, expected in (("8b45fc", "8b45f8", "STACK-SLOTS"),
                                    ("89c1", "89c2", "HOMES"),
                                    ("89c1", "01c1", "SAME-SIZE")):
            row = dict(name="test_", status="DIFF", va=0x400000, size=len(got)//2, missing=[],
                       problems=[], want=bytes.fromhex(want), got=bytes.fromhex(got))
            rows = [row] * 70
            records = compare.receipt(rows)
            self.assertEqual(parked.classify(records[0]), expected)
            args = SimpleNamespace(first=100, src="test.c", tu="src/main/test.c")
            out = loop.summary(rows, {"rows": records}, lambda _: "", args, Path("."))
            self.assertLessEqual(len(out.splitlines()), 60)
            self.assertIn(">", out)
            self.assertEqual(row["got"].hex(), got)
            self.assertEqual(row["status"], "DIFF")

    def test_known_mismatch_ahead_of_unknown(self):
        row = dict(want=b"abc", got=b"?bx", unknown=[0])
        self.assertEqual(loop.first_difference(row), 2)
        row["got"] = b"?bc"
        self.assertEqual(loop.first_difference(row), 0)


if __name__ == "__main__":
    unittest.main()
