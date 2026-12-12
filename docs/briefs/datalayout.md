# Research: Watcom 11.0 data segment layout rules (BSS, CONST, _DATA) for MDK

Several pilot lanes (`candidates/palloc/REPORT.md` BSS section, `candidates/pmem/REPORT.md` "Globals and
literals", `candidates/pgif/`, `candidates/psnd/`) found that functions match except absolute data references,
because the order/offsets of a TU's BSS / _DATA / CONST items differ from the original. Older Watcom (10.x DOS)
was found to order `_BSS` by size rank, groups of 25 declarations, then `hashpjw(name) % 241` (see
`docs/watcom_playbook_cyberstorm.md` and `C:\Users\jiriv\.claude\skills\matching-decompilation\references\compilers\watcom.md`);
palloc reports that renaming arrays moved BSS publics in 11.0 and that the old rule did not obviously apply.
Your directories: `research/datalayout/` and scratch `build/dl/` (short paths). Compiler: `C:\tools\watcom-11.0`
`binnt\wcc386.exe` with `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi` (also test `-zp1`). Use `tools/omf.py` to read
objects. Read-only everything else.

1. With controlled synthetic TUs, determine exactly how WCC386 11.0 orders and aligns: uninitialized globals
   and statics (`_BSS`), initialized data (`_DATA`), string literals and const data (`CONST`, `CONST2`), static
   locals, and how this depends on names, sizes, types, declaration order, first use, `static`, `-zp`, and
   whether externs/declarations without definitions matter. Derive an executable model
   (`research/datalayout/layout_model.py`: given a list of definitions in source order → predicted offsets) and
   validate it on random generated TUs (report accuracy; keep failing counterexamples).
2. Validate the model on the pilots' real candidate TUs (copy them into build/dl; do not edit candidates/):
   given each TU's oracle data references, can the original declaration set/order be inferred? Write a tool
   `research/datalayout/solve.py` that, given observed oracle offsets of a TU's data items (from relocation
   targets relative to the segment base), proposes declaration orders/names-independent arrangements consistent
   with the model, or reports that names must change (if the hash depends on names, original names may be
   recoverable/constrained — test this with PS1 original global names from research/ps1/globals.json).
3. Also determine WLINK 11.0's concatenation of same-named segments across objects (object order) with a
   multi-object link probe, as evidence for whole-image layout later.
4. REPORT.md with the rules (status verified/supported/hypothesis, counterexamples), the model accuracy and how
   lanes should use it.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
