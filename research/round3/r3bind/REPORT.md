# Round 3 binding review

Six of 17 targets pass STRICT in the staged two-TU batch. The gain is 1,649 of 12,026 bytes. Five more are RELOC_NORMALIZED (3,260 bytes) and six remain UNRESOLVED (7,117 bytes). Nothing was published. No ownership, function extent, verifier or accepted-source edits were made in the repository.

## Integration

Use only `wininput.diff`, `setupob.diff`, the eight guarded entries in `amend.json` and `publish_manifest.json` for this batch. The claim-preserving manifest includes the existing `joystick_caps_` and explicitly reviews the two remaining siblings with implication disabled. Its base includes both source patches and the staged symbol changes. Review those changes together before replay. The following commands show the integration sequence for the supervisor in an integration tree at 1,101 / 385,120.

```powershell
git apply --check candidates/r3bind/wininput.diff candidates/r3bind/setupob.diff
git apply candidates/r3bind/wininput.diff candidates/r3bind/setupob.diff
python tools/symbols.py amend candidates/r3bind/amend.json --apply
python tools/promote.py --batch candidates/r3bind/publish_manifest.json --scratch build/r3bind --json
```

`promote.json` is the dry-run receipt for all six wins. The initial result in `baseline1090/` was 1,090 / 380,225 to 1,096 / 381,874. The ledger advanced independently during verification. The 1,092 / 382,000 dry run gave 1,098 / 383,649, archived in `baseline1092/`. A further pass at 1,102 / 385,152 gave 1,108 / 386,801 in `baseline1102/`. At 1,102 the separate D34 check stopped on a changed `window.c` PostQuitMessage field at object offset 77, previously 78. `baseline1102/d34.json` shows identical derived order before and after the lane patches, with 3,584 import bytes and 109 verified thunks. The other integration rolled back that window change. The lane root uses the revised 1,101 / 385,120 ledger. The two TU entries are identical across the four runs. The latest dry run gives 1,107 / 386,769. The additional D34 check in `d34.json` used `idata.derive`, `idata.verify` and `idata.reviewed_order` on the same staged sources, including the restored `window.c`. It passed all three. I used the dry-run entries in the scratch ledger for this check, after a first attempt with the unstaged ledger stopped at its source hash guard. If the base moves again, regenerate with `tools/pubmk.py`, retaining the two explicit reviewed siblings and those exact claims. Exclude `leads/` and the independent review proposals in `identities.json`.

If unrelated TUs have been accepted in the meantime, run this from the repository root after applying the two patches and the reviewed amendments. It regenerates the manifest on the new base, preserves any existing claims and checks the dry run without publishing.

```python
from pathlib import Path
import json
import subprocess
import sys

lane = Path('candidates/r3bind')
scratch = Path('build/r3bind')
scratch.mkdir(exist_ok=True, parents=True)
path = scratch / 'batch.json'
review = json.loads((lane / 'publish_manifest.json').read_bytes())['tus']
args = [f"{t['tu']}={name}@{va}" for t in review for name, va in t['at'].items()]
subprocess.run([sys.executable, 'tools/pubmk.py', str(path), *args], check=True)
batch = json.loads(path.read_bytes())
for tu, old in zip(batch['tus'], review):
    assert tu['tu'] == old['tu']
    tu['reviewed'].update(old['reviewed'])
    tu['reviewed'] = {k:v for k,v in tu['reviewed'].items() if v not in tu['at'].values()}
    tu['imply'] = False
path.write_text(json.dumps(batch, indent=1))
subprocess.run([sys.executable, 'tools/promote.py', '--batch', str(path),
                '--scratch', str(scratch), '--json'], check=True)
```

