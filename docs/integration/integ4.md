# Integration round 4

## Verified result

Two reviewed D19 transactions added **378 STRICT functions and 106,944 bytes**. The resulting ledger has **812 STRICT functions, 183,991 bytes and 97 TUs**, up from 434 functions, 77,047 bytes and 75 TUs. All 434 old function records and every prior contribution record survived unchanged. These are function proofs. Whole-object equality, a complete link and the historical identity of working labels remain open.

`python tools/status.py` produced `before.json` and `status.json`. Values are function count / bytes. Held is a subset of STRICT. The 80 new closed functions cover 14,825 bytes. Another 298 new functions depend on at least one pending binding. Promotions can also close old dependencies, so ledger changes in each closure class include any such transitions.

| Class | Before | After | Change |
| --- | --- | --- | --- |
| STRICT | 434 / 77,047 | 812 / 183,991 | 378 / 106,944 |
| closed | 128 / 12,778 | 217 / 29,431 | 89 / 16,653 |
| pending-binding | 306 / 64,269 | 595 / 154,560 | 289 / 90,291 |
| held | 21 / 1,866 | 28 / 2,737 | 7 / 871 |
| RELOC_NORMALIZED | 34 / 7,005 | 24 / 5,337 | -10 / -1,668 |
| other | 702 / 410,762 | 334 / 305,486 | -368 / -105,276 |
| total | 1170 / 494,814 | 1170 / 494,814 | 0 / 0 |

No restored credit or EQUIVALENT verdicts. A DIFF remains UNRESOLVED. WinMain at 0040272c and movie01 were excluded under Q1 and Q8. The share/flic.c work concerns the separate decoder. No ABI amendment, oracle patch, inventory change, verifier change, tool edit or commit.

## Publication and replay

Commands ran from the repository root with `MDK_SCRATCH=build/integ4` and Python bytecode writes disabled. Paths below are relative to this report unless qualified. Manifests carry baseline hashes. They document the two historical transitions and cannot simply be resubmitted against the new ledger.

1. `python -B tools/promote.py --batch build/integ4/batch.json` then the same command with `--publish` produced `dry.json` and `publish.json`. Both gave 809 STRICT and 183,579 bytes. The 44 entries include 32 TUs with gains and 12 affected clients. The first replay is archived under `first/`.
2. A second review recovered a common surface binding after the renderer entered the DB. `python -B tools/promote.py --batch build/integ4/batch_video.json` then the same command with `--publish` produced `dry_video.json` and `publish_video.json`. DirectDraw and winvideo replayed together for another three functions and 412 bytes. The receipts in each pair agree except for the publication flag.
3. `python -B build/integ4/checks.py` ran `tools/verify.py`, `tools/status.py`, `tools/progress.py --json`, `tools/symbols.py check`, the full gate suite and the independent live audit. All returned zero. See `checks.json`, `verify.log`, `progress.json`, `symbols.log`, `gate.log` and `audit-live.log`. The test wrapper `tests.py` redirects test scratch to this directory and requires both tracked pilots. All 40 tests passed. The game totals from progress and status agree.
4. `results.py` compiled the 35 reviewed units against the prepared ledger, with a second full-placement diagnostic for each. No additional unclaimed STRICT public surfaced in the staged sources. `audit.py live` asserted exact equality of the prepared ledger and DB with the published pair. `report4.py` checked all 79 infrastructure gains by VA and size, every selected start in the five-TU manifest and all available high-confidence names. `git diff --check` passed.
5. `python -B build/integ4/merge4.py` ran `tools/notes.py merge` on 22 available lane logs plus ten integration notes. The original 380 rows are an unchanged prefix of 817 rows. See `merge.json` and `integration.jsonl`. Lean results without a separate attempt file remain documented in their candidate reports and the rejection records here.

## Results by input

The groups below partition the reviewed starts. The 79 gains in `build/infra/gains5.csv` are all included once, totaling 31,851 bytes. They overlap the other requests. In particular the six priority replays add 46 / 20,274 and keys adds 10 / 3,909. See `gains_replay.csv`. The five canonical files improved over the requested 40 / 15,793 by another three stats functions after resolving the shared names.

