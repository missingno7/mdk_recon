"""Use the image.py Q11 path convention for memerr and stage just the D51 input."""
import os
import runpy
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

os.environ["MDK_SCRATCH"] = "build/memerr"
sys.path.insert(0,"tools")
import cc
import common
import funcmap

cc.INFRA = common.scratch()
cc.tempfile = SimpleNamespace(TemporaryDirectory=lambda prefix, dir:
                             tempfile.TemporaryDirectory(prefix="",dir=dir))
copies = Path("candidates/memerr")
dest = Path("research/memerr")

def review(path):
    value = common.load_json(path)
    if path == funcmap.UNCALLED_REVIEWS:
        entry = common.load_json("build/p4/d51/mem_entry.json")
        assert value["entries"].setdefault("00424540",entry) == entry
    return value

def stage_review():
    funcmap.load_json = review

if __name__ == "__main__":
    sys.argv.pop(0)
    assert sys.argv[0] in ("tools/keep.py","tools/stable.py")
    stage_review()
    runpy.run_path(sys.argv[0],run_name="__main__")
