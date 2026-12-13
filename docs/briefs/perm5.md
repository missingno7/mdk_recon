# Permuter queue 5 (mechanical; continue queue 4)

Same rules and ownership pattern as docs/briefs/perm4.md, with these changes:
- write: build/perm5/, research/perm5/.
- **Scratch:** use short scratch roots, e.g. `--scratch build/p5` for promote dry runs. Queue 4's dry runs
  "failed" only because of the long scratch path (docs/questions.md Q11); the supervisor republished the same
  three matches fine.
- The canonical sources now include queue 4's three wins (ALIEN_Strafe_, SndPlay_, create_sample_buffer_).
- **Queue:**
  1. first, the 3 functions queue 4 didn't reach;
  2. then every eligible unclaimed game function whose current difference is 65 to 300 bytes, putting families
     "stack slot" and "register" first (research/blockers1/blockers.csv);
  3. functions over 4 KB last.
- **Mutation set:** prioritise declaration order and block-scoped declarations. Those produced all of queue 4's
  wins.
- **Wall budget:** about 5 hours in total; at most about 15 minutes per function, or 25 for functions over 1 KB.

Final answer: `STATUS:` plus ≤10 lines including `YIELD: <exact matches> functions, <bytes> bytes`, and point to
the smallest diff per match.
