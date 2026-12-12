# Process review: what could we have done better, and how to improve the pipeline

You are reviewing the process of this matching-decompilation project so far (one day of work: bootstrap,
toolchain identification, infrastructure rounds 1-4, pilot lanes, waves 1-3, integration rounds 1-3, research
lanes). The goal is cheaper and faster accepted STRICT bytes per dollar without weakening the proof rules in
AGENTS.md and docs/verification.md. Be concrete and evidence-based. Every claim cites a file, a number or a
commit. Read-only everywhere except your directory `research/process/` (scratch `build/process/`). No commits.
Do not edit docs/, tools/, config/, src/ or candidates/. Propose changes as text or diffs in your report.

Evidence to read, in bounded ranges:
- Project state and rules: `docs/` (status, decisions D1-D13b, questions, codegen_rules, worker_brief,
  verification, briefs/*.md including _footer.md and infra5_pending.md), `git log --stat`.
- Cost and yield: `research/efficiency/lanes.csv`, `usd_by_session.csv`, `tokens.py`. Codex session rollouts
  under `~/.codex/sessions/2026/12/12/` (jsonl; per-turn token_count events, commands and their failures). Sample a
  few of them (one good astra lane, e.g. core06 / core13; one poor lane, e.g. core11 / core21; one sol lane that
  stopped early, e.g. render04 / core28). Measure where the turns and tokens went: reading docs, compiling,
  searching, failed commands, repeated experiments.
- Lane outcomes: `candidates/*/REPORT.md` (STATUS lines, blockers, residue classes), integration reports
  `build/integ1/REPORT.md`, `build/integ2/REPORT.md` (and build/integ3 if present), infra reports `build/infra/`.
- Supervisor transcript (optional, large):
  `C:\Users\jiriv\.claude\projects\D--Prog-mdk-recon\244cafb7-c024-40ad-a6ba-1edd6534210e.jsonl`. Grep it only; do not read it whole.

Questions to answer, each with evidence and a recommended change:
1. Where did the money go? Split cost per lane into reading or onboarding, matching iterations, tool friction,
   verifier or boundary dead ends, and reporting. Is the worker brief and doc set too large for every lane to read?
   Propose a leaner onboarding, e.g. a 1-page lane quickstart.
2. Blockers found late: which systemic blockers did several lanes hit independently (negative addends,
   recursive _DATA, shared epilogues and held boundaries, switch tables, foreign compiler, ABI overrides)? How
   could they have been detected earlier, e.g. a pre-flight census over the whole inventory before launching lanes?
   What should infra round 5 prioritise by recoverable bytes?
3. Lane design: TU grouping and size, first-pass/second-pass split, sol stopping early, stop rules, checkpointing.
   What lane size and stop rule maximise STRICT bytes per dollar? Should lanes pre-bind or self-integrate?
4. Integration lag: STRICT reached the ledger only through integrators running every few hours. Is that the
   bottleneck? Propose a faster acceptance path that still has one writer (e.g. a mechanical luna integrator for
   clean dry-run-passing TUs, astra only for review exceptions).
5. Binding debt: 258 of 356 STRICT functions are pending-binding. What closes them fastest (Mac/PS1 name
   evidence, callee matching order, data anchors)? Should lane order follow the call graph bottom-up?
6. Supervision: what in the supervisor's behaviour cost time or caused errors (e.g. the commit -a incident, waiting
   on notifications, sequential decisions)? Recommend automation such as a status script, auto-generated briefs,
   or a cost dashboard.
7. Model and effort routing (D13-D13b): is the evidence sound? Recommend effort per task type.

Deliverables in `research/process/`:
- `REVIEW.md`: findings ranked by expected savings, each with evidence, a concrete change and the estimated
  effect on cost per accepted STRICT KB.
- `proposals/`: ready-to-apply text for a lean lane quickstart, the infra-5 priority list with estimated
  recoverable bytes, and any brief template changes.
- Any measurement scripts you write (stdlib Python, run with -I).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
