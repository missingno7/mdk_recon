# Byte-equal but unproven: turn 16 code-equal functions into STRICT (proof lane, high)

research/strict5/zero_targets.txt lists 16 unmatched functions (6,253 B) whose code compiles byte-equal to the
original (0 differing bytes in research/blockers1). They aren't STRICT because a relocation target, i.e. a data
placement (CONST, _DATA or BSS record) or a symbol binding, isn't proven. First re-measure each one fresh with
`python tools/try.py <tu> --find --json --scratch build/z1`, since some may have changed since blockers1.

Examples: cyl_pt_in_tri_, draw_trilist_, draw_bsp_node_, FALL3D_SetupRadarModel_, close_load_, setup_all_ob_,
create_bullet_, init_joystick_, sample_mouse_, shutdown_direct_input_, _enumerate_draw_driver@16, shutdown_dd_,
lockFrame_, unlockFrame_, open_d3d_.

**Goal: the exact missing obligation for each, and the evidence to discharge it under the existing rules.**
- D15–D20 and D24 for initialized CONST/_DATA records (content proof, two distinct claim sites, uniqueness);
- D39/D39a for BSS;
- D40's identity standard.

Read docs/decisions.md, docs/integration/proof3.md (the opthelp/optload/ddraw/fall_3d analyses), and
docs/integration/bss1 and proof4.

Ownership:
- write: research/zero1/ (REPORT.md, per-function obligations.csv, proposed record and amendment JSON in the
  formats the tools accept) and build/z1/ (scratch, short path);
- canonical files are read-only, no commits.

**Tasks:**
1. For each target: which relocation(s) are unresolved, to which segment or symbol, and what proof is missing.
2. Build the evidence:
   - fresh object compilation of the owning TU's CONST/_DATA;
   - unique content match in the locked image;
   - independent claim sites from other STRICT functions;
   - identity evidence.
   Many data records are shared: one record can unlock several targets. Also look across these targets to see
   whether two of them witness each other's record (allowed only if both are independently code-equal and
   neither is the sole witness for itself; check the D15 rules on this precisely).
3. **Dry run** with the existing promote/object_data tooling in dry-run mode: how many of the 16 become STRICT,
   and what else closes. Never publish.
4. If a rule gap blocks a clear case, write a separate proposal with counterexamples. Don't apply it.

Final: `STATUS:` plus ≤10 lines: targets re-measured, records proposed, projected new STRICT (count, bytes).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
