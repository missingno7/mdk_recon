# Research: how WCC386 11.0 assigns stack slots and frame size (x87 temporaries, spilled locals)

Recurring residue across lanes: instructions identical, but frame size and EBP displacements of locals/x87
temporaries differ: `candidates/psnd` (SOUND_ProcessConicSound 403750: sub esp 54h vs 50h, 68 displacement bytes),
`candidates/prdb` (0040B558), `candidates/core20` (airstrike_anim: seven displacements), `candidates/core14` (two
fan functions), `candidates/core05` (streamer drawing). Read those REPORT.md sections and `docs/codegen_rules.md`,
`docs/watcom_playbook_cyberstorm.md` (Rayman found "home sort / colour tie" mechanisms in 10.6 and built
`D:\Prog\rayman_recon\tools\explain.py` / `cgtrace.py` (allocator observation via debugger) — read them read-only,
they may be portable to 11.0's wcc386/wccd386.dll).
Your directories: `research/stackslots/` and scratch `build/ss/` (short paths). Compiler `C:\tools\watcom-11.0`
`binnt\wcc386.exe` with `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`. Do not edit candidates/ or src/.

1. With controlled synthetic C, determine the rules by which 11.0 orders stack homes: declaration order, first
   use, use counts / loop weights, type (double/float/int/aggregate), address-taken, x87 spill temporaries
   created by the compiler (conversions int<->float, FIST, comparisons), block scope, and how frame size is
   computed (alignment, dead slots). Produce an executable predictor if possible and its accuracy.
2. Apply to the real residues listed above (copy candidate TUs into build/ss): find source-level changes (natural
   C only — no dummy variables) that make them STRICT, or prove which ones need information we lack. Report every
   fix as a candidate patch (diff) per lane file in `research/stackslots/patches/` with the try.py verdict
   (`$env:MDK_SCRATCH='build/ss'`; `python tools/try.py ... --test-symbols candidates/<lane>/bindings.json`).
3. If allocator tracing (like rayman cgtrace) is feasible for 11.0, build it as `research/stackslots/trace.py`
   and document how lanes use it.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
