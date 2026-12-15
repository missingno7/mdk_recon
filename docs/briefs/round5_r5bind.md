# Round 5 lane r5bind

**Targets:** research/strict5/round5_r5bind.txt. Lane name for paths: `r5bind`.

Binding and boundary blockers. Remaining: codegen mismatches (BSP_PlaceObjects_, setup_one_ob_, init_direct_input_ AUTO descriptor bindings c_dfDIMouse/c_dfDIKeyboard, cylinder BSP pair, load_menu_). For the AUTO descriptors, write a reviewable proposal for representing SDK library data in AUTO (evidence, how the verifier would check it) in your REPORT; don't edit tools/.

**Your lane's history:** rounds 3 and 4 worked these TUs: research/round3/r3bind/ and research/round4/r3bind/ (REPORT.md, results.csv) plus candidates/r3bind/ and candidates/r3bind/round4/ (receipts, leads, improved candidate sources). Start from the best recorded candidate per target; do not repeat recorded failures.

**Important:** the integrator applies your patch to the real checkout and runs promote.py there. Make your final dry run as close to that as possible (complete copy of src/ including all headers, same relative layout and include paths, same tools), and state exactly how your check differs from the real tree. Round 4's movie match passed in a lane copy but not in the real tree.

## Context
- Current accepted state: 1,129 STRICT functions / 397,385 B; 139 functions are not STRICT.
- Your target list is the file named above (columns: va, name, TU, size), smallest first. It covers every
  non-STRICT function in your TUs, and you own those TUs exclusively in this round.
- Before working on a target, find its history: `rg -l <va> research candidates docs` (earlier lanes: small1,
  round2a, round2b, zero1, strict5, core*, render*, wcctrace1, regmatch1, deadroot ...). Read their notes and
  don't repeat failed trials; start from their best candidate if it improved the diff.

## Tools
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r5bind --json (dry run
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
- write: candidates/r5bind/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r5bind/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
