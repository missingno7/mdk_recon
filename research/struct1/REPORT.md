# struct1 | Seven open functions

All seven are **UNRESOLVED**. No score zero, ready file, stability claim or publication.
Scores below are MDK search scores. A lower score can belong to a wrong program.
Index means the recorded origin. Current means the pre-existing build/best/VA.c at sampling time.
STREAM's origin field said src, so I used the 22-point body, identical to matchkit C. Camera A and the 90-point origin also have identical bodies.

| VA | Function | Index | Current | Fresh | Simplified | Matchkit A / B best | Lane finding |
|---|---|---:|---:|---:|---:|---:|---|
| 00433b50 | STREAM_init | 22 | 22 | 136 | 504 | 392 / 84 | 22 retained, src 752 to 53 in current TU |
| 004174d0 | calc_camera | 90 | 39 | 163 | 4159 | 90 / 156 | 39 retained |
| 0041b0c0 | traversal_load | 97 | 55 | 1243 | 165 | 97 / 135 | 55 reproduced from index |
| 004709d8 | set_palette_range | 206 | 312 | 374 | 374 | 197 / 228 | Index invalid, corrected 312, prior mechanical 222 |
| 0046ac4c | DAMP_ControlSnowBoard | 235 | 167 | 2232 | 3560 | 235 / 2136 | 158, skipped heading assignment unresolved |
| 0047070c | write_palette | 12 | 12 | 412 | 412 | 12 / 341 | Mechanical 12, natural 15 |
| 0041c550 | check_connect | 342 | 342 | 5888 | 862 | 342 / 862 | 342 retained, 312 rejected |

## Evidence and controls

- [experiments.csv](experiments.csv) records the hand tests, controls and selected search findings. N means natural C, M mechanical steering or synthetic storage, S a semantic change or incompatible type. Classes describe the edit. S repairs of bad donors are diagnostic only. Automatic mutations are M until reviewed, with wrong programs rejected as S. Blank scores mean harness rejection.
- [regions.csv](regions.csv) gives per-interval instruction misses and gains against both baselines, including both relay arms and STREAM C. Offsets are hexadecimal and relative to the function. I used the lowest scored attempt per blind arm in its src TU. Gains use the search alignment mask. They cannot establish a fixup target.
- [unbound.csv](unbound.csv) lists unresolved fields in the traversal and snowboard replays. I compared real TU OMF references in order against oracle fields, checking named targets and literal contents separately. Sites can move. A nearest symbol plus an offset alone gives no ownership evidence.
- Scratch in build/struct1 uses indices 0 through 6 in table order. See *.p, *.ordered, *.diff, missing/, *.like, state/VA/tried.jsonl and the --spec outputs stream.txt, cam0.txt, cam1.txt, ix*.txt and ctrl*.txt. Round hashes in the CSV refer to tried.jsonl.
- The private launcher kept round.py --lane struct1 state here. The Windows process pool failed, so missing.py used a bounded subprocess map. Shortened compiler paths to 42 characters for rechecks. Broad reorder scans timed out. Targeted reorder runs retained 4, 21 and 2 wrong homes on current camera, snow and write. The old camera TU was scored separately.
- members.py improved none of the seven stored or current bodies. Plain src probes in table order gave 752→264, 11508→11086, 8840→8832, 697→312, 7616→7600, 1181→1035 and 7781→7781. Synthetic groupings included skill/game_state and a separate depth, damp_loc fields, paired dirty fields and isolated brightness. No layout is proved by that probe.
- Comparing bytes outside oracle reference fields using research/tumap, camera, snow and check agree with both MDK95 and MDK3DFX. Traversal agrees with MDK95. No unique corresponding row for STREAM or either palette routine. These comparisons do not verify relocations.
- like.py at 43431b, 417622, 41b717, 4709f0, 46ac67, 4707d5 and 41c68f returned 0, 4, 0, 15, 68, 5 and 0 accepted patterns. The common hits were generic stack, arithmetic and loop sequences. No evidence required a new assembly body or an extra helper.

## 00433b50 STREAM_init

