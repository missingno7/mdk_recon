# Integration round 7

## Verified outcome

Published all five reviewed TUs in one batch. The ledger contains 882 STRICT functions and 326,400 bytes across 107 TUs, up 27 functions and 17,274 bytes. All 855 previous function records replayed unchanged. The other 102 TU entries are unchanged. No commits, inventory edits, boundary changes, verifier exceptions or changes to assets or shared headers.

| Lane | TU | STRICT before | STRICT after | Gain | Bytes added | STRICT bytes after |
|---|---|---:|---:|---:|---:|---:|
| core23d | tr_alops | 20 | 32 | 12 | 5,806 | 9,842 |
| core26d | fall_3d | 22 | 24 | 2 | 3,320 | 9,848 |
| core28d | tr_damp | 23 | 24 | 1 | 2,048 | 10,594 |
| core25d | tr_alien | 36 | 37 | 1 | 940 | 12,457 |
| core22d | chunks | 13 | 24 | 11 | 5,160 | 8,764 |

Game C went from 843 to 870 functions and 305,763 to 323,037 bytes. Assembly remains 12 functions and 3,363 bytes. Overall closure rose from 236 to 242. Of the 27 additions, troll_alien, probe_wall, find_object and face_normal are closed. The others have reviewed dependencies pending identity or ownership proof. In all, 640 STRICT functions remain pending-binding. No EQUIVALENT or whole-object claims. RELOC_NORMALIZED remains separate at 24 functions, now 4,437 game bytes. STRICT_RESTORED remains zero. Held-boundary stays at 29 functions and 2,809 bytes.

See results.json for the TU totals and gains.json for every new public, address, extent, closure and comparison digest.

## Reproduction and checks

Ran from the repository root with MDK_SCRATCH=build/integ7 and PYTHONDONTWRITEBYTECODE=1. The short scratch root is intentional for Watcom. Before and after logs are named by phase and tool. Both *-checks.json files contain only zero exit codes.

| Command | Before | After |
|---|---|---|
| `python -B tools/test_gate.py` | 46 passed | 48 passed |
| `python -B tools/verify.py` | 855 STRICT, 309,126 B | 882 STRICT, 326,400 B |
| `python -B tools/symbols.py check` | 2,042 entries, 855 matched | 2,049 entries, 882 matched |
| `python -B tools/funcmap.py --check` | 1,877 inventory | 1,877 inventory, same breakdown |
| `python -B tools/status.py` | 229 closed + 614 pending game | 235 closed + 635 pending game |

1. Saved the baseline in recovery.json, symbols.json and base/ here. Ran `python -B build/integ7/checks.py before` and `python -B build/integ7/review.py original`. The latter rebuilt the lane sources through prepare. Four staged successfully. The fifth refused the changed _BSS obligation at 004d3a50. See original-*.json.
2. Ran focused controls recorded in controls.log, then `python -B build/integ7/stage.py`, `python -B build/integ7/review.py final` and `python -B build/integ7/audit.py`. The final-*.json receipts include the superseded data records and final replay without provisional code placements. The original, clean and final labels refer to different source or tool states. The scratch staging scripts are historical records.
3. install.py checked the original files, installed the reviewed source, captured the baseline and ran `python -B tools/promote.py --batch build/integ7/manifest.json --publish`. batch.json reports published true. Its five entries equal the reviewed entries exactly. The manifest is single-use because publication changes the baseline.
4. Ran `python -B build/integ7/parallel.py after` for the five checks above, then `python tools/readme.py`. README now shows 326,400 of 524,043 B (62.3%) and 323,037 game B (65.3%). `git -c core.whitespace=cr-at-eol diff --check` passed with the repository's existing CRLF files.
5. The additional read-only checks are `python -B build/integ7/prefix.py`, `python -B build/integ7/inspect_final.py` and `python -B build/integ7/additional.py`. The last checks the baseline against the published ledger. Expected bytes and relocation targets came from the locked primary via pe.py.

## Source review and rejected trials

The gate checked source and preprocessed C and rebuilt fresh objects. headers.json lists direct includes, local pack scopes, groups and segment definitions. The game structures use scoped pack(1) with resets, including shared player, camera, traverse and chunks types. No global ABI switch was added. mac.json pairs all 27 additions with capsule evidence and spelling in source. The medium-confidence spellings are draw_blit_alien, CHUNK_CreateFaceNormal and CHUNK_ProcessWound. Existing PC publics remain stable via mac_names.h and a local face_normal alias. These names are cross-platform evidence, not proof of original PC symbols.

