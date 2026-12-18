"""python -B tools/test_playbuild.py   Link a tiny fixture without running it."""
import tempfile
import unittest
from pathlib import Path

import playbuild
from common import dump_json, load_json


class PlayBuildTest(unittest.TestCase):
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
