Correction from the supervisor, important for your feasibility and plan sections: another lane found that
tr_alcmd.c is very likely compiled **without optimisation**. `local_to_world` (0045d770) is STRICT only under the
`debug` profile in config/toolchain.json (`-d2 -od`, otherwise the base flags); under the base profile the oracle's
argument spills to the frame ([ebp-0x24]...) are absent. Evidence: candidates/vm01a/REPORT.md, docs/questions.md
Q9. Reproduce: `python -B tools/loop.py candidates/vm01a/tr_alcmd.c --tu src/main/tr_alcmd.c --placements
candidates/vm01a/tr_alcmd.placements.json --profile debug` (set $env:MDK_SCRATCH to your build/vm dir).

Please:
1. Confirm or refute it with one-axis probes on tcmd_alien itself: frame and prologue, variable homes, whether
   expressions are re-loaded from the frame per statement. Discriminate -od vs -d1 vs -d2 if the bytes allow.
2. Re-base the feasibility analysis and plan on the confirmed profile. With -od there's no register allocation
   or rough sort, and matching should be largely statement-by-statement. Re-estimate cost: which stages can now
   run at astra medium?
3. Keep everything else in your brief. Same final-answer contract.
