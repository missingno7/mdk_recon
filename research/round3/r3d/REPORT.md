# Round 3 lane r3d

## Handoff

Apply only `chunks.patch` for promotion. It contains three new STRICT functions. All 25 existing claims in that TU survived. The seven other patches are diagnostic starting points. Endlev and texture have unchanged rebuilds and no patch. No claims are made for the 18 remaining targets. The full lane retained all 182 existing STRICT functions at identical VAs, sizes and code hashes across ten TUs.

| VA | New STRICT claim | Extent | Differing bytes before | After |
|---|---|---:|---:|---:|
| 00404f54 | CHUNK_GetBlit_ | 200 | 166 | 0 |
| 00407774 | CHUNK_RunStreamerStart_ | 512 | 362 | 0 |
| 004061d8 | CHUNK_Process_ | 604 | 41 | 0 |
| | Total | 1316 | 569 | 0 |

The original 1,090 / 380,225 baseline passed at 1,093 / 381,541. The shared movie integration then advanced the baseline to 1,092 / 382,000. I refreshed the staged inputs and manifest. All 20 full-TU receipts reproduced exactly. The final dry run in `promote.json` passed at 1,095 / 383,316 with the movie changes in the base. Only the three entries above are lane yield. Nothing was published.

### Reproduction

The batch verifier reads its own repository's source paths. I staged an isolated mirror under lane scratch, with only `src/main/chunks.c` changed. The staged tools, ledger, symbol database, inventory, profiles and oracle files came from the workspace. Oracle files were read only. The mirror also needed the pinned TU map and idata inputs for the object-data audit. The original source SHA-256 starts with `8a49a010eeba`. The patched LF source must have SHA-256 `198549aaa86cafb1ce35921da061cda4f50118a9453fb8059f00c5c9f80215c5`.

The following commands are for an integration copy at the manifest base. The last command is a dry run.

```powershell
git apply --check candidates/r3d/chunks.patch
git apply candidates/r3d/chunks.patch
python tools/promote.py --batch candidates/r3d/publish_manifest.json --scratch build/r3d/c --json
```

I used `tools/pubmk.py` with the three claims below in the staged tree, then added two independently reviewed peer placements to the resulting `reviewed` map. Preserve those entries on any refresh. The supplied manifest already has both.

```powershell
python tools/pubmk.py publish_manifest.json src/main/chunks.c=CHUNK_GetBlit_@00404f54 src/main/chunks.c=CHUNK_RunStreamerStart_@00407774 src/main/chunks.c=CHUNK_Process_@004061d8
```

* `CHUNK_RunStreamer_ = 00407974`. MDKD3D at 004078cb stores the callback into [esi+0c]. The absolute operand at 004078ce is 00407974.
* `CHUNK_SpawnStreamer_ = 004075e4`. The direct call at 0040795f is `e8 80 fc ff ff`. Its signed displacement at 00407960 resolves to 004075e4.

Both targets are inventory starts. High Mac and MAIN.SYM crosswalk identifications corroborate the callback and spawn relationships in the existing symbol evidence for the three streamer routines. The first unaugmented batch lacked proof of these same-object targets. Neither reviewed peer is a code claim. The claim list has 28 entries and retains all old claims.

The literal scratch path `build/r3d` caused unrelated `tr_alcmd.c` object-data drift in the mirror. With the same sources and toolchain, `tcmd_alien_` measured 103864 bytes there and 103868 STRICT under `build/r3d/c`, which also passed the stamp and data checks. See `scratch-control.txt` and Q11. The latter short subdirectory was used for the successful batch. Exploratory short paths also disturbed `SortPolyIn_` and `explosion_textures_init_`. I restored the normal working-path length and include environment before screening. Canonical full-TU measurements used `tools/try.py`.

## Why the three functions matched

* **GetBlit**. Nest the missing-bitmap return inside the cache miss, and return the assignment on a successful build. Removing the merge variable lets the source material stay in ESI while EAX carries the result. Other short guards changed the extent. Some early variants moved source-line values used by `CHUNK_UnInit_` and `CHUNK_ReleaseChunk_` and were rejected. The delivered cache edit has zero net line change.
* **RunStreamerStart**. Multiply sine and cosine by 15.0 before multiplying by the fraction. That corrects the x87 ordering and left 87 bytes off in a 516-byte build. Returning zero on completion of the activation branch as well as on fallthrough restored the 512-byte extent and the zero-result path at 00407966, leaving 19 bytes. The local orders `inter, start, end` and `bf, frac, sind, cosd` closed the homes. Both returns are reachable.
* **Process**. The nearby ProcessBubble calculation suggested widening the x product and widening the y and z time operands. This restored the load and multiply order but left 32 bytes off. Declaring the points in the order `start, inter, pos, end` closed the remaining differences.

