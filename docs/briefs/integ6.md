# Integration round 6: publish the asm01 assembly units (designated integrator, canonical write access)

Same authorization as integ4/integ5 (you are the single integrator; no other writer runs). Accepted: 843 STRICT.
Inputs:
- decision D28 (docs/decisions.md);
- build/infra8/ (REPORT.md, decisions.md, boundaries.csv, inventory.diff, toolchain.diff, batch.json, dry.py);
- candidates/asm01 (sources, REPORT.md).

Steps:
1. Apply D28 the canonical way. Encode the 12 reviewed asm entries in the inventory generator (tools/funcmap.py,
   reading a small reviewed list, e.g. config/asm_reviewed.json with VA, end and evidence key). Regenerate
   config/functions.json and check it equals build/infra8/inventory.diff applied: only eligible/kind change, no
   extent change. `funcmap.py --check` must pass. Apply toolchain.diff (tasm32-50, asm_default).
2. Repin the ledger's inventory hash through the supported mechanism (gate/promote). If there isn't one, implement
   the minimal repin step in tools/ that re-verifies every accepted claim under the new inventory before writing
   the hash, with a test. Never write the hash without the full replay.
3. Move the asm sources to their canonical place: src/asm/<name>.asm, or whatever directory layout the tools
   expect; one file per unit. Check source policy, header comments and provenance notes.
4. Publish in one batch (promote --batch) and resolve the two provisional external hypotheses with evidence, or
   leave the dependent entries pending-binding.
5. Verify: test_gate, verify.py, symbols.py check, funcmap --check, status.py before and after.

No commits (the supervisor commits). Report: build/integ6/REPORT.md.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
