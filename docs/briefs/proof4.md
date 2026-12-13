# Proof round 4: remaining BSS placements and symbol identities (research + candidate evidence; high)

State after D39 (commit 5fb45ad):
- 1,077 STRICT game functions; closed 879, pending-binding 198.
- D39 (docs/decisions.md; docs/integration/bss1/ REPORT.md, placements.csv, users.csv) discharged 17 of 41
  object-BSS placements.

Pending functions are blocked by two kinds of obligation:
- **(a) BSS placements that fail D39.** 24 placements fail, with these reasons per docs/integration/bss1:
  - offset zero is witnessed but no second witnessed PUBLIC: col_lut, findhit, gfx_rle, intro, mem, state_scale,
    winsound;
  - no witnessed PUBLIC at zero: cyl_coll, hud, keys, wininput;
  - data pointer only: winkeys;
  - self-witness only: optutil, perfchec, readcfg, timer, window, d3d_execute;
  - plus single-site and order cases: draw_tri, fall_3d, ddraw, cdcheck.
- **(b) Symbol identities:** referenced symbols whose identity is a reviewed hypothesis (config/symbols.json
  status `hypothesis`, 281 entries; also `confirmed` vs `matched`).

Regenerate the current blocker table with the existing tooling: research/proof1 remaining.csv and
bindings.csv were made by the proof lanes, see docs/integration/proof3.md. Rank each obligation by how many
functions it alone blocks.

Ownership:
- write: research/proof4/ (REPORT.md, ranked.csv, evidence files, scripts) and build/proof4/ (scratch);
- read everything.

Canonical files are read-only, no commits. The supervisor integrates afterwards.

**Tasks:**
1. **Ranked table** of the remaining obligations (BSS placement or symbol identity) with sole-blocked function
   counts and bytes.
2. **BSS, within D39 as accepted.** No rule changes. If you think a rule change is justified, write it as a
   separate proposal with counterexamples. For each failing placement, find independent witnesses D39 would
   accept:
   - other STRICT readers in *other* TUs through EXTDEF to a unique PUBLIC with confirmed identity;
   - a second witnessed PUBLIC start from a different STRICT reader;
   - reviewed full-span operations (memset or memcpy of the exact SEGDEF size, like SOUND_Init_). Propose any
     new pattern with exact instruction evidence for separate review.

   Also identify which unmatched functions, if matched, would supply the missing witness (e.g. draw_tri,
   FALL3D_Action 004114a4), as targeted matching leads.
3. **Identities, under the rules in docs/decisions.md for identity evidence** (crosswalk and evidence1
   matrix, Mac PPC tracebacks, PS1 MAIN.SYM, strings, imports, D33 evidence-first). For each hypothesis symbol
   blocking ≥1 function, gather independent evidence that would upgrade it to confirmed: exact names and
   types from Mac or PS1 with matching use patterns, string references, import thunks, call graph agreement.
   Also flag hypotheses the evidence contradicts.
   Output research/proof4/identities.csv: symbol, current status, proposed status, evidence, functions
   unblocked.
4. **Dry-run projection:** if all proposed upgrades and witnesses were accepted, how many functions close?
   Use the existing promote/symbols tooling in dry-run mode only (`--scratch build/p4`).

Final: `STATUS:` plus ≤12 lines: ranked top blockers, placements newly provable under D39, identity upgrades
proposed (count, strength), projected closed count.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
