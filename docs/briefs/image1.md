# Next proof level: object, section and image coverage map (analysis lane, read-only on canonical state)

The goal (AGENTS.md) is strict proof per function first, then per object (TU), section and image. We are at
1,057 STRICT functions (69.1% of game C plus asm). Nobody has measured the next levels yet.

Write: research/image1/ (REPORT.md, sections.csv, tus.csv, gaps.csv) and build/image1/ (scratch, short paths).
Read everything. Don't edit canonical files (config, src, recovery.json, tools); a proof integrator is running.
No commits.

**Tasks:**
1. **Per section** of the primary oracle (every PE section, plus the OMF-level groups and segments we use: CODE,
   CONST, CONST2, _DATA, _BSS, etc.), report:
   - bytes proven byte-exact by accepted claims: function bodies, owned padding, D27 data contributions;
   - bytes with an identified owner but no proof;
   - bytes with no owner (gaps).
   sections.csv.
2. **Per TU:** which TUs are object-complete, meaning every contribution of the object (code, data and
   padding) is accepted and placed contiguously in WLINK order. List the near-complete ones and what's missing.
   tus.csv.
3. **Gaps:** classify the unowned and unproven bytes: runtime library, import tables, resources, relocations,
   headers, game data, alignment and padding. Estimate the work for each class: automatable, needs a
   decision, or needs matching. gaps.csv.
4. **Feasibility of the next steps:** linking our objects plus the Watcom runtime with WLINK into a section-
   identical image, and what blocks a first "one section fully proven" milestone (e.g. CONST or _BSS). Base it on
   evidence from the existing tools (tools/object_data.py, verify.py, coff.py) and the cyberstorm sibling
   (D:\Prog\cyberstorm_recon\docs\verification.md, read-only).
5. **Recommendation:** the 3 cheapest milestones with the biggest proof gain, each with a concrete plan.

Effort: high. Analysis plus measurement only.
Final answer: `STATUS:` plus ≤12 lines including per-section proven percentages.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
