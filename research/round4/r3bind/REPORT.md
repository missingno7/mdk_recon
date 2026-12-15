# r3bind, round 4

## Handoff

Five new STRICT results, 3,448 bytes, from eleven still open on the 1,111-function tree. The six other entries in the round-3 list were already accepted. All 24 existing STRICT functions in these five TUs reproduced the same hashes. Of those, 17 are in the three TUs proposed for publication. The remaining targets are five UNRESOLVED and one RELOC_NORMALIZED. No equivalence claims.

| VA | New claim | Bytes | Resolved fields | Closure on staged inputs |
| --- | --- | ---: | ---: | --- |
| 0040b7f0 | draw_trilist_ | 416 | 15 | Pending D39, drawbsp BSS |
| 0040b9fc | draw_bsp_node_ | 856 | 34 | Pending D39, drawbsp BSS |
| 00428cfc | open_load_ | 672 | 50 | Closed |
| 00428f9c | optload_finit_ | 240 | 24 | Closed |
| 00409de0 | cyl_pt_in_tri_ | 1,264 | 3 | Closed |

The three top-level patches are `drawbsp.diff`, `optload.diff` and `cyl_coll.diff`. They apply to the current source versions recorded in `checks.json`. Review the eleven absent-to-confirmed data records in `amend.json` before using the batch. All names are descriptive PC roles. No spelling provenance, new BSS extent, section claim or altered boundary is implied. `leads/setupob.diff` is separate and outside the manifest. No patch needed for wininput.

The manifest was made with `tools/pubmk.py` from current claims, keeping unresolved siblings in `reviewed`, disabling implied additions and using the post-patch, post-amendment hashes from `promote.py --base`. The promotion command was `python -B tools/promote.py --batch <publish_manifest.json> --scratch <absolute build/r3bind> --json`. Its complete receipt `promote.json` covers all five new claims together. Published is false. No source, catalog, ledger, tool or asset changes were made to the live tree by this lane.

The initial dry run used 1,111 STRICT functions and 387,885 bytes. It returned 1,116 and 391,333. While I was checking outputs the integrator advanced nine unrelated sources and then the ledger to 1,124 and 393,937. All five before receipts, all three staged TU receipts and the setup lead receipt were identical on replay. The current top-level package is for ledger 5868bcfc2220db99a715aaa10b2d11d86e74fe839c129af51df23a70520f837d. The regenerated batch passed at **1,129 STRICT and 397,385 bytes**. The baseline1111 folder archives the earlier promotion and ranking for comparison. Its check hashes refer to the round folder as it stood before refresh. Use the top-level manifest for the current batch.

## Verification

* `history.json` records the case-insensitive repository content search by VA. The fallback was used because rg was unavailable. I checked the earlier r3bind and zero1 results, cross-platform matrix, prior trials and current sources. The preceding lane's 480-byte input attempt and 720-byte setup were superseded by the published versions.
* Each before receipt used `tools/try.py` with the full source, TU, all target placements in that TU, `--find --segments --json`. After receipts used the same placement rules. The isolated mirror copied tools, config, sources, required research inputs and the ledger. Oracle paths were absolute references to the original read-only inputs. Compiler root and include path pointed back to the original repository for SDK, header and extracted assembly lookup. The baseline matched before staging. Tool files were checked byte for byte. `git apply --check` passed and an independent application matched each compiled source hash.
* `results.csv` counts unequal bytes at the same offset outside candidate relocation fields plus absolute length difference, using `semdiff.rebuild`. This is a diagnostic only. A raw extent failure has blank missing counts. Only the full receipts determine STRICT. In particular the legacy data path in semdiff can leave optload CONST references unresolved on the old ledger. The full placement pass and promotion both resolve them.
* `checks.json` compares each accepted hash with the exact original bytes, including the 24-byte leading table in the protected bsp_set_vis_ extent. The 17 batch peers, six input peers and setup_all_ob_ are accounted for. `semdiff.csv` records the operand comparisons. `traces.json`, `opttraces.json`, `open_trace.json` and `row_trace.json` retain allocator and scheduler validation, input hashes and reported conflicts. The last trace is the intermediate 672-byte normalized open_load_, for which wcctrace reports no deciding register conflict.
* `experiments.json` records v4 model runs using one worker per run, targeted trials and discarded controls. The model found no exact match on its own. It skipped open_load_ as a regmatch1 target, so the four ol series tested structure, stack allocation and live indices directly. Search totals represent trials and include equivalent object files. A scratch collision invalidated one early cylinder series. The retained trials used isolated directories. The handoff includes only ordinary C. Where the source evidence did not decide between spellings, D25a guided the choice of a readable spelling that produced the observed bytes or the original inbound fields.