- **tr_alops** retained normal vector locals, movement fields, angle arithmetic and the nested free-list search. Dropped the volatile tinertia_alien experiment and kept the prior unresolved implementation. Shared camera.h supplies VIEW.vpn_zang_changed at 005739b0 and VIEW.vpn_zang at 00573918 through camera at 005738ec. This avoids two extra scalar hypotheses. The tracked height in angle_to_me_alien is assigned only for modes 0 and 1. Treat valid command modes as a precondition pending wider caller proof.
- **fall_3d** gained FALL3D_Init and FALL3D_HandleRadar. Kept the typed enemy names table, packed 480-byte fall state, shared radar types and the existing bones palette tree spelling. Matched hud.c's float declaration for invulnerable_time. A scratch comment shifted the allocation line in SetupRadarModel and lost four proven CONST sites at 00412fc6, 00412fda, 00413004 and 00413009. Restored the existing source line 2169 using available blank space. See clean-fall_3d.json. No line directives or literal haze byte workaround.
- **tr_damp** gained damp_move through DAMP_StandardControls. The chained reset order and player.pickupsvisible at player+4 agree with the accesses. Used palette.h for strike_fade_in. Excluded the proposed debug state overlay and snowboard fallback changes. The first public remains blocked below.
- **tr_alien** gained only draw_blit_alien. Reviewed four projected corners, UV clipping, two triangle submissions and the restoration of active textures. Kept the previous unresolved tail. Aligned CHUNK_CreateSlime's return declaration with the chunk pointer definition. Other callers such as tr_alcmd still need a separate prototype review.
- **chunks** accepted the full TU. The six-function staged fallback was unnecessary. Replaced raw offsets with shared alien members, used draw_tri.h and camera.h and kept local packed views for blit and streamer state. The DrawBlit field at 0040708f points to VIEW.size[0] at 0057392c. Rejected the proposed overlapping self-copy in the unresolved SpawnStreamer tail. It now emits 364 vs 400 bytes. Its intended copy source still needs proof.

## Binding hypotheses

All 12 new witness records are hypotheses. The field values below are verified. audit.py checked absolute HIGHLOWs or decoded relative branches, checked function starts and found each field in a claimed caller. evidence.json gives the callers, methods and repeated uses. additional.json checks the external ranges against all 137 pinned contributions. No pinned data contribution claims those ranges. The absence of a conflict does not establish historical ownership.

| TU | Binding | Field | Target | Evidence or limitation |
|---|---|---|---|---|
| tr_alops | ALIEN_Strafe | 0045e510 | 0045ec18 | thome_weak calls this peer, still DIFF |
| fall_3d | FALL3D_SetupRadarModel | 004103c9 | 00412f94 | Init calls the normalized peer |
| fall_3d | invulnerable_time | 0041009c | 00573bd4 | Zeroed here, x87 read at 004208df and float accesses at 00441a38 and 00441a41 |
| fall_3d | named_parts | 0041032d | 00490ca4 | Four references, 23 indexed flag and slot bytes immediately before oba_names plus one zero |
| fall_3d | hud_bitmap_names | 004103ce | 00490f54 | Also 00433e8c in stream, same shared spelling. 21 slots include SC_STAT, SC_BSTAT and SNIP_TXT |
| fall_3d | HUD_ReadBitmaps | 004103d3 | 004210ac | Call immediately after list load, callee implementation unresolved |
| fall_3d | stereo_enabled | 00410749 | 00574314 | Guards set_stereo_distance, separate from 00574318 |
| fall_3d | radar_ring | 00412c8c | 00490d4c | Second component at 00412c9d targets base+4, six TexUV pairs |
| tr_damp | damp_buttslide | 0046838e | 00468db8 | Same-object call, body DIFF |
| tr_damp | roll_set | 0046811c | 0057ff74 | Second store at 004685ef in opposite turning branch |
| chunks | CHUNK_RunStreamerStart | 0040750b | 00407774 | Local callback address in CreateStreamer, body DIFF |
| chunks | CHUNK_ProcessBubble | 0040653a | 00406590 | Callback address in CreateBubble, body DIFF |

**External ownership in fall_3d.** The 23 relocated names and null terminator fill [00490cbc,00490d1c). The next 96 bytes are 24 haze levels at 00490d1c, a zero vector at 00490d34, the unit up vector at 00490d40 and the six pairs at 00490d4c. geometry.json checks the image values and all field addends, including the 18 floats. Placing the two formerly static geometry objects directly after the names skips 36 bytes. Typed external references preserve the known targets without claiming this storage. Only radar_ring gains a binding among these four. Historical linkage is open. Adjacency suggests a possible shared TU contribution, which remains speculative.

## Contribution proof and exclusions