| Group | Reviewed | Added | Bytes | Open |
| --- | --- | --- | --- | --- |
| Five canonical TUs | 65 | 43 | 17669 | 5 |
| Lean lanes | 135 | 57 | 12898 | 46 |
| render02 through render09 | 138 | 110 | 28678 | 28 |
| core24 through core29 | 229 | 163 | 47379 | 66 |
| xform3d | 17 | 5 | 320 | 5 |

The table covers 584 reviewed starts. Closed, pending and held refer to all current claims in the unit. Open counts every unaccepted reviewed start, including 16 bodies kept in the core22 candidate alone. Three new source files have zero claims and therefore no ledger TU. The separate `functions.csv` gives canonical and placement-assisted results, `new.csv` lists each gain, and `per_tu.csv`, `groups.csv` and `summary.json` give the rollups.

| TU | Input | Reviewed | Prior | Added | +Bytes | STRICT | Closed | Pending | Held | Open |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `main/keys.c` | infra | 13 | 3 | 10 | 3909 | 13 | 5 | 8 | 0 | 0 |
| `main/muse5.c` | infra | 13 | 4 | 7 | 4216 | 11 | 0 | 11 | 2 | 2 |
| `main/stats.c` | infra | 16 | 3 | 12 | 6032 | 15 | 0 | 15 | 0 | 1 |
| `share/gifwrite.c` | infra | 12 | 1 | 9 | 1204 | 10 | 0 | 10 | 1 | 2 |
| `share/flic.c` | infra | 11 | 6 | 5 | 2308 | 11 | 9 | 2 | 1 | 0 |
| `main/savegame.c` | core12 | 32 | 20 | 10 | 2056 | 30 | 6 | 24 | 2 | 2 |
| `main/options.c` | core18 | 18 | 4 | 13 | 4110 | 17 | 0 | 17 | 0 | 1 |
| `main/endlev.c` | core15b | 14 | 5 | 4 | 544 | 9 | 1 | 8 | 0 | 5 |
| `main/chunks.c` | core22 | 32 | 3 | 10 | 2152 | 13 | 2 | 11 | 0 | 19 |
| `main/tr_alops.c` | core23 | 39 | 0 | 20 | 4036 | 20 | 12 | 8 | 0 | 19 |
| `d3d/d3d_overlay.c` | render02 | 1 | 0 | 1 | 280 | 1 | 0 | 1 | 0 | 0 |
| `main/gfx_rle.c` | render02 | 7 | 0 | 7 | 2613 | 7 | 0 | 7 | 0 | 0 |
| `main/sprite_draw.c` | render02 | 8 | 0 | 8 | 2388 | 8 | 4 | 4 | 1 | 0 |
| `main/gfx_span.c` | render03 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| `d3d/optd3d.c` | render03 | 9 | 0 | 6 | 2044 | 6 | 1 | 5 | 0 | 3 |
| `main/winvideo.c` | render03 | 10 | 0 | 6 | 719 | 6 | 0 | 6 | 1 | 4 |
| `share/blit_scale.c` | render04 | 2 | 0 | 1 | 519 | 1 | 1 | 0 | 0 | 1 |
| `main/ddraw.c` | render04 | 7 | 0 | 2 | 16 | 2 | 2 | 0 | 0 | 5 |
| `share/drawobj.c` | render04 | 13 | 0 | 10 | 1467 | 10 | 1 | 9 | 0 | 3 |
| `share/float_raster_wrap.c` | render04 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| `d3d/gfxtback.c` | render05 | 4 | 0 | 2 | 100 | 2 | 0 | 2 | 0 | 2 |
| `d3d/texture.c` | render05 | 32 | 0 | 31 | 3776 | 31 | 9 | 22 | 1 | 1 |
| `d3d/d3d_execute.c` | render06 | 11 | 0 | 9 | 3784 | 9 | 1 | 8 | 0 | 2 |
| `main/drawbsp.c` | render07 | 14 | 0 | 11 | 4570 | 11 | 4 | 7 | 0 | 3 |
| `d3d/d3d_device.c` | render08 | 6 | 0 | 6 | 1728 | 6 | 2 | 4 | 0 | 0 |
| `d3d/d3d_init.c` | render08 | 9 | 0 | 9 | 3867 | 9 | 1 | 8 | 1 | 0 |
| `main/draw_effect.c` | render08 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| `main/draw_tri.c` | render09 | 2 | 0 | 1 | 807 | 1 | 0 | 1 | 0 | 1 |
| `main/tr_bull.c` | core24 | 25 | 0 | 19 | 5400 | 19 | 5 | 14 | 0 | 6 |
| `main/tr_alien.c` | core25 | 49 | 0 | 36 | 11517 | 36 | 7 | 29 | 0 | 13 |
| `main/fall_3d.c` | core26 | 32 | 0 | 22 | 6528 | 22 | 0 | 22 | 0 | 10 |
| `main/traverse.c` | core27 | 59 | 0 | 44 | 10022 | 44 | 10 | 34 | 1 | 15 |
| `main/tr_damp.c` | core28 | 34 | 0 | 23 | 8546 | 23 | 3 | 20 | 0 | 11 |
| `main/stream.c` | core29 | 30 | 0 | 19 | 5366 | 19 | 2 | 17 | 0 | 11 |
| `share/xform3d.c` | core07 | 17 | 7 | 5 | 320 | 12 | 12 | 0 | 0 | 5 |