## How the data placements passed

The normal all-site test in `tools/object_data.py` uses each placed reader, original HIGHLOW target and segment offset, and checks the entire linked contribution. If contradictory sites require excluding a differing peer, the retry demands independent evidence. That was the obstacle in round 3. Here all inbound sites for the relevant initialized segments agree without exclusions. A still-differing reader is reviewed for its addresses only. Its extent receives no credit. The verifier, accepted inventory, oracle and D39 rules were unchanged.

### Load screen

The original filename loop joins the zero-test branch at 00428de6 from 00428f42. The previous while loop emitted a conditional plus a second jump and moved the copy to 00428f4d. Testing at most eight characters in a for loop with explicit NUL and delimiter breaks put the copy at 00428f47. This restored the 672-byte extent and cut the diagnostic from 150 to 72.

The apparent swapped 4 and 8 operands were preview pointer and dimension strides. WCC had assigned the pointer array to EDI instead of the height iterator. An explicit offset and height intermediate gave 13 differences, with the preview-address load at +355 in EDX instead of EAX. A row local put both strides in place but exchanged the filename buffers and left two register bytes. Separating the six-level loop index from the file count and declaring pattern before filename restored EBP-11c and EBP-21c respectively, including the last clearing register. The final sweep had 24 zero-difference variants out of 456. Allocation lines stayed fixed. The stage resolves every one of the 50 fields.

The free routine had three path fields at 00428fd7, 00429009 and 0042905c, all to +8. The 99-byte CONST at 00495254 now has 15 consistent fields. Six come from open_load_, six more from load_menu_ at 00429394, 0042940a, 0042951c, 004295b6, 004295e0 and 00429708. The physical addresses, hashes and proof sites are in the receipt. The five zero1 roles were checked against the enumeration, nine-byte sort, preview result, palette allocation and six freed pointers. Five more follow from the screen's independent uses.

| Proposed identity | Primary evidence |
| --- | --- |
| save_count 00491358 | Increment around findnext at 00428d4e/5b, sort count from 00428e36 |
| save_names 0049135c | Allocation at 00428db0, nine-byte qsort at 00428e53, selected name at 00429513 |
| save_status 00491360 | Preview result at 0042955f, reload 0042957c, teardown clear 00429023 |
| save_luts 00491364 | 0x1500 allocation before read_palette, restore and release at 00429003/14 |
| previews 0049136c | Indexed draw input at 004296a7, six slots cleared with stride four on teardown |
| save_row 00491350 | Up/down clamp at 00429117..54, Y-derived index at 0042929c..ba, selection for filename at 004294fb |
| preview_sizes 0057f1f0 | Width and height outputs, step eight, reused as a centered pair at 004296ba..da |
| bad_save 00491368 | Inverse preview result at 00429570, blocks activation and selects SVBAD at 004295b5 |
| save_mouse_active 0057f230 | Set by the pointer path at 0042927f, gates scrolling at 004292cc, cleared on click at 00429315 |
| last_save 0057f234 | -1 sentinel, equality skips preview at 00429500/06, updated from selection at 00429575/80 |

The existing matched SAVE_LoadSavedGame_ at 00430930 replaces the inferred loadGame in the differing caller. Its call field 004293c0 now resolves. load_menu_ remains UNRESOLVED at 1,577 bytes and 394 differences, down from 780 at 1,556 bytes. The bounded selection loop, explicit selected flag and palette branch first produced 1,578 bytes with 278 differences. That lead misplaced four references by one byte. Its WCC conflict was the address addition at +1041, EAX versus EDX. Live row, count and cancellation values changed the allocation order. Three of the last 414 trials recovered all six sites. I selected the lead preserving the complete literal placement. Twenty unresolved external fields remain in this differing reader. The original positions for the nine roles are in `identities.json`. In particular the two extra preview outputs have insufficient type evidence.

