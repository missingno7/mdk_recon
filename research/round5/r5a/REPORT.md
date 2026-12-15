# Round 5, lane r5a

One new STRICT function in the dry run. `HandleAirstrikeTargetGFX_` at `0041ef90` covers 820 bytes. Its closure is **pending-binding**. Two inferred float addresses remain hypotheses. No publication or changes to the accepted tree were made by this lane.

## Integrator replay

Apply only `patches/traverse.diff` to the checkout matching the final manifest. The commands below run from the project root and stop at dry verification.

```powershell
git apply --check candidates/r5a/patches/traverse.diff
git apply candidates/r5a/patches/traverse.diff
python -B tools/promote.py --batch candidates/r5a/publish_manifest.json --scratch build/r5a --json
```

The manifest comes from `tools/pubmk.py` with `src/main/traverse.c=HandleAirstrikeTargetGFX_@0041ef90`. It keeps all 47 prior claims, adds one, preserves 59 reviewed placements and uses `imply`. The real checkout supplied the historical claim set. A copy of its generated manifest was the historical input to pubmk in the mirror. I checked the resulting JSON for equality to the root version with only the source hash for main/traverse.c changed. The patched source SHA-256 is `05b220f14b845844b2401ae71e9f5e3bc2e229c2c7fef33593544c70ecdff1f6`. If another integration changes the base, regenerate the manifest with pubmk after applying the patch and repeat the dry run.

| Dry run | Before | Proposed | Record |
| --- | ---: | ---: | --- |
| Initial checkout | 1,129 / 397,385 B | 1,130 / 398,205 B | `receipts/initial/` |
| Refreshed checkout | 1,131 / 398,083 B | 1,132 / 398,903 B | `receipts/promote.json`, `receipts/real-proposal.json` |

The movie C file, its header, symbols and ledger changed in the shared checkout during verification. I refreshed all sources and tools and reran both checks. The final base ledger begins `ff5da5416465af10`. The old manifest under `receipts/initial/` is historical only.

### How the checks differ from integration

* Batch used a complete mirror at `build/r5a/m`. It contained all 196 source files including all 75 headers, all 59 tool files excluding Python caches, all seven config files, recovery.json, research/idata1 and research/tumap/functions.csv. Assets and extracted data were accessed through read-only use of directory junctions. Same relative source and include layout, same compiler installation and flags. Absolute checkout and include prefixes differed. Only the publication patch was applied. All input hashes were compared again with the real checkout.
* The successful batch ran `python -B tools/promote.py --batch publish_manifest.json --scratch D:\Prog\mdk_recon\build\r5a\p --json` from the mirror. The first run with literal `--scratch build/r5a` inside the mirror failed on unchanged tr_alcmd.c. Separate rebuilds produced 103864 bytes there and 103868 in the real checkout. A short scratch root outside the mirror's nested build directory passed. This is consistent with Q11 in docs/questions.md. The cause is unproven. See `receipts/initial-batch-error.txt`. A further attempt exposed the missing tumap CSV, which I copied unchanged before replaying. See `receipts/missing-input.txt`.
* The independent real-root check ran `python -B tools/promote.py build/r5a/m/src/main/traverse.c --tu src/main/traverse.c --placements build/r5a/at.json --reviewed-placements build/r5a/reviewed.json --imply --scratch build/r5a --json`. The two JSON mappings were the manifest's at and reviewed objects. This used the actual tools, ledger, source tree, global include path and short scratch path. Only the candidate and its first local include directory came from the mirror. It used the single-TU proposal entry point with full-ledger verification. The real tree was never patched.
* The two **entire proposed TU entries** are equal including the preprocessed hash `b23776c7fc885ac4aaf5b7518bb7d633e1b2284c7973d1ca169786c9f3694f55`, function claims, peers and data. All 47 old function records are unchanged. Both results have published=false. See `evidence/replay.json`. Final confirmation in place is the integrator's batch run.

## Why the 820 bytes match

The Mac traceback and signature at research/evidence1/matrix.csv row 0041ef90 support the public identity and void signature. D33 PC evidence governs the instruction and field choices. The seed retains round 4's paired reset order and uses the existing stereo_eye, airstrike_available, strikeTarget and main_batch identities with the batch calls. These shared declarations also required consistent names at other unresolved callers. No assertion line moved.

