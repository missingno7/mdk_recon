# Blocker census after integration 10

**47 functions account for 56,673 bytes of register-allocation leads**, just over half the screened bytes. The most useful shared test is much smaller. Six cross-product owners have the same recognizable instruction sequence. By contrast, the largest single unresolved routine in ?other? needs its own control-flow experiment.

| Primary lead | Screened functions | Screened bytes | All functions | All bytes |
|---|---:|---:|---:|---:|
| register allocation | 47 | 56,673 | 74 | 72,358 |
| other | 28 | 22,155 | 41 | 28,589 |
| shared helper or macro | 21 | 18,156 | 21 | 18,156 |
| stack-slot home order | 10 | 15,312 | 26 | 25,300 |
| compiler flags or profile | 1 | 282 | 10 | 9,685 |
| not yet attempted | 1 | 5 | 1 | 5 |
| struct or type layout | 0 | 0 | 0 | 0 |
| label alignment | 0 | 0 | 0 | 0 |
| data placement or binding | 0 | 0 | 19 | 6,688 |
| **Total** | **108** | **112,583** | **192** | **160,781** |

## How to read blockers.csv

* Start with eligible entries in config/functions.json, subtract the 1,052 accepted VAs in recovery.json and use research/tumap/tus.csv for TU ranges. Every TU subtotal agrees with build/tu_coverage.csv. Names are working labels. No changes to the inventory, gate, sources or acceptance status.
* Filter scope to `large` (107 rows with at least 64 known positional byte differences) and `unattempted` (one inferred exception). Sum **size**, the full oracle extent. The 5-byte matherr_bridge at 0048420e is a special jump with no lane body found. Treating it as unattempted is provisional. No confirmed untouched C stubs surfaced. Processor and timer bodies implement logic around placeholder operations, so they count as attempts.
* The other 84 rows comprise 65 smaller residues and 19 binding leads. Zero known code differences leaves open relocation targets, ownership and ABI proof. These lane diagnostics do not imply 19 canonical RELOC_NORMALIZED results. Only STRICT counts. See docs/integration/integ10.md for accepted state.
* Each evidence pointer identifies the diagnosis. The measurement column identifies the particular archived comparison, which can predate a later experiment. For segment JSON locate the named public, slice row.size bytes at its offset and compare to pe.load().read_va(va,size) from the primary oracle. Count unequal overlapping positions outside row.fields shifted by diff_base minus va, then add absolute length difference. For saved objects use gate.GateComparison reports with the lane placements and the same count on got/want. This is diagnostic only. Field masking can hide incorrect targets and one insertion can move hundreds of bytes. No credit for masked equality.
* Used saved lane source hashes to select segment receipts where available, including build/core25d/final.c. Exceptions include mixC drawobj and d3d_execute trial 3, mixB picture_frame r10 and palette r19, and object replays. The reset_colour_nodes count comes directly from core02 line 48. For mve_decode count the listed differing addresses in candidates/asm02/ml_results.csv, 32 bytes across eight functions (docs/questions.md Q12). No new builds or matching trials. These are reproducible snapshots of attempts, not a simultaneous TU build or minima over every discarded variant. For example mixD trial 12 reduced sound to 20 offsets versus 69 on the traced control. Choosing it instead would remove 812 screened bytes.
* One family per VA, based on the most specific reported obstacle. A changed spill choice goes under registers, exchanged homes under stack, and a repeated missing instruction idiom under helper. These are leads, not proof of the original source or promises of the full size. For example draw_damp alone holds 6,032 stack bytes with a correct frame, wrong first home and later scheduling changes. DAMP_ControlSnowBoard also has an unresolved advance. The order of helper and stack would change if STREAM_AddLayer and camera_check_walls proved to be ordinary allocation problems.
* ?Other? includes branch shape, x87 ordering, scheduling, instruction selection and unsupported hardware operations. No residual report isolates label fill or a demonstrated struct offset as primary. research/align/REPORT.md and docs/questions.md Q6 and Q11 argue for fixing path, profile and TU context during tests. A speculative overlay or frame gap alone does not establish packing. The gradient profile lead is suffix sensitivity, with no established historical flag. research/stackslots/REPORT.md predicts existing allocator decisions. A correct prediction alone cannot identify the original order.

## Three bounded experiments

