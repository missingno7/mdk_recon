# Permuter v3 design (supervisor synthesis, 2026-12-13)

Inputs: research/permsurvey/REPORT.md (siblings), online.md (decomp-permuter, reccmp, LLM loops), perm4/perm5 logs.

Evidence:
- MDK queue 4: 3 STRICT, 1,084 B in 68,172 compiles; all three are declaration-order-only, and first hits came
  within 21 s combined, out of 798 s of search. Queue 5's reviewed subset: 0 in 24,307 compiles.
- Broad random sweeps don't pay: LameDuke spent 54 CPU-hours for 0 new STRICT, Rayman got 1 STRICT in 14,117
  compiles. Scoped, agent-authored choices beat automatic search: LameDuke solved 5/5 historical cases, against
  2/5 automatically.
- WCC386 11.0's home pass sorts temporaries by raw signed size, with unstable ties (research/stackslots). Rayman
  10.6 shows register choice explained by conflict savings, affinity and register-list order, and scheduling as
  post-allocation and block-local. Upstream decomp-permuter is strongest when only register allocation is left,
  and weak on reorders and stack.

Design, in priority order:
1. **Classify first.** Align by mnemonic and label the residue:
   - register-renaming-only, an "effective match" (diagnostic only, never STRICT);
   - stack-home permutation;
   - pure scheduling or reorder;
   - insert/delete (structural).

   Store the class in the queue.
2. **Enumerate small spaces exhaustively.** All legal declaration orders up to 4 to 5 names (comma lists
   flattened; scope, initialisers and dependencies preserved). Implicated names go first, chosen from the first
   differing home or register definition. Then pairwise moves into or out of the innermost block. SHA-256 source
   dedup and object-hash dedup.
3. **Stop and reassign.** Stop at the first freshly confirmed exact match, then run a separate minimisation and
   replay step. Stop on stagnation (no score improvement in N compiles) and move the budget to the next target.
4. **Scoped choice files.** A sidecar keyed by baseline hash: named source spans, alternatives, constraints and
   protected peers, in the spirit of PERM_* macros. The tool enumerates small products, including pairs whose
   single edits regress. A reasoning lane (cheap, medium) writes these for functions classed structural or
   stagnated, capped at about 3 attempts per idea.
5. **Random walk last.** Use weighted families by residue class (register class: temporaries, types, variable
   removal; reorder class: statement swaps), with a plausibility filter (no x=x, ^0, (0,x), if(1) wrappers
   without review). Log every edit's effect, so family and site priorities can be learnt later.
6. **Line mapping (later).** Compile a -d1 sibling to map the first differing instruction to a source line,
   and mutate within ±k statements.

Not adopted: distributed permuter@home (we have 32 local threads); fixed upstream weights tuned for MIPS IDO.
