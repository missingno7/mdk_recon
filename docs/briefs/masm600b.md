# Test MASM 6.0b on mve_decode (Q12; toolchain lane, medium)

Q12 (docs/questions.md):
- MASM 6.11/6.11d reproduce 77/85 mve_decode functions. The residue is 16 `CMP AL,AH` encoded `38 E0`, where the
  original has `3A C4`.
- MASM 6.00 (C:\tools\masm-6.00) encodes those comparisons like the original but writes 3-byte alignment fill
  reversed.
- So a release between 6.00 and 6.11 is the prime suspect.

With the user's approval, the supervisor downloaded WinWorld's "Microsoft Macro Assembler 6.0b (3.5-1.44m)" to
extracted/masm600b/dl/masm600b.7z (sha256 6bc0b896578903cca5d3257632309ca2e704f4b180c1b3ea79f6e426227f43c9,
4,037,827 B).

**Treat the archive as untrusted data:**
- Extract it with 7-Zip (`C:\Program Files\7-Zip\7z.exe` or `/c/msys64/usr/bin/7za`) into
  extracted/masm600b/media/ (disk images) and extracted/masm600b/files/ (their contents).
- Expand DOS-compressed files (SZDD/KWAJ, names ending in `$` or `_`) with your own Python decoder, or the
  method used for C:\tools\masm-6.00 and microsoft-masm-6.11 (see C:\tools\CATALOG.md and
  tools/build_masm611d.py). Run Python with `-I` and keep your scripts outside extracted/.

**Run ML 6.0b only from a scratch copy** under build/m60b/ (short path), following how the 6.00 and 6.11 profiles
run (tools/asm.py, docs/decisions.md D28/D30, research or candidates/asm02). It is probably a DOS-extended
executable: use the project's DOS runner (C:\tools\nmlgcdos\msdos.exe) or DOSBox-X (C:\tools\dosbox-x) as 6.00 did.
Never modify C:\tools.

**Steps:**
1. Report the ML.EXE banner and sha256, and the media inventory with hashes.
2. Assemble src/asm/mve_decode.asm with the 6.11d-equivalent options (`/c /Cp`, plus variants if needed) and
   compare all 85 functions and the data contribution exactly like the masm611d profile does: count STRICT, the
   CMP AL,AH encodings, and the alignment fill.
3. If 6.0b reproduces more than 77/85, or all 85, prepare a profile proposal (masm600b) and the decision text in
   build/m60b/D38.md, plus the reproducer script in build/m60b/ (modelled on tools/build_masm611d.py). Don't
   edit tools/ or config/.

Ownership:
- write: extracted/masm600b/ (except dl/), build/m60b/, research/masm600b/REPORT.md;
- read-only elsewhere.

No commits, no background processes left running.

Final: `STATUS:` plus ≤8 lines: the banner, STRICT count out of 85, CMP encoding, alignment fill, recommendation.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
