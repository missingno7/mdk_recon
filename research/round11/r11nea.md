# r11nea — 10 UNRESOLVED, no zero scores

All ten ready TUs build to the original function size. Five have only EBP displacement differences in the scorer.
Scores below come from bsearch_try on complete TUs. Lead means the earlier search file rescored, even if unsound.
The 0040d6c0 report had 15 but its available input now scores 7. The gate was not run.

| VA | Function | src | Lead | Ready | Bytes | First remaining difference |
|---|---|---:|---:|---:|---:|---|
| 0042b468 | draw_diagnostic_lines | 173 | 10 | 10 | 99 | 42b4b8 delimiter reload |
| 0040d6c0 | draw_effect | 7 | 7 | 7 | 1060 | 40d796 negative depth |
| 0041e128 | draw_view | 17 | 15 | 15 | 540 | 41e186 timer pointer |
| 00407e2c | CHUNK_CheckMoveAndChangeArenas | 334 | 23 | 334 | 203 | 407e37 endpoint kept across calls |
| 0045f588 | hit_vec_bbox_2_noz | 31 | 17 | 31 | 1012 | 45f593 inter |
| 0045ef80 | hit_vec_bbox_2 | 209 | 55 | 152 | 1544 | 45ef88 p1 |
| 004398f0 | airstrike_anim | 158 | 15 | 15 | 1152 | 4398fe opt |
| 0047070c | write_palette | 1133 | 12 | 50 | 420 | 470718 start |
| 004704d4 | convert_palette_rgb555 | 607 | 59 | 59 | 228 | 4704fd green shift |
| 004709d8 | set_palette_range | 697 | 206 | 358 | 176 | 4709f0 remap addressing |

Addresses and EBP distances below are hex. Each lookup gives the start and length for like.py --at.

## 0042b468 draw_diagnostic_lines
42b484/3 hits flic_byte_run reading *src++. 42b4b4/2 finds MemDump and SAVE_WriteTravData advancing independent cursors.
At 42b4b4 the oracle reads *line, advances the string, increments the value and writes it back. Plain ++*line folds to INC [esi].
Reading the copied byte separately and holding the next line across ++s recovers MOV/INC/MOV without the lead's float cast.
Assignment in the condition and reusing y for the line calculation failed. The byte survives the call in [ebp-10] in both.
42b4b8/3 has no exact hit. Only MOV/TEST of DH versus BL remains. The choice of byte register is unexplained.

## 0040d6c0 draw_effect
40d794/3 hits draw_line_3d and find_hit2. The former uses a clipped pair, a fraction and a scoped endpoint swap.
FCHS feeds one saved -b->z at 40d796, compared at 40d79b and 40da10. All three references want -10, ours use -1c.
The compiler trace assigns the earlier home to fraction (t15) and the shared negation to t26. No second negation is missing.
Scoped swaps, grouping weights or colours, a final colour delta and uniform interpolation all regressed (best 33, 1962, 27, 544).
Used draw_tri.h for the clip bits and actual calls to xform_pt3D2D (46e2e0) and d3d_submit_line (472420). The spill remains.

## 0041e128 draw_view
Both branches at 41e1a8 and 41e1b1 skip the call at 41e1ba. Kept r9tra's guard around both first-pass calls.
41e186/3 hits draw_visible_arenas in this TU, also subtracting through a timer pointer. 41e18c/2 hits draw_blit_m.
timer.c stores unsigned profile_cycles. Corrected the timer types and used sky_draw's POINT arguments from gfxtback.c.
The viewport and scope arguments at 490df0, 490df8 and 490e00 are eight bytes apart. set_eye and draw_bullet_views bind by name.
The first timer call uses ECX in both. The reload after the second call wants ESI throughout the subtraction and store, ours uses ECX.
Caching the pointer before the call scored 70. Loading after, unsigned types and the timer alias tied 15. Word alpha tests regressed.

## 00407e2c CHUNK_CheckMoveAndChangeArenas
407e37/3 hits FAN_Check and gf_text forwarding arguments across calls. 407ed8/3 hits copy_indexed passing saved parameters.
Mac and PS1 agree on three Point3D pointers. Kept PS1's hita and hit, and kept inter distinct on every intersect_bsp call.
The 23 reads an uninitialized outer value and substitutes start for inter on the third call. At 407ea2 the oracle still reads -14.
Watcom scores start (t2) and end (t3) at 5 each. Its sorted order includes t3 then t2 and the final homes include t3.
The oracle saves start at -10 and keeps end in EDI. Ours keeps start. This reversal persists to check_connect at 407ed8.
Nested miss guards, typed endpoint aliases, explicit node/triangle/vertex locals and folded hit tests all scored at least 334.

