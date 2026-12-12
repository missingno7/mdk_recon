# Pilot matching lane `prdb`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/prdb/` and `build/prdb/`.

## Assignment
`..\mdksrc\share\readbin.c` (anchor 0042E100) and `..\mdksrc\main\savegame.c` (anchors 0042EBDC, 0042ED40; 'Mismatch Version on Save File'), region about 0042E000..0042EE00; plus `..\mdksrc\main\demo.c` and `endlev.c` (anchors 0040A51C, 0040A9E0; region 0040A500..0040AD00). The toolchain lane already reproduced 0042EBB0..0042EBDC (relativeOffset/absoluteOffset) and 0042ED14 (putBuffer) — see research/toolchain/probes.c.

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
