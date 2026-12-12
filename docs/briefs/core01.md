# Matching lane `core01`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core01/` and `build/core01/` (set `$env:MDK_SCRATCH='build/core01'`).

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries and names are proposals — confirm or correct them with evidence, report corrections):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| bni | - | 00404540 | 00404684 | 10 | 324 | medium | Directory scan and BNI loading share 4d3a40 per palloc. |
| debug | - | 0040a2d0 | 0040a452 | 8 | 386 | medium | debug.err and file error cluster. DOS 15690 onward. Clean aligned transition without fill. |
| intro | ../mdksrc/main/intro.c | 004217a0 | 004218f8 | 3 | 344 | high | Three functions between fills with intro paths. |
| loadbsp | - | 00422900 | 00422a03 | 1 | 259 | low | World parser used during arena loading. DOS loadbsp is a possible stem only. |
| loadmto | - | 004232b0 | 004235c0 | 8 | 784 | medium | MTO overlay loader and file state. No fill before pmem start. |
| opthelp | - | 00425e70 | 00426045 | 4 | 469 | high | popt HELP resources and CONST. |
| optutil | - | 0042c010 | 0042c53d | 15 | 1325 | medium | Shared ARROW and SND_PUSH menu primitives used across save and sound. |
| processor | - | 0042db70 | 0042de59 | 2 | 745 | medium | CPU vendor strings and local probe. |
| password_shift | - | 0042e060 | 0042e0f3 | 1 | 147 | medium | Reverse traversal with rotating letter and digit offsets. Used by password and main. |
| setup_stub | - | 00430ce0 | 00430ce7 | 1 | 7 | low | Empty seven-byte function between fills called by main and airstrike. |
| strmatch | - | 0043a040 | 0043a112 | 4 | 210 | high | Four short routines in PS1 string match order. |
| timer | - | 0043a120 | 0043a7d5 | 10 | 1717 | medium | Frame timer calls time service. VOID and debug display tail lack aligned break. |
| trig | - | 00440220 | 004402fe | 5 | 222 | medium | atan2 and sine family. Contiguous floating constants. |

If a TU in this list was already reconstructed in a pilot lane (`candidates/{pmem,pgif,palloc,psnd,popt,prdb}/`), skip it and say so. Goal: as many functions STRICT (closed or with clearly evidenced bindings) as possible, readable genuine source, full TU files in address order, and a report per the worker brief. Prefer completing whole TUs (all functions, data and CONST layout) over partial coverage of many.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