I used `build/r3bind/r` for a writable mirror of the compiler inputs, tools, ledger and catalog. The original baseline matched `promote.py --base` before staging. I pointed the oracle paths to the same locked originals, included idata1 and TU mapping evidence and used the repository's read-only cc.ROOT and cc.SRC for extracted modules and header lookup. Earlier mirror attempts without those inputs failed on missing research and a changed header prefix in init_texture_pool. I made no changes to comparison or proof logic. The successful run used `tools/pubmk.py`, `symbols.amend` and `symbols.save`, refreshed the staged base, then executed `tools/promote.py --batch ... --scratch ... --json` without publication. All generated lock files and scratch builds were inside the lane.

`checks.json` records baseline hashes, independently reapplied patch hashes and peer checks. `*.before.json` cover all five original TUs. `*.after.json` cover the publishable TUs with the staged catalog. `leads/*.lead.json` cover the three withheld experiments. I used `tools/try.py` with `--find --segments --json`, full TU paths and explicit placements for all targets in each TU. All 18 previously accepted peers retained STRICT and identical resolved bytes in the corresponding rebuilds.

## How to read the measurements

`results.csv` compares the current source with the proposed publication batch. The last two columns measure experiments outside that batch. Byte differences count unequal positions outside candidate fixup fields plus the absolute length difference, using an anchored diagnostic rebuild even for unequal extents. A zero there says nothing about proof of targets. Missing counts are omitted on DIFF. Only full-TU verifier results set the class. Explicit placements can expose more normalized candidates than the accepted ledger records. Of the inventory's placeholder names, 00429100 is the WCC public `load_menu_` corresponding to Mac `optload_action`.

`semdiff.csv` is the register-blind first pass. `traces.json` preserves wcctrace anchors and validation counts without the event streams. `experiments.json` includes prior-history paths, model runs, structural shape representatives and measured diffs. The history search used an equivalent case-insensitive Python scan because rg was unavailable. I checked D33 cross-platform evidence, zero1, round2b, core08, render07, helper and allocator research before choosing source changes. The structural search used the v4 compiler path and asmshapes, with single-worker v4 model trials on residual functions. Compiler variants describe tested spellings, not proof of the original spelling.

## Input and object setup

| VA | New STRICT public | Bytes | Deciding change |
| --- | --- | ---: | --- |
| 0046e4b0 | init_joystick_ | 500 | Two first-poll references finally bind |
| 0046e6a4 | sample_joystick_ | 548 | One float home shared by all six axes |
| 0046e8e8 | joystick_available_ | 32 | Shared initialized data |
| 0046e908 | sample_mouse_ | 252 | Swap result and state declarations, confirm window fallback fields |
| 0046ebe8 | shutdown_direct_input_ | 125 | Shared device state and acquisition flag |
| 00430fc8 | setup_all_ob_ | 192 | Restore all inbound literal sites in the parser |

The joystick trace first diverged at `fst [ebp-2ch]` instead of `[ebp-24h]`. Reusing the round2b float outside SAMPLE_AXIS removed 15 differences. The mouse trace showed changed argument homes. The zero1 declaration order removed 91 differences including the apparent global discrepancy at 0046e9cf. The original fallback reads buttons at field 0046e9d0 and deltas at 0046e9da/e1, then clears both deltas. Window writes, coordinate subtraction and acquire/cleanup sites independently identify the five functional labels in `amend.json`. I corrected the mouse Release and clear to 0046ec41/48 and the keyboard property call to 0046ebb6.

The decisive peer was `init_direct_input_`. Its original 480 bytes became 484 with zero diagnostic differences. A chained-result trial produced 468 and misplaced the failure blocks. Of 43 distinct shapes through trial wk207, explicit failure labels for failed cooperative level, nested format/acquire checks and the success jump to keyboard setup restored the cold paths. I chose that natural control flow under D25a. The guard is the already confirmed `force_software` at 004922b0. All sites now place the 24 bytes at 0049227c and the 132-byte literal pool at 00497dd0. The two device GUIDs have exact SDK values in the PE and the DirectInputCreateA thunk jumps through import 0048f42c. Full sites and guards are in `amend.json`.

Only two fields still prevent STRICT for that peer. The following original descriptor words are hexadecimal. Each ends in a pointer to its object table.

