# f1_stream | 00433b50 STREAM_init_ (3168 bytes): exact

## Result
- `candidates/f1_stream/ready/00433b50.c` (full copy of today's `src/main/stream.c`, only the body of STREAM_init changed).
  Dry-run gate `python tools/try.py candidates/f1_stream/ready/00433b50.c --tu src/main/stream.c`: **STRICT, 3168/3168**,
  every reference resolved (the seven colour_ramp references bind to the file's own `_DATA`, nothing unbound), all 30
  functions of the file STRICT (today's src: 29 + this DIFF). `tools/round.py ... --minutes 0`: DONE, lost [].
  `tools/stable.py`: 40 runs, one object. No header or other file changes. Line count of the file +7 (the file has no `__LINE__`).
- The same body, with MDK95's source differences applied (`lab.to95`: no texture/palette set-up, no RGBA table stores),
  compiles to MDK95.EXE's code of the function (0042b270) instruction for instruction, including its different LUT
  pattern, its different first interpolation and its different stack homes. That is a second, independent check of
  every tie in the function. MDK3DFX (0042aec0) equals MDKD3D except one call less before the loops; same pattern.

## What the source is (differences from today's src body)
1. `GAME_STATE.stereo_enabled`, `GAME_STATE.game_state = 5`, `config.skill` instead of the separate externs
   `stereo_enabled`, `game_state`, `skill` (FIELD). **This was the whole residue** (rule 1 below). `level_index` may
   be either spelling (no change); the body uses `GAME_STATE.level_index`.
2. `stream.<alien>->flags |= 8;` stands after `anim`, not at the end. Both builds accept it after anim, frameno,
   animpause, framespd or speed and reject every other place (after iframeno only MDKD3D). The flag temporary takes
   CH/CL, which ends the register life of the 1.0f constant: `scale` is stored from ECX, `vel.y` as an immediate.
3. `stream.gunter->anim = stream.gunt_anim;` follows `scale` as in the two other blocks (MDK95 shows it directly).
4. `stream.currentcreatedepth = stream.currentviewdepth = 0;` (store order; was bound the other way round, masked code equal).
5. Declarations after the PS1 symbols: `byte lut[9]; byte *data; int iw, ih, i;`, then `{ byte templut[1024]; ... }`
   and `{ int n, j, steps; ... }`. `data` keeps its name (PS1: `temp`) because the header macros use it. `steps` is
   not in PS1's block (n, j); without a variable the compiler re-reads `colour_ramp[n].steps` everywhere (tested), so the
   PC source has one. Today's flat declarations give the same code; so do `palette[256][4]` and `i++` in the for header.
- Everything else is the natural body: symmetric interpolation `(lut[c] * (steps - j) + lut[c+3] * j) / steps`,
  `STREAM_GetAlien(stream.currentviewdepth + 16.0f, ...)` inline, `vel.y = 1.0f`.
- The old 22-point body (`data/old22_tu.c`) was wrong in four places that compensated one another: a swapped blue
  interpolation, `double depth` as a local, `vel.y = 1.0`, flags before speed. It gave MDK95's interpolation and tail
  too, which is why it looked so stable. Do not use it as a model.

## Slot table (slots.csv)
Nine homes: templut 1024, lut 9, data, iw, ih, i (all address-taken), steps, and two compiler homes (n*4 induction
value; `level_index >> 1` for fild). `n` itself is never stored. MDK95 orders the last three homes differently
(n*4 at -0x20, steps at -0x1c, temp at -0x18); the delivered body reproduces both orders, so the variable set is right.

## Compiler rules found (Watcom C 11.0, base profile)
1. **An extern scalar is a conflict, a structure member is not.** Every scalar or pointer global that a function names
   (`extern int skill;`) adds one entry (`class1`, savings 0) to the function's conflict list. The same object read as
   a member of an extern structure adds none. Code identical, list length N different.
   Reproduction: `probes/m1.c` (4 conflicts) against `probes/m2.c` (1 conflict), same instructions.
   Here: 224 conflicts with three externs, 221 with members (2 `class1` left: light_luts, free_alien).
2. **Equal-savings ties are decided by N.** The allocator visits conflicts in the order of the rough sort (savings
   descending, gapped exchange sort from gap N/2, not stable: research/regalloc1). Temporaries of equal savings are
   permuted by their positions and by N. One conflict more or less anywhere changes ties in distant code.
3. **The alternation of the six LUT calls.** Per call three temporaries have equal savings (5641): A = `i<<8`,
   B = the load of light_luts, C = `A + constant`; the sum goes to ECX (parameter). Visit order decides:
   C before A and B: C takes ECX (affinity 2), then A is forced to ECX: index scaled in ECX, light_luts in EAX.
   Otherwise A takes EAX (first of the list, no affinity) or B takes ECX: index in EAX. Call 1 has only A and B.
   `sim.py TRACE.json` predicts the pattern from a `tools/wcctrace.py --full` trace without compiling (verified on
   every body traced: old 22 CAAACA, natural CAAACA, final CACACA, MDK95 forms); `--perturb` lists the single
   insertions and deletions that give a wanted pattern; `sim2.py` scans counts before/after the loop for two builds.
   The byte stores of the alpha constants (BH, CL, AL, CH, AH, BL) are scratch requests of the rotating byte rover
   and have no part in it. Probe: `probes/p2.c` (six calls after six byte stores, index address-taken) gives CAACAA.
4. **Block cut at 76 instructions.** The code generator ends a block at the end of the statement that brings it to 76
   or more IR instructions (counted at generation: `probes/ircount.py`, `probes/b1..b7.c`; interpolation 8, a
   six-store chain 18, an alpha store 3, LUT call 13/14, `i++` 2). The inner loop is cut after the third store chain
   (78) in MDKD3D and after the fourth call (79) in MDK95. Later blocks of the loop were not cut again in the real
   function (101 and more instructions); the reason was not found.
5. **32 temporaries per block get a dataflow bit in the first round.** The earliest temporaries of a block beyond 32
   are not scored in round one (savings 0, no bonus) and are allocated last. MDKD3D's first loop block has 33: the
   zero-extended lut[0] is deferred. MDK95's has 37: the whole first interpolation is deferred, hence its other shape.
6. `x = y = 0` writes y first; the gate sees it only through bound relocations (already in docs/codegen_rules.md).

## Hypotheses, in order (each with compiler evidence)
- H1 partial-register history of the alpha stores decides the tie (set_palette_range analogy): **no**. Trace: the stores
  are rover requests; the six calls are allocator leaves. Cause is rule 3.
- H2 one conflict more before the loop temporaries or one less after them fixes the old 22 body: sim predicted it,
  diagnostic statements confirmed the LUT pattern (CACACA), but the first interpolation and the tail then broke:
  the old body's other spellings were tuned to the wrong N. So the old body is not one step from the truth.
- H3 a variable for `steps - j` (PS1 `int a`): **no** (worse in both builds). PS1's `a` are locals of inlined
  fixed-point helpers in single-line blocks at lines 237, 269, 292, not locals of this function.
- H4 no `steps` variable (hoisted by the compiler): **no**, the loop changes completely.
- H5 the block cut lies elsewhere in the original: **no**; the cut and the deferred temporaries of the natural body
  already give both builds' first interpolation.
- H6 MDK95 as a second equation: with the old body MDK95 needed one conflict *less* before the loop, MDKD3D one more.
  `sim2.py` over (before, after) found one common point near: natural depth expression (one less before) and
  **three less after**. Diagnostic deletions of three conflict-owning statements made loop, tail and homes right in
  both builds; the homes also needed an odd number of late temporaries among the three.
- H7 what removes three conflicts without removing code: the three extern scalars (rule 1). 64 member/extern
  combinations of stereo_enabled, game_state, skill and level_index: exactly the five with all three as members are
  exact in both builds.

## Other builds and sources
- Aug-1996 DOS demo: no STREAM_init (no stream strings in MDKDEMO). PS1 STREAM.CPP:453 gives the locals and scopes used.
- `builds.py` prints the three Windows builds side by side; `data/` holds the two listings the lab compares with.

## Semantic notes
- Original quirk kept: `make_xform_deg_xyzs` is called with `->scale` before `scale = 1.0f` is assigned.
- `STREAM_AddLayer(); for (i = 1; i < 31; i++) STREAM_AddLayer();` and the if/else for laststream are as the code shows.
- No doubt remains about behaviour: every instruction and every reference is the original's.

## For the integrator
- `src/include/fields.h` still declares `stereo_enabled`, `game_state`, `skill` for other units; nothing to change there.
  Other open or future functions that read state or config scalars: try the member spelling first
  (`tools/members.py` scores by bytes and cannot see this effect when the code stays equal).
- The comment `/* UNRESOLVED: shape */` before the function is still in the candidate; remove it on promotion.
- Tools (research/f1_stream): `lab.py` (both builds, region scores), `sim.py`, `sim2.py`, `lst.py` (conflict list of a
  trace, diff of two), `blk.py` (block structure of the loop from a trace), `builds.py`, `probes/p.py` (compile and
  list a probe), `probes/ircount.py`. Scratch and the experiment scripts x1..x25 are in build/f1_stream.
- wcctrace failed with "control mismatch" (traced object differs from the plain one) on some MDK95-form bodies; the
  delivered D3D file traces and compiles to one object.
