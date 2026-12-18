"""python -B tools/test_playbuild.py   Link a tiny fixture without running it."""
import re
import tempfile
import unittest
from pathlib import Path

import playbuild
import pe
from common import dump_json, load_json


class PlayBuildTest(unittest.TestCase):
    def test_field_views(self):
        playbuild.OUT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=playbuild.OUT) as tmp:
            root = Path(tmp)
            work = root / "out"
            (root / "src/movie").mkdir(parents=True)
            (root / "play").mkdir()
            dump_json(root / "recovery.json", {"tus": {}})
            inputs = load_json(playbuild.idata.RESEARCH / "inputs.json")
            inputs["sources"] = {"src/main.c": {"first": 0}}
            (root / "src/main.c").write_text(
                "unsigned timer[2] = {1, 42};\n"
                "extern unsigned ticks; extern char mode;\n"
                "int __stdcall WinMain(void *a, void *b, char *c, int d) { return ticks + mode; }\n",
                encoding="ascii")
            (root / "src/movie/movie.c").write_text("int movie_open_context;\n", encoding="ascii")
            (root / "play/storage.c").write_text("char state[4];\n", encoding="ascii")
            views = root / "play/views.c"
            source = ("extern unsigned timer[2]; extern char state[4];\n"
                      "struct View { void *p; unsigned offset; };\n"
                      "struct View view_ticks = {&timer[1], 4}, view_mode = {&state[3], 3};\n")
            views.write_text(source, encoding="ascii")
            self.assertEqual(playbuild.build(root, work, inputs), 0)
            report = (work / "MDKD3D.MAP").read_text(encoding="latin-1")
            symbols = {n: int(a, 16) for a, n in re.findall(r"^([0-9a-f]{8})[+* ] +(\w+)$", report, re.M)}
            self.assertEqual(symbols["_ticks"], symbols["_timer"] + 4)
            self.assertEqual(symbols["_mode"], symbols["_state"] + 3)
            self.assertNotIn("_view_ticks", symbols)
            image = pe.PE((work / "MDKD3D.EXE").read_bytes())
            self.assertEqual(image.u32_va(symbols["_ticks"]), 42)
            self.assertEqual(image.read_va(symbols["_mode"], 1), b"\0")

            views.write_text(source.replace("state[3], 3", "state[3], 2"), encoding="ascii")
            with self.assertRaisesRegex(ValueError, "field offset drift"):
                playbuild.build(root, work, inputs)
            self.assertFalse((work / "MDKD3D.EXE").exists())

    def test_overlay_and_unresolved(self):
        playbuild.OUT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=playbuild.OUT) as tmp:
            root = Path(tmp)
            work = root / "out"
            (root / "src/movie").mkdir(parents=True)
            (root / "play").mkdir()
            dump_json(root / "recovery.json", {"tus": {}})
            inputs = load_json(playbuild.idata.RESEARCH / "inputs.json")
            inputs["sources"] = {"src/main.c": {"first": 0}}
            (root / "src/main.c").write_text(
                "extern int play_value;\n"
                "int __stdcall WinMain(void *a, void *b, char *c, int d) { return play_value; }\n",
                encoding="ascii")
            (root / "src/movie/movie.c").write_text("int movie_open_context;\n", encoding="ascii")
            overlay = root / "play/storage.c"
            overlay.write_text("int play_value = 1;\n", encoding="ascii")
            self.assertEqual(playbuild.build(root, work, inputs), 0)
            self.assertTrue((work / "MDKD3D.EXE").is_file())
            self.assertIn("play/storage.c", load_json(work / "build.json")["draft_units"])

            overlay.unlink()
            self.assertEqual(playbuild.build(root, work, inputs), 1)
            self.assertEqual((work / "unresolved.txt").read_text().splitlines(), ["_play_value"])
            self.assertFalse((work / "MDKD3D.EXE").exists())


if __name__ == "__main__":
    unittest.main()
