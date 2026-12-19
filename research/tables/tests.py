"""Run gate controls on staged files. Never invoke the publication subprocess."""
import sys, unittest
from unittest.mock import patch
from lane import proposed,dest
import gate
sys.path.insert(0,str(dest/"tools"))
import test_gate
assert test_gate.__file__.endswith("tables\\tools\\test_gate.py")
paths = proposed()
original = gate.tu_path
def candidate(tu):
    return paths.get(tu) or original(tu)
test_gate.Proof.test_publication_guard = unittest.skip("invokes publication subprocess")(test_gate.Proof.test_publication_guard)
with patch.object(gate,"tu_path",candidate):
    outcome = unittest.main(module=test_gate,verbosity=2,exit=False).result
    if len(sys.argv)==1: assert test_gate.Proof.pilots=={"switch","aggregate"}
    raise SystemExit(not outcome.wasSuccessful())
