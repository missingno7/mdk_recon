# Traverse, round 9, lane r9tra

Eight independent TU copies are in [ready](ready/). All nine targets remain **UNRESOLVED** (gate DIFF). No new STRICT, RELOC_NORMALIZED or EQUIVALENT claim. No new bindings, inventory changes or boundary concerns. The unmodified 4065f6 seed is still the best structural lead for check_connect.

## Scorecard

The TU is `src/main/traverse.c`. Source, entry and final are fresh `bsearch_try.py` scores with symbol penalties. Entry is the best available search state by its recorded score at the start. Report scores in parentheses predate the rescore. Sizes are scorer bytes, including its copy's alignment, with MDKD3D on the right. A higher score can accompany a necessary correction to a store or conditional test.

| VA | Function | Source | Entry snapshot (report) | Entry | Final | Size | Changed CONST exclusions |
|---|---|---:|---|---:|---:|---:|---:|
| 0041a304 | tfire_gun_ | 13499 | ed6e18 (2248) | 2248 | 1216 | 2084/2088 | 16 |
| 0041b0c0 | traversal_load_ | 8428 | 1bec4f (1912) | 1992 | 486 | 2472/2472 | 60 |
| 004174d0 | calc_camera_ | 11396 | f8ab2f (1480) | 1496 | 2200 | 2560/2584 | 52 |
| 0041d4d8 | traversal_action_ | 2384 | c4ea67 (1344) | 1440 | 1390 | 3159/3152 | 50 |
| 0041c550 | check_connect_ | 7405 | 4065f6/start (726) | 726 | 726 | 3451/3444 | 32 |
| 004185f0 | draw_arena_ | 11191 | 297eae / a7b051 (568) | 568 | 568 | 2576/2572 | 19 |
| 004183f0 | BirdsEyeView_ | 1646 | 064efa (352) | 401 | 381 | 516/512 | 10 |
| 0041e128 | draw_view_ | 17 | source | 17 | 15 | 540/540 | 0 |
| 0041eb10 | draw_sniper_bullets_ | 2062 | a1477f (158) | 254 | 1384 | 1164/1152 | 16 |

[All 436 residual regions](regions.tsv) are indexed by original VA, instruction counts and cause. The last columns are the scorer's aligned instruction text. It masks relocations. The per-function notes below use the original addresses with the common `0041` prefix omitted for code in this TU. They also cover differences hidden by alignment or masking. Scratch files under `build/r9tra/` include `<suffix>.asm`, `.diff` (source and entry), `.ed` (entry edits), `.new` (ready), `.objlist` (full TU), and `0041<suffix>.refs` (OMF references).

## Findings by function

### 0041a304 tfire_gun_

The entry's third call returned into a shadowed `value`. Its self-assignment left the outer score stale. At a588, a635 and a6dc the original keeps each result for its own comparison (FST to frame offsets -28, -3c and -40 hex, followed by FLDZ and FCOMPP). The bad third path popped to -50 then reloaded -28. A separate `body_score` now feeds both the test and update. The part path still uses the per-object transformed box, the fallback tests the alien box and both BSP paths have their own registration and ricochet logic. `intersect_bsp_gettri` supplies a `Triangle *` on both paths.

A single shared result scored 5823 and three outer locals 5946. The block-local correction scored 3552. Search c61ca7 then found 1312, eventually 1216. At a849/a850 the original subtracts from a word and checks that word again. The a8a3/a8aa maximum-HP transfer is also word sized. A short local reproduced that transfer at 1312, but the full compile of one spelling changed the length of the neighboring unresolved traversal_load by four bytes. The final 1216 version copies the word directly, uses a float for the fallback X midpoint and reuses the finished part loop's integer for the hit flags. Only tfire_gun changed in the full masked sibling comparison.

Residue at a407/a467 is the placement of the second-arena null check and back edge. Both tests are present. Two zero stores move at a780/a789. At a958-a97b the compiler scales the 7-times-part index separately instead of using scale four in both field operands. The actual field offsets agree. The last difference is alignment.

### 0041b0c0 traversal_load_

At b104/b10a the LOAD_MSG pointer goes to 00573fa4. The one at b11a/b125 goes to 00573f90 and feeds the progress counter at b1a0. Assigning active first in C recovered those targets. The stream at b350-b377 uses four float reads for position and angle. For each glass entry, b449-b487 reads four dwords and stores their low bytes in the order blue, alpha, green, red at offsets 0,3,1,2. ECX advances before stores to 005744d4 through 005744d7, so the first effective address is 005744d8. The integer `k` holds green during this loop and is later the enemy index.

