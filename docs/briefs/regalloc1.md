# Root-cause model of WCC386 11.0 register allocation and scheduling (research lane, high)

Goal: explain, and then predict, how Watcom C 11.0 WCC386 (`-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`, the
pinned `base` profile) chooses registers, stack homes and instruction order. The aim is that a matching lane
can compute which source change yields the original allocation, instead of guessing.

**Why.** research/blockers1 attributes about 56.7 KB of the remaining ~160 KB to register allocation and 15.3 KB
to stack-home order. Random and evidence-guided search stalls there (research/permtool3, mac2, ps1loc1).

**Prior art to read first (read-only):**
- D:\Prog\rayman_recon\docs\COMPILER.md, around lines 358-513, plus its tools: Watcom 10.6. Global conflicts
  sort by unsigned savings with unstable ties. Move affinity, containment and register-list order explained
  3,575/3,575 observed choices. A rotating scratch selector. Scheduling is post-allocation and block-local.
- research/stackslots/REPORT.md (ours, 11.0): the home pass sorts temporaries by raw signed size; equal-size ties
  cross.
- research/align/REPORT.md: label alignment depends on recycled label-record memory.
- docs/questions.md Q6 and Q11: path and context sensitivity.
- research/permsurvey/REPORT.md, the Watcom section.
- Open Watcom 1.x source is a close descendant of the 11.0 code generator. C:\tools\openwatcom-1.4 has binaries;
  if its source isn't local, the published Open Watcom cg/ sources are a reference you may read online
  (regalloc, conflict, scheduling: cg/c/regalloc.c, conflict.c, sched.c, the "savings" logic). Use them to form
  hypotheses only. The binary to explain is the pinned 11.0 WCC386.

Ownership:
- write: research/regalloc1/ (REPORT.md, model code `model.py`, controls.json) and build/regalloc1/ (scratch,
  short paths, cleaned at the end);
- read everything.

Don't edit canonical files or C:\tools. No commits. Don't download or run untrusted binaries. Reading published
source code online is fine.

**Method:**
1. **Observation harness.** Compile small controlled C variants with the pinned 11.0 compiler and extract the
   allocation from the object: which variable or temporary lives in which register or stack home, the order of
   saves and restores, and the order of instructions within blocks. Use tiny functions first, then real MDK
   functions from canonical source (STRICT ones as positive controls).
2. **Hypotheses from Open Watcom source and Rayman's model,** each tested by prediction. Topics:
   - conflict graph construction and the "savings" ordering;
   - tie-breaks by symbol or temporary creation order, i.e. declaration order and first use;
   - register-list order;
   - move affinity;
   - how loops weight savings;
   - when a variable is split or kept in memory;
   - the stack-home sort (signed size);
   - block-local scheduling rules.
3. **Optional, read-only instrumentation:** if a debugger can trace WCC386.EXE internals without modifying
   C:\tools (e.g. a breakpoint on the allocator in a copy under build/), document what was observed.
   Otherwise rely on black-box experiments.
4. **Model:** research/regalloc1/model.py takes a function's source-level variable and temporary list (from the
   compiler's own output or a simple front-end approximation) and predicts the register and home assignment.
   Validate it on held-out STRICT MDK functions: the prediction rate is the key number.
5. **Application test:** pick 3 register-allocation near-misses (research/blockers1/blockers.csv, e.g.
   reset_colour_nodes 3 B, pick_waypoint8 2 B, destroy_alien_quiet 4 B) and 1 stack-home case. Use the model to
   name which source change should fix each, try it in build/, and report whether the prediction was right.

Final answer: `STATUS:` plus ≤12 lines: model coverage (rules explained, held-out prediction rate), the
application test results, and what a matching lane should do with it.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
