# Task: transfer original names and types from the PS1 debug symbols to the PC primary oracle

Primary oracle: `assets\gog\MDKD3D.EXE` (PE, Watcom 11.0 C, register convention `-5r`). Canonical function
inventory: `config/functions.json` (read `docs/verification.md` for its format; VAs are hex; boundaries may still
get small corrections). Tools: `python tools/show.py VA` (disassembly), `tools/pe.py`.
PS1 evidence (read `research/ps1/REPORT.md` first): `research/ps1/functions.json` (987 functions, C++ mangled
names, params/locals, source file + line ranges), `globals.json`, `types.json` (311 structs, 15 enums),
`lines.json`, `sourcefiles.json` (`C:\psx\mdk\*.CPP`), extracted disc `extracted/ps1/` (SCPS_100.52 exe; MAIN.SYM
describes a slightly different resident build — overlays match with +8 shift, resident code in shifted runs).
PC evidence: assert/diagnostic calls pass `..\mdksrc\<dir>\<file>.c` and `__LINE__` (look at callers of the
memory/assert routines; `research/demo/lines.csv` shows the pattern), strings, call graph.
Other evidence (labels only, not original): `research/external/godot_functions.csv`, `godot_globals.csv`,
`godot_types.json`, `research/demo/correspondence.csv` (Aug-1996 DOS demo ↔ MDKD3D).
Your directory: `research/crosswalk/` only.

Goal: for as many MDKD3D functions/globals as possible, a candidate ORIGINAL name (from MAIN.SYM, demangled to
the C base name) with evidence and confidence; plus the original source file (TU) assignment; plus struct
layouts mapped to PC field usage.

Methods to combine (document which worked):
1. Anchor the PS1 SYM functions to the SCPS_100.52 code (resident shifted runs, overlays +8) so PS1 code bytes
   and string references per named function become available (MIPS disassembly via capstone).
2. Strings: diagnostic/error strings referenced by a named PS1 function and by a PC function.
3. Line numbers: PC assert `__LINE__` immediates per `..\mdksrc\...\X.c` vs PS1 line records of the same-stem
   `X.CPP` (chunks, traverse, tr_alcmd, fall_3d, allocenm, setupob, ...): the same source may keep the same
   (or consistently shifted) line numbers, which identifies functions AND gives PC function order inside TUs.
4. Call-graph propagation from anchors (callee/caller structure, argument counts, constants, field offsets).
5. Struct layouts: PS1 `alien_data`, `chunk`, `arena_struct`, `bullet_data` etc. vs PC field offsets used in
   matched functions (sizes may differ by platform: pointers 4 bytes both; PS1 lacks floats? check); compare with
   Godot's object size 0x32e, arena stride 0x466.
Do not force names: a name needs at least one strong independent signal (string, line, unique constant) or a
consistent call-graph position between two anchors. Platform-specific code (GPU/GTE on PS1, D3D/DirectX on PC)
has no counterpart; say so.

Outputs: `research/crosswalk/names.csv` (pc_va, pc_extent_end, ps1_name_mangled, c_name, ps1_file, ps1_lines,
pc_tu_path, confidence high/medium/low, evidence), `globals.csv`, `structs.json` (struct name, PS1 layout, PC
observed offsets, agreement), `tu_order.csv` (per TU path: functions in address order with line-number evidence),
`symbols_proposed.json` (only high-confidence rows, in the config/symbols.json schema described in
docs/verification.md, kind func/data, status "proposed"), and REPORT.md with method, coverage numbers and
counterexamples.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
