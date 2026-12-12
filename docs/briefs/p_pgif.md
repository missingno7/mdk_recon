# Pilot matching lane `pgif`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/pgif/` and `build/pgif/`.

## Assignment
`..\mdksrc\share\gifread.c` (anchor 0041F8A8; region about 0041F800..00420400) and `..\mdksrc\share\loadmats.c` (anchors 00422C00..0042325C; region about 00422B00..00423400). The Aug-1996 demo has gifread.c with assert line numbers 128,129,130,299 vs retail 124,125,126,295 (see research/demo/REPORT.md) — use the demo code (research/demo/MDKDEMO.asm.txt, correspondence.csv) as the unoptimized reference for statement order.

This is a PILOT: besides matching as many functions STRICT as you can, the deliverable is knowledge: which Watcom 11.0 source patterns reproduce which code, where the profile deviates (per-TU flags?), what slowed you down in the tools/workflow, and concrete suggestions. Put those in REPORT.md under 'Codegen facts' and 'Workflow friction'.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