### Header clients refreshed without new claims

| Client | Retained |
| --- | --- |
| `src/share/allocenm.c` | 6 |
| `src/main/optperf.c` | 1 |
| `src/main/trig.c` | 5 |
| `src/main/soundset.c` | 18 |
| `src/main/streamer.c` | 8 |
| `src/main/fan.c` | 16 |
| `src/main/password.c` | 2 |
| `src/main/perfchec.c` | 2 |
| `src/share/findhit.c` | 2 |
| `src/main/tr_pick.c` | 14 |
| `src/main/optsave.c` | 5 |
| `src/main/control.c` | 6 |

## Source review and supported interpretations

Shared declarations live under `src/include`. The packed PC views of alien_data, arena_struct, hotspot_struct, paths and animation records in `traverse.h` are shared with savegame and traversal. The narrower actor, bullet, DAMP, level and sample views use the tr_* headers. Common fields and legacy serialization views share storage. The checks include 814-byte actors, 252-byte bullets, 0x466-byte arenas and 724-byte DAMP state. The PS1 names guide interpretation where the PC offsets agree. Unidentified ranges and some callback prototypes remain provisional.

Packed game records use pack(1) with packing restored afterwards. Native surface interfaces retain their platform layout. BLIT, BSP object, projected point, texture and sprite information, surface types and execution structures are shared. The existing fan and menu consumers were reconciled, as was the main_batch declaration in strikean. Extending the common typedef set initially disturbed optsave and soundset storage. Keeping tags in the common header and narrower typedefs in the actor view resolved it. A broad transform include shifted drawbsp BSS. A type-only projected point header preserved it. The PC header name ddraw_pc.h avoids shadowing the toolchain header.

Inferred paths are marked in source where an original path could not be established. The render08 split at 00472df0 is a supported inference. Separate BSS runs of 84 and 3,064 bytes and CONST runs of 377 and 3,290 bytes support device and initialization groups. The gaps receive no credit. The split does not establish historical file names. `lines.csv` checks 18 line-sensitive diagnostics and FREE sites against candidate line numbers and immediate operands in the original code.

### Cross-lane bindings

The addresses below come from relocation fields and original relative calls. Names and proposed purposes are interpretations unless backed by stronger evidence. `fields.csv` preserves trial spellings, `witnesses.csv` records implied bindings and `dependencies.csv` lists the resulting function dependencies.

- The call at 0041bbde goes to 00421990, the keyboard release loop. Dropped the traversal name init_collision. Stats now shares FlushMessageQueue at 0042587c, the input state at 0057eb30 and the menu and fade dependencies.
- The two target-animation labels converge at 00490e10 from 0041d467 and 0046bed7. Scope bitmap references 0041bcc8 and 0041d4c7 both select 00574ae4. The sniper state at 00573a64 is separate. Independent writes fix the next DAMP animation at 0057ff78 and priority at 0057ff70. The paired zero assignment agrees after correcting the source order.
- Texture cleanup calls converge at 00474650. The frame blit at 00404690 has consistent image, position and callback use across lanes. The renderer and stream clients share begin/end batch and main_batch at 00582a38. The shared sound block starts at 00574440 and its initialization clears 38 pointer slots together.
- The device field at 00472a59 and video fields 0046f8de, 0046f9a7 and 0046fa27 all identify render_target at 00492320. The secondary surface at 0046f920 is 0049231c. The clear colors address RGBQUAD entries 0 and 16 of palette_rgb at 00581828. See `video_fields.csv`. The new claims at 0046f8a0, 0046f93c and 0046f9bc remain pending. These incoming references alone cannot prove DirectDraw's initialized contribution.