The seed had a zero register-blind operand diff but three `DC C8` self-multiplies where the PC has `D8 C8` at 0041f071, 0041f096 and 0041f28f. Capturing just the Y expressions cut the distance to one byte. Three block-scoped float captures alone moved the first FISTP home from -34 to -38 and left 40 bytes off in b13 trial 13. I grouped the actual span coordinate next with left and right at function scope to recover the stack order while keeping each square local. Each capture feeds both operands. The second Y capture occurs after the circle call, allowing an intervening change. The rot13 trials 6, 7, 8, 10 and 20 all reached RELOC_NORMALIZED. Trial 6 groups the related coordinates together. This is a D25a source choice. The original declaration order and spelling are unknown.

The two line calls use d3d_submit_line from the catalog. Its prototype matches src/include/draw_tri.h line 18. The rel32 fields 0041f155 and 0041f184 resolve to 00472420, as do calls at 0040f9b2 and 0040dad8. See `evidence/pc-checks.json`. Changing the old alias removed two outstanding fields.

The plain full-TU try result in `receipts/publish/traverse.json` is **RELOC_NORMALIZED** with 16 unbound fields. The independent promotion gate resolves those to two implied targets, returns **STRICT** and records **pending-binding**. This counts once under the current gate. There is no claim of closed storage ownership.

| Proposed identity | PC address | First field | Separate store in traversal_action_ |
| --- | --- | --- | --- |
| scope_scale_x | 00573c58 | 0041efe9 | 0041d5b4 |
| scope_scale_y | 00573c5c | 0041f011 | 0041d5ae |

The adjacent stores use EBX after a load of 3f800000 and an intervening call. They support a paired reset. The caller remains unresolved. A separately proven producer or an original storage record would strengthen ownership. The names describe the C roles and have no original-spelling claim.

## Lane results

`results.csv` covers all 31 targets in list order. All 11 complete TUs were rebuilt with 136 prior STRICT functions protected. All 31 best round 4 distances reproduced. Ten targets improved from those seeds and 21 improved relative to the checkout. Thirty remain UNRESOLVED. There are no EQUIVALENT claims.

| VA | Function | Checkout | Round 4 | Best full TU |
| --- | --- | ---: | ---: | ---: |
| 0047070c | write_palette | 177 | 161 | 157 |
| 004183f0 | BirdsEyeView | 216 | 197 | 135 |
| 00439d70 | airstrike_camera | 417 | 411 | 396 |
| 0041ef90 | HandleAirstrikeTargetGFX | 3 | 3 | 0 |
| 0042aa30 | optperf_draw | 530 | 525 | 523 |
| 0045e810 | tinertia_alien | 868 | 868 | 857 |
| 00417ee8 | camera_check_walls | 969 | 953 | 947 |
| 0041b0c0 | traversal_load | 1528 | 1528 | 1423 |
| 004174d0 | calc_camera | 1641 | 1577 | 1556 |
| 0041c550 | check_connect | 3074 | 2966 | 2903 |

Distances are permute.metric bytes_off on parked.masked comparisons. Unknown fields can be masked and changed extents can use raw diagnostics. See raw, after_extent, target_bytes, missing_fields and try_status in the CSV. Only a protected promotion result determines the yield.

* `after_diff_bytes` uses the full experimental TU in the final receipts. For the match the isolated publication patch also gives zero. `patch_diff_bytes` is the actual replay of the eight distributed diffs. `after_source` identifies where each best result is available.
* `near/` contains seven **research-only** TU patches against the checkout. The unpublished traversal experiments are in the complete `leads/traverse.c.txt` instead of a second patch. They include changes to floating point staging, precision and summation order. These require independent semantic checks. Leave them out of the publish manifest. opthelp.c, tr_pick.c and d3d_execute.c retained the checkout source.
* `receipts/{base,seed,final,publish,check,refreshed}` contains full try reports. Matching directories under `evidence/` hold semdiff records, first decisions, unresolved fields and peer counts. The initial patch replay and the refreshed replay of all eight patches used complete source copies and gave identical JSON for every TU. `evidence/patch-check.json` contains the hashes and preserved __LINE__ positions.

## Search and negative evidence

