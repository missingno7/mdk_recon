# Matching lane `render04`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/render04/` and `build/render04/` (set `$env:MDK_SCRATCH='build/render04'`).

Accepted state: `src/` (published TUs), `src/include/*.h` shared headers (use them; extend only in your lane copy and report proposed header additions), `recovery.json`. Register/stack-slot residue: use the allocator tracer (docs/codegen_rules.md, research/stackslots/REPORT.md). Note: some code in the image is not Watcom (the movie library is MSVC 4.2, docs/questions.md Q8) — if a TU looks foreign-compiled or hand-written assembly, report the evidence instead of forcing C.

Keep your context small: read files in bounded ranges, prefer `--json`/summary output, do not dump large disassembly into the conversation (write it to build/ and grep).

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries/names are proposals — confirm or correct with evidence):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| blit_scale | - | 00404690 | 00404aff | 2 | 1135 | medium | Two scaled dimension routines between BNI and chunk prefix. Surface lock calls. |
| drawobj | - | 0040daf0 | 0040e71f | 13 | 3119 | high | PS1 vertex stack sequence and local polygon callers. Eleven sibling hits grouped early in 3DFX. |
| float_raster_wrap | - | 00415540 | 00415614 | 1 | 212 | low | Unreferenced x87 wrapper calls 40f9c0. Function isolated by zero fill. |
| ddraw | - | 00473d10 | 0047448c | 7 | 1916 | high | DirectDraw creation and surface locking. Includes first two stubs called by gfx_rle. |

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