### Per-unit evidence and limitations

| Unit | Review |
| --- | --- |
| `keys` | The history ring, key labels and two key tables account for the cursor and string pointers. Polling and the diagnostic buffer are externally witnessed. |
| `muse5` | Camera offsets and the flash and shake history are reused in traversal. The strings and float pool survive the two independently differing draw peers. Plane and arena drawing are hypotheses. |
| `stats` | Read and write counters agree across the score screens. Text labels, both row layouts and the enemy names feed indexed loops. The head drawing call supports a peer start only. |
| `gifwrite` | Dictionary, output accumulator and mask table agree with the compressed-output loop. The block initializer uses held predecessor evidence. |
| `flic` | The callback table now has its delta reader and the earlier decoder owns the return. The small literal contribution serves the file opener. |
| `savegame` | Packet lookup advances by eight bytes from the DEMO record. Demo playback resets timing before reading the rate. Serialization checks preserve the actor, bullet and arena sizes. |
| `options` | Menu resources, slide buffers, fade calls and open/close paths constrain the menu state and literals. The central menu handler still moves relocation fields. |
| `endlev` | The shake field at 00573aa8 agrees with the cinematic view. Free and run now pass. Init and player movement remain open. |
| `chunks` | The blit tables, allocation labels, cleanup diagnostics and pointer initializer remain consistent in the reduced TU. Smoke, wound and blit callback addresses are hypotheses only. |
| `tr_alops` | The motion, box, limit and push fields have independent PC offsets. Two cleanup loops share the debris head. The homing call addresses thome_turn2 but its body differs. |
| `d3d_overlay` | Surface lock and unlock surround the colour conversion. The shared colour table is an address hypothesis. |
| `gfx_rle` | The screen pointer has allocation and release consumers. All four run walkers and both display stubs are accounted for. |
| `sprite_draw` | The 600 by 360 buffer, material and initialized material pointer agree with the lock, upload and draw operations. The loader itself still differs. |
| `gfx_span` | Shaded line interpolation is a draft with no accepted claim. |
| `optd3d` | Option state, camera backup and texture allocation sites agree. Camera setup and the test renderer cannot anchor the initialized contributions. |
| `winvideo` | The screen origins and the two frame surfaces are distinct. Palette entries 0 and 16 agree with the shared RGBQUAD view. The conversion and presentation loops remain open. |
| `blit_scale` | The buffer version passes. The frame version has shifted fields. Scale, image size, pixel pointer and row callback positions agree across three callers. |
| `ddraw` | Only the two stubs close. The render target has a separate external witness. This still leaves the initialized buffer ambiguous for enumeration, shutdown and both lock operations. |
| `drawobj` | The vertex stack and sort buffer fit the capacity and element sizes. The callback prefix agrees with the full packed BSP record. The line effect is a pending callee. |
| `float_raster_wrap` | Triangle sorting and clipping are still a draft. |
| `gfxtback` | Surface pointers and setup are pending. The setup entry has an unresolved CODE prefix. The sky projection also differs. |
| `texture` | The flags at 00492300 include the dimension bits in byte two. Palette converters, texture slot lists and frame tables fit the consumers. The surface loader still differs. |
| `d3d_execute` | The state words, batch and buffer fields match the device users. Material selection is a pending peer. The fan retains stack residue. |
| `drawbsp` | The projected point and BSP fields support the shatter constants and BSS. The repeated initialized eight-byte range has no unique owner. Hit script and end-level placement are pending. |
| `d3d_device` | The descriptor and handle occupy 84 bytes. Creation and release consume the device fields. The renderer ownership split is inferred. |
| `d3d_init` | Eight enumerated records, batch and four trailing words account for 3064 bytes. Error strings and the enumeration callback are exact. No bytes in the intervening gaps are claimed. |
| `draw_effect` | The original depth clipping path leaves a stack displacement difference. |
| `draw_tri` | The line uses the shared projection and vertex types. Projection call address is witnessed. Triangle body remains open. |
| `tr_bull` | The camera and target records share the packed bullet and actor views. Path and area callees retain their actual field witnesses. The shared sound declaration leaves a scheduling difference in creation. |
| `tr_alien` | The 814-byte actor and 40-byte path keys feed the interpolation and animation loops. All twelve spline coefficients feed a cubic. Both initialized sample names and the float and string pool are constrained. |
| `fall_3d` | The literal leaf has independent code references and pointer checks from 00490cbc. No credit for the competing initialized owner. Helpers without independent starts are outside the claim map. |
| `traverse` | Song switches, arena links, timer fields, scope bitmap and the 38 sound slots have multiple consumers. The actor box, line and part fields share their PC offsets. The actual arena loader remains a draft. |
| `tr_damp` | Priority stores differ from animation number stores. The paired zero reset agrees with both. Gravity, ledge and looking peers remain hypotheses. Distinct slots in the shared sound block supply the sample arguments. |
| `stream` | The tunnel size and offsets are compile-time checked. The layer, camera, blit and render uses constrain the pool. The scene and batch calls agree with the renderer. |
| `xform3d` | All five viewport routines use the same validated literal pool. The isolated macro brings no extra acceptance. Projection pointer storage is still unproven. |