These are inferred C spellings under D25a. The PC bytes decide acceptance. Neither declaration order nor exact original expression spelling is established by the cross-platform evidence.

## Reading the evidence

`results.csv` follows the 21-row target list and records per-target predictions, tests and remaining conflicts. Eleven targets have a smaller measured diff in the delivered patches, including the three matches. See `peers.json` for patch mapping, source hashes and gains. All eight patches passed `git apply --check` and reproduced their measured sources byte for byte in separate scratch copies.

* `pre_*.json` and `post_*.json` are full-TU receipts from `python tools/try.py SOURCE --tu TU --scratch build/r3d/m` with an explicit `--at name_=VA` for each lane target in that TU. Each old STRICT tuple of name, VA, size and got hash is present after the rebuild. The base profile uses WCC386 wc110. The rows use canonical verifier statuses. The CSV maps unresolved differences to UNRESOLVED. There are no EQUIVALENT or RELOC_NORMALIZED claims.
* Diff counts are diagnostic. They count unequal overlapping bytes after `parked.masked`, plus the absolute length difference. Unknown fields or raw relocation slots can be masked at candidate offsets. Shifts can exaggerate differences or hide operands. `first_diff_after_hex` is a byte offset, sometimes inside an instruction. STRICT requires the independent full-extent check including actual relocation targets.
* I searched the target VAs in research, candidates and docs before testing, including core22d, mixD, mixA, render05, mixB, regmatch1 and the allocator work. I checked the evidence matrix, PC operands and prior solutions before treating a difference as a register choice. The prior savegame second-loop index reproduced at 24 bytes off. I reproduced 21 bytes off for a clean sound variant, one more than the earlier reported 20. The four-byte typed black initializer in texture again reached 10 bytes off at 1284 but broke `texture_start_level_`. I rejected it.
* `wcctrace.txt` contains the 21 baseline WCC386 traces. `trace_stats.txt` covers the improved stats variant before combining adjacent int declarations. At +7a t42 has ECX affinity 2 and EDX 0. The final diff also moves the halfwidth load across the indexed read. `shapes.json` summarizes bounded asmshapes samples taken during investigation. A negative result there only excludes sampled variants. `CHUNK_SpawnStreamer_` needs an inline 0x600-byte copy with ESI equal to EDI at +170. The two memmove forms failed. There is insufficient evidence for hand assembly. The 172/176-byte PlacePolys boundary remains held and unchanged.
* `search.json` records v4 model runs on all targets, one worker, seed 38, at most 18 iterations or 30 seconds per target, 213 compiles reported. I selected a lane-local prior-completion list for these reattempts. Sound and savegame used split-variable seeds. The latter's scoped seed was worse than the function-scoped k declaration retained in the patch. No verifier inputs were changed.
* `probes.csv` records 3347 additional tagged trials. Series numbers are zero-based target indices. The suffix distinguishes trial batches. A screen row was pruned before peer review. A nonempty lost column disqualifies a trial. Compile errors preserve a short compiler message. Discarded intermediates include an undeclared NULL, duplicated declarations, a timer argument reversal and incomplete local renames. No such intermediate is a delivered source.

## Operand audit

I ran `tools/semdiff.py` and repeated its register-blind comparison with explicit placements on both source sets. See `semdiff.csv`. The `none` rows mean no aligned operand flags. `bindings.csv` lists unresolved candidate sites and possible aligned oracle operands. Length-changing raw rows can omit missing sites, including the post-HUD row. Alignment can also pair instructions that have traded places. In particular, discard the automatic 00599928 match for damp_animlast and 00000220 for rounds_hit. The original operands below are from independent reads of MDKD3D. All sites in the tables are field addresses.

### Confirmed source corrections in diagnostic patches

| Reference in src | Confirmed name and VA | MDKD3D sites | Independent evidence |
|---|---|---|---|
| game_paused in draw_hud | stereo_enabled 00574314 | 004208bd | proof4, FALL3D_Init stereo enable and STREAM_init |
| pause_flash | stereo_eye 00490018 | 00420aec | proof2, do_bullet_camera operands 00461cdb and 00461d3d |
| sniper_depth | damp_snipergo 00573a64 | 00420959 | proof3, event_loop and calc_camera consumers |
| rounds_hit | hits 00573c48 | 00462b3f, 00462b52, 00462d6d, 00462d7a | proof2, statistics read at 00433083 paired with rounds fired |

The HUD code tests stereo_enabled and then the eye before advancing flash. It compares damp_snipergo with 1. Both bullet paths increment the same counter. These four corrections use confirmed entries in the existing symbol database. No identities were edited there. Correcting only the counter gives **1151** differing bytes in tmove_bullet, up from **1140** with missing fields masked. Reordering the point homes recovers nine bytes on either basis, giving **1142** after correction or **1131** with the wrong name. The CSV uses 1142. The patch also reduces BulletTurn from 38 to 35.

