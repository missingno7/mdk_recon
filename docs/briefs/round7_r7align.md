# Follow-up lane r7align: _BSS alignment of abortcon.c (unblocks SOUND_ProcessConicSound_)

Lane name for paths: `r7align`. You own src/main/abortcon.c and src/main/3d_sound.c (read-only; you write patches).

candidates/r7conic/ (REPORT.md "Why promotion stops", 3d_sound.patch, publish_manifest.json, d39.json) has a full-TU
STRICT SOUND_ProcessConicSound_ 00403750 (812 B). The batch is rejected by the D39 order veto: 3d_sound's _BSS ends
at 004d3a28 and abortcon's `selection` starts at 004d3a30, 8 bytes later, while our abortcon.obj _BSS has alignment 4.
Both TUs become function-complete, so the interval must be exact.

Hypothesis to test (not established): the original abortcon _BSS SEGDEF had alignment 16 (ACBP 3). Neighbouring
contributions start on 16-byte boundaries (bni 004d3a40, chunks 004d3a50, col_lut 004d4e10, cyl_coll 004d4e30;
docs/integration/bss1/placements.csv), and r7conic saw natural source details switch WCC386's _BSS alignment
between 4 and 16 in 3d_sound.

1. Find what makes WCC386 emit _BSS alignment 16 versus 4 (source construct, allocator/segment state, or stale
   memory as in research/q11). Use small probes, objects of accepted TUs that already have 16 (e.g. chunks.c) and
   tools/wcctrace.py. State the rule and its limits; confirm it is stable over repeated compiles at the D42 path.
2. From that rule, look for an ordinary abortcon.c spelling with alignment 16 that keeps every STRICT function in it.
   Tell apart a real source property from a lucky heap state, and say which it is. No added or enlarged storage, no
   padding, no unused variables, no pragma.
3. Test the alternatives as seriously: storage owned by 3d_sound after the sound buffer, or by a missing TU. Who
   owns 004d3a38 (56 HIGHLOW references) and 004d3a3c (7), between abortcon and bni, and does a +12 veto for
   abortcon -> bni then also need resolving?
4. If 2 succeeds, run the batch dry run with both patches and a pubmk manifest, from a private copy of src/ if the
   batch needs the integrated tree. It must keep all existing claims and all D39 consumers. If nothing natural works,
   report the negative result with evidence. Do not propose weakening D39 as the main outcome.

## Context
- Accepted state: 1,135 STRICT functions / 401,111 B (working tree; two claims newer than HEAD b59848b). This is a single-target follow-up on a
  near miss from round 6; one target, full depth.
- Read the recorded work first and do not repeat its failed trials (the brief names the reports).
- Final real-tree check (cheaper than a mirror and closer to the integrator): from the real repository root run
  the single-TU proposal entry point on your candidate copy, e.g.
  `python -B tools/promote.py candidates/<lane>/x/<file>.c --tu src/<dir>/<file>.c --placements <at.json>
  --reviewed-placements <reviewed.json> --imply --scratch build/<lane> --json` (see research/round5/r5a or
  candidates/r5a/REPORT.md for the exact use). Never patch the real src/. Don't build full mirrors of the repo.
- D42 (docs/decisions.md): tools/cc.py now always runs WCC386 from a fixed 42-byte build/infra/cc directory;
  research/q11/REPORT.md explains the heap-address mechanism. Scratch-path dependence (Q11) is otherwise known. If a result depends on the scratch path, report it
  as path-dependent; never choose a scratch path to claim a match.

## Tools
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r7align --json (dry run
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
4. Guided permuter v4 search, about 30 min CPU at most, worker pool of at most 3 processes (three lanes share this machine).
5. Rebuild the full TU with peers protected: no STRICT function in the TU may change.
6. You have one target: go deep, but stop when ideas repeat; record every hypothesis and its outcome.

## Source rules
- Natural C only. No volatile, dummy locals, padding externs, invisible statements, inline asm or byte blobs
  (D25a, D41; the lemmings95 numbering-shift tools are not allowed).
- Where several natural spellings exist and evidence doesn't decide, choose the most likely one that matches
  (D25a), and say so.
- A dummy-local probe may only localise a tie in scratch; the real fix must be an ordinary construct.
- Watch `__LINE__` in files with asserts.
- If you conclude a function was assembly or is not compiler output, give the evidence; don't write asm.

## Ownership and output
- write: candidates/r7align/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r7align/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