## Data, dependencies and held boundaries

- The gate ran whole-contribution checks under D15. The live audit independently checked disjoint ownership for 133 contributions, including 49 new ones, compared initialized hashes with the original image, and checked 3,812 retained sites including 2,104 new ones. `data_review.json` has the ranges and evidence by segment. `data_sites.csv` has every retained site and offset. BSS placement remains pending.
- `exclusions.csv` maps every excluded site to a DIFF owner outside the accepted set. The audit reread the actual fields and reconciled the exact excluded lists. There are 871 sites in 77 owners, comprising 647 extent, 130 ordinary-byte and 94 HIGHLOW failures. Even the 294 coincidentally agreeing sites remained excluded. No DIFF peer supplied placement credit.
- D16 has one self-edge. The keyboard cursor at 00491174 points to 00491154, offset 324 of the 372-byte initialized range starting at 00491010. The buffer has independent incoming evidence and no excluded sources. See `self.csv`.
- A simple range-only audit initially flagged two fields. Both match the specific D17 indexed stores, gifwrite at 0042013e to 00574b2f with offset -1 and stats at 00431dbb to 0057f39c with offset -4. The index and stride account for the displacement with independent origin evidence. Only these two exceptions were admitted in the scratch audit.
- D18 leaves the inventory intact. The 140-byte predecessor at 00432d40 ends at 00432dcc before the five dispatch cells of the 1,160-byte reader at 00432de0. The return at 004153d2 belongs to the accepted predecessor at 00415368 and is shared by the reader at 004153ec. No duplicate byte credit.
- `witnesses.csv` includes the intermediate hypotheses later upgraded. All 328 new witnesses were decoded again from an accepted caller. There are 221 pending data bindings, 44 pending external function bindings, 36 pending same-object function bindings and 27 that became matches. Every function target was checked against a canonical start. A call to an unaccepted peer supports its address only. The callee body must earn its own proof. See `dependencies.csv` for current callers and sources.

The seven new held acceptances are below. The full held list, including unresolved starts, is in `status.json`.

| VA | Public | Evidence |
| --- | --- | --- |
| 004200bc | `gif_init_block_` | 00420090 terminal + alignment |
| 004153ec | `flic_delta_` | shared return 004153d2 owned by 00415368 |
| 00401518 | `rle_draw_mirrored_` | 004014c8 terminal + alignment |
| 0046fb84 | `draw_video_rows_` | 0046fb60 terminal + alignment |
| 0047475c | `texture_surface_changes_memory_` | 0047470c terminal + alignment |
| 00473c58 | `display_d3d_error_` | 0047319c terminal + alignment |
| 0041d4a8 | `current_scope_bitmap_` | 0041d460 terminal + alignment |

