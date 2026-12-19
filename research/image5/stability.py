"""Repeat protected compiles after staging. No changes to the ledger."""
import sys
import dry_run as dry
dry.setup(True)
import stable
from common import load_json

if __name__=="__main__":
    failed = []
    for t in load_json(dry.bundle/"manifest.json")["files"]:
        if t.startswith("src/"):
            runs = 40 if t.endswith(".c") else 2
            sys.argv = ["stable.py",t,str(dry.tree/t),"--runs",str(runs),"--jobs","5"]
            if stable.main():
                failed.append(t)
    assert not failed,failed
