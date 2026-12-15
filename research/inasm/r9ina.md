# r9ina structural pass

## Measurements

Scores are from bsearch_try, lower is better. The prior column is the best earlier search result I found, rescored where available. First is the first inline draft. The Bytes column counts differing bytes with relocation fields masked. The diagnostic compiles a renamed copy and can differ from the actual full TU, especially for BSP and AddLayer. All VAs are hexadecimal in the primary image.

| Function | VA | src | Prior | First | Final | Bytes | Diagnostic size | Full TU |
|---|---|---:|---:|---:|---:|---:|---|---|
| set_test_camera_ | 00476804 | 3442 | - | 2702 | 100 | 20 | 672/672 | +10a |
| BSP_PlaceObjects_ | 0040bddc | 11435 | 5633 | 5260 | 4299 | 1855 | 2024/2008 | peer loss |
| camera_check_walls_ | 00417ee8 | 9281 | 1304 | 1976 | 1976 | 564 | 1296/1288 | 1296 |
| STREAM_AddLayer_ | 00434838 | 11300 | 3935 | 2528 | 0 | 0 | 1836/1836 | STRICT |
| STREAM_CreateCamera_ | 00436828 | 3379 | 2472 | 2082 | 0 | 0 | 728/728 | STRICT row, pending binding |
| airstrike_camera_ | 00439d70 | 3151 | 3289 | 1956 | 0 | 0 | 710/710 | STRICT row, replay blocked |
| anim_apply_matrix_track_ | 0043af28 | 4959 | 2441 | 1177 | 0 | 0 | 476/476 | STRICT |
| CalculateObjectTFBBOX_ | 0043f370 | 11927 | 11277 | 2554 | 2554 | 30 | 1168/1168 | +385 |
| tmove_bullet_ | 00462708 | 4660 | 2296 | 3061 | 1960 | 812 | 1960/1964 | 1960 |

The last column shows the promote result, first differing offset or compiled extent. AddLayer and the animation matrix track passed complete dry runs. The two other zero-score rows reached STRICT in their TU diagnostics but project replay failed on the D34 check. STREAM_CreateCamera_ also has a pending data binding. The five nonzero targets remain UNRESOLVED. Earlier r8 drafts in table order scored -, 7720, 2334, 5234, 4783, 3289, 3170, 16900 and 3886. The prior AddLayer search log reported 3927. The earlier airstrike result is from its report alone.

## Evidence and reusable patterns

I used the 23 primary-image sites from r8dot and the approved D45 header. Both PC renderers provide corresponding sites for the eight main functions. The test camera is D3D-specific. Mac names support the main functions, with weaker associations for airstrike and animate_tform. The latter's Mac argument list differs, so the existing PC interface stays in place. The code below refers to the observed PC operations.

The three camera builders need two cross products each. Their translations use ordinary C dot products. Repeating the negative dot in both norm_mat and orth_mat lets Watcom reuse intermediate products and emit the observed float stores for the Y product, X+Y sum and Z product. Scaling the already stored norm_mat translation loses those stores. The forward row stays unscaled. At 47684c, 436866 and 439dc2 the zero stores target VIEW.topleft[1] then [0] before centre[0] and [1]. The addresses are 573940, 57393c, 573934 and 573938. Masking can conceal the swapped destinations. Chained initialization fixed the first stream camera mismatch at +3f.

### set_test_camera_

476885 and 4768ca cross test_up with forward into right, then forward with right into test_up. The row assignments now follow the right, up, forward order. Just restoring ordinary dot expressions scored 1442 before repeating the translations. The original calls at 47687b and 4768c2 target 438f9c, the accepted matvec_normalise_, as in the other cameras. Replacing normalize_vector_ resolved both relocations. The shared airstrike vertical offset pattern took this from 415 to 100. Only local dword offsets differ between 47690c and 476a40.

### BSP_PlaceObjects_

40be94 and 40beb9 use the two endpoint addresses and the same node plane. 40c0b9 uses the centre. The 48-byte copy at 40bf19 and xget_inter at 40bf2e precede the object count increment at 40bf39. Direct node->pln fields reproduce loads through the node at 40c182..40c1ed better than caching a plane pointer. The part-centre distance remains C. The two fabs comparisons need the saved double operands and the shared branch at 40bfbb. Simplifying that cascade removed a qword comparison. The compiler still places the two terminal leaf paths differently around 40bfe0/40bfee and can turn the negative bounds initializer at 40c331 into integer stores.

