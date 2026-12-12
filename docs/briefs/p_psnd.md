# Pilot matching lane `psnd`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/psnd/` and `build/psnd/`.

## Assignment
MDKD3D range 00402B24..00403CF8 (sound subsystem: DirectSound voices, 3D attenuation, SNI sample loading; labels sound_* exist in config/symbols.json; the demo has a `3d_sound.c` file name; WinMain-like code at 0040272C is NOT yours). Determine the TU(s) covering it (likely 3d_sound.c and maybe more), reconstruct them.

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
