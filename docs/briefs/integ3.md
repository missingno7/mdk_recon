# Integration round 3: publish wave 2 (you are the designated integrator)

Same authorization and constraints as rounds 1-2 (read `docs/briefs/integ1.md` and `build/integ2/REPORT.md`;
no commits; no tool edits — report tool problems). Accepted state now: 323 STRICT / 51 TUs (verify.py).

Inputs, in this order:
1. Lane candidates: `candidates/{core02,core06,core08,core09,core10,core11,core13,core17,core21,platform01,render01}`
   (each has REPORT.md, dry-run receipts, proposed header additions). core17 extends canonical `src/main/main.c`
   and `src/share/gifread.c`; never lose an accepted function.
2. Stack-slot patches `research/stackslots/patches/{core14-fan,core05-streamer,prdb-endlev}.diff` against the
   corresponding canonical TUs (fan.c, streamer.c, endlev.c), review for authenticity and apply if they promote.
3. Source review as in previous rounds (authenticity, shared headers in src/include, dedupe, pack(1), assert lines,
   inferred-path header comments). For names: prefer `research/mac/pc_names.csv` high-confidence Mac originals for
   *newly published* functions (record replaced DB names); do not mass-rename existing ones (a separate pass will).
4. Review every data placement and callee hypothesis the dry runs rely on; reject steering.
5. Known exclusions: WinMain 00402945 is a no-CD patch site in the oracle (docs/questions.md Q1) — leave it
   unaccepted, keep the genuine `call check_cd` in source. movie01 is MSVC-compiled (Q8) — do not publish.
6. Merge lane attempt logs, run verify / symbols check / progress / test_gate, write `build/integ3/REPORT.md`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
