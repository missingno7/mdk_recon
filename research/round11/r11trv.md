# r11trv - all six UNRESOLVED

No zero scores. All six full TUs compile with the current scorer. Each preserves the 4,333 lines of
src/main/traverse.c, including the three __LINE__ calls at 1343, 2600 and 3902. No promotion attempted.

| VA and function | src | frozen search | clean input | ready | compiled / oracle bytes |
|---|---:|---:|---:|---:|---:|
| 00417ee8 camera_check_walls_ | 9201 | 280 | 424 | 19 | 1288 / 1288 |
| 0041b0c0 traversal_load_ | 8740 | 146 | 174 | 133 | 2472 / 2472 |
| 0041d4d8 traversal_action_ | 2376 | 868 | 1182 | 1102 | 3163 / 3152 |
| 004183f0 BirdsEyeView_ | 1634 | 213 | 365 | 365 | 516 / 512 |
| 004174d0 calc_camera_ | 11316 | 968 | 1744 | 1744 | 2560 / 2584 |
| 0041c550 check_connect_ | 7685 | 846 | 846 | 846 | 3451 / 3444 |

Scores are fresh bsearch_try runs. Clean inputs are earlier ready bodies or corrected search starts.
The directory 0041c550-4065f6 had only start.c when frozen. The old report says 726. The same file scores 846 today.
I used the round 9 and 10 traverse reports, the evidence matrix, and accepted sources found with like.py.
The scratch wrapper redirects compiler output into build/r11trv. It uses the project scorer unchanged.
There, [b,w,l,t,c,a] correspond to BirdsEyeView, walls, load, connect, camera and action.
The numbered .py files contain --spec variants. See *final.diff, cdeep.diff, *.asm and *peers.txt.

## 00417ee8 camera_check_walls_

- The first probe had an unnecessary copy. The 280 body assigns top.x and then adds dx.
  At 418187 the oracle starts with FLD [5739c0], FADD local. The split assignment adds two MOVs.
  Direct addition alone scored 360. Watcom then shared Z via FLD ST(0), losing one of the two
  FLD [5739c8] at 4181b7 and 4181db that bracket the +4.f and -4.f calculations.
- Prediction confirmed in w4/w6. A Point3D pointer to damp_loc.pos scoped inside on_floor prevents
  this reuse. Using it even for one Z reference scored 19. Ready uses it for the first probe's XYZ.
  Kept the typed radius, collision prototypes and D45 inasm_MAT_planedist from round 10.
- Lookups at 418187/2 found direct field arithmetic in DAMP_HandleLooking and damp_run_anim_frame.
  At 4181b7/2, thome_turn2, find_jump_set and muse_calc_camera also load a field before a copy.
  At 418219/3 no exact hit. FALL3D_FadeToBlack and draw_updatetimer at 418216/2 mix float and double.
- Chained X assignments, integer 4 and explicit float casts failed. Double 4.0 scored 2456,
  a Z scratch 688 and a function-wide pointer at least 2357. Seven bytes remain, all displacements
  of three qword temporaries at 418219, 41821e, 418221, 418227, 418233, 418236 and 4182b6.

## 0041b0c0 traversal_load_

- The search's separate arena counter added a line. At 41b94f MOV EBX,0xa28 passes 2600.
  Grouping arenaIndex with the other counters removes the 2601 error and scores 133. PS1 has
  multiple index locals including aid, hn and an. Kept SW_THUMP before SW_DUM_M and green in k.
- First remaining difference at 41b451 is the lifetime of the four channel values. From 41b449
  the oracle reads offsets 0,4,12,8 and writes B,A,G,R. Ready reads 0,8,4,12 and writes A,G,B,R.
  I checked the actual byte targets at 41b460/69/75/81, including the +4 index bias.
  Both map input words 2,1,0,3 to output bytes 0,1,2,3. There is no channel reversal to fix.
- At 41b449/3 teleport_to_marker and MakeBBox use typed postincrement. An int cursor, output pointer
  or grouped unsigned channels scored at least 370. Direct reads while advancing the cursor cost
  at least 960, an RGBA struct at least 3747. At 41b50e/2 I checked Draw3DLine and draw_damp_anim.
  Alternate hotspot members tied. Inlining the name or walking a pointer scored 3338 and 4043.
  Two local homes still interchange at 41b50e/41b6e0 and pointer allocation differs at 41b717/41b9ef.

## 0041d4d8 traversal_action_

- Rejected 868. It swaps max.y before max.x, losing FXCH at 41d610, and increments damp_gametimer
  after timer_frame. The oracle increments [573aa4] at 41de5c before read_cycles and the 41de6f call.
  At 41d610/2 FALL3D_CreateMissile has two products sharing a scale. At 41de5c/2 muse_action
  increments before timer_frame and STREAM_HandlePlayer uses a simple field increment.