The first version scored 1394. Search 71cd1c suggested staging section 8 and reached 664 during review. Its final search report gives 512, but that variant swaps SW_THUMP and SW_DUM_M. The primary at b8b8 loads 004944f4 (SW_THUMP) before b8c7 loads 00494500 (SW_DUM_M). A `byte *sky` and the original channel stores brought this to 499, then 486 with line 2600 restored at b94f (0xa28). Integer pointer, channel array, byte locals and a separate index changed the stream code or made the score worse. The two hotspot lookups still use area.max at +18 hex. The progress updates at b7fc-b870 now align.

The remaining structural question is which pair of dwords stays live across the channel stores. The compiler advances the input early and spills a different pair at b449-b46f. The remaining hotspot and error paths differ in registers and local offsets. All 107 branch, call and return events agree in order and branch destinations by event index. The subsequent ab7cb8 reordered declarations and reached 384. Its extra declaration lines moved the literal at b94f to 0xa31. A later ab7cb8 result scored 231. It wrote alpha before blue and changed hot->id to an uninitialized pointer dereference. The stores at ba08 and ba21 use [EDI+4], the current hotspot. I kept the original store order and the initialized pointer.

### 004174d0 calc_camera_

The load at 7955 is detail_toggle (00490db0). At 7990 the original tests it first, jumps on zero, then tests pitch_adjust (00573b1c) with 7fffffff and jumps on nonzero. The entry and search 020c7c (1440) reversed these reads. The ready version restores the short circuit. It keeps double intermediates for the Y displacement and roll, and stages the three row translations for later reuse by NORMAL_ROW. An integer -20 preserves the dword comparison at 7de3 where a -20.0f variant selected a qword constant.

The third translation still lacks the original single-precision intermediate stores at 7ace, 7ae0 and 7aef. The candidate uses FADDP on the x87 stack. In 7bcf-7bfc four multiplies use a live scale instead of the original memory operand at -2c. Named partial sums, a projection vector, separate lengths and repeated dot products did not recover those stores. Intermediate rounding remains unproven. At 7c1d and 7e86 the viewport constants agree, with different register choices and a shifted shared store tail. No additional branch or call is missing.

### 0041d4d8 traversal_action_

Search moved check_passwords ahead of the timer increment. The sequence at de5c, de62, de6f, de74, de79 is INC [00573aa4], timer_now, timer_frame (0043a158), check_passwords (0042c5f0), timer_now. Restoring that sequence first scored 1582. Also, db11 jumps to db2c on no floor. Only the sprintf at db24 is conditional. The text call at db40 must still execute. Restoring this path brought the score to 1390. The d8d0-d8df call supplies three arguments to timer_display, including 4 and 44.

The compiler splits the increment into load, INC and store, accounting for the one excess known reference to damp_gametimer. At dd84 the original compares the shake coordinates directly against memory and then against 20 and 60. The compiler caches the last pair. Replacing them with local x/y scored 1352 but selected the wrong operands. Other load/test splits are at d64c and d7ed. The apparent dcf8/dd05 mismatch is alignment against two similar tests. The full compile has the original conditional paths and all 203 control transfers in order.

### 0041c550 check_connect_

No replacement submitted. The existing seed already contains the two directions of the crossing logic with explicit XOR of the strict comparisons. The Y bounds at c684/c694 and c6af/c6c1 use the same inclusive span tests. At c6a6 the original XORs EDI with [-24] and jumps to c5c8 on nonzero. The false paths at c6df-c6ef reuse zero in EDI. In the reverse direction c832 skips setting EDI to one. The repeated XOR tails at c84b and c869 each branch to c742 or c56f. The compiler materializes a boolean in memory and inserts a jump back to the common test on one path. All 186 conditional branches remain. The extra transfer is unconditional. The 0x466 multiply at cef2 differs only in registers.

Nested guards, early continues and swapped XOR operands did not beat 726. Inequality or different crossing factorizations changed the shape (1382, 2174 or 4904). Stopped after three rounds with no structural gain. The unresolved point is the zero/one materialization shared between the two span checks.

### 004185f0 draw_arena_

The score was unchanged by a real guard correction. At 89be the original tests option_a (00490e08). The JE at 89c5 goes to 8a35 and bypasses FAN_Show. The zero-hotspot path at 89d5 goes to 8a2d and still calls 00414034 at 8a30. The entry called it unconditionally. The ready body implements both paths.