### BSP traversal

The eight initialized zero bytes at 00490c68 were ambiguous under exclusion. The three front-end reads at 0040b8dd, 0040b8f8 and 0040b909 pass the same edge color into line drawing. The node references at 0040ba71, 0040bab4, 0040bb2d, 0040bb70, 0040bbfa, 0040bc3d, 0040bcba and 0040bcfd use the +4 list slot. Both are same-object identities. The D40 A record for reverse_bsp_order at 00490c80 uses its single direct field at 0040ba2f. The original branch 0040ba38 switches which sign of the plane distance leads to the first child and first list. For positive distance the nonzero case traverses the negative child and rear list at 0040ba4c..68, the zero case the positive child and front list at 0040bc94..b1. The opposite sign path corroborates the reversal.

For BSP_PlaceObjects_ the previous lead already had the right extent but the last two data fields were one byte late. WCC reported the initial parameter home at -50h versus -34h. Separate endpoint distances, reading flags before nodeid, branching explicitly to line_rear after a split and the radius-first comparison changed the layout. The split count is a local value. The line split now increments it just before xget_inter, after taking the slot address. That call receives no count pointer. A broad replacement in an early trial also incremented the model count twice. I discarded that trial and tested 48 corrected combinations with one increment per split path. One combination preserved all four fields at 0040bdf8, 0040be27, 0040c11d and 0040c167. The 15 fields now agree on the entire contribution.

The helper improved from 2,012 bytes and 1,838 differences to 2,008 and 1,767. The x87 code and stack homes are still substantially wrong. Primary comparisons at 0040c10d and 0040c157 use 004646a4, identified as draw_damp by the Mac traceback. Their actual immediate fields are 0040c110 and 0040c15a. The candidate fields are two bytes late. A name confirmation alone cannot fix that. The two new STRICT readers still depend on 004d5350 object BSS. This is the existing pending-binding category.

### Cylinder collision

The two differing readers initially lost six CONST witnesses. In cyl_bsp_coll_ the flag conflict was EDX versus EAX, with the original field spacing requiring 240 bytes. Copying the cylinder with memcpy, moving independent initializations and using a conditional allow_slide assignment aligned 004094fb and 004095eb. Putting string.h before the globals disturbed BSS placement in a control. The patch keeps it next to stddef.h. The signed distance clamps in cyl_bsp_coll_node_ now use explicit branches with the original strict comparisons, and the time bound tests one first. The first saved floating value in the old WCC trace used -38h versus -30h. These changes shifted four constant references back 19 bytes to 00409b72, 00409b9a, 00409bc6 and 00409bfb. Six of 644 top-level trials and eight of 287 node trials in the last sweeps recovered the required site sets.

The 48-byte CONST pool at 004934e8 now has all seven fields. The final field 00409e07 leads to double 0.1 at +40. The independent 24-byte initialized contribution at 00490578 has 00409e19 and 00409e2d to +0 and +4. The full 1,264-byte function matches. The prior hypothesis for the call from bsp_leaf_tri_test_ at 00409ccb can be superseded by the definition. Its caller still has a separate BSS obligation. The helper extents are 652/660 and 1,540/1,472. Their raw differences fell from 348 to 217 and 1,218 to 1,035 respectively. Their field positions alone do not prove their semantics.

### Setup and input

The setup_one_ob_ signature and eight PS1 locals agree with the evidence matrix. The Mac multiply by 12 supports the record stride. The original at 00430e41..4d forms four times EDX, subtracts EDX and shifts by two. Signed multiplication by three produced a base-plus-twice-base LEA. Using sizeof(Point3D) or unsigned folding gave a memory imul. See `vertex_shapes.json` from asmshapes. The original attachment update at 00430fba..c1 loads ESI, ORs, then stores using the same EDX pointer. The existing spelling folds the OR into memory. An explicit mask split the operations but overwrote EDX and reloaded the pointer, producing 732 bytes and 103 differences. The first sweeps covered 282 scale trials and 108 mask trials. A further 171 register and count trials and 107 pointer and mask trials missed the required instructions. The prior artificial arithmetic probe was excluded.