Cost estimates are single-worker time including review. Keep the same source path, peer set and compiler options throughout. Check the named recovery.json STRICT controls and all accepted TU peers after each build. Reject a peer regression. Local improvements remain UNRESOLVED pending full strict verification.

### 1. Registers ? isolate the SPANS comparison lifetime

Target arena_name (0041c550, 3,444 bytes). core27d line 29 aligned 186 conditional jumps but repeatedly found a live EDI operand where the oracle reads memory. Hypothesis: a span field is captured before a direction split and kept through adjacent comparisons. In one direction only, compare the current form with a block-local read at first use and a direct member expression, preserving evaluation and alias semantics. Inspect La5 through L134 before extending to the other seven paths. Falsify if neither removes the first EDI XOR and redundant move while preserving the jump sequence, or if the same change fails in a second direction. Control fix_connect (0041c22c). Budget 4?6 builds, 30?45 minutes.

### 2. Other ? recover the second clipping index

Target STREAM_DrawClippedTri (0043731c, 5,972 bytes). core29d line 25 found that cl8 fixes constant mask tests while cl3 alone recovers the byte toggle. Hypothesis: a saved opposite-side index lives across projection, separate from the current side. Hold cl8 masks fixed and vary only the lifetime of that second index across the closing edge, comparing a loop-carried copy with one computed at edge entry. Require the +111 setup and +b4e toggle together, no extra mask retests, and a frame moving from 2e8h toward 2d0h. Stop if neither form preserves both signatures or the frame moves farther away. Controls STREAM_RenderFrame (0043592c) and STREAM_GetAlien (004347b0). Budget 4 builds, 30?45 minutes.

### 3. Shared helper ? test a single cross-product interface

Targets los2mat, STREAM_AddLayer, STREAM_GetLookMatInStream, STREAM_CreateCamera, airstrike_camera and set_test_camera (4,638 bytes across 12 sites). research/helpers/REPORT.md reports zero STRICT kernel owners out of 16 tested. core29d lines 11 and 20 already tried product temporaries. Hypothesis: the missing three address registers come from passing complete vector objects to an inlined helper whose output may alias an input. Keep the six-product schedule fixed. Compare one ordinary C helper using pointers to whole vectors against the same expressions expanded at the call site, first in los2mat and GetLookMatInStream. Verify actual inlining and inspect the three LEAs near 00412404 and the EBX save at +3 in Look. Reject this C spelling if either pilot lacks its signature, emits a call or inflates the known frame. Only then replay across the four other owners. Controls FALL3D_GetAlien (00410a84) and STREAM_GetAlien (004347b0). Budget 6?10 builds, 45?75 minutes. Even success leaves unrelated projection and spill differences.

## Near misses worth checking before another large pass

No later fix was located in the reviewed reports for these last recorded residues. Several had substantial earlier trials. Small byte counts measure distance only.

| VA | Function | Differences | First check |
|---|---|---:|---|
| 00407f38 | reset_colour_nodes | 3 | Strongest older lead. All three targets resolved. EBX/ESI for current and next link are reversed. Avoid the already tested terminal index rewrite (core02 line 48). |
| 00460a6c | pick_waypoint8 | 2 | EBX/ESI in the loop after splitting failure returns. Header permutations failed (core23d line 13). |
| 0041e128 | draw_view | 5 | Second bg_time access alone uses ECX vs ESI (core27d line 12). |
| 0040d6c0 | draw_effect | 3 | Six calls resolved. Inspect fraction lifetime across swaps for the -1ch/-10h slot (mixC line 29). |
| 0043596c, 00435a34, 00435b18 | STREAM_HandleLightBlob, HandleGunter, HandlePower150 | 2 each | Shared reset store after transformPoint. core29d line 38 suggests shortening origin lifetime. Recheck Power150 CONST sites per core29c line 20. |
| 0043d7bc | destroy_alien_quiet | 4 | ESI/EDI around memset. Reversing restores already traded one mismatch for another (core25d line 7). |

Lower priority despite proximity: 0041ef90 has three FMUL encoding differences after operand swaps failed. Parser CL/BH survived mixA trials 03?14. The movie timer's single opcode depends on overlapping suffixes (docs/integration/movie02.md lines 55?58). Exclude the WinMain patch site and the rejected duplicate saveGame arms (docs/integration/integ8.md line 59) from cheap-win forecasts.
