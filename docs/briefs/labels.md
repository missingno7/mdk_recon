# Task: consolidate external labels into a reviewed symbol proposal for MDKD3D

Inputs (read-only): `research/external/godot_functions.csv`, `godot_globals.csv`, `sdl_functions.csv`,
`sdl_globals.csv`, `claims.md`, `godot_config_keys.csv`, `research/demo/correspondence.csv`, the canonical
inventory `config/functions.json` (format: `docs/verification.md`), `python tools/show.py VA` for disassembly.
Your directory: `research/labels/` only.

1. Build `research/labels/labels.csv`: one row per MDKD3D VA with every candidate label from every source
   (godot ApplyNames func/data, godot notes, sdl, demo correspondence), its provenance class
   (`reconstructed-label`, `guessed`), and whether the VA is a canonical inventory function start (func) or lies in
   DGROUP/.bss (data). Flag VAs that are code interiors or synthetic VM case labels (exclude those).
2. Resolve conflicts: same VA with different names, same name on different VAs, labels contradicted by
   `research/external/claims.md`. Choose one working label per VA by a simple documented rule (prefer Godot
   ApplyNames over notes over SDL), list all conflicts in `conflicts.csv`.
3. Normalize to C identifiers (snake_case as given; no invented prefixes). Write `symbols_labels.json` in the
   config/symbols.json schema from docs/verification.md with status "label" (these are working labels, not
   original names) and kind func/data.
4. For each Godot ApplyNames function, record its canonical inventory extent and size, and whether its body
   references a `..\mdksrc\` path string (which TU it belongs to). Short REPORT.md with counts.
Mechanical, careful work; verify every VA against the inventory and section ranges.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
