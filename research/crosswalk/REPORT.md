# MAIN.SYM to MDKD3D crosswalk

## Result and limits

The strongest starting points are the script interpreter at `00440bc8`, the arena-name pair at `0041a1ac` and `0041a244`, and the alien defaults at `0043bc20`. The proposals below are hypotheses about PC source identity. MAIN.SYM verifies the PS spellings and declarations. The retail image does not certify the PC spellings, linkage, or C types. All reconstruction verdicts remain UNRESOLVED. No function or byte receives STRICT, RELOC_NORMALIZED or EQUIVALENT credit.

| Output | High | Medium | Low | Total |
|---|---:|---:|---:|---:|
| names.csv | 124 | 170 | 45 | 339 |
| globals.csv | 35 | 45 | 5 | 85 |

The installed inventory changed during research. The final run used SHA-256 `6bf041b7fd3e8449a1c3968237e76f7c0198fb510febcbc9aae8814601990cd7`. Of 1,877 entries, the search used 1,170 classified as function, leaving 501 runtime-library, 109 import thunks and 97 assembly candidates outside it. All 339 rows use eligible starts and exact exclusive ends. They cover 29.0% of those 1,170 entries and 282,759 of their 494,814 extent bytes (57.1%). The large interpreter alone spans `00440bc8..0045a184`, including owned data. These figures measure naming coverage only. The PS side spans 32 source stems. There is no comparable exhaustive PC data inventory.

`symbols_proposed.json` contains exactly the 159 high rows, all with status `proposed`. I used likely Watcom register-C external spellings `name_` and `_name` for functions and data, and `src/dir/file.c::` for 16 presumed locals using PS storage and the candidate PC TU. Treat decoration and static scope as additional assumptions until object inspection. Unknown-scope PS statics are capped at medium. No symbol was installed. `label_overlap.csv` compares the supervisor's working labels by VA only (129 functions and 48 data locations, zero identical proposal keys). These labels are secondary, as are Godot's annotations. For example, the label at `0041c550` says arena_name, while the call pattern and position favor check_connect. Health at `00574324` is compatible with the first member of player.

## Reproduction

Run from the repository root with Python 3 and Capstone. Only the scripts in this directory write research outputs here.

```powershell
python -B tools/pe.py check mdkd3d
python -B research/crosswalk/extract.py
python -B research/crosswalk/publish.py
python -B research/crosswalk/layouts.py
python -B research/crosswalk/audit.py
python -B tools/show.py 0043bc20
python -B tools/show.py 00405250
python -B tools/show.py 00419c54
```

The PE lock passed. Extraction checks the PE against the inventory, the Japanese EXE hash and both WAD member hashes. The audit prints source hashes, checks graph sites, coverage, uniqueness, field bounds, proposal membership and controls, ending in OK. It is an output consistency check. It cannot certify proposed identities. Rerun after inventory changes and revisit the explicit inspection queue in `pairs.py` if starts change. No original executable was run.

## PS code and data coordinates

`anchors.csv` is indexed by (overlay, ascending SYM address), starting at zero. Keep overlay, SYM VA, disc VA and disc end distinct. For resident bytes subtract 0x8000f800 from the disc VA, including the 0x800-byte header. For overlays 7 and 8 subtract 0x800e5938 from the disc VA in overlay.bin or movies.bin. Both use SYM +8. The PS report and `tools/psxsym.py` supply the independent decode and probe definitions.

For resident code I searched word-aligned shifts, following runs of end-minus-eight returns, then checked transition functions against frame allocation, saves, neighboring boundaries and incoming targets. The start uses the previous displacement at a change. The following table gives the first **end** at each shift, in decimal bytes. It is a fitted address map, so counting returns again is a consistency check.

| Index | 0 | 7 | 39 | 88 | 125 | 216 | 532 | 534 | 537 | 698 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Shift | 0 | 16 | 92 | 152 | 116 | 180 | 156 | 132 | 88 | 124 |

986/987 return probes, 712/721 short frame probes and 678/680 save probes pass. 786 starts have at least one decoded direct call or external jump target site. Seven short frame failures recover at byte offsets 20 through 56, including trav_damp_collide at +48. Main1 has a 64-byte frame vs 56 and ends in a jump rather than the expected return. I left it out. handle_door_alien has a 56-byte frame vs 40, a supported incoming target and changed length. Its PC row is medium. Displacements inside changed functions remain unknown. Code gaps stay outside these inferred extents.

