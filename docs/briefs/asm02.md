# Assembly lane asm02: mve_decode (lean, medium)

Same approach as asm01 (candidates/asm01/REPORT.md, build/infra8/REPORT.md, D28): genuine assembly assembled
with the pinned TASM32 5.0 profile `tasm32-50` (tools/asm.py; the gate supports .asm units). The target is
mve_decode 00487c2c-0048e13c, 85 inventory functions, 25,866 B, probably Interplay's MVE video decoder.
build/infra8/REPORT.md has a section on what mve_decode needs (boundaries, relocations). Read it first.

Steps:
1. Evidence that it is assembly (instruction idioms, dispatch tables, no Watcom or MSVC prologues), and whether
   it is one module or several. Data tables inside the module: identify them as data with explicit labels.
2. Write the .asm in candidates/asm02/, assemble, compare per inventory function (tools/asm.py and
   compare). Note held boundaries and mis-cut functions as boundary-review items with evidence (don't change
   the inventory).
3. Iterate until bytes match; unresolved relocations become proof items.

Rules: no db runs for instructions. Lane dirs candidates/asm02/, build/asm02/. No commits. Checkpoint REPORT.md.
End: `YIELD: <functions byte-equal>/85, <bytes>/25866` plus the boundary-review list.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
