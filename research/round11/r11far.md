# r11far | Seven UNRESOLVED functions, no zero scores

Single-file bsearch_try rescoring. Saved means the lowest reported search snapshot at intake, rescored here.
R10 denotes the earlier ready copy. Sizes are ready / oracle. These are leads only. No gate or publication.

| VA | Function | src | Saved (old to current) | R10 | Ready | Bytes |
|---|---|---:|---:|---:|---:|---:|
| 00463a94 | damage_area_ | 2700 | 1055 to 1292 | 2416 | 3640 | 1800 / 1816 |
| 0046ac4c | DAMP_ControlSnowBoard_ | 7560 | 1207 to 1207 | 2078 | 2072 | 4716 / 4684 |
| 0040bddc | BSP_PlaceObjects_ | 11487 | 888 to 3885 | 2176 | 1896 | 2008 / 2008 |
| 00433b50 | STREAM_init_ | 752 | 224 to 224 | 256 | 224 | 3176 / 3168 |
| 00438bfc | STREAM_DrawBG_ | 2441 | 243 to 243 | 665 | 600 | 856 / 852 |
| 0043731c | STREAM_DrawClippedTri_ | 64931 | 9381 to 9381 | 15021 | 15021 | 5991 / 5972 |
| 00478be8 | muse_draw_arena_ | 904 | 387 to 407 | 751 | 751 | 1400 / 1396 |

## 00463a94 damage_area_

- At 463b9d-463bd3 the arena is saved, the mask cleared and the base reloaded for two indexed tests
  at +6c and +8c, advancing by 1 and 4. Ready hoists the reload and compares against a cleared register.
  The 463bca lookup led to COL_GeneratePaletteTree_ and input_read_axes_ (index and pointer walks).
  Advancing just the command pointer scored 2310 but introduced a separate base adjustment.
  Flag pointer alone gave 2438, both 2616. Kept the shared arena index.
- 463f67 tests a byte before reloading the flags for SAR 24 / DEC at 463f8d. The saved double
  conversion and cached flags lose that structure. The SAR/DEC hit BSP_RegisterHit_ uses an int group.
  No exact SHL / TEST slot hit. hit_bbox_albox_ and draw_alien_ test an integer one-bit mask.
- 463fa1 tests the stack mask. 464103 reloads the same count and shifts again after BSP_RegisterHit_.
  Group zero gives -1. Ready uses the low five bits for shifts only and preserves full groups for blocker
  comparisons at 464088/464175. This adds an explicit AND and changes allocation, hence the higher score.
  Signed byte 3032, separate decrement 3706, retained bit 3128 or 3985 masked, bounded command walk
  3914, unsigned bounded index 3640. Range guards (3023+) also change behavior for large group bytes.

## 0046ac4c DAMP_ControlSnowBoard_

- The first discrepancy is flag lifetime across sincosd. 46ad1f compares [ebp-34] to zero. Ready
  tests EDI and reserves 14c instead of 140 bytes. The call / CMP slot / JE lookup includes
  force_teleport_ and BULLET_TraceTarget_ with named state. Kept separate int flags as in PS1.
  Assigning flag predicates gave 6824/6152, delaying contacts 2528, reusing the sine output 4656.
- 46ad7b spills a qword. The 46ad8d test sequence also occurs in stats_action_ and bsp_shatter_
  with floating zero checks. A float steering copy gave 2238, direct member reads 4320, collapsed
  side expression 2376. Split dot and sine 3958, dot alone 2790, wider rate scope 3614.
- The 1207 seed aliases the probe and result despite distinct -12c and -108 addresses at 46b0bb-46b12d.
  It also reads an unset heading. 46b4ce and 46b5d5 can skip the only store at 46b64d before
  46b720/46b774. The push/call lookup includes dir_to_obj_ (angle set on both arms) and
  FAN_SetConveyorSpeed_. The sibling TurnToAngle call uses BOARD_HEADING. Keeping that heading
  on either non-advance exit is an assumption. Shared and separate exits both scored 2072.
  Ready uses separate exits and keeps the probe separate. The PC skip-path value remains unknown.

## 0040bddc BSP_PlaceObjects_

- The saved negative branch follows the child before testing its index. 40bfc0 CMP word [eax+10],0
  / JL / MOV [eax+e] checks the current node first. Exact hits intersect_bsp_node_ and the
  DRAW_CHILD macro in draw_bsp_node_ both descend on a nonnegative index. Applied to both line
  branches, keeping three D45 inasm_MAT_planedist calls and uniform corner tests.
- This restores the extent and the early 40be58 multiply by 48 before the flags test. The multiply
  lookup found STREAMER_Draw2_ (indexed section) and optdispl_drawbar_ (48-byte stride).
  Positive branch alone scored 1896, negative alone 2176. Shared leaf labels 2176, pointer walk
  4063, separate current pointer 2928, scoped locals 3307.
