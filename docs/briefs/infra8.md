# Infra round 8: assembly units in the gate (asm01), plus the boundary review

Context: candidates/asm01 (REPORT.md, results.csv, tools/asm.py) rebuilt the nine hand-assembly routines with
TASM32 (4.0 and 5.0 give identical bytes; MASM 5.10A reproduces mve_vga). 3,331 of 3,363 comparable bytes are
equal, and the remaining 32 bytes are 8 unresolved relocations. All 12 canonical function entries are "held for
boundary review" (eligible=0 in the inventory), so nothing can become STRICT.

Tasks:
1. **Gate support for assembly units.** These are the steps REPORT.md step 3 lists:
   - a reviewed assembler profile in a proposed config/toolchain.json diff: write it to build/infra8/, don't
     edit config;
   - `.asm` routing through gate source validation and compile_checked;
   - assembler identity, hash and options in rebuild stamps;
   - promotion and profile selection for .asm units;
   - genuine-assembly source checks: no `db` runs standing in for instructions; data tables allowed only in data
     segments or with explicit labels;
   - verify.py covering them.
   Keep every existing extent, fixup and held check. Add tests, including a negative control where a db blob of
   code bytes is refused.
2. **Boundary review (inventory).** For each of the 12 held entries, assemble the evidence:
   - entry symbol and reference sites;
   - trailing gaps (zero fill to paragraph);
   - Ghidra and cross-build (MDK95, MDK3DFX) extents;
   - the assembler's own segment and alignment output.
   Propose for each either "eligible, extent unchanged" or a corrected extent with a justification, as
   decision text for docs/decisions.md. Do not edit the inventory; the supervisor applies it after review.
3. **Relocations:** resolve the 8 unresolved fields as proof under the current rules (D15-D20, D24, D27), or
   list them as one-line blockers.
4. Dry-run promotion of the asm01 units with the proposed inventory and profile applied in a scratch copy, if
   your tools allow that without touching canonical config. Report the would-be STRICT results.
5. Note what mve_decode (25.8 KB, 85 functions) would need under the same scheme (just a look; no matching).

Your files: tools/ (gate, promote, verify, cc, asm, tests), `build/infra8/`. No edits to config/, recovery.json,
src/ or the inventory. No commits or publication. test_gate must pass and verify.py must stay at 843 STRICT.
Report: `build/infra8/REPORT.md`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
