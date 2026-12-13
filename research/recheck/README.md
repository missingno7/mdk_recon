# Free re-check of all lane candidates after integration round 4 (2026-12-13)

Every candidates/<lane>/<tu>.c whose TU still had unaccepted bytes was compiled with its own placements via
tools/loop.py under the round-5 rules (recheck.py, results in recheck.csv). Negative result: no candidate has
more dry STRICT functions than the accepted ledger, except vm01a/tr_alcmd (10 vs 0), which is blocked on proof
(debug-segment references and the interpreter's constant pool). The remaining residue in the old lanes is real
DIFF, not proof; it goes to the permuter queue (build/permq2.sh, from build/integ4/queue.csv) and then to lean
lanes.
