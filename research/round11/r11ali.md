# r11ali | Six UNRESOLVED functions, no score zero

The largest gain was destroy_alien0, 108 to 25 to 14. Taking the address of the debris list head changed which stores Watcom could move. Six frame displacements remain.

Scores below use the current scorer. Each ready file is a full tr_alien.c with only its named body changed. All six have the original extent when compiled in place. No publication or verification gate was run.

| VA | Function | src | Earlier ready | Rescored search lead | Ready in place | Differing bytes / size |
|---|---|---:|---:|---:|---:|---:|
| 0043b65c | setup_alien_draw | 2092 | 188 | 14 | 32 | 16 / 1476 |
| 0043d7bc | destroy_alien_quiet | 20 | 20 | 20 | 20 | 4 / 200 |
| 0043d224 | destroy_alien0 | 2209 | 720 | 108 | 14 | 6 / 1100 |
| 0043efcc | trun_ws_nuke | 224 | 168 | 6 | 25 | 5 / 448 |
| 0043eb48 | Alien2AlienBBoxHit | 203 | 203 | 203 | 203 | 27 / 848 |
| 0043daf4 | trun_pickup | 387 | 325 | 325 | 387 | 75 / 952 |

For directories without best.c I used the best available source or prior seed. The old 183 and 265 are stale. Appended bsearch_try scores agree with in-place ready scores except for 0043eb48, detailed below.
Evidence in build/r11ali includes the per-function *base.txt, *asm.txt, *final.log and --spec logs. Compiler observations use research/regalloc1 on diagnostic TUs (track.py and finaltrack.py, before and after). Each score above uses an individual TU. Lookup addresses refer to the original instructions in tools/like.py.

## 0043d224 destroy_alien0

- At 43d35a the head load feeds [eax+84h], then [573c6c] receives eax and [eax+9] receives FF. Direct C already said this. Watcom emitted the three stores in reverse. I predicted the global and member stores were independently schedulable.
- sched.json block 19 confirms all three were ready together in the backward scheduler. It emitted IR 1070,1060,1050 in forward order. With badguy **head = &temporary_debris_models, the two accesses through *head make the possible alias visible. fsched.json shows one eligible store per step and 1050,1060,1070 in the output. Score 108 to 25.
- No exact 43d360 pair. The broader member/global store pattern finds SOUND_Load linking samp before setting sampflags and reset_keys doing chained stores. change_alien_arena has the same head insertion through a member. The local head pointer reproduces the store sequence. Whether the original used a macro remains open.
- At 43d37d and 43d38e the fallback chunk loop exchanged the position and chunk base registers. Lookups include GenerateBonesAirstrike, trun_thumper and trun_thrownpickup. 43d3b2 finds the max.z minus min.z idiom in DAMP_HandleSniperLockManual. Naming the explosion frame box and computing dz in one expression restored the loop, 25 to 14.
- Retained the hide test inside the name match (43d537, hit_bbox_albox) and no zero store when the angle calculation is skipped (43d665/66b). At 43d2e3/e8/f6 the 3D flash distance uses -38h instead of -40h. At 43d43f/455/657 dz uses -40h instead of -38h. The home traces exchange t10/t13. The 2D distance has a separate temporary. Compare alien_visible and tfire_score at the 43d2e3 pattern.
- Failed tests included saving the old head value, initializing epad earlier, caching position or chunk head, removing the hidden flag, separating the 2D distance, scoping flash, and using pointers for both boxes. See dhead, dinit, dind, dchunk, dheight, dmatch, drange and dblbox.

## 0043d7bc destroy_alien_quiet

- The only differences are the two saves and restores across memset. At 43d84d/852 the original preserves arena in ESI and next in EDI. At 43d859/85d it restores next then arena. The compiler exchanges ESI and EDI throughout, preserving the field order.
- sort/reg show next and arena tied at savings 43. The first conflict, next, takes ESI. This explains the exchange despite different live ranges. The cause of the original tie order remains open. The release, sound and clone functions all return void.
- No exact 43d84d five-instruction hit. The load/call/member-store search found storeAlien and do_create_alien preserving arena references. fix_connect also has paired stores after a call. Here the code clears the record while retaining both links. destroy_alien1 offsets a position and calls destroy_alien, which delegates to destroy_alien0. The actual unlink and insertion are in change_alien_arena.
- qsave, qslot and qlink tested using the memset result (1054), caching model (1041), wound/ambient locals, traversing wound slots, saving field addresses and unsigned iteration. Nested clone checks tie at 20 and keep both excluded models explicit. No evidence of a missing swap.

## 0043efcc trun_ws_nuke