| Field | Role | Target | Six DWORDs |
| --- | --- | --- | --- |
| 0046eb28 | c_dfDIMouse | 00484b40 | 18 10 2 10 7 00484ad0 |
| 0046eb62 | c_dfDIKeyboard | 00485b60 | 18 10 2 100 100 00484b60 |

Both have distinctive SDK layouts and use sites. Both are in AUTO. `symbols.check_target` accepts data only in the file-backed DGROUP or .bss range. I withheld them. A reviewed way to represent these library descriptors would be the most direct next step for 484 bytes.

For `setup_one_ob_`, the Mac traceback at +0004efb4 supports the parser identity. The triangle pointer now skips the count and the cursor advances once over count plus records. Trial sy60 preserved the assert line and restored CONST fields 00430d9a, 00430da2, 00430eea, 00430f58 and 00430fa0. Together with 0043105d these place 115 bytes at 00496108. The parser improved from 720 to 724 of 728 bytes and from 349 to 115 differences. The oracle computes four times the vertex count minus the count before scaling, and uses a separate attachment load, OR and store. Count temporaries and typed walks changed reloads or introduced imul. An arithmetic probe hit the extent with 24 differences and was discarded. Four model compiles exhausted the available edits.

## Three withheld TUs

**Draw BSP.** The initialized eight zero bytes at 00490c68 are ambiguous when the differing reader is excluded. The zero1 identity for `force_edge_color` has three draw sites at 0040b8dd, 0040b8f8, 0040b909 and independent toggles at 00467da9/ba. `reverse_bsp_order` at 00490c80 selects opposite plane comparisons and child orders via 0040ba2f. These roles alone cannot place the object contribution. `draw_trilist_` needs three fields and `draw_bsp_node_` needs the flag plus eight reads of `dampobjlist` at 00490c6c.

The trace for `BSP_PlaceObjects_` shows the first argument saved at -3ch instead of -34h. The initial hypothesis was that capturing flags as a byte would recover the register test and the second list field. Trial bg36 did so. The later EDX absolute store cost an extra byte compared with EAX. Testing list pointers, split order, flag lifetime and distance temporaries gave bm7, the cleaned-up `leads/drawbsp.diff`. It restores the extent from 2,012 to 2,008. The four expected field addresses are 0040bdf8, 0040be27, 0040c11d and 0040c167. The final two still land at 0040c11e and 0040c168. Trial bl8 instead moved the second by three while aligning both late fields. The model tried 68 compiles. The repeated x87 sequences documented in research/helpers remain a structural lead. I found no basis for treating the entire function as assembly.

**Load menu.** The three `optload_finit_` path fields at 00428fd7, 00429009 and 0042905c all point to 0049525c. With both differing readers excluded they supply only one independent offset. I checked the zero1 proposals against the original relocation sites. `save_count` at 00491358 and `save_names` at 0049135c supply the count and nine-byte array for qsort (00428e36/4d/53). `save_status` at 00491360 is stored and tested at 0042955f/7c and cleared at 00429023. `save_luts` at 00491364 receives the palette allocation at 00428e2b and is consumed at 00428ff4. `previews` at 0049136c is walked in four-byte steps at 00428fc9/fe6 and indexed at 004296a7. These proposals remain outside the batch.

The two `open_load_` stride differences at 00428eb7/c0 reflect the exchange of a stride-eight dimension iterator and a stride-four preview iterator. Both increments are present. Changing the palette expression cut 150 differences to 136 in the lead but left 676 versus 672 bytes. Name-loop sentinel and backedge variants gave other layouts. I discarded a 672-byte probe with questionable cross-member pointer arithmetic. The v4 driver skipped this prior regmatch1 target, so direct structural trials covered it. `load_menu_` is 1,556 versus 1,577 bytes. The literal instruction at 00429393 moves forward 15 bytes while 00429707 moves back 21. The 53 model compiles did not restore both.