`ps1_features.json` contains per-index MIPS direct calls, possible tail jumps, constants, offsets, address references and printable strings. The image plus the anchor bounds supplies each body without redistributing the code. A Capstone MIPS32 little-endian pass combines nearby LUI and signed low halves or ORI, and uses the startup GP setup at `80090018` (0x800b7bb4). This matters for get_arena, whose count and base use GP+4e24 and GP+4e20. 184 functions yielded printable references. Short-lived register tracking is approximate across jumps and delay slots. Indexed references, pooled suffixes, assembly and indirect calls can be missed. Raw features may include false strings and intermediate constants.

For typed data I tested displacements independently of the code. Over mapped function references, among displacements -256 through +256 by four, 73/258 distinct SYM starts in [800b7b00,800ba600) hit at +132 (runner-up 57 at +136). In [800bc8dc,800e5900) 268/530 hit at +8 (runner-up 189 at -8). These are region hypotheses. Dense small globals give false hits and no blanket shift was applied to the intervening range. The free lists, startup GP and arrays provide stronger checks.

## Pair selection and failures

`pc_features.json` uses installed function spans, skipping canonical embedded data and padding. Addresses come from HIGHLOW references and x86 direct control flow. PC strings start at the actual pointer, since scanning printable runs once missed some path suffixes. The curated queue in `pairs.py` aligns blocks by content, paired callers, callback stores, order, shapes, parameters, constants and layout. Indices are inspection aids. `build.py` tests individual pairs and removes unsupported leaves. 339 of 384 inspected placements survived.

* **Strings.** 54 retained rows have an exact shared printable literal. Distinctive errors include the two arena lookups, three connection errors in fix_connect, and the overflow and underflow pair in gosub_error. The interpreter shares ten literals and 90 distinct mapped neighbors. Common resource names alone fail. BOLT and BIGBOLT in PS destroy_alien_quiet would lead to the PC allocator or a cinematic. DEM_PLY1/2 occur in PS Main_Loop but in the PC traversal loop. The traversal_action proposal uses 15 shared neighbors and stays medium because responsibilities moved.
* **Graph.** `graph.csv` lists both sites for 828 shared directed relationships (call or external jump) and 30 code-address relationships. Address-taking is separate from execution. `names.csv` abbreviates long lists. Ordered windows within callers support 170 rows. These windows project onto mapped calls, collapse consecutive repeats and also try omitting common or inlined helpers. They need not be adjacent in the binary. The audit checks connectivity after leaving out one vertex at a time, allowing independently anchored and ordered-window rows. Rotating the PC placements one position in queue order retained only 43 direct edges. Selection used the graph, so this control cannot estimate precision. Argument checks include get_var_ptr versus get_flag_ptr (EAX/EDX/EBX versus EAX/EDX), the two-angle timer helper and the fourth parameter to STREAMER_InitRaw. No general ABI equivalence is assumed. `ps1_signatures.json` retains original return and parameter evidence.
* **Constants.** STREAM_Draw at `00436b00` and overlay 7 `800f4e94` share six signed immediates from -1349 to -1029 spaced by 64. The first five are each unique in both extracted sets. draw_updatetimer at `00420cb0` wraps two angles using 6.28318530717958, exactly the PS double divided by 65536. A single rare immediate can mislead. 0x10d also pairs PS Damp_Psx_Draw with PC chunk cleanup, where it is line 269. I rejected that coincidence.
* **Confidence.** High candidates have a distinctive independent anchor, multiple corroborating checks, or a dense consistent shared neighborhood (normally five or more distinct neighbors). Medium covers converging but less specific signals, including uncertain scopes or platform replacements. Low covers weaker positions between anchors, ambiguous wrappers and empty stubs. The tiers are review priorities, without calibrated probabilities. GPU/GTE code, PS drive and memory card routines, PC D3D/DirectX and platform startup have no assumed counterpart. For PS render stubs such as CHUNK_DrawBlit the low claim concerns only the callback role. Five creators install its address. No rendering implementation transfers.

## Source and line evidence

`pc_lines.csv` gives 70 literal sites in 46 functions for 25 embedded paths. I checked the path, call target and immediate presence for 53 retail rows from the demo survey and inspected 17 extra scheduled arguments and other helpers. Register reuse across intervening calls makes these possible lines. `tu_order.csv` includes the 36 directly attributed functions without accepted name hypotheses. Of 339 named entries, 10 carry a direct path and 94 inherit a same-stem path by supported group order. The totals are chunks 26, traverse 25, fall_3d 23, tr_alcmd 23, allocenm 5, setupob 2. Another 235 have no supported full path. There are 213 bare stem suggestions among them, including 44 with a DOS demo basename hint. The demo correspondence supplies 33 candidate links for named rows. Unassigned rows are grouped by PS file. No inferred run is a complete TU boundary.

`line_probes.csv` maps calls in unchanged-length PS extents back to the last same-file line event at or before the call. Lines vary even for paired operations.