The separate lead replaces error_message with the already confirmed diagnostic_buffer at 004d1a50. Instructions 00430eee and 00430efb contain fields 00430eef and 00430efc. The sprintf/debug_error pair is independently witnessed at 00421a44 and 004747ce. This removes eight unknown diagnostic bytes while preserving line 48 and setup_all_ob_. The parser stays at 724/728 and 115 differences.

init_direct_input_ remains RELOC_NORMALIZED with zero ordinary differences at 484 bytes. There are exactly two missing fields. See `directinput.json` for header words, GUID values, archive symbols, comparison hashes and all differences. I compared the DX5 COFF objects from the local dinput.lib against the primary table and descriptor bytes, resolving each GUID through dinput.h and checking all original HIGHLOW positions.

| Descriptor | Primary field and call | Independent evidence |
| --- | --- | --- |
| c_dfDIMouse 00484b40 | 0046eb28, call 0046eb34 | dilib1.obj, relative 16-byte state, X/Y/Z GUIDs, four buttons at 12..15, seven objects at 00484ad0 |
| c_dfDIKeyboard 00485b60 | 0046eb62, call 0046eb6e | dilib2.obj, relative 256-byte state, 256 GUID_Key rows with ordinal and offset equal at 00484b60 |

Both calls use SetDataFormat slot +2c. Both descriptors match after address resolution. The entire 4,120-byte keyboard contribution matches. Each mouse type word has an FF instance byte where the primary has zero in bits 16..23. Those seven positions account for every differing byte. This supports the descriptor role while leaving the exact mouse library version open. Both targets are in AUTO. The present data check in symbols.check_target rejects both. No amendment in this package attempts to treat them as DGROUP, imports or functions. A reviewed way to recognize these two library exports would remove the last two unresolved fields.

## Pending-binding review

The requested earlier census of 78 consumers is in the parent folder. On the round-4 opening ledger, objcert.replay and status.summary returned 80 pending consumers and 133,645 bytes over 57 targets. The refreshed 1,124 ledger has **81 consumers and 133,937 bytes over 60 targets**. The ranking in identities.json uses bytes that would close from each target alone. Exposure overlaps. Its game C subtotal excludes 97 assembly functions. It is measured before the five new claims.

The highest-yield placement remains tr_alcmd at 0057fc30. Withholding its 103,868-byte consumer removes all +0 witnesses, leaving +4 and +16 in the historical D39 test. The next data lead, damp_jumping at 00573a44, still has the competing chute interpretation. mem and gfx_rle each have only a single suitable PUBLIC start. strikePath at 0057fb30 has just one direct site at 0043fb01 and no independently distinguishing second use for a D40 B confirmation.

The three earlier review-only confirmations are los2mat, CHUNK_CheckMoveAndChangeArenas and draw_diagnostic_lines. I rechecked the two triples of x87 subtractions and both square roots in the first, the three independent direct CHUNK calls and intersection tests in the second, and the separator 5Ch plus centered renderer call in the third. These three roles together could close four already STRICT functions for 3,308 bytes.

The new pending consumer is map_item_ at 00427a98. The LANG literal at 004950f0, its lookup at 00427b19/1e, and the F and G tests at 00427b37 and 00427ba7 distinguish the three single-site tables. Their rows at +10h independently read QWERTYUIOP, AZERTYUIOP and QWERTZUIOP. Their original fields are 00427b2a, 00427b41 and 00427bb1. Each ranks at zero sole bytes. Confirming all three together could close 292 bytes. The six records in guarded_review_only passed a separate symbols.amend preview and together cover five consumers for 3,600 bytes. This potential gain is excluded from the lane yield. The eleven batch records, two AUTO holds and unclaimed helper roles are separate in identities.json.
