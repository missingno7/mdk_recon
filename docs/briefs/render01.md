# Matching lane `render01`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/render01/` and `build/render01/` (set `$env:MDK_SCRATCH='build/render01'`).

Accepted state exists now: `src/` (published TUs), `src/include/*.h` shared headers (use them; extend only in your lane copy and report proposed header additions), `recovery.json`. Callees already accepted bind automatically.

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries/names are proposals — confirm or correct with evidence):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| draw_scan | - | 0040e720 | 0040e765 | 1 | 69 | medium | Surface lock pair and 45d8c0 pixel routine. |
| fade | - | 004148b0 | 004149ab | 3 | 251 | medium | Palette calls to 47070c and clock-based fade. |
| gfx_fade | - | 00416f80 | 0041744c | 8 | 1228 | medium | Palette ramp and flash family uses 47070c and 470af8. |
| gfx_rect | - | 0041f4a0 | 0041f62d | 4 | 397 | medium | Surface lock and palette conversion family after traverse. Used for loading and menus. |
| picture_frame | - | 0042d9c0 | 0042db64 | 2 | 420 | low | Texture frame helper pair called by VM. 42dadc only called by 42d9c0. |
| palette | - | 004701d0 | 00470b37 | 15 | 2407 | medium | Colour packers used by DirectDraw plus palette setters and getter. |

Goal: whole TUs (all functions, CONST/_DATA/_BSS layout) STRICT with readable genuine source; report per the worker brief, including a promote dry-run with `--imply --placements`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
