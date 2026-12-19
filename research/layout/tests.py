"""Run the order, BSS and initialized-data controls after dry_run.py."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

import dry_run as dry
import cc
import idata


def main():
    root = dry.tree
    sys.path.insert(0, str(root/"tools"))
    import object_data
    import gate
    import promote
    import symbols
    assert Path(object_data.__file__) == root/"tools/object_data.py"
    assert gate.object_data is object_data
    cc.INFRA = idata.BUILD_DIR = dry.work
    cc.tempfile = SimpleNamespace(TemporaryDirectory=dry.private)
    object_data.ROOT = gate.ROOT = idata.ROOT = root
    gate.SRC = promote.SRC = idata.SRC = root/"src"
    idata.RESEARCH = root/"research/idata1"
    symbols.LEDGER = root/"recovery.json"
    symbols.DATABASE = root/"config/symbols.json"
    sys.path.insert(0, str(root/"tools"))
    import test_gate
    import test_idata
    assert Path(test_gate.__file__).parent == root/"tools"
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite([
        loader.loadTestsFromName("Proof.test_d54_order", test_gate),
        loader.loadTestsFromTestCase(test_gate.BSSProof),
        loader.loadTestsFromTestCase(test_gate.DataTables),
        loader.loadTestsFromTestCase(test_idata.ImportSection),
    ])
    outcome = unittest.TextTestRunner(verbosity=2).run(suite)
    if not outcome.wasSuccessful() or outcome.skipped:
        raise SystemExit(1)


if __name__=="__main__":
    main()