### Proposed identities for independent review

| Function and field | MDKD3D sites | Potential target | Remaining check |
|---|---|---|---|
| CHUNK_CheckMoveAndChangeArenas, check_connect_ | 00407ee1 | 0041c550 | A second call operand at 0045ec03 in tinertia_alien resolves to the same entry. Mac and crosswalk agree. Review the placement and arena/point prototype. The start/end EDI tie also remains. |
| ENDLEV_Init, town_flags | 0040aa17 | 0057440f | Label only. Check the packed flag width against a separate town-state writer. |
| ENDLEV_Init, levelSound | 0040ab0d | 00491e44 | Check the level loader and value passed to SOUND_Lookup. |
| muse5_plane, faded | 004779f6, 00477aba | 00573c38 damp_fadedout | Original-candidate. Verify the fade transition in an independent routine. |
| muse5_plane, damp_animlast and damp_animframe | 00477a50, 00477a93 | 00573a74 and 00573a78 | Check previous-animation and frame updates in the animation advance code. The current animation also receives 100 at 00573a70. |
| do_bullet_camera, bullet_camera_anim | 00461c4d, 00461c91 | 00574adc | Identify the owner and loading path for this pointer. |
| tmove_bullet, bullet_cylinder | 004628a9, 004628e7 | 00491f24 mortar_extents | Label only. Confirm the geometry and type from a separate initializer or user. |
| draw_hud, local flash and lastrange | 004208c9, 004208d7, 00420b10 and 004209e0, 00420a06, 00420a10, 00420a16, 00420b2f | 00491008 and 0049100c | Both words start at zero. Verify the segment offsets through the HUD data layout and the two update patterns. |
| draw_hud, bulldots and bulllines | 00420a60, 00420a6a and 00420b89, 00420b93 | 00490fd8 and 00490fa8, each with addends 0 and 4 | Twelve little-endian ints at each base exactly match the two six-pair initializers. Verify the static-data map and relocation sites after code alignment. |

### Other flags

* PlacePolys uses a derived base of object + 0x5c. Its 0/4/8 fields correspond to the same 0x5c/60/64 components. Sound and RunStreamer immediate differences in the prologue are frame sizes. Sound regained 0x54. RunStreamer still has 0x58 in the promotion source.
* In muse5_plane, the 100, 71 and 10.0 materializations and the stores to 00599928 and 00599940 have moved. In stats, 0057f3a8 is still read through the index. The aligned comparison pairs a moved read with a local. The savegame call flag disappears on rebuilding with k. Both versions already call 0041a11c twice before 0041bc98.
* In tmove_bullet, 00573b00 is loaded earlier than the 00573a68/00573a6c pair. Both 0x24 and 0x28 loads occur around intersect_bsp. The oracle branches below at +4ef to +1.0, falling through to -1.0. The candidate branches above or equal at +4e4 to -1.0, falling through to +1.0. The comparison and floating-point stack sequence still need work. These flags alone do not justify changing fields or flipping literals.

## Separate RunStreamer experiment

`probe_chunks.json` is a full-TU rebuild with the same 28 STRICT functions and **14 bytes off** at 00407974, compared with 86 off in the promotion patch. This probe is separate so the single chunks patch and its manifest contain only the three successful edits. To reconstruct the probe on top of that patch, change only `CHUNK_RunStreamer`. Use these declarations and assignments in place of their respective originals.

```c
    Point3D end, start, alpos, inter;
    BspNode *hit;
    alien_data *alien, *next;
    float bf, xdif, ydif, avpn;
    damp_activepowerup = 1;
    end.x = me->spd[0] * g_frame_dt + (start.x = me->mat[3]);
    end.y = me->spd[1] * g_frame_dt + (start.y = me->mat[7]);
    end.z = me->spd[2] * (double)g_frame_dt + (start.z = me->mat[11]);
```

Declare `float len;` as the first statement inside the target-with-positive-hitpoints branch immediately before `alien = STR(me)->target;`. The 0x50 frame and all homes then match. Only the y instruction order differs, beginning at +29.

| Oracle | Probe |
|---|---|
| fld [esi+18e] | mov eax,[esi+30] |
| mov eax,[esi+30] | mov [ebp-48],eax |
| fmul st(1) | fld [esi+18e] |
| mov [ebp-48],eax | fmul st(1) |

Flipping products, splitting assignments, moving the flag store and introducing named step, speed or delta locals did not close the gap. Widening the y operand can restore the load order but grows the frame. The next useful check is the scheduler dependency between the y speed load and the integer copy under the 0x50 frame. A secondary target is the ECX preference at +7a in draw_heads_item.