## Rejections and negative experiments

The complete 150-row rejection list is in `rejected.csv` and `rejected.json`, with VA, reason, residue, TU and status. Of 134 unaccepted staged starts, 11 reach RELOC_NORMALIZED with trial placements and 123 remain DIFF. Four of those 11 lose normalization without the extra placements. The remaining 16 are candidate-only chunks starts.

- At 00430870 the two THMB arms performed the identical write. Keeping both solely to emit a comparison would steer the compiler. Restored a single write and withheld saveGame at 188 versus 192 bytes. restoreWorld also differs.
- Full chunks would replace the protected CONST at 0049323c, changing 176 bytes and 35 sites to 452 bytes and 44 sites. Retained a 16-body subset with 13 STRICT including three prior claims. Two trial matches in the full draft and 14 additional differing bodies stay in candidates/core22. No artificial constants or dummy storage were added to force placement.
- At 00461e88 create_bullet normalized with an independent sample global. That declaration conflicts with the shared traversal clear. The common block leaves a difference at +476. Flattening the views and trying a separate pointer did not restore it.
- DirectDraw has ambiguous initialized storage, drawbsp has a repeated eight-byte range, and xform3d lacks independent projection anchors. The fall_3d literal leaf at 00493870 covers 1,712 bytes with independent references and pointer checks from 00490cbc. The incompatible 00490cbc and 00490ce0 initialized bases remain unclaimed. The radar projection into CODE at 0040fec0 is invalid as data. Three helper publics with no independent mapped start were given no inventory credit. The prefixes of open_d3d and sniper_forceout have no D18 authorization.
- Reviewed and compiled the core07 isolation patch. Its partial products were live and plausible, but both versions yielded the same 12 STRICT. The projection body grew from 236 to 244 bytes, still short of the original 248. Kept the simpler existing implementation. The five added viewport functions and 320 bytes come from D15. See `isolation.py`, `isolated.json` and `xform3d.canonical.json`.

### Placement blockers and withheld trial matches

| VA | Public | Trial | Reason |
| --- | --- | --- | --- |
| 00405900 | `CHUNK_SetupDebris_` | STRICT | Full lane changes protected CONST. Kept in candidates/core22 only. |
| 00406434 | `spawn_effect_a_` | STRICT | Full lane changes protected CONST. Kept in candidates/core22 only. |
| 00475fe8 | `open_d3d_` | DIFF | unowned CODE prefix |
| 00473d20 | `_enumerate_draw_driver@16` | RELOC_NORMALIZED | _enumerate_draw_driver@16 has unproven object or import references |
| 00474314 | `shutdown_dd_` | RELOC_NORMALIZED | shutdown_dd_ has unproven object or import references |
| 004743ac | `lockFrame_` | RELOC_NORMALIZED | lockFrame_ has unproven object or import references |
| 00474450 | `unlockFrame_` | RELOC_NORMALIZED | unlockFrame_ has unproven object or import references |
| 0040b7f0 | `draw_trilist_` | RELOC_NORMALIZED | draw_trilist_ has unproven object or import references |
| 0040b9fc | `draw_bsp_node_` | RELOC_NORMALIZED | draw_bsp_node_ has unproven object or import references |
| 00410018 | `FALL3D_Init_` | RELOC_NORMALIZED | FALL3D_Init_ has unproven object or import references |
| 00412af8 | `FALL3D_HandleRadar_` | RELOC_NORMALIZED | FALL3D_HandleRadar_ has unproven object or import references |
| 00412f94 | `FALL3D_SetupRadarModel_` | RELOC_NORMALIZED | invalid data address 0040fec0 |
| 004645c8 | `sniper_forceout_` | DIFF | unowned CODE prefix |
| 0046db50 | `set_projection_` | RELOC_NORMALIZED | set_projection_ has unproven object or import references |
| 0046e2e0 | `xform_pt3D2D_` | RELOC_NORMALIZED | xform_pt3D2D_ has unproven object or import references |

## Permuter queue

