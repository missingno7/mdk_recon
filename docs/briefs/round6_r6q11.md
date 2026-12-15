# Round 6 lane r6q11: scratch-path dependence of WCC386 output (Q11) and setup_one_ob_

Lane name for paths: `r6q11`. You own src/share/setupob.c (read-only; you write patches) and research/q11/
(create it; REPORT.md plus machine-readable data). You may also write candidates/r6q11/ and build/r6q11/.

Problem: the same preprocessed source, flags and compiler give different objects depending on the current
directory / scratch path (docs/questions.md Q11; research/align/; infra7). Observed cases:
- tr_alcmd.c (profile base-d2) loses CONST/_BSS obligations in some nested or absolute scratch paths
  (candidates/r5c/alcmd-controls.txt, nested-scratch-failure.log; candidates/r5d/REPORT.md, paths.csv).
- setup_one_ob_ 00430cf0 (setupob.c): a natural Point3D cursor spelling matches 728 B and keeps peer
  setup_all_ob_ when cwd is 37..40 characters, but a 43-character cwd gives 712 B and loses the 0043105d CONST
  witness (candidates/r5bind/REPORT.md "setup_one_ob_", diagnostics/setupob.path-sensitive.c, workdir.json).

Goal 1 (main): find the mechanism. Hypotheses to test: path strings (cwd, source name, -fo, TMP) stored in
compiler heap so later allocations shift, and something in codegen depends on heap addresses or allocation
alignment (pointer-keyed hashing/sorting, memory-recycling state); environment block size; argv length. Use
tools/wcctrace.py (debugger trace of WCC386) to locate the first divergence between a passing and a failing
path at identical inputs. Determine which inputs matter (total length? alignment mod 4/8/16? which string?),
and the exact rule (e.g. len(cwd) mod N in a range).
Goal 2: given the rule, determine which setting the canonical gate actually uses (tools/cc.py, promote.py,
verify.py scratch handling) and whether the gate is self-consistent: does every currently accepted STRICT
function remain STRICT for the canonical paths? Propose a written fix: e.g. pin a canonical compile
environment (fixed cwd/path string lengths) in the toolchain wrapper, with justification from the mechanism,
and say whether the original build path (`..\mdksrc\<dir>\` names embedded in the binary) implies a natural
pinned value. Do NOT edit tools/ or config/: write the proposal (a diff in research/q11/ is fine) and its
evidence; the integrator decides (it is a verifier change requiring a written decision).
Goal 3: with the canonical environment your proposal implies, say whether setup_one_ob_'s natural spelling is
STRICT with its peers, measured with a scratch copy of the tools only.

## Context
- Accepted state: 1,133 STRICT functions / 399,267 B (76.2%), HEAD 61c20a5. Round 5 yielded 4 functions; broad
  passes are exhausted, so this round is narrow: a few named leads, each with a concrete residue recorded.
- Read the recorded work first and do not repeat its failed trials (the brief names the reports).
- Final real-tree check (cheaper than a mirror and closer to the integrator): from the real repository root run
  the single-TU proposal entry point on your candidate copy, e.g.
  `python -B tools/promote.py candidates/<lane>/x/<file>.c --tu src/<dir>/<file>.c --placements <at.json>
  --reviewed-placements <reviewed.json> --imply --scratch build/<lane> --json` (see research/round5/r5a or
  candidates/r5a/REPORT.md for the exact use). Never patch the real src/. Don't build full mirrors of the repo.
- Scratch-path dependence (docs/questions.md Q11) exists. If a result depends on the scratch path, report it
  as path-dependent; never choose a scratch path to claim a match.

## Tools
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r6q11 --json (dry run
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
4. Guided permuter v4 search, about 15 min CPU per target at most, worker pool of at most 3 processes (four lanes share this machine).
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
- write: candidates/r6q11/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r6q11/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
