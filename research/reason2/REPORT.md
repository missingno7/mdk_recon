# reason2 | DAMP_ControlSnowBoard_ | 0046ac4c | UNRESOLVED

- Best full TU is candidates/reason2/0046ac4c.c. Score 158, 4684/4684 bytes, 90 unequal bytes, distance 17. Ties struct1.
- candidates/reason2/path.c is a diagnostic second TU. Score 1408, 4696 bytes. It recovers all ten stack accesses missing in struct1's survey together.
- Neither is safe for acceptance. Both retain an unresolved read of newvpn. No STRICT, RELOC_NORMALIZED or EQUIVALENT claim, ready file or gate change.

## Natural source alternatives and owners

- Ran packet.py 0046ac4c. members.py reported 167 to 167 on build/best, 158 to 158 on struct1 and 7616 to 7600 on plain src. The last result grouped next_damp_animpri with roll_set. No evidence they share an owner. Real member accesses on src gave 7616.
- GAME_STATE.no_die compiles to quit_game+82h = 005742e0. The Mac reads a state field at +84h. Used PC members for draw_flags, firing, newturnhyst, zvel, forward, side, vpn, animframe and animpri. The board owns pathidx, pathpause, pathangle, pos, rmat, tilt, vpn and vpnz.
- Kept DAMP_AIR.jumping at damp_loc+8c. The direct member spelled jumping is at +84. BOARD_HEADING is the float at +268. It is distinct from newvpn.
- PS1 MAIN.SYM, TR_DAMP.CPP:5416, function at SYM 80027a70. See ps1.csv. flixed holds an int, so its names and scopes inform PC reconstruction while PC x87 operand widths decide the types. The PS1 key has an int time and stride 28h. The actor has short pathpause, flixed pathidx and pathangle.
- PS1 timeofffloor is a block-local static int, block 1743, SYM 800b85cc. Both Mac functions (update 38264, CD 38260) have a one-time initialization guard at +c40. TOC-658c guards the zero store at +c54 to TOC-6588, then +c64/+c8c and +cd4/+d08/+d0c read, clear and accumulate it. The thresholds are 15 and 7.
- airtime.csv enumerates all PE relocation sites into each counter dword. Each is zero in file data and referenced five times, only here. MDKD3D reads a signed int, uses FILD, adds DT and stores with FISTP. This strongly supports block-local static int timeofffloor = 0. No extra storage needed.
- The full object has a four-byte _DATA segment, no public for this local and five references to _DATA+0. They need a supervisor binding to 004920d4. The unused extern board_airtime in tr_damp.h is untouched.
- Best replay has all 288 fixups at the same offsets, with 212 resolved names (including 35 calls), 71 literals checked by value and those five unbound sites. See 0046ac4c_references.csv. path_references.csv pairs by order. Its two reordered rows exchange the forward load and the double factor at +154/+15a by operand, with both targets accounted for.

## Control flow by region

- Offsets in this section are hexadecimal from PC entry. regions.csv lists every aligned miss by interval, including out-of-line arms. stack.csv pairs all 276 EBP accesses after checking their operation sequence.
- +000..1d9 and +c3a..f06 save onfloor and ucontrol, use the turn hysteresis, then adjust forward and side. The first difference is onfloor at +1b, EBP-34 instead of -2c. Explicit slow coast subtraction retains 158. Mac +134..1e4 has the same ramp and cap.
- +1d9..396 accumulates displacement. The second push precedes the side accumulation. The sign flip includes D. +396..54e and the other contact arms agree in the best TU. PS1 dvel/wall block 594 contains the probe block 1057. Reproducing that nesting alone did not fix the homes.
- +54e..72a clamps the target by the current pitch and handles slopes after gravity. The uphill and pitch snapshots explain PC double loads, although PS1 names only sine in that block. +72a..858 handles jump, sound and gun. The ground snapshot controls the sound branch.
- +858..98f takes the failed fine sample along to the heading calculation. Mac +dac..ec4 confirms both searches and the rollback. PC +98f..a04 and Mac +ec8..f24 read the old point first, save time and pause, subtract X/Y, then call atand2pos.
- +a04..aca reuses pos2.z for planar speed squared and the correction scale. Mac +f60/+fb4 both store at SP+40 inside pos2 at SP+38. The previous X/Y registers f31/f30 are reused for correction. PC multiplies both components by one reciprocal.
- +aca..c3a and +1184..124c turn, place the mount, ease roll and handle contact damage. All loads and stores in the best TU from +b2b through the first return agree after masking. The four turn-speed arms match the Mac branch structure.

## Why the heading cannot be filled in

