# Watcom runtime library: prove the 309 RELOC_NORMALIZED members (designated integrator, canonical write access)

Inventory D7: the runtime library is 501 entries, 46,629 bytes, matched to Watcom 11.0 CLIB3R, MATH387R and
EMU387 members. 309 of them (38,245 B) are RELOC_NORMALIZED, i.e. equal with relocation fields masked. They are
excluded from game progress, but they block object and segment certificates and image proof. The objcert1
lane already pinned CLIB3R members for CONST2 (tools/objcert.py).

You are the only canonical writer in this round. Other lanes write only to candidates/ and research/.

**Tasks:**
1. Extract the exact library members (pinned by hash) for every library extent.
2. Resolve every relocation field against independently proven targets: game symbols, other library
   members, and data segments.
3. Publish the members that are fully proven as a separate library class through the existing tools. If the
   ledger has no class for library members, propose decision text in build/lib1/D37.md and dry-run only. Keep
   them out of the game totals; README and status show them separately.
4. Then check whether XI/YI/DATA32 or other segments can now be certified under D32.
5. Run test_gate, verify.py, symbols.py check, funcmap --check, status.py and readme.py.

No commits. Report: build/lib1/REPORT.md.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