- At 43431b the third (80 percent) LUT uses EAX for the scaled index and ECX for the base. The oracle exchanges them. Four instructions, six bytes. The current TU has 247 named references and 55 literal values in agreement, including seven light_luts references to 5738e4 and the six generator calls.
- src also emits 88 call instructions. Its aliases obscure clear_frame_color twice, setup_material_textures twice and set_stereo_distance. N rebinding those five sites or expanding and rebinding the LUT macros alone stayed 752. Earlier Gunter animation, earlier actor flags and double power150 depth together gave 105, adding the blue sum order gave 53.
- Isolated N on 22 with bsearch_try. Moving Y just after scale gave 176. It reuses ECX for 1.0, removes four bytes and moves branch destinations. Moving Z there gave 169 by moving the zero store and flags load. Swapping power150 speed and X gave 22. planetdims + 1 gave 22. Both compiled identically.
- Removing the Allocate cast also produced identical code at 22. Reject the unchecked conversion (S) because Allocate takes unsigned and memblock_level takes int. Reversing red, green or blue alone gave 196, 74 or 74. Each disturbed the corresponding multiply order at +687, +6a3 or +6bf and kept the +7cb miss. Blue already has the reversed sum.
- Fresh, simplified and B fix LUT 3 but lose 5 and 6. N output-address splices alone tied 22. Whole ramp splices gave 419, 471 and 367 (B uses an M temporary). Inlining power150 depth with those ramps gave 96, 148 and 44, versus 838 with the stored ramp. Later local lifetimes affect this allocation. Only 66 of 1043 objects recovered that third sequence.
- PS1 lut[9] and templut[1024] tied 22. Mac +a174 corroborates FL_HVR, FL_WAVE and GUNTA. The PC stores the correct resource names in both src and current.

## 004174d0 calc_camera

- Indexed first difference at 4175f5 is pitch at EBP-28 instead of -24. Current starts at 417622 with upper at -40 instead of -30. Later pivot scratch takes -30 instead of -40. The other displaced locals are sinta (-5c for -1c) and zang (-1c for -18). All 184 named and 27 literal references agree.
- N isolated upper and lower pitch splits gave 134 and 115 on 90, together 110. On 39 they gave 110 and 60. Only stack displacements changed in the individual probes. The source splits can introduce rounding points.
- N expanded X shake gave 1256 on 90 and 2600 on 39. Allocation changed as far back as sincosd address arguments, lengthening 2584 bytes to 2596 and 2600. Splitting magnitude declarations, initializing each separately or dropping explicit sqrt casts retained 90. The assignments already are separate. Moving all three into vmag scope on current gave 4585.
- Integer -20 emits the correct dword fcomp at 417dec against c1a00000. Both -20.0f and -20.0 produce a qword comparison and score 864 on indexed, 1672 on current. Fresh has a qword at 163 and integer there gives 2232. Mac +f44 confirms -20 and eight calls.
- Fresh recovers sinta. Its pivot with shared locals tied 39, independent tmp gave 2376 and independent distance 4801. Fresh clamp gave 45. PS1 distinguishes zdiff, lookval, tmp, d2 and three magnitudes. None of the 47 upper-correct objects also got sinta and zang right.

## 0041b0c0 traversal_load

- At 41b454 the index loads blue where the oracle loads alpha. N simplified B,A,G,R stores alone gave 448. Sharing k with alpha instead of blue and later enemy lookup alone gave 640. Together they gave 55, recovering +394/+39a/+3a0/+3a9 without losing any sites. Input order stays R,G,B,A.
- The remaining 11 bytes start at 41b717. The hotspot name and enemy cursor exchange ESI and ECX in two lookups. The 12 matching donors lose the earlier color or frame region. PS1 outer hot/namptr scope and a shared lookup cursor each gave 237. Inlining the src name gave 4376.
- The 55-point replay 2.replay.c has 25 unbound fields. Using current sky_texture_offset/shifted at 5991e8/ec and nine HUD aliases in 2.all.c retained 55 and reduced this to 13. The original source string at 494180 is ..\mdksrc\main\traverse.c and __LINE__ emits 2600. Mac +581c corroborates CROSS and H150_I/R.
- Outstanding targets are secondary_top/bottom at 5991f4/599204, command_size at 574af0, hud_bitmaps at 490f00 and icon_h150/reload_h150 at 574b14/574b20. Stores and calls are present. Their symbol ownership remains open.

## 004709d8 set_palette_range

