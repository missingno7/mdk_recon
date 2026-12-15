# Round 6 lane r6bind: identity and binding review (no matching)

Lane name for paths: `r6bind`. You write only candidates/r6bind/ and build/r6bind/. No src/ or config/ edits.

You are an independent reviewer. Several functions are exact or blocked only by an unproven identity or binding.
For each proposal, check the evidence independently from the oracle (Ghidra project / capstone over the oracle,
xrefs, the Mac and PS1 symbol evidence in research/evidence1/matrix.csv and research/mac*, research/ps1*,
config/symbols.json conventions and D40 in docs/decisions.md), then return a verdict ACCEPT / REJECT /
NEED-MORE with the decisive evidence, and for ACCEPT an amendment file in the format tools/symbols.py amend
takes (look at earlier amend files: `rg -l '"amend' research candidates`) that the integrator can apply.
1. ENDLEV_PlacePolys_ 0040b438: binding 0040b46f (+37..+3a) to the global at 00490dc0, proposed as the existing
   spelling `draw_arena_current` shared with traverse.c (stores at 0041898b and 00478e67) and muse5.
   Source: candidates/r5d/REPORT.md, test_only_current_arena.json. Also review the held extent: the shared
   return at 0040b18d and CODE ownership questions mentioned there.
2. r5e's call binding: rel32 at 0040f65d -> `d3d_submit_polygon_` at 00471ea4 (candidates/r5e/REPORT.md,
   binding.json).
3. r4b's two sound identity corrections (research/round4/r3b/REPORT.md or candidates/r3b; search "identity").
4. r3e keyboard-table identities with map_item pending binding (research/round3/r3e, candidates/r3e).
5. init_direct_input_ 0046ea04 (RELOC_NORMALIZED): r5bind's proposal to admit two reviewed library-data
   AUTO bindings c_dfDIMouse / c_dfDIKeyboard in .text-adjacent ranges (candidates/r5bind/REPORT.md). Assess
   whether the data at those VAs really is the DirectX dinput.lib data format tables (compare structure with
   C:\tools\dx5sdk lib/headers: DIDATAFORMAT sizes, object counts, GUID pointers), whether the proposed
   validator change is sound and minimal, and list exactly what it would change in tools/ (as a proposal).
6. CODE ownership at 0040fec0 and 00475fd0 (search research/ and docs/ for those VAs): state what is known and
   what evidence would settle it.
For any accepted identity, run the full-TU check (`tools/promote.py` single-TU proposal dry run from the real
root with a candidate copy and the binding, see candidates/r5a/REPORT.md) to show the target becomes STRICT
with peers protected, and give a pubmk manifest.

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
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r6bind --json (dry run
  only), tools/pubmk.py (claim-preserving manifest; see research/round2b/publish_manifest.json for its use).
- tools/semdiff.py: register-blind operand diff. Run it first: a field, immediate or global difference is a
  source bug to fix before any allocation work.
- tools/wcctrace.py: debugger trace of WCC386's real allocator and scheduler (research/wcctrace1/REPORT.md).
- research/regalloc1/model.py trace_first; tools/permute_model.py and the permuter v4 `--model` mode.
- tools/asmshapes.py: which construct families reach an instruction shape (for structural residue).
- Evidence: research/evidence1/matrix.csv (Mac and PS1 symbols, signatures, locals); D33 evidence first.

## Per target (matching lanes; for you only steps 5-6 apply)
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
- write: candidates/r6bind/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r6bind/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
