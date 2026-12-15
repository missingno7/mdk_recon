# Lane r8dot: the repeated inline vector operations

Write only in `candidates/r8dot/` and `build/r8dot/`. Never edit src/, tools/, config/, docs/, research/ or
recovery.json. Never commit, never run promote.py --publish. Never modify assets/ or copy from it; project tools may
read it. Leave no background processes. A long search uses most of the CPU; do not stop it.

Lane r8ali found the same 24-byte FPU sequence (first FLD through an indirect FSTP, fixed registers, `fxch`) at
0045e9b5, 0045eaa4 (tinertia_alien), 004094b3 (cyl_bsp_coll), 004097eb, 004098d8 (cyl_bsp_coll_node) and 00462991
(tmove_bullet). See candidates/r8ali/REPORT.md and candidates/r8bul/REPORT.md. Find out what it was in the source.

1. Search all three executables for this sequence and for close relatives (other dot, cross, add, scale, distance and
   matrix operations with the same style), by byte pattern with registers and displacements masked. Table every
   occurrence with its function and whether that function is accepted.
2. For occurrences inside accepted functions, read how our matched C produces them. If accepted C already generates
   the sequence, the answer is that macro or helper: apply it.
3. If not, test natural C: macros, static inline-able helpers (`__inline`, functions in the same TU that WCC386 -oaxt
   expands), struct pointers, float against double temporaries, argument order. `tools/bsearch_try.py` with `--spec`
   tests many forms at once.
4. Only if C cannot produce it: collect evidence for or against a Watcom `#pragma aux` inline routine in the original
   (instruction choices WCC386 never makes, fixed parameter registers at every site, identical bytes at every site,
   Watcom's own headers or period Shiny/Watcom vector libraries using the same code). Do not use one in a
   candidate. Report the evidence; the project decides.
5. If you find the C form, rebuild the affected functions (src/main/tr_alops.c 0045e810, src/share/cyl_coll.c 004093e0 and
   00409680, src/main/tr_bull.c 00462708) starting from the newest file in build/bsearch/all/<va>-*/best.c or
   candidates/*/ready/<va>.c, and write full TU copies to candidates/r8dot/ready/<va>.c for the search.

Report `candidates/r8dot/REPORT.md`. Final message: first line `STATUS: done | partial | blocked | failed`, then at
most 15 lines.