- The indexed code changes source bytes at the first discrepancy, 4709f0, and never uses a valid remap cursor. Replacing setup and loop from fresh or simplified gave 374, from current 312. The corrected B guarded loop also gave 312. All eight current references agree in order.
- Oracle setup scales start with LEA EDX,[EAX+EAX], then loads EAX with palette_remap (581c28). Current loads EDX first and doubles EAX destructively. The loop is a byte early until padding. The dirty stores agree. Of 255 objects, 28 had the LEA.
- N byte offset gave 328. M adjacent tables or local storage stayed 312, dirty grouping 358. Reproduced r15a's M extra count copy at 222. It still allocates 0x10 versus 0xc and changes red/green load order. Neither palette function has a PS1 local list or mapped Mac body here.

## 0046ac4c DAMP_ControlSnowBoard

- The first miss at 46ac67 is onfloor/ucontrol at EBP-34/-38 versus -2c/-34. All 35 calls remain. In 4.replay.c 212 named references and 71 literal values agree. Five board_airtime fields point at 4920d4, including the zero store at 46b434. PS1 timeofffloor is int. N function-static storage tied 235 and 167, with ownership unproved.
- N expanding just the slow coast subtraction gave 564 on indexed but 167→158 on current. It recovered five uses of EBP-40 at +bc6/+bcf/+bf3/+bfb/+1216 without losing sites. All 90 residual byte differences are stack displacements. Ten path sites never recovered their homes, including previous distance, conversion and recovery Y at -58 versus -18.
- B's Y product and jump order tied on both bases. B's pos2 scope gave 1416, PS1 scoped dx/dy 2656, scoped dvel 1304. Mac +38264 confirms CMEAT_1, SKILAND, SKITURN and 0.0666667.
- Both bases can read an unset heading. Oracle +882 and +989 branch to +aca past the sole store at +a01, followed by a push at +b28. The bytes do not establish whether these paths are reachable in play. S default assignments gave 4080–4358. No safe initialization is established.

## 0047070c write_palette

- The 12-point M body already has 0x41c. The same 256 entries consume 0x400 in every draft. Fresh/simplified use six extra dwords (0x418) and retain blue in BL. The oracle spills the reloaded blue argument for pack_color, giving seven dwords.
- At 4707d5 and 470875 the M body uses EBP-10 for the bright loop bound instead of -20. Blue has the inverse error at 470854/59. None of 92 bound-correct objects overlaps the 15 blue-correct ones.
- N fresh bright-loop splice gave 486, dark loop 300. In 5.nat21.c splitting all three additions, using a local level and saving unsigned packed color gave 15. It restores the bound and exchanges blue with remap instead. Any proper subset of the three splits in that control yielded 0x418. All six targets agree. Reorder left at least two homes wrong.

## 0041c550 check_connect

- At 41c556 the indexed fallback's extra float value corresponds to a 0xa8 frame with a hole at -58. Original 0xa4. Shifting -80 to -84 widens displacements and branches. The 20 literal values and eight arena references agree. PS1 has hot, nhot and nz. Mac +7090 confirms no calls and the five-unit margin.
- N simplifying the final diagonal to one product or a full nz as in simplified/B restores 0xa4, recovering 69 of 70 prior misses but scoring 862. It spills the Y crossing booleans differently at 41c68f and 41c834 and exchanges registers for the arena index at 41cef8. Keeping just the final factor or width gave 1150. A full-width param snapshot gave 4230. Testing zero with ! tied 342.

## Semantic rejections

- STREAM fresh/B used PL_HVR, PL_WAVE, PWH150 and PWHANM. Restoring five references to FL_HVR, FL_WAVE, SWH150 and SWHANM gave 136→96 and 84→44. Reject A's pointer/depth narrowing and zero scale. Camera B's char threshold becomes +236.
- Traversal A relay links fans at j+2600 instead of j+1 (264). Hardcoding the cleanup line is M. Range 206 and A 197 read unset pointers/values, mutate input or index by an address. B 228/236 uses count for start, overwrites start and swaps channels. Relay also tests the wrong dirty field. Search 293 writes one remap entry late.
- Snow B substitutes DANT_2, .1 for 2/30 and .2, and 15 for 22.5. Relay changes -180 to -8. Write B stores blue only on overflow, repeats blue and indexes red by a channel. Repairing packing gave 341→420. Reject its pointer-through-int copy.
- Check 312 narrows param to short for the 7 test. For example 65543 then matches 7. A full-width unsigned comparison retained 342. B relay changes the margin to 1 and exchanges a Z operand with a bound (1288).