Run the 10 STACK-SLOTS and six HOMES cases first. The other 19 are speculative scheduling candidates. They have equal lengths and identical decoded mnemonic counts after masking, which leaves open operand, register and control-flow differences. Each queue entry is a staged DIFF. `queue.csv` and `queue.json` are the shortlist. `permuter.csv` and `residue_triage.csv` preserve the broader 54-case screen, including rejected shapes and boundary work. `queue4.py` reproduces the filter. Review any successful permutation for authenticity before replaying it through the gate.

| VA | Public | Residue | TU |
| --- | --- | --- | --- |
| 0041e5a0 | `traverse_free_all_aliens_` | HOMES | `traverse.c` |
| 0043596c | `STREAM_HandleLightBlob_` | HOMES | `stream.c` |
| 00435a34 | `STREAM_HandleGunter_` | HOMES | `stream.c` |
| 0043d7bc | `destroy_alien_quiet_` | HOMES | `tr_alien.c` |
| 00471290 | `d3d_set_material_` | HOMES | `d3d_execute.c` |
| 00476afc | `render_d3d_test_` | HOMES | `optd3d.c` |
| 0040b558 | `ENDLEV_HandleDamp_` | STACK-SLOTS | `endlev.c` |
| 0040d6c0 | `draw_effect_` | STACK-SLOTS | `draw_effect.c` |
| 00410874 | `FALL3D_GenerateLUTs_` | STACK-SLOTS | `fall_3d.c` |
| 0043a89c | `animate_alien_` | STACK-SLOTS | `tr_alien.c` |
| 0045e448 | `thome_weak_` | STACK-SLOTS | `tr_alops.c` |
| 0045ef80 | `hit_vec_bbox_2_` | STACK-SLOTS | `tr_alops.c` |
| 0045f588 | `hit_vec_bbox_2_noz_` | STACK-SLOTS | `tr_alops.c` |
| 004603d4 | `probe_wall_` | STACK-SLOTS | `tr_alops.c` |
| 00463174 | `BulletTurn_` | STACK-SLOTS | `tr_bull.c` |
| 00471ea4 | `d3d_submit_fan_` | STACK-SLOTS | `d3d_execute.c` |
| 00404690 | `blit_scaled_to_frame_` | scheduling candidate | `blit_scale.c` |
| 0040564c | `CHUNK_CreateTriangle_` | scheduling candidate | `chunks.c` |
| 00407e2c | `CHUNK_CheckMoveAndChangeArenas_` | scheduling candidate | `chunks.c` |
| 0040a9e0 | `ENDLEV_Init_` | scheduling candidate | `endlev.c` |
| 0040af9c | `splitPoly_` | scheduling candidate | `endlev.c` |
| 0040e5f4 | `DRAW_SortAndDrawPolyList_` | scheduling candidate | `drawobj.c` |
| 0040e770 | `model_draw_triangle_` | scheduling candidate | `draw_tri.c` |
| 0041e128 | `draw_view_` | scheduling candidate | `traverse.c` |
| 0041ef90 | `HandleAirstrikeTargetGFX_` | scheduling candidate | `traverse.c` |
| 0042fb18 | `restoreWorld_` | scheduling candidate | `savegame.c` |
| 0043daf4 | `trun_pickup_` | scheduling candidate | `tr_alien.c` |
| 0043eb48 | `Alien2AlienBBoxHit_` | scheduling candidate | `tr_alien.c` |
| 0045e2bc | `thome_turn2_` | scheduling candidate | `tr_alops.c` |
| 004602c8 | `troll_alien_` | scheduling candidate | `tr_alops.c` |
| 004605d0 | `can_see_kurt_` | scheduling candidate | `tr_alops.c` |
| 00460730 | `kurt_faces_object_` | scheduling candidate | `tr_alops.c` |
| 004612e0 | `camera_track_object_` | scheduling candidate | `tr_alops.c` |
| 00463a94 | `damage_area_` | scheduling candidate | `tr_bull.c` |
| 00473ebc | `init_direct_draw_` | scheduling candidate | `ddraw.c` |

## Mac names and prior DB labels

All 220 high-confidence Mac names available for the 378 new functions are used in source. The other functions retain supported PC or descriptive names. For the 49 conflicting reserved DB identities below, `mac_names.h` maps source identifiers to their existing public spellings. The DB retains the PC names because a catalog rename is outside the authorized publication operations. No code bytes or ABI changes are in the aliases. `renames.csv` records the worker, prior DB, Mac, C source and actual accepted name for every addition. `aliases.csv` isolates the conflicts.

