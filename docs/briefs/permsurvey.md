# Survey: permuters and source-search tools in sibling recon repositories (read-only research)

The user wants the permuter improved by design, not only by more brute force. Find what made search tools
effective in our sibling projects, with numbers.

Read only: D:\Prog\*_recon. Don't run anything there or modify anything. Copy into build/permsurvey/ if you
need to execute a tool against MDK.

Tools found:
- blupi_recon/tools/permute.py
- dostales, gp, pop2, stunts, simant: search.py
- simant: autosearch.py
- jng_recon: perm.py, permute.py, permute_both.py, search.py
- lameduke_recon: tools/msearch, tools/permute, docs/SEARCH_RETROSPECTIVE.md
- rayman_recon: permute*.py, permute.md, permute.LICENSE (likely derived from decomp-permuter)
- simantw_recon: permuter*.py, alloc_search.py, pool_search.py
- tales_recon: shape_search.py
- z6_recon: mutate_check.sh

Also read each repo's docs and status files for permuter results: wins, matched bytes, compiles, hours, and
which mutation classes produced the wins. Our own tool is tools/permute*.py, with results in research/perm4/ and
build/perm5/.

Write: research/permsurvey/REPORT.md and tools.csv. tools.csv columns: repo, tool, compiler, search strategy,
scoring, mutation classes, guidance (e.g. register-allocator tracing, targeted edits from the diff), measured
results, notes. Don't edit anything else. No commits.

**Questions:**
1. Which tools produced the most STRICT wins per CPU-hour, and why: search strategy (random, beam,
   systematic or exhaustive enumeration of a small axis), scoring (byte or instruction distance, weighted
   diff, peer protection) and mutation set?
2. Which tools are guided rather than random? Examples:
   - mapping the instruction diff back to source lines and mutating only there;
   - allocator models that predict register or stack-home order, like simantw's alloc_search or our
     research/stackslots;
   - enumerating declaration orders systematically (n! for small n);
   - learning from a corpus of past wins;
   - combining an LLM proposer with a compile-check loop.
3. Watcom-specific lessons (rayman, simantw, jng, blupi?): what controls register choice, stack-home order
   and scheduling in WCC386, and which source edits move them.
4. Negative results: what didn't work, and dead ends to avoid.
5. A concrete recommendation for MDK. List the top 5 changes to tools/permute.py, ranked by expected wins
   per effort, each tied to evidence from the survey. Note: another worker is currently adding a worker pool,
   whole-TU opportunistic scoring and more mutation kinds (docs/briefs/perm_tool2.md). Say what to add or change
   beyond that.

Effort: medium; analysis only.
Final answer: `STATUS:` plus ≤15 lines with the ranked recommendations.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