- The score-6 lead writes a truncated result back through a float before converting to int again and has an unused outer double. Only the FISTP and reload at 43f149/14c disagree there. Ready uses separate arena and chunk counters, a guarded list traversal, a float frame count and one conversion to int.
- The original uses FILD at 43f127, x87 arithmetic, truncation and FISTP. The 43f144 pattern and the broader FILD/call/FISTP search find animate_alien and options_text_bigcenx. trun_thrownpickup also casts a frame expression. Checked CHUNK_GetNewChunk and CHUNK_Setup against chunks.c and the 16-piece loop in destroy_alien0.
- The simpler expression first diverges around 43f076. Hoisting 20 competes with hoisting 16. The split-counter trace shows two candidates tied at savings 41 with only ESI available. The later frame expression changes that choice. With frames named, all instructions agree except stack allocation and displacements.
- fhome records a four-byte home for frames even though the arithmetic stays on the x87 stack. Hence 43efd4 reserves 12 rather than 8 bytes and the conversion slots at 43f124/127 and 43f149/14c move down four bytes. This accounts for all five bytes at 25.
- nfl through nfl4 tested counters alone (168), integer denominator (471), progress, scale, reusing flash, cached position or animation, suffixes and implicit conversion. A double denominator scored 13 but introduced another unnecessary home.

## 0043b65c setup_alien_draw

- The score-14 lead exchanges the object index at 43b7a4/c8/f5 and 43b805 with the horizontal run at 43ba91/aa0 (-18h and -20h). The opcodes and constants agree. Removing artificial double casts in matrix and box operations changes the assignment of frame locations.
- No exact triples at 43b7a4 or 43ba91. At 43b7c8 the CL load and 1 mask find DRAW_objects and DRAW_CreatePolyList, both using a part index for the shift. animate_alien_model separates iteration variables too. PS1 locals distinguish i and rn and name the horizontal and vertical differences.
- Ready separates the reference index and scopes turn, run, rise and pitch. It keeps two tilt updates and explicit corner choices. Score 32 has only frame displacements left. First uses of model, object offset, reference offset and run at 43b685, 43b7c1, 43b916, 43ba91 use -28/-24/-18/-1c versus -1c/-28/-24/-18 hex. The underlying source lifetime that gives the original ordering is unknown.
- bidx, bmat, biter and bboxloc tested split indices alone (180), local slopes (104), matrix and scale locals, walking object/reference pointers (1256/233), hide masks (tie), bounding box and projected-depth locals (2013 or worse).

## 0043eb48 Alien2AlienBBoxHit

- Appending the function redirects three early exits at 43ec43/55/62 to 43d7b5 and loses the epilogue at 43ee8d. That scores 410 with 840 bytes. Compiling in place restores all 848 bytes and scores 203 for source and ready alike.
- The first real difference at 43ede4 saves the contact result in EDX instead of ECX. It stays live through both comparisons with 2. At 43edf1 the original can update status through DH. The compiler trace has EDX live at IR 1541, excluding DH. Using BL forces the EBX store of found before the status change. The optional hit pointer store then uses ECX.
- contact spans 22 IR instructions and ties several conflicts at savings 1666441. The source of that tie order remains open. tr_alops.c confirms an int result with 2 for inside. The Mac parameters and PS1 result and point locals support the existing types. Ready clarifies hitpos, slide and contacts only.
- 43ede4 finds intersect_bsp and animate_alien_model saving call results. 43ee27 finds Point3D copies in destroy_alien1 and intersect_bsp. Arena handling at 43ee52 resembles tpush_alien and handle_door_alien.
- estatus, ecopy, epart and eroom tested local contact (888), saved status (436), conditional point pointer (460), memcpy (1917), local part (760), and cached or inverted arena tests (426 or worse). Scores here use the appended test.

## 0043daf4 trun_pickup

- The old 265 now scores 325. Its float temporary for dy * 40.0 risks rounding before addition. At 43dca3 the original keeps the double constant and product on the x87 stack. Ready scopes the movement locals and preserves the direct expressions, tying src at 387.
- First difference at 43dc97 is the sine output address (-18h versus -14h). Cosine agrees at -1ch. Subsequent dy and angle offsets exchange. 43dc97 finds trun_thrownpickup, thome_weak and alien_floor_blu with separate sine and cosine locals. Splitting those from the position differences scored 626.
- There is also a distinct byte-register allocation problem. The trace requests AH for random idle, DL for run start, DH for movement and BL for far idle. The original uses BL, AH, DL and DH respectively at 43ddc7, 43de22, 43dd2c and 43dd68. This suggests different control-flow traversal for random idle. The source shape is unproven.
- The broader 43ddc7 animation-store pattern finds trun_holodamp and trun_thrownpickup. 43de22 finds trun_holodamp and FALL3D_Intro setting frame and animation flags. psin, pcond, pstart and pvec tested inverted run (606), nested/merged idle conditions (832+), common animation reset (724), float speed (675), scaled vector and named double products (1076+). None fixed both issues.

## Findings that transfer

- Check in-place exits before interpreting a length mismatch. An appended copy can share an earlier return sequence.
- For reversed stores, check which writes the scheduler sees as independent. A real list-head lvalue can change alias dependencies while retaining the same source order.
- Equal allocation savings can couple distant expressions. Check live values across a call before rewriting a later byte update. A named float can reserve stack space even when the x87 code never reads it from memory.