- In the 1182 body five aligned operands still pointed to different globals. Chained clears reverse
  the writes. See operand VAs 41d578/57e (vpn_zang, pitch_adjust), 41d660 (power counters) and
  41e105/10b (enemies, firing). At 41d576/2 CopyProgress and memblock_reset_level assign fields
  separately. Splitting the clears, including lock_offset, restored target order and scored 1102.
- First residue at 41d64c is an early load before the cycle store, then TEST instead of 41d64e
  CMP [573a2c],0. The pattern recurs at 41d7ed. At 41d64e/2 finish_finit and joystick_available
  use plain global tests. Signed, unsigned long, flag and block variants tied. Used timer.c's
  unsigned cycle API. The tick remains MOV/INC/MOV. Its source order now matches muse_action.
- At 41db6b/2 dir_to_obj and alien_floor_blu test floats against zero. Kept both shake tests and
  set the center on either false path so x and y remain defined across palette calls. This changes
  the 41db75 zero branch and ties 1102. A single >1 guard scored 2064, unconditional defaults 4959.
  The light_luts cast is intentional. 41dcba reads [5738e4], passed in EAX at 41dcc2 to 41f5b4.
  gfx_rect.c declares that stub's first argument int. The intended parameter type remains uncertain.

## 004183f0 BirdsEyeView_

- The 213 body multiplies Y by cosine, overwrites that result with cosine alone and repeats matrix
  writes. The oracle at 41848a..49e computes Y*c and X*s, then FSUBRP and FCHS. Ready restores
  both translations, including the negated products at 4184d8..ec, and reuses them in both matrices.
  At 41849c/2 the only hit, CHUNK_Draw at 406f8b, also negates a parenthesized difference.
- After local offsets the first extra instruction is a Z copy at 4184fc, stored at 41850e. At 418514
  the oracle uses FLD [5739c8], FADD [490dec] and rounds height once for scaling, norm and vrp.z.
  At 418514/4 and 41848a/5 no exact hits. At 418514/2 trun_collectedpickup uses damp_loc.pos.z
  directly and options_get_zoom adds a timing field to a float.
- A direct height sum changed earlier x87 reuse and scored 1392. Repeating the sum with promotion
  reached 585, a scoped point pointer 686, alternate signed products at least 1393 and grouped
  row expressions or product locals at least 585. Some forms failed to compile. Retained the
  corrected round 10 body at 365. The extra height copy and later load placement remain.

## 004174d0 calc_camera_

- The 968 body truncates pitch_adjust to int and reuses it across calls. It also merges roll cosine
  with the later forward scale. The oracle copies float bits at 4175f0 and tests with 0x7fffffff
  at 4175f8, then tests [573b1c] afresh at 417994. DAMP_HandleSniperLockManual and
  FALL3D_HandlePlayer at 4175f8/2 use float guards. Ready keeps a float pitch and both global reads.
- The first missing operation after offsets is FSTP dword at 417ace. The oracle spills the forward
  Y product, XY sum and Z product at 417ace/ae0/aef. Ready uses FADDP in registers. Scale reloads
  at 417bf3/bff and viewport stores also differ. At 417ace/3 muse_calc_camera has the same spill
  at 478196 in a DOT-based row macro. loading_draw also rounds intermediate float arithmetic.
- Copying the sibling row structure with sqrt and sign variants scored at least 3303. Pointer rows
  cost 1856 and copying vrp at least 4319. Narrowing yDistance or roll or losing the first scale's
  promotion cost at least 3756. Testing pitch tied 1744, caching across calls cost 4237.
  Retained round 10's separate translation values and the two qword intermediates. Why the forward
  row alone stays on the x87 stack is still open.

## 0041c550 check_connect_

- Round 10 recorded all 20 constant references in order. I found no aligned target mismatch.
  The first substantive split is the Y crossing at 41c68f. The oracle keeps the first boolean
  in EDI and XORs the second from memory at 41c6a6. Fallthrough leaves EDI zero for 41c6ea.
  Ready spills the first, XORs into EAX and clears another zero. The upper test also differs
  around 41c832/869. One extra jump survives. No evidence of a missing geometric test.
- At 41c6a6/2 and 41c69d/2 no exact hit. At 41c68f/2 hit_vec_bbox_bbox_ugly uses named axis hits.
  Compared its sibling hit_vec_bbox_bbox and traverse's HOT_XY, SPANS and CROSSES.
  Naming one boolean or sequencing it cost at least 4088. Unsigned, !=0 and ternary forms tied
  846, byte forms cost at least 8482. Naming all axes cost at least 5488. Direction snapshots
  and const pointers cost 3576, corner pointers 10611. Kept the single nz and the shared span tests.

## Causes that transfer

- Check source and destination addresses of equal-looking MOVs. The action clears needed correction.
  In the loader, changes to both sides of the copy preserved the actual channel mapping.
- A block-local point pointer changed reuse of two global loads in walls. Extending its lifetime
  lost that result. Inspect the first missing load or rounding store before changing the arithmetic.
- A sign-masked float zero test preserves fractional values. A cached integer can hide both a
  conversion and a missing global reread. Likewise, source line drift can alter a real immediate.
