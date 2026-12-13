# Integration round 9: mve_decode under a MASM 6.11d reproducing profile (designated integrator)

Same authorization as integ6 (assembly units, build/integ6/REPORT.md) and D28. Accepted: 931 STRICT.

Input: candidates/asm02 (mve_decode.asm, REPORT.md, masm_versions.json, profile.json, axes.csv), and docs/questions.md Q12.
- MASM 6.11d, built with the user's approval from the pinned MASM 6.11 media plus Microsoft's ML611D patch
  (extracted/masm_patches/dl/ML611D.EXE sha256 113a2254...), reproduces 77/85 inventory functions byte-for-byte,
  all 84 alignment sites and the full data contribution.
- 8 functions differ only by `cmp al,ah` encodings: 3A C4 in the original, the pre-6.11 form.

Tasks:
1. Toolchain pinning: put the patched ML 6.11d at a project path the tools can use (e.g.
   extracted/toolchain/masm-6.11d/), with a reproducible build script (tools/ or build recipe documented) from
   the pinned 6.11 media plus the pinned patch zip, and hashes. Add profile `masm611d` to config/toolchain.json
   and drive it from tools/asm.py with a test. Document that it is a reproducing configuration only, not a claim
   of the historical assembler (Q12).
2. Boundary review of the 85 held entries: the three drivers 00488609/0048a084/0048b1d8, the dispatch loops, 48
   handler labels, the two 3-byte alignment gaps, and the shared restores at 0048da19 and 0048de6c. Propose
   decision text (D30) in build/integ9/; I will review it. Apply eligibility only through the inventory
   generator (config/asm_reviewed.json, as integ6 did) and only for entries whose evidence holds. Use
   `promote --repin-inventory`.
3. Resolve the 283 relocation fields as proof under the current rules, plus the movie library externals (Q8;
   the MSVC part stays unaccepted).
4. Publish the byte-equal functions in one batch. The 8 cmp-encoding functions stay DIFF, with a note.
5. Run test_gate, verify.py, symbols.py check, funcmap --check, status.py and tools/readme.py.

No commits. Report: build/integ9/REPORT.md.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