At 89d7 the type is loaded once. Types 5 and 8 use the small box. The alternate block at 8fb1 handles the other types and rejoins at 8a20. At 89e2 and 89fc, qword -0.5 and +0.5 are reused for X and Y, while low Z is copied and high Z adds one. The candidate has both groups. The scorer pairs some identical instructions across the two groups. Z loads, LEA and stores near 8a0d-8a1a still interleave differently. A shared explicit tail, center point, bounds array and radius forms did not improve this. ADD_LINE takes the end-height predicate for each expansion. Remaining iterator and mask differences at 8627, 880a, 8b1a and 8bbf include an extra register copy near the inverted hide bits. The 190-entry bound is intact. Search a1bc96 reached 155 with only 35 differing bytes after declaration edits and a loop spelling change. The hotspot differences are gone in that version. At 8d99 its CMP 1 / JG compares against the equivalent bound to the original CMP 2 / JGE, so that edit has no structural benefit.

### 004183f0 BirdsEyeView_

The 064efa search result multiplied a previous translation, then replaced it with camera.scale[2]. The alternative 7c6b0a scored 362 and provided a better semantic reference. The original sums damp_loc.pos.z and overhead_height (8514-8520), multiplies the rounded height by scale at 8523-8529 and stores the unscaled height twice at 859c and 85a1. The scaled result goes to orth_mat[2][3] at 85a6. The ready version preserves all three writes and reuses the X and Y dot products. The newer 652f19 search result scored 324 but lost the VRP.z store at 85a1 and introduced a cast on the left side of a matrix assignment.

The load at 84fc/850e stages Z through a local and 851a adds from that local instead of the original global. Near 852c-8542 the zero and sine stores are interleaved differently. The direct sum scored 1420 and lost early coordinate reloads. Dropping the double promotion scored 711. Explicit repeated dots and separate height variables did not improve the structure. Stopped with the field-correct version at 381.

### 0041e128 draw_view_

The JE at e1a8 and the second guard at e1b1 both target e1bf. They skip the scope pass and the call at e1ba to HandleAirstrikeTargetGFX. Source put the latter outside both guards. Moving it inside leaves three differing bytes, all in the bg_time pointer load, dereference and write at e186/e190 (original ESI, compiler ECX). No known structural gap remains. Search a27fa1 tested 142890 variants, 30464 objects and stayed at 15. No register tuning attempted.

### 0041eb10 draw_sniper_bullets_

The search cast the centre[0] lvalue to double and cleared a temporary in place of topleft[1]. The original loads 180 at ebdf and the bit pattern for -1.0 at ebe4, writes centre[1] at ec27 (00573938), and writes orth_mat[2][1] at ec2d (00573968). At ec35 the integer 300 is loaded for centre[0] at ec7b (00573934). A 0x4072c000 high dword from the cast has no place here. The original zero run at ec42-ec74 includes both offsets at 0057393c and 00573940 plus nine matrix fields. The ready copy restores all eleven zero writes and the two integer centers. The scale constants are 3f555555 and 3fb1c71c.

Watcom still emits two zero groups and moves the -1 and scale stores. The known field references have the required counts. Split assignments, row order, a view pointer, expressions derived from dimensions, zeroing before setting the basis and a separate index failed to recover the single run. All 43 control transfers agree. The higher score reflects the restored stores and changed layout. The 1ea437 search scored 157 but used a cast on the left side of orth_mat[2][1] and replaced the write to orth_mat[2][3] with a write to a temporary. I rejected that version.

## Evidence and checks

Mac `research/mac/pc_names.csv` has high-confidence names for eight targets, including the three-argument check_connect and the arena pointer to draw_arena. draw_view retains its project label. No name changes proposed. PS1 TRAVERSE.CPP supports the function groupings. The Mac and PS1 types inform the declarations, while the PC instructions determine offsets and widths. No site in these nine functions was identified by the `research/inasm/REPORT.md` census as a pending inline expansion. The camera dot product residue is ordinary generated x87 arithmetic. No inline replacement was attempted.

For secondary evidence I searched each secondary code section for the original primary extent, wildcarding HIGHLOW fields and E8 displacements only. These are unique corroborating starts. A dash means no full-body result under that test. This test makes no claim about relocation targets.

| Primary | MDK95 | MDK3DFX |
|---|---|---|
| 0041a304 | 00432f84 | 004347ec |
| 0041b0c0 | 00433d40 | - |
| 004174d0 | 004301e0 | 004319d0 |
| 0041d4d8 | - | 004379cc |
| 0041c550 | 00435178 | 00436a44 |
| 004185f0 | - | - |
| 004183f0 | 00431100 | 004328f0 |
| 0041e128 | - | - |
| 0041eb10 | - | - |