**Cylinder collision.** `cyl_pt_in_tri_` needs double 0.1 at 00493510, offset 40 of the 48-byte CONST pool. Only field 00409e07 remains after excluding both differing readers. D15 independence fails. The D39 BSS question is separate. A missing independent zero-start witness cannot be replaced with this function's own reads.

`cyl_bsp_coll_` has 632 of 660 bytes. The apparent global swap at 0040944d is a scheduling mismatch. Both stores to 004d4e34 and 004d4e70 occur. `cyl_bsp_coll_node_` has 1,560 versus 1,472 bytes and a 5ch frame instead of 58h. Its apparent operand differences coincide with pointer-based x87 sequences at 004096c9/0040973c and 004097eb/004098d8. The PC dot sequence at 004094b3 also expects address registers. Typed inline helpers with an output pointer still folded operands. The first extent rose to 640 but the diagnostic worsened from 348 to 351. The node stayed unchanged. WCC also emitted two unplaced helper bodies. The cylinder lead is a recorded negative experiment only. The v4 runs exhausted one edit and reached 106 compiles respectively.

## Pending-binding priorities on the original snapshot

`identities.json` maps all 78 originally pending STRICT consumers (130,841 bytes) to the 52 ranked targets in `tools/status.py`. It uses `verify.replay` and `status.summary` on the unmodified ledger. The rank uses bytes closed by that identity alone. Exposure overlaps. The guarded proposals are review-only. They neither change the measured gain nor assert new original symbol names.

| Selected targets | Sole bytes | Finding |
| --- | ---: | --- |
| tr_alcmd.c BSS | 103,868 | Withhold 00440bc8 and only +4 and +16 survive. All six +0 readers belong to that consumer. D39 fails. |
| damp_jumping | 3,784 | Competing chute interpretation in the PS crosswalk. Hold for the state transition. |
| mem.c BSS | 1,940 | Only one PUBLIC start. Interior heap fields do not supply a second. |
| gfx_rle.c BSS | 1,761 | One PUBLIC in four bytes. No approved span. |
| strikePath | 1,480 | Single direct witness 0043fb01. Downstream use is indirect. Hold under D40 B. |
| los2mat | 1,280 | D40 A, Mac signature and two cross products with normalization and nine outputs. |
| draw_diagnostic_lines | 872 | D40 A, separator scan and exact centered text layout. |
| CHUNK_CheckMoveAndChangeArenas | 552 | D40 B, independent CHUNK calls and three intersection tests with a common result slot. |
| CHUNK_GetBlit | 492 | D40 A, material lookup and lazy blit cache construction. |

The four proposals on the original snapshot account for 3,196 bytes. The file gives their exact instruction sites, provenance and guards. A repeat on the live tree stopped at the stale-input guard when unrelated source files changed. A clean replay on the saved 1,092-function baseline verified all 78 original consumers and 52 totals unchanged. The refresh_1092 section adds _rmstepmovie at 004861b0 (1,580 bytes), now 79 pending functions and 132,421 bytes. Its four simultaneous hypotheses each have zero sole bytes. At 1,092 the leading ranks and four proposals were unchanged.

The 1,102 snapshot then added two pending CHUNK functions and independently matched CHUNK_GetBlit. I archived that fourth proposal under `superseded_1102`. `refresh_1102` is an `objcert.replay` and `status.summary` ranking after that integration, with no D34 claim. It has 80 pending consumers and 57 identities. The three remaining proposals would close four consumers for 3,308 bytes. CHUNK_CheckMoveAndChangeArenas now accounts for 1,156 sole bytes including 004061d8. Its third user 00407774 needs two additional functions. These are potential binding closures for already STRICT functions, excluded from the six newly matched functions.


On the revised 1,101-function ledger the independent `objcert.replay` and `status.summary` run returned exactly the same 80 pending consumers (133,045 bytes), including their dependencies and all 57 ranked targets. `refresh_1101` references the identical full lists at `refresh_1102`. Both review-only and batch amendment sets passed separate guarded previews.