| VA | Mac | Previous_DB |
| --- | --- | --- |
| 004149b0 | `FLIC_OpenMem` | `open_memory_movie` |
| 00414e70 | `FLIC_FreeTempMemory` | `reset_movie` |
| 00414ee8 | `FLIC_NextFrame` | `advance_movie` |
| 0042ed40 | `SAVE_WriteClose` | `finishSave` |
| 004303b4 | `SAVE_ReadPacket` | `readPacket` |
| 004305c0 | `SAVE_GetPacket` | `findPacket` |
| 00426050 | `options_start_sound` | `start_song` |
| 0042618c | `options_init` | `init_options` |
| 0042793c | `free_gif_pict` | `free_slide` |
| 0040b328 | `ENDPOLY_GetAvgPnt` | `centrePoly` |
| 004067b8 | `CHUNK_CreateWound` | `effect_attach` |
| 0045da40 | `dir_to_obj` | `angle_to` |
| 0045edf4 | `ALIEN_FindPart` | `find_model_part` |
| 0045ee40 | `ALIEN_FindPartN` | `model_find_part` |
| 0045ee88 | `scale_bbox` | `bbox_scale` |
| 0045ef08 | `hit_bbox_albox` | `parts_overlap` |
| 0045fba8 | `hit_bbox_bbox` | `bbox_overlap` |
| 0046046c | `alien_floor_blu` | `probe_floor` |
| 00460518 | `damp_visible_loc` | `point_sees_player` |
| 004608b0 | `alien_object_center` | `part_world_pos` |
| 004611e4 | `bounce_alien` | `avoid_objects` |
| 00401464 | `draw_damp_anim` | `damp_sprite_draw` |
| 004014c8 | `draw_anim` | `rle_draw_hotspot` |
| 0040c694 | `bsp_set_vis` | `tri_group_set_state` |
| 0040c828 | `bsp_shatter` | `shatter_group` |
| 0040d46c | `bsp_reset_visibility` | `setup_arena_bsp` |
| 004634ac | `BulletMoveGrenadePath` | `bomb_follow_path` |
| 004635b0 | `mortar_path` | `bomb_set_path` |
| 0043c794 | `tpath_play` | `path_apply` |
| 0043cb2c | `make_explosion` | `explosion_spawn` |
| 0043d93c | `cmdtab_get_obtab` | `cmi_model_directory` |
| 0043da80 | `cmdtab_get_arena_control` | `cmi_find_arena_script` |
| 0043f284 | `MakeBBox` | `vertices_bbox` |
| 00417450 | `DISTANCE` | `distance3d` |
| 00417480 | `DISTANCESQ` | `distance_sq` |
| 004174ac | `DISTANCE2` | `dist2d` |
| 004193d8 | `calc_arena_bbox` | `prepare_arena` |
| 0041970c | `force_material_load` | `arena_switch` |
| 0041983c | `continue_material_load` | `arena_load_step` |
| 00419f78 | `clear_arenashow` | `arena_clear` |
| 0041a0d0 | `wait_for_load` | `finish_arena_load` |
| 0041a2d0 | `load_arenaname` | `arena_set_neighbour` |
| 0041bc98 | `traversal_resume` | `resume_game` |
| 0041e784 | `DrawAxisBox` | `draw_box` |
| 00467f7c | `DAMP_ShakeScreen` | `max_573aa8` |
| 00468800 | `DAMP_LoseInertia2` | `vel_friction` |
| 00468954 | `DAMP_AddToInertiaFD` | `vel_accel` |
| 00468be0 | `update_slide_speed` | `slide_accel` |
| 004694bc | `DAMP_HandleJumping` | `damp_vertical` |

## Next work

Start with the 16 direct permuter cases. Independently establish the ambiguous initialized owners and the two unresolved CODE prefixes before retrying their callers. A supervisor review of the protected chunks CONST and a coordinated symbol migration would address the two withheld trial matches and the remaining DB naming discrepancy. The D3D split, inferred paths and partially reconstructed layouts remain open to stronger object or source evidence.
