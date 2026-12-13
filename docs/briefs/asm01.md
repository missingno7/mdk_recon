# Assembly modules: identify the assembler and rebuild asm-01 (lean, medium)

Goal: the small hand-assembly routines in MDKD3D, as genuine assembly source assembled by the original
assembler, proven STRICT with the project verifier. Targets (research/tumap/tus.csv, lane asm-01, about 3.4 KB):

| Routine | Range |
|---|---|
| pixel_remap | 00401010-00401314 |
| raster_float | 0040f9c0-0040fbad |
| raster_line | 0040fbb0-0040fd15 |
| clip600 | 004160c0-00416260 |
| masked_pixel | 00416260-004162b1 |
| pixel_lookup | 0045d800-0045d8bb |
| scan_words | 0045d8c0-0045da3e |
| scale_words | 00470b40-00470dbb |
| mve_vga | 00485e40-00485e68 |

mve_decode (25.8 KB) is out of scope; only note what it looks like.

Read docs/quickstart_draft.md, AGENTS.md (assembly is legitimate only with evidence it was assembly), the
evidence in research/toolchain/ (MDK95's span renderer has TASM/MASM-like encoding) and docs/status.md. Use
`tools/capsule.py <tu>` for each target, and the PS1/Mac/demo research (are these C there? If the Mac/PS1 port
has them as C with the same name, record that; the PC version can still be asm).

**Steps:**
1. Evidence that each one is assembly: no PC source path, non-Watcom idioms (register conventions, instruction
   choices Watcom never emits, alignment fill), symbol spellings (no trailing underscore), segment names.
   Assembler fingerprints: TASM vs MASM vs WASM. Encoding choices (e.g. `add r/m,r` vs `add r,r/m` direction
   bits, short-jump forms, `lea` NOP fill, segment class names). Probe the pinned assemblers in C:\tools
   (tasm-*, masm-*, Watcom WASM in watcom-*), read-only, with tiny one-axis probes.
2. Write genuine .asm for the smallest routine, assemble it, and compare with the project comparator. Does
   tools/cc.py/compare.py handle an assembler-produced OMF object? If the tools can't take an .asm unit, write
   a small separate assembler wrapper `tools/asm.py` (pinned assembler hash, scratch, OMF out) and report what
   the gate/promotion needs. Don't modify gate/promote yourself.
3. Then the rest, in ascending size.

Rules: no db/byte blobs standing in for instructions; data tables inside the module are fine if they are data.
Unknown bytes stay explicit labelled debt. Lane dirs: candidates/asm01/, build/asm01/; new tool file
tools/asm.py allowed. No commits. Checkpoint the report.

End: candidates/asm01/REPORT.md (the assembler identification with evidence, per routine verdicts, and what
integration needs) and `YIELD: <routines STRICT>/9, <bytes>/3363`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
