# Pilot matching lane `palloc`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/palloc/` and `build/palloc/`.

## Assignment
MDKD3D range 00403CF8..00405400: `..\mdksrc\main\abortcon.c` (anchor 00403CF8), `..\mdksrc\share\allocenm.c` (anchors 00404080, 00404188), start of `..\mdksrc\main\chunks.c` (anchor 00404C94; PS1 has CHUNKS.CPP and ALLOCENM.CPP with original names, types and line numbers — use them). Reconstruct abortcon.c and allocenm.c fully; start chunks.c if time allows.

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