All ready copies were checked serially with `gate.compile_checked`, `GateComparison` and `gate.protect` under the accepted profile. They retain all 48 prior STRICT claims and the reviewed peer placements. The unchanged check_connect search seed also retained them. `gate.check_records` against the existing entry reported changed `CONST.excluded` lists for the nonzero rows above. Their symmetric differences were confined to the target extent. All other data records agreed. The dry run must rederive these lists for a changed TU. See `build/r9tra/verify-final.txt`, `verify.txt` and `flow-final.txt`. I compared the actual full-TU code as well as scorer copies since the scorer appends a separately named body and its layout can differ. The three existing `__LINE__` sites remain at 1343, 2600 and 3902 using the existing blank runs.

I checked the 244 direct CALL instructions in order across the nine compiles. All 235 targets bound by the accepted database agree. The remaining nine calls have no binding in this check. They call camera_check_walls and BirdsEyeView in calc_camera, tmove_damp, tfire_gun, calc_camera, draw_view twice and timer_display in traversal_action, and draw_sniper_bullets in draw_view. The 142 CONST references also agree in order using the existing TU constant base 00494068. This is diagnostic evidence only. See `build/r9tra/callcheck.py` and the per-function OMF listings.

The final copies use existing names for seven callees identified by their destinations. In traversal_action they are strike_fade_in (004171c4), present_indexed_frame (0046f6b8), set_palette_effect (00470a88), draw_disabled_box (0041f5b4) and flush_palette (004708b0). In draw_view they are draw_bullet_views (00461d80 twice) and set_eye (004339a0). The first argument to draw_disabled_box deserves review. At dcba and dcc2 the caller passes [005738e4] through ESI to EAX before the CALL at dcc4. I cast light_luts to a 32-bit int to use the accepted empty function's signature in `src/main/gfx_rect.c`. A color interpretation is unproven. The two updated copies passed the same protection and control-flow checks again in `verify-bind.txt` and `flow-bind.txt`.

I ran `python -B tools/promote.py candidates/r9tra/ready/0041a304.c --tu src/main/traverse.c --scratch build/r9tra` with no new claims. The first run stopped when src/main/fall_3d.c changed during replay. After the writer lock cleared the full dry run passed on retry with 48 STRICT and 11 DIFF rows in traverse.c. See `build/r9tra/promotion.json` and `dry-second.txt`. I did not run pubmk or --batch. The batch code loads the canonical TU path, so I used the single-source dry run to test the separate candidate. Only 0041a304 had a full-project replay. Nothing was published.

The two most useful checks for other lanes were resolving both ends of a conditional branch and tracking a returned value through its first use. Equal-sized calls and repeated MOVs can score well after a guard changes or a neighboring field loses its write. A cast on an assignment destination and a shadowed self-assignment both led to invalid search leads here. The fixup comparison catches excess known references, but it does not prove a binding for unnamed constants or unresolved globals.

## External search snapshot

Observed 2026-12-15 14:40 local in `build/bsearch/all/`. Pending means the supervisor had collected the input but had no report at this check. Earlier rows cover replaced inputs. The supervisor search remains independent of this lane.

| Input | Directory suffix | Best in report | Variants | Hits |
|---|---|---:|---:|---:|
| 0041a304 earlier | bb04eb | pending | - | 0 |
| 0041a304 earlier | c61ca7 | 1216 | 54695 | 0 |
| 0041a304 ready | d3d347 | pending | - | 0 |
| 0041b0c0 earlier | 71cd1c | 512 | 23626 | 0 |
| 0041b0c0 ready | ab7cb8 | pending | - | 0 |
| 004174d0 ready | 020c7c | 1440 | 25518 | 0 |
| 0041d4d8 earlier | 7e8de3 | pending | - | 0 |
| 0041d4d8 earlier | ac6731 | pending | - | 0 |
| 0041d4d8 ready | faec5b | pending | - | 0 |
| 0041c550 existing | 4065f6 | 726 | 21650 | 0 |
| 004185f0 earlier | 519f87 | pending | - | 0 |
| 004185f0 ready | a1bc96 | pending | - | 0 |
| 004183f0 ready | 652f19 | 324 | 141291 | 0 |
| 0041e128 ready | 89faa6 | pending | - | 0 |
| 0041e128 earlier | a27fa1 | 15 | 142890 | 0 |
| 0041eb10 ready | 1ea437 | 157 | 85474 | 0 |
