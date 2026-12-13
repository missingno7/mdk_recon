# Integrate MASM 6.00B for mve_decode (designated integrator, after lib1)

research/masm600b/REPORT.md and build/m60b/ (D38.md, profile.json, build_masm600b.py, run.py, check.py,
results.json): MASM 6.00B under DOSBox-X with `/c /Cp` reproduces all 85 mve_decode entries (25,866 B) and the
6,464-byte data contribution. That includes the 16 `CMP AL,AH` sites (`3A C4`) that masm611d gets wrong, and all
84 alignment fills.

You are the only canonical writer now.

**Tasks:**
1. **Install:** move the reproducer into tools/build_masm600b.py, modelled on tools/build_masm611d.py. It pins
   the archive in extracted/masm600b/dl, the extractor, the expansion, DOSBox-X and the output pair, and builds a
   project-local install (regenerable, not committed, like masm611d).
2. **Config:** in config/toolchain.json, add install and profile `masm600b` and set tu_profiles for
   src/asm/mve_decode.asm. Keep masm611d as a control.
3. **Assembler:** in tools/asm.py, add a masm600b branch, run through DOSBox-X (follow build/m60b/run.py), with
   the same source restrictions and exact flags as masm611d. Its stamp holds the ML and ERR hashes, the DOSBox-X
   hash and the invocation. Never launch DOS ML directly.
4. **Tests:** in tools/test_gate.py, add tests for the masm600b profile and lock, including a negative control
   (a wrong ML hash is refused). Keep the masm611d tests.
5. **Decision:** write D38 for me in build/integ11/D38.md, based on build/m60b/D38.md. Update Q12 in a draft at
   build/integ11/Q12.md: answered as a reproducing configuration, historical attribution still open.
6. **Publish:** re-promote the mve_decode TU with all 85 entries through tools/promote.py, using the
   `--scratch build/p4` short root. Every other claim must replay.
7. **Checks:** run test_gate, test_idata, verify.py (with certificates), symbols.py check, funcmap --check,
   status.py and readme.py.

You may edit tools/build_masm600b.py (new), tools/asm.py, tools/test_gate.py, config/toolchain.json,
recovery.json, config/symbols.json (statuses) and README.md. No commits.

Report: build/integ11/REPORT.md with STRICT before→after.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
