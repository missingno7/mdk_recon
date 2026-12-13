# Object and segment certificates: first milestones (infra plus designated integrator for these, high)

research/image1/REPORT.md measured the next proof levels: AUTO 62.7%, DGROUP 73.7% and .bss 54.2% proven; 34
objects pass local completeness checks and 41 are near-complete; no object certificates exist yet. Read its
"Three recommended milestones".

A permuter tool lane is editing tools/permute*.py, so don't touch those. Ownership: tools/verify.py,
tools/object_data.py, tools/gate.py, tools/test_gate.py, new tools/objcert.py, recovery.json (through tools only),
build/objcert1/. Rule text goes in build/objcert1/D32.md for my review. Don't add a new accepted result class
without it. No commits.

1. **Design: D32 proposal for object-level and segment-level certificates.**
   - OBJECT_STRICT: every contribution of the object (code, data, padding, alignment fill) is byte-equal at its
     placement, with relocations resolved. Placement and order come from an independent witness, never from
     the oracle map fed to the linker as proof.
   - SEGMENT_STRICT: a logical segment such as CONST2 is complete, with every byte owned by certified
     contributions.
   Keep these separate from function STRICT, as their own counters in verify.py, status.py and the README.
2. **Implement the checker**, tools/objcert.py, integrated into verify.py as a separate stage. Tests: one
   positive control, and negative controls (a missing fill byte, a moved contribution, wrong order, an unresolved
   relocation target).
3. **Milestone 1:** the 574-byte relocation-free object pair (build/image1 run 6), then every other locally
   complete object that passes. Report how many certify.
4. **Milestone 2:** CONST2 (60 bytes) as the first SEGMENT_STRICT, pinning the two library members as image1
   describes.
5. Dry run only until I accept D32. Then, in the same session, I'll resume you to publish.

Run test_gate, verify.py and status.py. Report in build/objcert1/REPORT.md with the certifiable counts.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