The 8-byte initialized _DATA contribution relies on references from BSP_PlaceObjects_ (40bdf8, 40be27, 40c11d and 40c167). The compiled references move. The gate excludes those sites and the remaining initialized data is ambiguous. draw_trilist_ and draw_bsp_node_ therefore drop to RELOC_NORMALIZED on _force_edge_color. This is a loss of proof even though their C bodies are unchanged. An interim search result scored 3491 at 2008 bytes but passed an uninitialized local instead of dampnode and dropped a minimum-Y store, so I rejected it. The submitted candidate previously scored 4256 at 2012 bytes. Rechecking direct flags, list aliases and split destinations did not restore the sites. The search already captured 0040bddc-9e28c8/start.c. I kept the full TU in candidates/r9ina/0040bddc.c outside ready pending peer protection.

### camera_check_walls_

417fef takes eye, last plane and side. The radius is a vector, and the collision and push declarations now agree with their callees. Retained the live-alien guard and the repeated floor checks. At 4181ab the XY copy direction differs, at 4181db the original loads damp_loc.pos.z twice, and at 418216 the saved lateral offsets still lead to an extra floating-point duplicate. Copying the whole point produced three movsd. Using 4.0 scored 1088 but changed a dword add to qword and disturbed CONST proof, so the draft retains 4.0f. The search now finds the right extent but its best cast changes the precision of dy.

Adding two lines changed the line number passed to mem_free in force_material_load_ at 4197a4 from 0x53f to 0x541. Using existing whitespace for the declarations protects the later call and the dry run retained all 48 prior placements.

### STREAM_AddLayer_

434846 clears the wall pointer. 434925 scales the previous ring index by 512, and 434a46 tests the saved pointer. 434a59 requires the double 1.0 in the shade expression. 434b52 and 434bfa cross edge and side directly into the two wall normals, followed by normalization and ordinary negative dots. Indexing wall[2*i] and wall[2*i+1] avoids advancing the plane pointer. Indexing alone scored 3464, the literal alone 3262. Together they scored 264 in a batch and zero standalone. An earlier full TU was four bytes short, with a different second-wall address reload around 434c2c..434c50 in the short diagnostic. The first STRICT row encountered an unrelated changed input in fall_3d.c during replay. After refreshing against the new stream TU, the complete dry run passed with all 23 prior claims and the new 1836-byte STRICT entry.

### STREAM_CreateCamera_

4368b6 and 4368fb use stream_camera_up, forward and right in the same pattern as the test camera. Local aliases for the matrices suppressed the second series of float stores and scored 2067. Direct VIEW accesses initially left 12 differing bytes around 436980 and 4369e5. The airstrike vertical_offset form closes those differences. The original loads 491cf8 at 4368b1 into EAX and 4368eb into EBX. That address holds the float triple (0,0,-1). The implied _stream_camera_up binding is a hypothesis at 00491cf8. The 728-byte row reports STRICT with pending-binding closure. All 23 prior claims stayed STRICT. Project replay stopped on D34.

### airstrike_camera_

439dee normalizes forward before initializing up at 439df6..439dff. 439e02 and 439e45 use independent up, forward and right vectors. Replaced the local CROSS and row workarounds. Reusing the forward translation lost fstp instructions at 439f53, 439f66 and 439f77. The repeated expression restores them. The 73f5be run found three RELOC_NORMALIZED variants in 254500 trials. The two unresolved calls have fields at 439def and 439e3e that both resolve to matvec_normalise_ at 438f9c. The readable version splits the up-vector initialization and names the scaled vertical translation as a double before the matrix store. The search's artificial block is unnecessary. Separating the unscaled projection first changed the generated arithmetic. Capturing both scaled offsets scored 70. The gate resolves all references, including CONST. The 710-byte row is STRICT with closed dependencies. Whole-project replay stopped on the D34 pin described below.

### anim_apply_matrix_track_

