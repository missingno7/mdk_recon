# Process lessons from sibling recon projects

Many matching-decompilation projects live under `D:\Prog\*_recon`. They are read-only for you: never write,
build, commit or run their tools in place. Some, like blood2_recon, have workers running right now. The long-running
ones went through the same phases we are in: scaling lanes, integration, binding debt, residue tails and cost
control. Extract the process lessons that would significantly improve MDK's long run, measured as accepted STRICT
bytes per dollar, quality and supervision effort. Skip anything we already do or that is only a minor tweak.

Your directory: `research/process/siblings/` (scratch `build/process/`). No commits.
Context on MDK: AGENTS.md, docs/decisions.md, docs/worker_brief.md, docs/verification.md,
research/efficiency/lanes.csv.

Method, keeping your context small (bounded reads, grep, git log --stat / --grep):
1. Rank projects by history size and maturity (e.g. hercules 904 commits, jng 798, rayman 719, blood2 639, pop2
   520, simantw 459, tales 415, simant 382, lameduke 356, aladdin 340, blupi 320, kegg 294, cyberstorm 218).
   In each, find process documents: lessons, retrospectives, decisions, status history, playbooks, orchestration
   notes, worker briefs, failure logs, and AGENTS.md or CLAUDE.md evolution (git log of those files shows what they
   had to add after mistakes).
2. Extract recurring themes across projects:
   - lane sizing and ordering (call-graph order? data-first?)
   - integration cadence and automation
   - binding and naming closure
   - residue-tail handling (permuters, tracers, when to stop)
   - cost and model routing
   - what wasted the most time
   - verifier mistakes they had to correct
   - how they kept worker onboarding cheap
   - throughput curves over time (STRICT per day from git history, if available)
3. For each lesson, check whether MDK already does it (cite our file) and estimate its value for MDK.

Deliverable: `research/process/siblings/LESSONS.md` with the top lessons ranked by expected value for MDK. Each
lesson cites the source project file or commit, says whether MDK already has it, and gives a concrete adoption
step. Also include a short list of things the siblings tried that did not work, so we avoid them.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
