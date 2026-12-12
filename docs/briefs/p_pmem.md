# Pilot matching lane `pmem`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/pmem/` and `build/pmem/`.

## Assignment
`..\mdksrc\main\mdkfopen.c` (anchor 004238C0) and `..\mdksrc\main\memblock.c` (anchor 004250B0), region about 00423800..00425300 (44 functions). Memory manager (magic 0x71625344, 'multiple initialization' error; demo MemInit at demo 0x2b71c ↔ retail 0x4247b8) and file opening. Determine exact TU boundaries and reconstruct.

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
