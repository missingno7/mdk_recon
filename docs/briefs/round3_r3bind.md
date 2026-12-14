# Round 3 lane r3bind

**Targets:** research/strict5/round3_r3bind.txt. Lane name for paths: `r3bind`.

Binding blockers, round 3 (matching + proof, xhigh). These functions are blocked mainly by unresolved data/code bindings or boundary ownership, not codegen. research/zero1/REPORT.md ('Remaining eleven functions') has the current analysis and proposed identities (amend.json, identity_sites.json, required.json). Goal: turn them into STRICT with independent evidence for every identity (D39/D40 rules: docs/decisions.md), fixing any remaining codegen residue (e.g. init_direct_input_ 480 vs 484, sample_mouse_, BSP_PlaceObjects_ 2012 vs 2008, setup_one_ob_ 720 vs 728). Also rank the 78 pending-binding STRICT functions (tools/status.py targets) by the identity that would close the most bytes, and give evidence-backed proposals for the top ones in candidates/r3bind/identities.json.

## Context
- Current accepted state: 1,090 STRICT functions / 380,225 B; 178 functions are not STRICT (4 RELOC_NORMALIZED).
- Your target list is the file named above (columns: va, name, TU, size), smallest first. It covers every
  non-STRICT function in your TUs, and you own those TUs exclusively in this round.
- Before working on a target, find its history: `rg -l <va> research candidates docs` (earlier lanes: small1,
  round2a, round2b, zero1, strict5, core*, render*, wcctrace1, regmatch1, deadroot ...). Read their notes and
  don't repeat failed trials; start from their best candidate if it improved the diff.

## Tools
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r3bind --json (dry run
  only), tools/pubmk.py (claim-preserving manifest; see research/round2b/publish_manifest.json for its use).
- tools/semdiff.py: register-blind operand diff. Run it first: a field, immediate or global difference is a
  source bug to fix before any allocation work.
- tools/wcctrace.py: debugger trace of WCC386's real allocator and scheduler (research/wcctrace1/REPORT.md).
- research/regalloc1/model.py trace_first; tools/permute_model.py and the permuter v4 `--model` mode.
- tools/asmshapes.py: which construct families reach an instruction shape (for structural residue).
- Evidence: research/evidence1/matrix.csv (Mac and PS1 symbols, signatures, locals); D33 evidence first.

## Per target
1. Re-measure fresh with tools/try.py; classify the residue (source bug / allocation / stack homes / scheduling /
   structural / binding / boundary / not-C).
2. semdiff and fix genuine operand bugs.
3. Allocation or stack homes: wcctrace the deciding conflict, then name a natural source change with a
   predicted effect and test it. Structural: asmshapes. Binding: identify which unresolved field blocks it and
   what independent evidence would resolve it (identity proposals go in your report with sites; you don't edit
   config/).
4. Guided permuter v4 search, about 15 min CPU per target at most, worker pool of at most 3 processes (seven lanes share this machine).
5. Rebuild the full TU with peers protected: no STRICT function in the TU may change.
6. Time-box: if a target shows no progress after a serious attempt, record it and move on. Breadth across the
   list matters more than one stubborn function.

## Source rules
- Natural C only. No volatile, dummy locals, padding externs, invisible statements, inline asm or byte blobs
  (D25a, D41; the lemmings95 numbering-shift tools are not allowed).
- Where several natural spellings exist and evidence doesn't decide, choose the most likely one that matches
  (D25a), and say so.
- A dummy-local probe may only localise a tie in scratch; the real fix must be an ordinary construct.
- Watch `__LINE__` in files with asserts.
- If you conclude a function was assembly or is not compiler output, give the evidence; don't write asm.

## Ownership and output
- write: candidates/r3bind/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r3bind/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
