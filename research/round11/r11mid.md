Two natural C candidates score 0, CHUNK_RunStreamer_ (00407974) and muse5_plane_ (004779e0). Neither has been through the STRICT gate.

# r11mid

Scores from bsearch_try with current scope and constant checks. The lead column is a rescore of the lowest historical report's best.c or its starting file when best.c was absent.
The last column is the retained score. Only the three marked ready have new full TUs. The other five remain UNRESOLVED.

| VA | Function | Source | Lead | Retained |
|---|---|---:|---:|---|
| 00407974 | CHUNK_RunStreamer_ | 1001 | 110 | 0 ready |
| 004779e0 | muse5_plane_ | 373 | 128 | 0 ready |
| 0040a51c | nextDemo_ | 128 | 98 | 118 ready, UNRESOLVED |
| 00425f60 | opthelp_action_ | 159 | 155 | 159 source |
| 004026d0 | parse_command_line_ | 216 | 51 | 216 source |
| 004075e4 | CHUNK_SpawnStreamer_ | 461 | 421 | 461 source |
| 00433268 | draw_heads_item_ | 216 | 130 | 216 source |
| 0042fb18 | SAVE_ReadTravData_ | 680 | 120 | 120 existing r6near seed |

## 00407974 CHUNK_RunStreamer_

- The r6near seed restores the 50h frame with a scoped normalization length, separate points and a widened Z product. Its only difference starts at 0040799d. The original interleaves FLD speed Y, MOV matrix Y, FMUL ST(1), MOV start Y. The seed puts both integer moves first.
- `like --at 0040799d 3` found CHUNK_ProcessBubble and CHUNK_Process. Both multiply velocity by frame time and assign the start coordinate inside the sum. They use ticks. Here 0040798a reads seconds at 00491e24.
- Prediction confirmed by isolating the address expression. The standalone float and Timing member denote the same address, but the member at g_timing + 10h changes scheduling. Changing just the seconds reads gives 0. Changing just the integer ticks stays at 110. Both fields together give 0 and use the existing mdk.h declaration.
- Directly copying the siblings' casts scored 1792. Widening Y scored 1132, dropping the Z promotion 95, caching time locally at least 1824. A second mdktime.h include redefined Timing and was removed. See isolate.py under build/r11mid.

## 004779e0 muse5_plane_

- At 00477a09 the original prepares 100 before the first three MOVSDs. It delays the camera pointer and animation stores until after the second point copy at 00477a40. The old lead undoes the alien height increase, repeats the X offset and loses the animation history store.
- `like --at 00477a40 2` found muse_move_alien and STREAM_HandleBones using point assignments. At 00477a4f the three-store pattern also occurs in FlushMessageQueue and mto_close. The former groups fields. The latter uses separate globals, so this pattern alone cannot prove storage.
- Mac 00016580..00016624 saves camera_alien first, uses last_camdist for the offset and ends with the animation and mode changes. The nearby camera setup also uses last_camdist. That structure scored 277. Moving the pointer alone or using its value for the motion reads did not close the gap.
- Address evidence and controlled tests identify the dependency. From damp_loc at 005739c0 the animation prefix is +ach, and the action at 00573c60 is +2a0h (inventory + 2ch). The TU has its own BspObject, so the local view uses the DampAnim prefix from tr_damp.h without importing its conflicting BspObject.
- With the Mac structure, grouping animation alone gave 149 and action alone 208. Both together gave 16 with **zero masked byte differences**. The chained assignment wrote 00573a70 before 00573a74. Explicit last then anim agrees with 00477a4f/54 and gives 0. Grouping VPN made no difference.

## 0040a51c nextDemo_

- The 98 lead reads an unset cursor. At 0040a59f the picture starts in EAX, EDX scans it, EAX is pushed at 0040a5c2 and EDX terminates it at 0040a5cf. `like --at 0040a59f 3` found save_heading and help_item retaining the base and walking a separate pointer.
- Keeping the first cursor as the picture base fixed the pointer roles. Alone this scored 248, with zero extension through BL instead of INC CL and AND ECX,ffh. Binding the ctype input to an int scored 168, byte inputs 216 or worse. Scanning from the array instead of fgets also lost the first loop.
- `like --at 0040a667 2` found SAVE_LoadSavedGame dispatching on game_state for the same two initializers. A scoped signed byte snapshot lets Watcom reproduce both scans, including the mask and final store. A switch scored 124 and introduced extra branches. A nested waitDemo guard or separate cleanup paths scored 529.
- Ready is 432/436. The first changed jump at 0040a5f0 reflects the shorter tail. At 0040a667 and 0040a6ac the candidate compares AL instead of BH, shortening each compare by one byte and changing end padding. The mem_free line remains 108.

## 00425f60 opthelp_action_

