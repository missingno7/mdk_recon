# Research: plan and diagnostics for the 104 KB script interpreter `tcmd_alien` (00440BC8, 103,868 bytes)

This one function is 21% of all game code (tr_alcmd.c). It is kept as a single inventory extent (D7); never
split it or give partial credit. The goal is a cost-efficient, measurable path to matching it.

Your directories: `research/vm/`, scratch `build/vm/`. New tool files allowed: `tools/blockdiff.py`,
`tools/test_blockdiff.py`. Read-only elsewhere. No commits.

Evidence:
- `python tools/capsule.py tr_alcmd --out build/vm/capsule.md` (lines 762-23947 are tcmd_alien)
- PS1 SYM: research/ps1 (is the interpreter a function there, with line numbers or per-command functions?)
- Mac names and signatures: research/mac (tracebacks may name per-command helpers)
- the 1996 unoptimized demo (research/demo; frame spans are in the capsule demo section)
- docs/codegen_rules.md
- the sibling lesson `D:\Prog\lameduke_recon\tools\blockdiff.py` and AGENTS.md section (read-only), where a
  single huge function was matched by tracking basic blocks matched over time

1. Structure map. Dispatch (the 253-way switch, its table, case-to-handler mapping), the shared exits, the
   common prologue and epilogue and the local-variable frame. Handler sizes and grouping, the repeated idioms
   across cases (macros or inline helpers), and the script opcode semantics as far as recoverable (names from PS1,
   Mac or demo strings). Output `research/vm/cases.csv` (case, target VA, size, idiom class, likely source
   construct, evidence).
2. `tools/blockdiff.py`: a diagnostic measure of progress for one huge function compiled in its full TU. It
   compares basic blocks keyed by dispatch case and control flow (matched, unmatched, gained and lost), with
   ambiguity handling. Never credit and never a proof. Validate it against a smaller known switch function and a
   deliberately broken case.
3. Feasibility: the frame layout and register allocation of a function this large under WCC386 11.0. Does the
   allocator tracer (research/stackslots) scale to it? Do whole-function properties (frame size, home order)
   couple all cases, so that matching cannot be incremental? Run small probes: a skeleton switch with N case
   bodies and see how adding a case shifts the others.
4. Plan and cost estimate: a staged approach (skeleton and dispatch first, then case groups by idiom, using
   blockdiff to measure each stage). Say which stages lean astra lanes can do and which need xhigh/max/persistent,
   with a rough budget and stop criteria. Write `research/vm/REPORT.md`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
