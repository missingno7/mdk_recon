# Lane {lane}: is the draft the right program? Rewrite it from the original code

The project rebuilds the C source of a 1997 Windows game so that its original compiler (Watcom C 11.0) produces the same bytes. 1,227 of 1,268 functions are exact. Yours are among the last ones. Their stored drafts stay
short of exact after hundreds of thousands of searched variants. In several earlier cases the reason was simple: the draft was a WRONG PROGRAM, or a right one with tricks, that only imitated the registers.
Work from D:/Prog/mdk_recon with `python`. Your functions, in this order:
{funcs}

## Per function
**A. Derive the program yourself, before you look at any draft.** `build/lanes/{lane}/VA/original.txt` is the complete original code with symbol names. Read all of it. Write down for each variable what it holds, each memory access
(address, size, signed or not, order), each call with its arguments, each condition (signed, unsigned, float), each loop bound, and each value that has a stack home of its own. Use evidence about the author's spelling:
- `python tools/packet.py VA` prints the PS1 locals (the author's own names and types, with block numbers), the declarations, similar accepted functions and earlier notes, but ALSO the stored draft. Redirect it to a file
  and for step A read only the sections "Declarations used", "PS1 version" and "accepted functions contain".
- Sibling functions in the same src/ file that are exact: how does this author write the same thing (loops, tests, struct access, macros)? Copied code usually has the same spelling everywhere.
- `python tools/packet.py --type NAME` prints a structure. `python tools/like.py --at ADDRESS N` lists exact functions with the same instructions, so their source shows a spelling that gives them.
Then write `build/lanes/{lane}/VA/plain.txt`: the plainest natural C body, from your own derivation.
**B. Audit the stored draft** (`build/best/VA.c`, the body in src/ and the section "Best body" of the packet). Compare with your derivation, block by block. List every point where the draft is another program (wrong or missing
or doubled access, wrong order of side effects, wrong bound, wrong signedness, read of a variable that is not set, value computed from the wrong variable) and every trick (useless copy, variable with two unrelated roles, cast
without purpose, odd operand order, different spelling in copied blocks). Where you and the draft disagree, decide with the addresses of the original instructions. The draft can also be right and you wrong: say so.
**C. Make it exact.** Start from the plain program, not from the old draft, even when it scores worse at first. Turn the open points into a template and sample it:
  `python -B tools/forms.py SRC/FILE.c name_=VA FILE.c TEMPLATE.txt --minutes 3 --jobs {jobs} --seed 1 --out build/lanes/{lane}/VA/f1`
  In a template `[[a~~b~~c]]` is a choice between texts (may be empty or nested), `[[x=a~~b]]` names it and `[[x?c~~d]]` elsewhere follows it, and `<<` / `>>` on their own lines around a list of declarations sample their order too.
  FILE.c is a full copy of the source file. Score 0 is exact; differing instructions count first, then stack homes. If nothing is exact after about 50,000 versions the template lacks an alternative: more time does not help, think about the first
  remaining difference instead. Put all orders of independent statements in the template, also those that contradict the order in the code: the compiler moves loads and stores.
  `python -B tools/bsearch_try.py SRC/FILE.c name_=VA COPY.c --diff 20` shows the remaining differences of one full copy. `python tools/round.py VA BODIES.txt --lane {lane} --minutes 2 --jobs {jobs}` tests 5 to 30 bodies separated by `=====`.
  When every instruction is right and only stack homes differ: `python research/stackslots/order.py -h` and `reorder.py -h` compute the declaration order.
  A wrong register with right instructions usually means one temporary too many or too few: `?:` against if/else, a product or sum with or without a variable, a float argument, a pointer against an index, a structure member against a global.

Keep your context small: long output into files, then read parts. Stop on a function after about 8 rounds without a new cause, or three rounds that gain nothing, and take the next.

## Deliver (also when nothing is exact)
`build/lanes/{lane}/VA/plain.c`: full copy of the source file with the best VALID natural version. `build/lanes/{lane}/VA/AUDIT.md`, at most 60 lines: verdict on the old draft (RIGHT PROGRAM / WRONG PROGRAM / RIGHT WITH TRICKS) with
addresses; what you changed; score of the old draft and of plain.c; the first remaining difference and the causes you excluded; anything that the compiler seems unable to make from C (with addresses and reason).
If exact: `build/lanes/{lane}/VA/exact.c`.

## Rules
Valid, natural C that a game programmer would write: no undefined behaviour, no asm, no pragmas, no volatile, no dummy variables or statements, no always-false tests, no byte arrays, no integers that hold pointers. Never copy
original machine code into a source. Keep the line count of files that use `__LINE__`. Write only inside build/lanes/{lane}. Never edit src/, config/, tools/, docs/, research/, assets/. No commits, no promote.py --publish. No background
processes, one search at a time, at most {jobs} jobs.
Never claim more than the tools print. A different program with a better score is a failure, not progress.

Final answer: `STATUS: done | partial | blocked | failed`, then at most 15 lines: per function the verdict, old and new score, exact or first remaining difference, best idea left.
