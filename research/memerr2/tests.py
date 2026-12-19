"""Run gate controls, omitting the subprocess that invokes the forbidden publish flag."""
import sys,unittest
from unittest.mock import patch
from lane import copies,dest,work
import gate
sys.path.insert(0,str(dest/"tools"))
import test_gate
assert test_gate.__file__.endswith("memerr2\\tools\\test_gate.py")
path=gate.tu_path
def candidate(tu):
    if tu in {"src/main/"+p.name for p in copies.glob("*.c")}:
        return copies/tu.split("/")[-1]
    return path(tu)
test_gate.Proof.test_publication_guard=unittest.skip("spawns promote with publish flag")(test_gate.Proof.test_publication_guard)
with patch.object(gate,"tu_path",candidate):
    outcome=unittest.main(module=test_gate,verbosity=2,exit=False).result
    if len(sys.argv)==1: assert test_gate.Proof.pilots=={"switch","aggregate"}
    raise SystemExit(not outcome.wasSuccessful())