| Function | PC possible lines | PS operation lines | Interpretation |
|---|---|---|---|
| ALIEN_BlowPartOff | 6033, 6094 | 6724, 6786 | Allocation and release shift by -691 and -692, plus BLOWOFF. Raw numbers instead land in two homing routines. |
| make_blit_enemy_clone | 92, 105, 118 | 84, 93, 111 | Same allocation order, variable deltas. |
| free_enemy_clone | 207, 209, 211 | 302, 304, 309 | Three frees, first two both -95. |
| CHUNK_ReleaseChunk | 359 | 296 | +63. Bit tests and list edits determine identity. |
| setup_one_ob | 48 | 65 | XG1_HEAD and XG1_BODY corroborate the TU. |
| FALL3D_SetupRadarModel | 2169 | 3207 | RADAR and Object plus init caller, shift -1038. |

The helper at `00404c94` carries chunks.c line 156 but the linked pool initializer is `00404b70`. Assigning by containment alone fails. At `00404374` the callers favor make_enemy_clone, while PC lines 176,182,190 fall inside PS make_enemy_clone_orig. PS has a wrapper and an implementation. The exact suffix is unresolved and excluded from proposals. No uniform shift survived across a whole TU.

## Globals and field use

`global_refs.csv` gives 676 paired users with reference sites. For pool and table bases I checked strides, stores, bounds or consuming code. Other globals use a reviewed subset of the reference profiles in `data.py`. The score is 80% Dice similarity of mapped user sets and 20% multiset Dice of reference counts. Alternatives must share at least two mapped users. Statistical rows require score at least 0.77 and margin at least 0.09, with tighter rules for sparse pairs. Statistical high requires at least six shared users, 0.92 score and 0.16 margin. Tied slider coordinates and pickup number arrays were withheld. Candidate scores rely on the function map and are correlated evidence.

`structs.json` embeds all PS members for 13 selected structures. `field_sites.csv` provides paired instruction locations. Of 191 offset comparisons, 38 have reviewed semantic checks, 41 follow a PC argument register or its copy in the entry block, and 112 are **speculative co-occurrences**. The latter only show both displacements in the paired functions. Base registers may refer to other objects. A named field and a matching offset alone never establish its PC type. The label column uses Godot only for a secondary offset comparison.

| PS type | PS bytes | PC bytes | Independent PC observation |
|---|---:|---:|---|
| alien_data | 928 | 814 | 0041b5ef links 400 records from 00523504. 0045fe11 clears 0x32e. |
| arena_struct | 1248 | 1126 | 00419c86 steps 0x466 and 0041b4b5 multiplies the count. |
| chunk | 604 | 426 | 00404b70 builds 96 links, PS builds 40. |
| bullet_data | 240 | 252 | 00461f3e steps 0xfc. Three records clear together. |
| streamer | 1588 | 1588 | 0043902a steps 0x634, 64 records versus 32. |
| a_fan_struct | 64 | 72 | 0041b63d links 32 records. |
| badguy | 140 | 136 | 00404188 allocates 0x88, table clears 80 records. |
| cameracam | 200 | 212 | 00424194 clears camera and sets width near 2.4 at +0x30. |
| anon_PLAYER | 240 | 239 | Next clear is 0xef, then health 100. PC load_time is unaligned at +199. |

The Godot object and arena sizes agree. Alien position begins at +0x10 on both. PS velocity +0x34 maps to +0x28 and current arena +0x6c to +0x60. Pending arena +0x2c0 maps to +0x2bc. At `0043ca00` the linked-list transfer also checks arena head +0x68. The embedded arena control record starts at +0x118. The fan list moves from +0x4d0 to +0x45e, exactly the alien size difference. PC chunk flags move to +0x186 and the pending arena to +0x1a6. Bullet movement dispatch moves from +0xc8 to +0xd4. The number of bytes each field occupies must be checked separately.

The PS data model includes four-byte pointers and explicit float types (anon_floatPoint3D, anon_floatPlane3D and anon_floatTexUV). In gameplay `flixed` contains a four-byte int. PS `80033c1c..80033c44` and PC `0043bc34..0043bc5a` store the same ordered defaults 50, 10, 15, 30, 64 and 32 as 16.16 and IEEE binary32 respectively. This is strong conversion evidence for those fields only.

## Next review

Start with get_arena and strmatch, the chunk sentinel, and get_var_ptr/get_flag_ptr. Check PC linkage with the original toolchain before using any proposed spelling in a binding. Review the 112 offset-only observations with object-specific register tracing, especially alien variant storage and the overlapping PC chunk payloads. The next useful evidence for absent paths would be another PC build with more diagnostic calls. No change to canonical inputs or public state is required to inspect these results.
