"""DIAGNOSTIC ONLY (lane bind1): tools/keep.py gate for one copy with the gate's text scan switched off for that
copy, to learn whether the data proof of a refused table would pass. Prints what the scan refuses first.

  python research/bind1/gate_nopolicy.py src/main/fall_3d.c candidates/bind1/policy/fall_3d.c
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
os.chdir(ROOT)

import cc      # noqa: E402
import gate    # noqa: E402
import keep    # noqa: E402

tu, copy = sys.argv[1], Path(sys.argv[2]).resolve()
sys.path.insert(0, str(ROOT/"research"/"bind1"))
import nopolicy  # noqa: E402

real = nopolicy.install(gate, [copy])
print("text scan refuses:", real(copy) or "nothing")
cc.install(cc.profile()["install"])
lost, notes = keep.gate_check(tu, str(copy))
for line in notes:
    print("   ", line)
for line in lost:
    print("LOST", line)
print(f"{tu}: {'every accepted function STRICT' if not lost else 'NOT kept'} (diagnostic, scan skipped)")
