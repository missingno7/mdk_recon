# Lane @LANE@: get functions structurally right, the search does the rest

Write only in `candidates/@LANE@/` and `build/@LANE@/`. Never edit src/, tools/, config/, docs/, research/ or
recovery.json. Never commit, never run promote.py --publish. Never modify assets/ or copy from it; project tools may read it, so promote.py and gate dry runs are allowed
(run them one at a time; if the writer lock is held, wait and retry). Leave no background processes.
A long search is using most of the CPU; do not stop it. docs/worker_brief.md lists the evidence sources (MDK95 and
MDK3DFX bodies, PS1 and Mac symbols, demo, accepted functions) and the source rules.

Functions (TU, VA, name):
@LIST@

## How the work is split
`tools/bsearch_all.py` runs all day. It tries hundreds of thousands of natural spellings per function: declaration
order, scopes, temporaries, casts, statement order, loop and condition forms. It has matched functions that had
hundreds of wrong bytes. So never hand-tune registers, stack slots or instruction order. The search cannot invent
missing logic, wrong types, wrong struct fields, missing or wrongly factored macros, or a different algorithm.
That is your job: make every block, call, loop, branch, constant and memory access of the original present, with
the right operand types and the right amount of repeated code.

## Loop
1. `python tools/bsearch_try.py TU name_=VA FILE.c --diff 40` scores a full TU copy and lists every region that does
   not align (0.5 s). Start from the better of src/ and `build/bsearch/all/VA*/best.c` or `build/bsearch/s1/VA/best.c`
   (search results; read them as hints, their edits can be ugly).
2. Sort the regions into (a) real structural differences: extra or missing calls, branches, loads, stores, FPU
   operations, constants, different operand sizes or signedness, shared against repeated tails; and (b) the same
   operations with other registers or slots. Ignore (b).
3. Fix (a), largest region first. Use `--spec` to test many alternatives in one run. Prefer the spelling already used
   by an accepted function for the same operation (shared macros in src/include, similar code in the same file).
4. When a version is structurally better, write it as a FULL TU copy to `candidates/@LANE@/ready/<va>.c` (lower-case
   8-digit VA; only that function and the declarations it needs differ from src/). The search picks it up within
   minutes and writes to `build/bsearch/all/<va>-<hash>/` (report.json, best.c, hit*.c). Go on with the next function,
   then come back: read what the search changed, and what it could not fix, and improve the structure again.
5. Do not run bsearch yourself. Stop on a function after three rounds without a structural gain.

Keep code natural: correct types, no inline asm, no volatile, no unused variables, no filler. Do not break other
functions in the TU (prototype or struct changes affect them): check your last ready file once with
`python tools/pubmk.py candidates/@LANE@/<va>.json ...` + `python -B tools/promote.py --batch ... --scratch build/@LANE@`
(dry run), or say that you did not.

Report `candidates/@LANE@/REPORT.md`: per function the structural causes found (with the instruction evidence), score
before and after, search result, and what is still structurally wrong. Note anything that may apply to other
functions (a macro, a type, a field, an inline expansion). Final message: first line
`STATUS: done | partial | blocked | failed`, then at most 15 lines.