The history index in `evidence/history.txt` is the deduplicated path and VA output of a combined case-insensitive rg scan of research, candidates and docs. I used the round 3 and 4 r3a reports, CSVs, candidate receipts and earlier notes including core17, core06, stackslots and wcctrace1. The seed tree applied the seven round 4 near patches plus the saved 0045ef80 body. Each measurement used tools/try.py with every lane placement in its TU, then semdiff.rebuild, semdiff.differences, permute.metric and gate.protect. The published TU and all experimental builds used the actual project tools.

There are 30 wcctrace seed reports, extra pickup tie traces and 21 structural asmshapes samples in `evidence/traces/` and `evidence/shapes/`. None of the 81 seed and early sample variants reached the full oracle shape. These are bounded samples preceding the later rot13 result. The first aligned conflict identifies possible owners. It does not by itself prove a particular source declaration.

I ran 36 bounded v4 model searches with one worker each, using a lane-local proposal iterator for targeted C changes. The driver allows another pass at previously listed roots, observes the root once and supplies hand-selected one-step families. The real compiler and v4 scoring, rejection and peer checks remained in use. No shared tool was modified. Of 2,509 attempts, 2,384 scored, 97 lost a STRICT peer and 28 pickup variants failed to compile. Maximum summed reported search elapsed time per target was 97.505 seconds. `evidence/search.csv` identifies every run, generator and best trial. The trial logs, including errors and rejected variants, are under `evidence/search/`. The phase names describe these guided runs.

* parse_command_line and draw_diagnostic_lines remain two bytes off. The first has a 1601-saving scan interval taking CL, with BH wanted. The second spills c and reloads BL where DH is wanted. Cursor, delimiter and ctype lifetime changes failed. read_config has a similar DL versus CL conflict among 4281-saving intervals. Palette RGB555 remains 11 off on mask and shift scheduling.
* GiveDampPickup shares the final store instead of the direct store to [ebx+4]. pickupnumbers and name both save 28. Splitting the tail can let name take ESI and shrink the frame. The b9 trial 22 sound split restored a spill but yielded a 604-byte extent and 30 differing bytes. I retained the original 608-byte, 11-off source. A redundant copy to steer a tie was excluded.
* The two hit_vec_bbox_2 variants, d3d_submit_fan and airstrike_anim retain 19, 58, 8 and 7 stack differences respectively. d3d_set_material's state_header still takes ECX. Peer protection rejected 50 fan and 24 material trials. The other rejected trials were 15 in a13 and eight in a28.
* For finished_material_load both +18 and +1c occur in each stream. For event_loop both disputed call pairs occur in the same order. For traversal_action both 00415620 and 00415b8c occur twice in each stream. Treat displaced pairings cautiously. The large VIEW, reflection, loading and arena candidates retain field or global discrepancies. Their block mapping and data layout require further review before any equivalence claim.
* MDK_Main, public _WinMain@16, was measured but excluded from mutation. Q1 and candidates/core17/winmain.json document the changed opcode. The PC bytes at 00402945 begin B8 16 68 07 00. The C call emits E8. The following immediate is not proof of a call edge. No source change or oracle exception was used.

## Binding review and records

`evidence/bindings.csv` lists all 93 fields from the best experimental builds before implication. It carries forward round 4's independent references and reviews after checking addresses against fresh PC bytes. The field type is the candidate's requirement. I checked HIGHLOW membership or a call opcode and decoded every aligned target. Of 91 aligned fields, 16 belong to the proposed match. The two unaligned fields have empty target columns. The blit left reference at 00404812 is displaced to HIGHLOW 00404816, while Q1 accounts for 00402946.

For opthelp the three strings are at 00494f88, 00494f94 and 00494fa0. A second independent CONST claim and segment proof are needed. For airstrike_anim the six CONST sites and two plane_parts references still require the whole table and its six nested pointer fields. For other outstanding names the CSV lists existing catalog candidates or separate producer and consumer sites where available. Confirm type, addend and ownership on a matching block before adopting an alias. No config edits were made.

`evidence/experiments/` preserves lane scripts as experiment records. They assume the repository root, an isolated build/r5a workspace and the recorded round 4 inputs. For a search replay, copy the Python files there, use `python -B build/r5a/base.py init` on an empty seed tree, then `python -B build/r5a/run.py rot rot 13` for the successful family. Other generator names and indices are in search.csv. The integration scripts also require the mirror inputs described above. These files are separate from the publication patch.