## 0045f588 hit_vec_bbox_2_noz
45f593/3 finds point_in_triangle and bsp_shattertriangle. The latter uses component difference and midpoint macros.
45f7ee/3 finds plane_pushout_xy and plane_pushout saving a float before comparison. The PS1 locals support shared t and nt.
Only three homes rotate. Oracle to ready distances are inter 18→14 (6 uses), t 14→10 (10), Y-min nt 10→18 (3).
The 17 introduces asymmetric double midpoint temporaries. Kept the shared face macros and ordinary half sums.
Expanding the midpoint, staging projection deltas, changing comparison precision and introducing min/max pointers or copies
all tied or worsened 31. Removing the redundant final cast is neutral. This ready file offers no structural gain over src.

## 0045ef80 hit_vec_bbox_2
45ef88/3 finds apply_texture_delta and bsp_leaf_tri_test keeping input pointers across a loop. 45ef99/3 finds push_damp
and STREAM_AddLayer using point members. Both box routines have a local centre and reuse the per-face intersection point.
The 55 promotes only p1->x to double and stages only min.x. Removing both retains the lead's plain typed locals.
This restores p2 at -2c. p1 still wants -28 instead of -24. The 118 displacement differences form 14 consistent mappings,
including an exchange of the point and centre storage. The lower score than src comes with more unequal bytes (118 vs 77).
Trace shows five extra scalar temporaries t80–84 for the six faces. Centre staging, explicit projection products,
single-precision limits and corner copies did not resolve the split lifetimes. No evidence for changing the axis tests.

## 004398f0 airstrike_anim
4398fe/2 hits draw_anim and FAN_Check retaining parameters across early tests. PS1 gives int opt. 4399f3 has no exact AND hit.
The alternate 5 applies the mask through an unset pointer. Kept plane, used the unsigned long mask and the shared sky_draw prototype.
Reusing i for frame ticks before updating blink_counter recovers 1152 bytes. The trace splits i's uses and exchanges the homes
of opt and old_textures relative to src. Only opt (five uses, wants -2c) and saved textures (two, wants -28) differ in ready.
Part-name and mask locals, other counter sharing, hoisting the mode, and the sky prototype failed to break 15.

## 0047070c write_palette
470718/3 finds sound_load_set and draw_picture saving arguments for later calls. 4707d5/3 finds gfx_makecrossfade and
rle_blit_to_texture. store_palette and palette_565 provide the source walk and saturation idioms. 470846/3 has no exact hit.
The controlled pair 7rgb3.c and 7rgb6.c differs only in splitting raw copy and brightness addition in each channel.
Combined expressions yield MOV BL,AL at 47083b, forwarding blue directly to pack_color (408 bytes, score 442).
With separate int red, green, blue and compound adds, Watcom reloads blue at 470846 and spills/reloads it at 470854/59.
That restores the 41c frame and 420 bytes. All 22 differences are seven frame offsets. Start at 470718 wants -28, ours uses -14.
One shared component, a single staged channel and an isolated level temporary failed to recover this sequence cleanly.
The 12 swaps two homes but relies on float conversions and a short green temporary unsupported by the byte data.

## 004704d4 convert_palette_rgb555
4704fd/3 and 4704f1/3 have no exact hit. 4704f1/2 finds gif_get_code's indexed byte read. Compared palette_565 and palette_444.
The adjusted arm uses palette_565's byte conversion, separate loop index and unsigned-short masks. The fast arm first
masks green and red as ints, combines their shifted fields and ORs in blue. No extra blue temporary is needed.
Wider channel arithmetic and shifting before masking failed. Separating the red/green expression retains 59.
Only SHL EBX,2 moves from 4704fd to just before SHL EDX,7 at 470509, after both red masks.

## 004709d8 set_palette_range
4709f0/2 finds apply_texture_delta and cmdtab_get_arena_control computing indexed bases. 470a12/3 and 470a0c/4 hit store_palette.
The range routine needs start and count again for dirty tracking. A separate byte cursor as in r10mix's packed3 preserves both.
The 206 mutates input and dereferences an unset remap cursor. The other lead consumes an extra source byte.
The oracle forms 2*start in EDX with LEA then adds it to the remap base in EAX. Ready doubles EAX and adds it to EDX.
The relocated loads shift, green and red load in the opposite order, and a NOP precedes the join at 470a4c.
Staging the packed word, inlining a store helper, byte strides and changing pack_color's prototype all scored 374 or worse.
Retained the byte-argument prototype and the earlier 358 structure. No new structural gain.

## Causes shared across functions
* A short live range can require a real spill. For write_palette the copy/add split alone controls blue forwarding.
* A single location choice propagates widely. Count distinct value mappings alongside byte counts for clipping and box tests.
* Equal allocation costs make endpoints sensitive to call context. Preserving argument identity rules out the tempting 23 and 206.
* Matching sizes leave register choices, scheduling and relocated operands unproved. No STRICT result is claimed.

Lane scratch in build/r11nea/ contains the spec batches, final0.txt through final9.txt in table order and Watcom traces.
audit.json records ready file hashes, scores, line checks and the five displacement maps with use counts.
Observed and control OMF files agreed for traced builds. The traces describe candidates only. Original bytes come from the oracle.
All __LINE__ positions and total line counts were preserved in optperf.c, traverse.c and chunks.c.
