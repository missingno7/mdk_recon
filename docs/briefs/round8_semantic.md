# Lane r8sem: rebuild missing logic, then let the search finish

Write only in `candidates/r8sem/` and `build/r8sem/`. Never edit src/, tools/, config/, docs/, research/ or
recovery.json. Never commit, never run promote.py --publish. Never touch assets/. Leave no background processes.
Another process is using the CPU heavily; do not stop it. Follow docs/worker_brief.md for evidence sources and rules.

We now have a search that fixes spelling (declaration order, temporaries, loop form, casts, statement order) without
help: `python tools/bsearch.py src/main/x.c func_=VA --src CANDIDATE.c --minutes 5 --jobs 6 --out build/r8sem/bs`.
It cannot invent missing logic. So do not spend time on register or stack-slot differences. Your job is the
structure: every block, call, loop, branch, constant and memory access of the original present, in the original
order, with the right types and the right repeated code (macros, or helpers expanded inline).

Functions, in this order (our size / original size):
1. 0043731c STREAM_DrawClippedTri_ src/main/stream.c (476 / 5,972). Almost certainly one clipping step repeated by a
   macro for several planes. Find the repeat period in the disassembly first, write the macro once from one
   expansion, then check that each other expansion differs only in its parameters.
2. 0043f370 CalculateObjectTFBBOX_ src/main/tr_alien.c (479 / 1,168). Probably an inner transform written out or
   expanded from a macro. Look for the same expansion in accepted functions.
3. 0043af28 anim_apply_matrix_track_ src/main/tr_alien.c (300 / 476).
4. 0041357c FALL3D_RenderLandscape_ src/main/fall_3d.c (1,018 / 1,166).

For each: compare instruction by instruction (`python tools/show.py VA`, `tools/try.py FILE --tu TU --diff`), use the
MDK95 and MDK3DFX bodies and the PS1/Mac symbols in research/ for names and locals, and reuse macros and types that
accepted functions already use. When size and call/branch sequence agree, run bsearch for 5 to 10 minutes, read what
it changed (`tools/bsearch_min.py`), and use that as a hint about the real source. Then improve the structure again.
Stop on a function after two rounds without a better structure and go on to the next.

Deliver full TU copies in candidates/r8sem/src/<dir>/<file>.c, with all currently accepted functions in those TUs
still STRICT (check with `python -B tools/promote.py --batch ... --scratch build/r8sem` dry run, manifest from
`tools/pubmk.py`). Report `candidates/r8sem/REPORT.md`: per function the structure found, evidence, bsearch score
before and after, what is still wrong. Final message: first line `STATUS: done | partial | blocked | failed`, then at
most 15 lines.
