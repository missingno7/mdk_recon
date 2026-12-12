# Pilot matching lane `popt`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/popt/` and `build/popt/`.

## Assignment
Options/menu cluster `..\mdksrc\main\optdispl.c`, `options.c`, `optload.c`, `optmenu.c`, `optperf.c` (anchors 00425940, 0042793C, 00428CFC, 00429730, 0042A8E0), region about 00425900..0042AB00 (60 functions, 21 KB). The config table at 004913D0 (research/external/godot_config_keys.csv) belongs here. Determine TU boundaries; reconstruct as many TUs as you can, smallest-first.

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