43af35 loads the base frame. Twelve signed keys build the matrix, with translation shifts for indices 3, 7 and 11. At 43b095 the arguments are matrix, base vertex and obj->verts[i]. The loop uses a 12-byte stride. The original saves the base and reloads the count near 43b078 where the initial 468-byte draft folded a comparison. Incrementing the base pointer reached 476 bytes but scored 1456, postincrement in the call scored 1348 and delaying the base load scored 1479. The incrementing key initializer produced 500 or 508 bytes. The shared 8ede91 run found two hits in 17330 variants. The natural fix uses piece->baseframe directly in both expressions and separates locating the key block after the vertices from adding the frame offset. This also removes the stale base variable in hit1. The cleaned-up indexed loop scores zero at 476 bytes. The full candidate dry run passed and preserved all 40 prior claims. The current src body now agrees with the cleaned hit.

### CalculateObjectTFBBOX_

43f39c, 43f408, 43f474, 43f4dd, 43f546, 43f5af, 43f618 and 43f681 transform one corner into points[7], then points[0] through [6]. Only one component changes between consecutive corners. MakeBBox takes eight points, followed by six pairs of min/max comparisons. The first difference is at 43f6f5 after all eight transforms. Repeated tail blocks confuse the alignment score. The 30 differing bytes appear to be local offsets. A search result scored 50 with just ten differing offsets, starting at 43f743. It only changed declarations. Kept the original natural grouping. Refreshed this candidate to carry the new matrix-track body in src. The recheck kept all 41 prior claims.

### tmove_bullet_

462991 takes the plane normal, velocity and normal_speed. 462bd2 takes oldpos, the node plane and side. A local position pointer reflects the address formed at 4627d5 and reused at 4628b2, 462b87 and 462bb9. At 462d5b the signed comparison against 0xfde8 skips the subtraction at 462d67. The rounds_hit increment follows at 462d74. Retained the direct hit fields. The first position-pointer draft scored 2280 at 1956 bytes. Direct global arena access scored 2416. The 1048 search lead exposed a missing reload and add of 0x20 before the push at 46290f. BSP_RegisterHit now receives &b->pos, as in the other call in this file. That restores the calculation. The remaining four-byte gap includes arena pointer copies in the intersection paths at 462b6f and 462ba8.

## Search and verification

The search picked up the eight main-function drafts. No folder or book entry appeared for set_test_camera_. I ran only bsearch_try for scoring and left the shared search running. The search snapshots below include intermediate drafts. Run identifiers below are the six-character suffixes after the VA.

| VA | Shared search under build/bsearch/all | Outcome |
|---|---|---|
| 00476804 | - | No pickup observed |
| 0040bddc | 9e28c8 | 3235, unsafe local substitutions in the damp path and float conversion of a bitmask. Rejected. |
| 00417ee8 | 5667f0 | 415 at 1288 bytes. The cast of the dy lvalue introduces qword accesses at 41823c and 418248. Rejected. |
| 00434838 | 7b116e | 0, two hits. The lane draft had already passed. |
| 00436828 | 42a1da | 0, three RELOC_NORMALIZED leads. bind1 independently used the vertical translation from the airstrike result. Cleaned draft 82dd4e. |
| 00439d70 | 73f5be | 0, three relocation leads. Cleaned into bd86a6. |
| 0043af28 | 8ede91 | 0, two hits. Cleaned into a6f886. |
| 0043f370 | 9a26cc | 50, declarations only. Refreshed TU in 00daa1. |
| 00462708 | 5a3a82 | 1048 at 1956 bytes, includes a cast of the velocity.y lvalue. Recovered the missing position calculation in fc6fe6. |

I used pubmk and sequential candidate-path promote dry runs with each manifest's placements, reviewed placements and imply setting. I skipped --batch because it compiles gate.tu_path(tu) from src, which would ignore the lane copies. Check outputs are build/r9ina/0gate.json through 8gate.json in table order. These dry runs make no changes to accepted state. The early AddLayer and matrix-track copies retain their original UNRESOLVED source comments. Their gate JSON records the later result. The stream drafts were refreshed after STREAM_GetLookMatInStream changed. Outside the BSP issue above, the existing claimed peers remained STRICT in the candidate rows. Unresolved target failures stop before whole-project replay.


### D34 replay issue

During the later dry runs the live SHA-256 of research/idata1/inputs.json was 7fd7a2dea0832162ea5ecda28edc43c99fbbd9861613ee591992ef097a91672e. The bss_order check at tools/object_data.py:521 requires c804d8bffe38fcd572c328f9e82463e1692681fd2542e540507f42ae21dab902. The reported failure was "review changed D34 order inputs". This check is outside the lane. No pin, input or verifier was changed. The earlier successful dry runs refer to their respective snapshots.
