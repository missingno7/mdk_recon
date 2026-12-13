# BSS proof: close the object-BSS obligation (designated integrator, high; phase 1 = proposal + dry run)

Direction from the user: proof work on BSS.

189 pending-binding functions still depend on object BSS. For 157 of them it is the **only** remaining
obligation (docs/integration/proof3.md "Binding evidence"; research/proof1 bindings.csv, remaining.csv). The
highest counts are 3d_sound (20) and soundset (12).

D15 (docs/decisions.md) deliberately left BSS pending: _BSS contributions have no file bytes, so the
content-proof part of a D15 witness can't apply. D27a defines BSS supersession rules (same segment and section,
unique 32-bit DGROUP _BSS contribution, matching SEGDEF size and alignment, no file backing, no overlap) but no
rule for the first proof of a placement. proof3 (bss.csv, bssproof.py, bss-probes.csv, inference.json) already
records 41 placements and 3 candidates, plus counterexamples: draw_tri (single site), fall_3d (two offsets
17 bytes early), ddraw (no claiming record).

**Goal.** Define a rigorous, falsifiable proof rule for a TU's _BSS contribution placement, implement it with
negative controls, and dry-run it. Publish nothing in phase 1.

**Candidate rule elements** (justify each with counterexamples; drop or add as the evidence requires):
- **Size and alignment:** the contribution's size and alignment come from the freshly compiled object's _BSS
  SEGDEF, and its symbol offsets from that object (never from the oracle).
- **Offset agreement:** every HIGHLOW site in STRICT functions of that TU that targets the contribution resolves
  to base + the symbol's offset, with no conflicting site. Require ≥2 distinct symbol offsets, or a full-buffer
  span argument, so a single site can't fix the base.
- **Independent bounds:** the base lies within DGROUP _BSS and does not overlap any other recorded contribution
  or known library BSS. Neighbouring contributions in WLINK order (the TU order from the D34/tumap link order)
  must be consistent with the alignment gaps. Investigate whether a whole-_BSS layout closure (sum of all
  contributions plus alignment equals the oracle's _BSS extent, in link order) is achievable. That would be the
  strongest form, perhaps as SEGMENT_STRICT for _BSS later.
- **No circularity:** sites from the function under test are excluded from its own witness, i.e. a function
  can't close on a placement only it witnesses. External incoming sites from other proven functions count.
- **File backing:** the region has no file backing (virtual size beyond raw data, or the zero-fill section as
  laid out).

**Deliverables (phase 1):**
1. build/bss1/D39.md: proposed decision text with the rule, rationale and limits.
2. **Implementation** in tools/object_data.py and gate/objcert as needed, behind the D39 rule. Add tests in
   tools/test_gate.py with negative controls:
   - single site;
   - shifted base;
   - overlap;
   - wrong alignment;
   - size disagreement;
   - self-witness only;
   - conflicting offsets;
   - file-backed target;
   - wrong segment.
   Each must be rejected.
3. **Dry run:** how many of the 41 placements and 3 candidates pass, and how many pending functions would
   become closed (expected up to 157). Run `promote.py --batch ... --json` without --publish, using
   `--scratch build/p4`. List the failures with their reasons.
4. Checks: test_gate, verify.py --objcert, symbols.py check, funcmap --check.

You may edit tools/object_data.py, tools/gate.py, tools/objcert.py, tools/promote.py, tools/test_gate.py and
build/bss1/. Don't change recovery.json or config in phase 1. No commits.

Report: build/bss1/REPORT.md. Final: `STATUS:` plus ≤12 lines.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
