# Online permuter research (Claude subagent, 2026-12-13; summary, unverified where noted)

- decomp-permuter (simonlindholm): random walk with restarts (keep_prob), 37 weighted randomizer passes, SHA-256
  source dedup, PERM macros for explicit enumeration (PERM_GENERAL/LINESWAP/ONCE/VAR/RANDOMIZE). Score =
  1 stack + 1 branch + 5 regalloc + 60 reorder + 100 insert/delete on a mnemonic-aligned diff; stack diffs off by
  default. Authors: best near the end when mostly regalloc differs; weak on stack and reorders. MIPS/PPC/ARM only.
- reccmp (isledecomp, MSVC 4.20 x86): "effective match" when a consistent register swap makes the function equal;
  stackcmp for stack near-misses; documents MSVC "entropy" (unrelated declarations, path, process boundary change code).
- LLM loops (Mizuchi benchmark, Chris Lewis, djsaunde/decomp): LLM proposer + compile/diff verifier; permuter as
  background polisher on near-matches; cap ~3 attempts per strategy; reject identical resubmissions; line-mapped
  asm<->C diffs; simplest-first ordering. Unverified claim: Retrobench 98.4% mean byte match.
- Open ground: compiler-instrumented regalloc dumps; corpus learning from past wins.

Ranked recommendations: (1) register-renaming "effective match" check + regalloc-graph score (diagnostic only,
never STRICT); (2) classify the diff and pick mutation families by class; (3) exhaustive enumeration of small
spaces (declaration orders, line swaps) instead of sampling; (4) map mismatches to source lines (Watcom -d1/-d2
line info) and mutate nearby; (5) LLM proposer for structural diffs, permuter only above a threshold;
(6) TU context as a dimension, plausibility filters for no-op mutations.

Sources: github.com/simonlindholm/decomp-permuter (randomizer.py, scorer.py, permuter.py), github.com/isledecomp/reccmp,
isledecomp/isle CONTRIBUTING.md, github.com/encounter/objdiff, gambiconf.substack.com (LLM matching benchmark),
blog.chrislewis.au (coding agents for N64), simonwillison.net 2025-12-06, retroreversing.com, github.com/djsaunde/decomp.