- +882 (end) and +989 (equal) jump to +aca past the sole store to EBP-64 at +a01. Ground reads +ad4. The push at +b28 is unconditional. Both Macs jump from +de8 and +ec4 to +fd0, bypassing the only definition of f29 at +f24. They consume f29 at +fe0 and +10ac. PS1 newvpn is an automatic flixed at -336 in block 0.
- event_loop_ 00401cc6..00401d03 sets x87 precision to 64 significand bits and rounding toward zero. At +971 the original adds binary64 -0.2 to a binary32 time. FST at +97d rounds the memory copy only. FCOMP at +980 still sees the extended result.
- Under that mode, for nonnegative finite old index t and last sample z below 2^31, equality is excluded. For t >= 0.2 both z and t would be multiples of 2^-26. Their difference cannot approach the double constant closer than about 2.98e-9, exceeding the x87 error bound 2^-33.
- For t below 0.2 equality would require z between 0.2 and 0.4. The subtraction is exact there, an odd multiple of 2^-54 because the constant is 3602879701896397 / 2^54. The smallest positive result exceeds 2^-29, where no binary32 stores an odd multiple of 2^-54. This argument excludes unordered comparisons and assumes the control word persists.
- heading.csv gives arithmetic examples, with 53/24-bit nearest modes as controls. With 24-bit nearest, t = 0.5 and no advance can compare equal. No claim about the live mode after external calls.
- The end skip remains possible from valid local inputs. Two keys at times 0 and 1, X positions 0 and 1, unit outgoing/incoming X tangents and Y zero give x(t)=t in tpath_get_point. Starting at 0 with post-movement X=2, the unbounded search stores 1.999999761581421 in the configured mode and pause 1. A retained index takes +882 next call.
- tpath_alien can return on matching integer pause. tmove_damp checks control and board flags, not the last key. This example does not establish that a shipped level reaches it. No C fallback follows from the bytes.

## Stack result and negative tests

- Watcom 11.0 base. Traced objects matched independent normal builds byte for byte in build/reason2/v and y. Best has 483 names at final sort. The pathpause conversion at sorted index 23 gets the first reusable home -18, forcing t to -1c. It also holds forward Y, lastd on the fine pass and recovery Y.
- In path.c an int conversion before the short store follows the PC dword FISTP and word store. The PS1 inner declarations pos, lastd, d, dx, dy are together. A local steer captures the double used by the zero test, rate serves as pitch step, and uphill speed is read directly. Exact original declarations remain unknown.
- The 481-name trace gives t the first home -18 at index 126, then d at -1c/-20 and lastd at -24. The conversion at index 157 gets -58, shared with fine lastd and recovery Y. This fixes +924/+966/+9ab/+9bf/+9c2/+a7f/+a87/+aaa/+ab5/+abf together and both initial control flags.
- Costs include 163 displaced stack accesses, pos at -114 instead of -144, pos2 at -138 instead of -120, and a different multiply sequence at +14c. Best has 90 displaced accesses but the right instruction forms and point homes. Recovering both sets together remains open.
- tests.csv gives fresh full TU and batch scores. Changing only path.c to implicit or short conversion gives 1864 and loses all ten. Adding the uphill snapshot scores 736 and loses all ten too. Adding the int conversion alone to best gives 1574. Scoped dx/dy and the separate pitch step matter independently in the path test.
- missing.py on 2779 stored inputs and 500 edits left 24 homes unseen, including struct1's ten. The path TU reproduces all 24. Coverage is sample-dependent. like.py found 69 accepted FISTP/MOV sequences. stackslots/reorder.py solve on best left 20 wrong allocation records. Shifted instructions in other traces made predictions unreliable, so only actual replays count.

## Mechanical steering

- rounds.csv records the round.py controls. search.csv summarizes the structural batches, expanded assignments and spelling searches. The private launcher redirected scratch and round state under build/reason2. Automatic forms are diagnostic only. The spelling walk found 1071 layouts with correct instruction forms, none exact.
- Rejected synthetic extern groupings, reusing last as conversion storage and unreviewed search captures. The 1432 to 606 search used a cast and a captured double. Neither TU is a search hit. No zero to minimize or run through stability.

## Semantic changes

- N describes a natural edit only. M is mechanical. S flags semantic risks or rejected changes. Both diagnostic TUs preserve the missing assignment and can read an indeterminate automatic. Neither provides defined C behavior on that path.
- src initializes heading to BOARD_HEADING. Forcing this on best gives 4318 and on path gives 1430. Rejected both, as well as replacing reciprocal multiplication with separate divisions. No initialization, changed path bounds, new inline code or edits outside this lane were adopted.
