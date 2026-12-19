# Brief: one of the last four open C functions (lane f1_<name>)

MDK (1997) is being rebuilt so that Watcom C 11.0 reproduces the original bytes. 1,161 of 1,170 game functions are
exact. Four ordinary C functions are left; many lanes have worked on each and all stopped at the same kind of
residue (stack homes or one register tie). You get one of them. Work from `D:/Prog/mdk_recon` with `python`.

## What counts
Only byte-identical code (`tools/round.py` prints DONE, then `tools/try.py`/`promote.py` dry run says STRICT).
A lower score is not a result. A remaining honest mismatch is better than a fabricated or semantically doubtful match.

## Rules
- Write only inside `build/f1_<name>/`, `candidates/f1_<name>/` and `research/f1_<name>/`. Never edit `src/`, `config/`,
  `tools/`, `docs/`, `assets/`, `recovery.json`, other research directories. No commits. No background processes left running.
- Set `MDK_SCRATCH=build/f1_<name>` for every tool call (PowerShell: `$env:MDK_SCRATCH='build/f1_<name>'`; bash: `export`).
  Use `--lane f1_<name>` with round.py. Run at most one round.py or search at a time, `--jobs` at most 4.
- Valid, natural C a game programmer of 1997 would write: no asm, pragmas, volatile, dummy variables or statements,
  no read of a local that was never set (unless the original provably does; say so), no integers holding pointers,
  no `__LINE__` literals. No change to other functions. Keep the line count of the file when it passes `__LINE__`.
- Only the natural form may be delivered. A search hit is a lead: reduce it (`tools/bsearch_min.py`), find out what the
  compiler needed, write the natural equivalent and test that.

## State you inherit (read this first, about 15 minutes)
- `python tools/packet.py VA` and `AGENTS.md` section "How to match a function".
- Reports of the last lanes: `research/alloc2/REPORT.md`, `research/alloc1/REPORT.md`, `research/reason2/REPORT.md`
  (snowboard), `research/reason3/REPORT.md` (check_connect), `research/struct1/REPORT.md`, `research/blind/REPORT.md`,
  `research/mk1/REPORT.md`, `research/stackslots/REPORT.md`, `docs/codegen_rules.md`, the last two days of
  `research/handoff/log.md`. They list what was tried. Do not repeat a search they ran; say what you do differently.
- **The stored best bodies no longer apply to today's source.** `src/` changed after they were written (storage and
  port work): today's `src` body scores far worse than the documented best, and the old best TU does not compile
  against today's headers. The old tree is kept for you: `build/f/old/src/` (sources of commit 1480ab0) with its
  headers in `build/f/inc/`, and the candidates as `build/f/{stream,cam,damp,conn}.c`.
  `python research/final1/envsweep.py TU build/f/X.c name_=VA --inc "D:\Prog\mdk_recon\build\f\inc" --cwd 42-42`
  reproduces the documented score in the old context.
  **Step 1 is to rebase:** bring the best old body into today's `src/<dir>/<file>.c` (names, member spellings such as
  `GAME_STATE.level_index`, `FIELD(x)`, new declarations) until `tools/round.py VA BODY --lane f1_<name> --minutes 0`
  gives the documented score. `tools/members.py` matters here: reading a global as a structure member or as its own
  `extern` compiles differently. If a declaration of the file or a header must differ, work on a full copy and pass
  `--context COPY.c`; list every such difference in your report (the integrator decides).
- **Excluded, do not retest:** the function's code does not depend on the compiler's working directory length (25 to
  110 bytes) or on the header root length (+0 to +12); every one of the four gave one code over all 1,118 combinations
  (`research/final1/envsweep.py`, 2026-12-19). The residue is in the source.

## Method (what is different this time)
1. **Derive the program from the original code before you trust any draft** (`docs/briefs/audit21.md`): blocks, every
   memory access with width and signedness, every x87 load/store width, every stack slot with its size, its first
   write, its reads and its lifetime, the registers that hold values across calls. `python tools/show.py VA` gives the
   listing. Write this slot table down (`research/f1_<name>/slots.csv`). Then compare it with the body: each original slot
   must have exactly one source value with that lifetime; each source local must have exactly one slot or register.
   The earlier lanes concluded "the set of variables is wrong" but kept the drafts' set. Question the set itself:
   one variable with two roles, two variables that should be one, a struct local (Point3D, a small record) where the
   draft has scalars or the reverse, a parameter copy, a value kept in a global or a member instead of a local,
   float against double locals, int against short or char, a block-scoped variable, a static local.
2. **Use every other build of the same function as a second observation.** MDK95.EXE and MDK3DFX.EXE contain the same
   function (other addresses, same Watcom): differences between the three builds show what is a temporary and what
   is a variable. The PS1 symbols (`research/ps1/functions.json`, the author's locals with types, block numbers and
   declaration order), the Mac PowerPC code (`research/mac*`) and the unoptimised Aug-1996 DOS demo
   (`research/demo/correspondence.csv`, `MDKDEMO.asm.txt`: one stack slot per source variable, statement order
   visible) are independent evidence for the variable set. Check whether the demo has your function; if it has,
   its frame is the most direct evidence there is for the declared locals.
3. **Ask the compiler, not the score.** `tools/wcctrace.py` and `research/stackslots/{trace,predict,reginv,rank,rounds,
   homes,order}.py` show the allocator's own names, conflict savings, sort and slot reuse for a body. For each home
   that differs, name the compiler temporary or variable that sits there in the original and in ours, and what would
   have to exist (or not exist) for the sort to give the original place. That is a hypothesis about the source; test
   it with a body that has a natural reason for the change. Compare the trace of two near bodies that each get a
   different subset right: what do their name lists differ in?
4. **Minimal reproductions.** When a tie or a home depends on a small construct, cut the function down to a
   stand-alone probe that still shows the original behaviour and the miss, and vary one thing at a time there.
   Record the rule you find (trigger, effect, counterexample) even if the function stays open: it goes into the
   shared compiler notes.
5. Search (`round.py --minutes N`, `tools/bsearch.py`) only from a body whose program you have checked, to settle
   spelling. Stacking equal-code edits and declaration-order sweeps are exhausted (ties.py, formorder.py, 820,000
   sets); do not run them again.

Stop when the function is exact, or when you have spent a serious effort (several distinct structural hypotheses
with compiler evidence, not variations of one) and can state precisely what is left.

## Deliverables
- `candidates/f1_<name>/ready/<va>.c`: full copy of today's TU with the exact body, natural form (only if exact), plus
  any header or other-file change it needs as full copies next to it, named in the report.
- `candidates/f1_<name>/near/<va>.c`: otherwise the best semantically correct body on today's source.
- `research/f1_<name>/REPORT.md` (at most 120 lines): result; the slot table findings; each structural hypothesis with
  its evidence and outcome (also the failures); compiler rules found, with minimal reproductions under
  `research/f1_<name>/probes/`; semantic doubts (what the original does that the body does not, or the reverse);
  the exact remaining difference and the most promising next step.
- Final message: `STATUS: exact | near | blocked`, then at most 15 lines.