- The historical row variable advances three times per iteration. Keep distinct 1-based keys and 0-based rows. Mac 0006ca68..94 derives the latter as i-1. The single-index version scored 243, unsigned 268.
- `like --at 00425fe1 4` had no hit. Three instructions found file_io_error and MemCheckAlloc formatting a local message for a following call. help_item consumes the key in the second argument. At 00425fe1 the original forms its address in EDX twice, across sprintf. Watcom pushes EAX and hoists the second LEA into EDX before the call.
- This agrees with round2a's first-address allocation tie. Explicit variadic, old-style and absent sprintf declarations, array versus aggregate storage and advancing i in the format call all retained 159. The ordinary TU is 229/229 with nine differing bytes. The appended copy includes two more alignment bytes.

## 004026d0 parse_command_line_

- `like --at 00402709 3` found parse_option's byte walk at 0040249f and similar text scans in save_heading and help_item. The latter also restores a delimiter. The 51 lead tests the saved byte instead of restoring it after parse_option.
- The ordinary object is 92/92 with exactly two changed bytes. MOV at 00402709 and TEST at 0040270d use CL for the lookahead instead of BH. The appended copy jumps to another epilogue and measures 88. There is no missing exit in the TU.
- The initial byte snapshot matters to the ctype expansion. Testing *cmd directly shrank the clone to 84 and scored 364. Signedness of the cursor and separator, explicit char/int ctype arguments and binding the inner byte failed to improve 216. No justification for changing the delimiter handling.

## 004075e4 CHUNK_SpawnStreamer_

- The first missing load at 0040773e retains me across AddSection. At 00407746..65 the original loads the stream at +8ch, adds 34h, sets ECX to 600h and copies EDI to ESI. Both addresses are the same 32 by 4 Point3D array. The earlier r10str Mac listing at 0004dd44..54 independently passes identical addresses.
- `like --at 00407756 5` found save_stereo_camera, init_palette and STREAM_HandleBones using memcpy. CHUNK_CreateStreamer confirms setup through AddSection. A copy from him would select a different source. Overlapping memcpy has undefined behavior. The historical lead duplicates setup without the copy.
- Beyond the earlier memmove and bcopy calls, tested Watcom movedata (602, 431 bytes), far memmove (1204, 420) and per-point assignment (1673, 412). None produced the inline tail. Retain the 364/400 source pending a defined implementation.

## 00433268 draw_heads_item_

- The test at 0043342a uses full dwords. At 0043343e the original reuses ECX for maxheads minus capacity, copies it to EBX, reloads the indexed count at 00433448, then subtracts capacity at 00433453. Source retains ECX and uses ESI for the difference, omitting a six-byte reload. The 130 lead inserts a word load and MOVSX.
- `like --at 00433448 3` found no exact precedent. The subtraction at 0043343e matched FALL3D_FadeToWhite and loading_draw, both with named differences. Neither proves a reload. draw_stats_item and Mac 00015d0c..34 support full-width counts.
- Independent branch assignments scored at best 471. Explicit repeated indexed expressions still merged. Long or unsigned intermediates tied or worsened 216. Substituting sibling parameter speed scored 336 and contradicts the global read at 00433347. Keep 716/720.

## 0042fb18 SAVE_ReadTravData_

- The r6near seed separates the final arena index. In the first allocation loop 0042fd7f..a3 the saved count and arena offset exchange ECX and EDX. `like --at 0042fd7f 3` found counted loops in flic_palette64 and poll_keyboard. SAVE_WriteTravData shares a count between the two packet sizes.
- `like --at 0043004a 2` found FAN_Find and FAN_Show following the same list. Mac 0007807c..f0 also follows next after decoding both fields. The seed has the right links and stride. The fan cursor uses ECX instead of EBX, the arena offset EBX instead of EDI, and the bullet end and zero exchange ESI and EDI at 00430091.
- The r6near trace identifies equal savings at the first discrepancy. Splitting counts or sharing loop indices tied or worsened 120. Saving nextFan early gave 256, recomputing the indexed arena gave 860, and explicit allocation results tied. Naming the arena offset tied, preloading the script offset gave 464. No new seed beyond the existing 1704-byte one.

## Transfer and checks

- Test a proven parent object and its field offset before more arithmetic variants. The same address written as a standalone extern can change x87 scheduling or the ordering of unrelated-looking stores.
- Check target order even when two identical values are stored and the masked byte count is zero. Compare ordinary TU extents before trying to explain missing epilogues or padding in appended scorer copies.
- build/r11mid/finalcheck.py and the three VA logs record ready-file rescoring, ordinary object comparisons with fixup fields masked and line checks. Only the target changed among 32, 13 and 5 code symbols respectively. This is diagnostic evidence. The supervisor owns relocation proof and publication.
