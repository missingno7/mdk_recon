# Tool: a local source permuter for the residue tail (CPU instead of tokens)

**Problem.** The remaining DIFF functions mostly have the right shape but differ in register choice, instruction
scheduling or stack homes. LLM lanes pay $5-15 per pass on these. A local permuter can search source variants
for free on the CPU.

Sibling implementations to study read-only (do not run them in place, do not modify):
- `D:\Prog\rayman_recon\tools\permute*.py` and `permute.md` (Watcom 10.6)
- `D:\Prog\lameduke_recon\tools\msearch`, `tools\permute` and `docs/SEARCH_RETROSPECTIVE.md`. Key lesson: many
  repairs need coupled or non-monotone steps, so scoring must not discard them.
- `D:\Prog\cyberstorm_recon\docs\` permuter notes, if any.

Your ownership: new files `tools/permute.py` (plus `tools/permute_*.py` helpers), `tools/test_permute.py`,
`docs/permuter_draft.md`, scratch `build/perm/` (short paths; the Watcom 10.6 and 11.0 NT loaders dislike long
paths). Do not modify existing tools, docs, config, src or candidates. Another worker is changing tools/ now; use
their public interfaces only. No commits. No background processes left running.

## Requirements
- Input: a candidate TU (copied to scratch), a target function, and the lane placements or fixture JSON. Compile
  the full TU with `tools/cc.py` and the base profile. Score the target function against the oracle with the
  existing comparison (tools/compare.py / try.py internals), never a reimplemented proof, with relocation fields
  resolved as the lane does.
  - Score: an instruction-level distance, plus regression penalties for peers in the TU (never break an already
    passing function).
- Mutations must be natural C:
  - statement and declaration reordering, temporaries in and out, expression operand order, `0` vs `0.0`;
  - loop form (for, while, do), condition inversion, `!=` vs `<`;
  - pointer vs index, struct-copy vs field;
  - `__inline` helper vs macro, block scoping, cast placement;
  - register-pressure tricks that are still natural C.

  No dummy locals, no asm, no `#pragma aux` code, no volatile hacks. Each mutation is reviewable as a diff.
- Search: parallel workers (cap concurrency to keep the host responsive; check load, 4 by default), a beam with
  random restarts and two-step coupled moves, deduplication by compiled-object hash, and a time or iteration
  budget.
- Output: the best variants as unified diffs with score and verdict, and the full list of exact matches.
  Determinism: seedable.
- Integration with the allocator tracer (research/stackslots/trace.py, predict.py): optionally prefer
  mutations predicted to change home order.

## Validation
- **Known-repair benchmark.** Take source pairs where a lane found the fix (research/stackslots/patches/*.diff:
  fan, streamer, endlev; core17's gifread declaration order; earlier attempt logs in docs/attempts.jsonl). Starting
  from the "before" source, measure whether the permuter finds the fix, how many compiles it takes and how long.
- **Live targets**, with a fixed budget of about 20 minutes each (report before and after):
  - render09 `draw_tri` (36 bytes of register selection);
  - core02 `reset_colour_nodes` (EBX/ESI swap, 3 bytes);
  - core21 `muse5_plane`;
  - one core27 traverse DIFF.
- `docs/permuter_draft.md`: usage for lanes (how a lane hands a function to the permuter and reviews the result).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
