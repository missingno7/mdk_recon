# Matching lane `render07`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/render07/` and `build/render07/` (set `$env:MDK_SCRATCH='build/render07'`).

Accepted state: `src/` (published TUs), `src/include/*.h` shared headers (use them; extend only in your lane copy and report proposed header additions), `recovery.json`. Register/stack-slot residue: use the allocator tracer (docs/codegen_rules.md, research/stackslots/REPORT.md). Note: some code in the image is not Watcom (the movie library is MSVC 4.2, docs/questions.md Q8) — if a TU looks foreign-compiled or hand-written assembly, report the evidence instead of forcing C.

Keep your context small: read files in bounded ranges, prefer `--json`/summary output, do not dump large disassembly into the conversation (write it to build/ and grep).

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries/names are proposals — confirm or correct with evidence):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| drawbsp | - | 0040b7f0 | 0040d6b2 | 14 | 7850 | high | Seven early BSP routines precede visibility switch and PS1 shatter series. Same sibling offsets. |

Goal: whole TUs (all functions, CONST/_DATA/_BSS) STRICT with readable genuine source; report per the worker brief, including a promote dry-run with `--imply --placements`. End your report with a line `YIELD: <dry-run STRICT functions>/<total> functions, <bytes>/<total> bytes`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