- The loop setup still differs near 40be0c. Leaf blocks 40bfe0/40bfee still follow the comparison
  tails in the candidate. R10 flagged peer relocations for draw_trilist_ and draw_bsp_node_.
  This lane has no new peer or relocation proof.

## 00433b50 STREAM_init_

- After branch offsets, 43420f/43421a exchange the two blue products. The byte-load / IMUL lookup
  found gfx_makefade_ and gfx_setfade_ using the same weighted sum for each channel. Preserved that
  symmetry, separate depth assignments and a PS1-style 1024-byte palette (tied 224). Repeated step
  reads gave 6315, byte steps 6453. At 43431b/434365 the row shift and table base still trade roles.
  Typed 256-byte rows tied. Splitting layer offsets gave 902/1480.
- The eight extra bytes come from losing 1.0f across animation setup. The original copies EDX to
  ECX at 43444c for scale and velocity. Ready copies it to EBX, then the BH flags update at 4344de
  destroys the copy. 434579 and 434750 become immediate stores. The +58 store lookup found
  make_explosion_ (float scale). The 4344e7 hits trun_holodamp_ and FALL3D_HandlePlayer_ set
  flags with |= 8. Local actor rewrites scored 1542+, velocity from scale 790, chained zeroes 894.
  The source-level reason for the different lifetime is open.

## 00438bfc STREAM_DrawBG_

- The 438e55 difference is the lifetime of horizontal scroll on the zero-X path. R10 reuses the
  zero for the null blit argument. Staging right-edge clipping restores PUSH 0 and scores 625.
  A long bottom from dest.top + src.bottom - src.top then scores 243, first difference 438f08.
  The indirect call +14 lookup and sibling review found clearVideo_ and the gfxtback.c Blt
  rectangle formula. No exact three-instruction hit at 438f08. The saved double is unnecessary.
- Scratch 4final.c has that 243 but a separate subtraction only where X is known zero. Ready
  shares SET_WRAP_EDGE between the first right and wrapped left edges. That costs a destination
  store around 438dc5 and four bytes overall. At 438f08-40 the source top and bottom stores
  still swap around the pushes. Kept long video offsets, stereo_offset and render_target.
- Parenthesized height 1799 (1199 with a long local), staged subtraction 2257, early bottom 959,
  source-width forms 940+, common first rectangle 2600+. The scroll words and previous matrix still need binding per R10.

## 0043731c STREAM_DrawClippedTri_

- At 437336/39 B and C load from +8/+c. Three independent -1029 minus colour operations precede
  the A/B/C loads at 43735b/368/375. The 9381 seed overwrites C with A. Ready preserves all three
  indices and uses packed dword transfers. The original A material saved at 437330 must survive
  through 4374f1 and 438a36/59, consistent with sibling STREAM_DrawTri_.
- No exact chained subtract hit. Repeated scaled-by-four loads in DRAW_PopVertexSpaceState_
  and FLIC_OpenMem_ illustrate index reuse. Here the loads themselves rule out sharing A and C.
  Ready computes A early and delays C past the first lookup. The resulting differences continue
  through the expanded clip edges. The precise source construct for those lifetimes remains open.
- Reusing B/C parameters 46877, negated difference 16525, inner scope 31474, loop locals 15375+,
  index array 41831, individual colours 22137, separately saved A 15359. Unsigned and packed
  copies tied at 15021. Clip macros stay visible to the scorer's appended function copies.

## 00478be8 muse_draw_arena_

- The 407 seed converts a pointer to int, narrows count and projects an unwritten position.
  478c27 swaps index and stride registers. The 478c44 lookup found setup_bullet_draw_ and
  DRAW_CreatePolyList_ using indexed point walks. Unsigned index 771, reusing count 806.
- At 478d1c the original transfers depth by FLD/FSTP, copies three dwords, raises Z and calls
  project_point at 478d3e. No exact load/store/copy hit. destroy_alien1_ also copies then raises
  Z. Ready scopes the initialized position to this projection. Watcom still schedules MOVSD
  before the first FISTP and copies depth via MOV. Postincrement tied, memcpy 1118, component
  copies 1766, player pointer 1952, rereading Z 976.
- 479015 AND / CMP compares with memory. Ready uses a cached register. Relaxed hit
  update_d3d_options_ uses an unsigned mask. Unsigned damp_platobj and reversing the comparison
  tied at 751. A local mask gave 1150. No declaration change was supported. Two --spec batches
  showed 3030 for the unchanged base, so the table uses standalone 751 for both R10 and ready.

## Causes shared across functions

- Verify each operand at its last use. Aliased outputs, a discarded index and a premature
  projection all shortened live ranges in saved search results. The low scores survive rescoring.
- Audit byte writes within the lifetime of a wider constant, and test child indices on the parent.
  A late leaf decision can change earlier loop setup. Equal function size alone proves very little.
- Scratch under build/r11far uses indices 0 through 6 in table order. Files ending in ready.diff
  are individual --diff 40 runs. The other diffs and Python specs record the experiments.