| TU | Segment | Base | Bytes | Prior sites | Proven sites | Excluded |
|---|---|---|---:|---:|---:|---:|
| tr_alops | CONST | 00497158 | 724 | 26 | 108 | 34 |
| fall_3d | CONST | 00493870 | 1,712 | 178 | 178 | 41 |
| fall_3d | _DATA | 00490cbc | 96 | 0 | 4 | 0 |
| tr_damp | CONST | 00497594 | 1,584 | 79 | 91 | 187 |
| tr_alien | CONST | 004968a0 | 836 | 75 | 83 | 58 |
| tr_alien | _DATA | 00491e40 | 8 | 3 | 3 | 0 |
| chunks | _BSS | 004d3a50 | 5,046 | 68 | 85 | 17 |
| chunks | CONST | 0049323c | 452 | 35 | 59 | 34 |
| chunks | _DATA | 004900f8 | 4 | 8 | 10 | 0 |

placements.json lists each proven HIGHLOW and target. Every prior site survives. Initialized contributions passed whole-segment proof including the old digest where replaced. chunks CONST grew from 176 to 452 bytes. Its _BSS interval [004d3a50,004d4e06) stayed fixed. The fresh DGROUP _BSS SEGDEF uses alignment code 3 (16 bytes). PE .bss starts at 0049c000 with raw pointer zero, size 0xfee00 and matching SizeOfUninitializedData. The usable extent ends at 0059ae00 before section rounding. New witnesses come from CreateSmoke (5), CreateBubble (6) and CreateSlime (6). Eleven GetBlit excluded coordinates moved by three bytes and six ProcessBubble exclusions appeared. None replaces a proven site.

peers.json lists every unaccepted public, peer status, diagnostic anchor, issues and missing targets. full.json is a separate mapped comparison for diagnostics. Of 46 unaccepted rows, 45 are UNRESOLVED (DIFF, including the unplaced fall_round helper), one is RELOC_NORMALIZED. The 19 reviewed peer bindings give no code credit. thome_turn2 and FALL3D_HandleRadar moved from peers to claims. exclusions.json lists 377 diagnostic fields from 33 independently differing readers, comprising 280 extent, 67 HIGHLOW and 30 ordinary-byte failures. Of these, 371 belong to pinned records. The other six are FALL3D_Action references to unclaimed fall BSS. Provisional placements were discarded on acceptance replay.

## Suggested decision text for D27

During promotion only, allow a TU to supersede its own _BSS record after fresh proof. Replay every old STRICT claim unchanged, including identity, extent, scope and obligations. Require the same segment and section, complete coverage of the old interval and preservation of every proven incoming HIGHLOW at its image VA and target. Recompute excluded DIFF coordinates independently. They cannot discharge proven sites. Require a unique 32-bit DGROUP _BSS contribution with matching SEGDEF size and valid starting alignment, wholly inside the locked uninitialised .bss extent. Require no initialized coverage, internal fixups or overlapping image relocations and verify zero fill. Reject any overlap with another contribution across the complete ledger. Retain the prior record in the review receipt. Ordinary verification still requires exact record equality. Initialized records retain D27 digest checks.

Implementation is confined to object_data.py and the module argument in promote.py. Existing gate.protect, data_proven and global reserve checks remain in force. test_gate.py covers legal growth, shrinkage, loss of a proven site, overlap with an adjacent contribution, misalignment, wrong section, end overflow, size disagreement, file backing and missing DGROUP. The focused run passed 4/4 including existing BSS and initialized controls.

## Open proof items

1. **sniper_forceout** has equal relocated body digests across 220 bytes at 004645c8 and the sole diagnostic “unowned CODE prefix”. prefix.json verifies that the first 24 fully covered, fixup-free _TEXT bytes equal [004645b0,004645c8). HIGHLOWs 004668bf and 00469d99 address 004645b0 and 004645bc. Both image sequences copy three dwords to stack locals. The rebuilt tmove_damp1 and damp_ledge_grab have corresponding segment fixups to the two initializers, delta (0,0,0) and radius (0.5,0.5,2). Both readers still differ. The evidence supports tr_damp aggregate ownership. The inventory labels [004645a8,004645bf) padding and [004645bf,004645c8) unknown. Recommend separate D9-style review to keep the first eight padding bytes and classify only the 24 bytes as data-in-code with object_prefix. No override or extra function credit here.
2. **FALL3D_SetupRadarModel** remains RELOC_NORMALIZED. Field 00412fb3 targets 0040fec0 for a 46-dword CODE template ending at 0040ff78. Review _radarLUT ownership independently of the adjacent DGROUP data. No claim for that template or the unresolved los2mat reference.
3. Resolve the remaining external data ownership, callback bodies and shared prototypes before claiming TU closure. In particular, recover the original streamer copy and the arena_name target at 00407ee1. No gameplay equivalence was tested or assumed.
