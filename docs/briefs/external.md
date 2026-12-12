# Task: integrate existing external MDK reverse engineering

Checkouts (read-only): `D:\Prog\mdk_recon\refs\external\mdk-godot` (commit d6ce122), `mdk-sdl` (367cc6f),
`mdk-recomp` (bef8ed8). Original binaries: `assets\gog\MDKD3D.EXE` (sha256 fabf7169...), `MDK95.EXE`
(e57bd63b...), `MDK3DFX.EXE` (920292c1...), PS1 disc under `assets\ps1_japan`.
Your directory: `research/external/` only.

1. For each repo, document what it is, what binary/version it targets and what it contains of value for a
   matching decompilation: function names + addresses, data structure layouts, global variable addresses,
   file-format docs, engine documentation, Ghidra scripts, calling-convention notes, behavioural claims.
2. Determine exactly which executable(s) each repo's addresses refer to (look for hashes, sizes, timestamps in
   their docs/scripts; then VERIFY by checking a sample of ≥30 claimed function addresses against the real
   bytes of each GOG exe: function starts at plausible prologues / after ret+padding, claimed strings/xrefs at
   claimed addresses). Report match rates per exe.
3. Extract all names into machine-readable form: `research/external/godot_functions.csv` (address, name, exe,
   source of name in the repo, kind: original-symbol vs reconstructed label vs guessed, signature/notes),
   `godot_globals.csv`, `godot_types.json` (structs with member offsets), and the same for mdk-sdl and
   mdk-recomp where they have such data (mdk-recomp is PS1 and may hold names from the original MAIN.SYM — mark
   these as PS1-original-symbol derived). Distinguish names that come from original debug symbols from
   reconstructed labels.
4. Summarize the Watcom calling convention claim of mdk-godot (exact register assignment, return, who cleans
   stack, callee-saved regs) and check it against ≥5 real call sites in MDKD3D.EXE.
5. Collect important behavioural/engine claims worth verifying later in `research/external/claims.md`, each
   with the repo file reference and a verification status (verified / unverified / contradicted) for the ones
   you checked.
6. Licences of the three repos (what we may reuse) in the report.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
