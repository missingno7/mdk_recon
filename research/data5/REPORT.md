# data5 | Storage for MemError_ and write_palette_

**Scratch only.** Both added functions are STRICT and closed on 1480ab0, ledger 59aa9d21. No publication or new object claim.
[Joint replay](joint.json) retained 1,257 prior functions, added 436 bytes and reached 236 D39 records, up from 199. No withdrawal.
[Ready copies](ready.json) use candidates/data5/ready/00424540.c and 0047070c.c. The same whole files and all companions are in candidates/data5 with slashes in the original path replaced by underscores.
Use the scratch review from build/p4/d51/mem_entry.json for 00424540. The final proposal adds no catalog hypotheses, indexed exceptions or boundary edits.

| Live replay | Functions STRICT | D39 | Effect |
|---|---:|---:|---|
| [Baseline](baseline.json) | 1,257 | 199 | Prior gate |
| [MemError alone](held_mem.json) | 1,258 before refusal | 194 | +1,568 after rounding. Five optsave losses starting at 0042b4d0 |
| [Data4 reproduction](replica.json) | 1,258 | 230 | Twelve files, external msg |
| [Memory and nine menus](mem.json) | 1,258 | 230 | All old D39 records identical. MemError_ score 0, 16 bytes, one call, no heap use |
| [Held write alone](held_palette.json) | 1,258 before refusal | 197 | +1,560. Window loses 0046fc94 and 0046ffec |
| [Palette storage alone](palette_only.json) | 1,258 | 199 | Window retained. +4 before execute vetoes all six palette discharges |
| [With execute alignment](window_omitted.json) | 1,258 | 205 | Same six gains without accounting for the font |
| [Palette, execute, window](palette.json) | 1,258 | 205 | write_palette_ score 0, 420 bytes, six resolved fields. Two window sizes and hashes refreshed |

The initial HEAD was 1499cdb, ledger ff436e72. Only the two locally changed peers used Git copies checked against that ledger.
[Original twelve](head_replica.json) reproduced 1,258 / 230. [Dropping HUD and traversal](head_mem10.json) retained 230. [Both final proposals](head_joint.json) gave 1,258 / 236.
After traversal landed I repeated the checks on live sources. HUD already equals data4 and traversal differs by a comment. Neither is required here.
[Closure differences](closure.json) matter. Seven prior STRICT functions in optdispl, opthelp and optmenu change from closed to pending-binding.
Each file has only one BSS PUBLIC. The remaining +144 also vetoes mem and optdispl. No saved D39 consumer is among those seven.
The independent downstream execute-to-device +8 and device-to-init +4 vetoes already existed. No claim is made for those intervals.

## Memory through optsave

Addresses are hex, sizes and offsets decimal. [Definitions](definitions.csv) lists every PUBDEF in order with measured sizeof, alignment, rank, bucket and prior sibling labels.
[Reader sites](sites.csv) covers all 586 HIGHLOWs in 0057ec48..0057f2b0 and 00581800..00581e38, end exclusive.
527 agree with fresh D39 fields. The 58 external msg references and 004028bb in the open main function have no D39 credit.
The nine menu sources reproduce the [data2 patch](../data2/mem.patch) hashes. The local names joy_column, mouse_col and total_frames stand for joy_button, mouse_column and frame_total in the catalog.
Their declaration groups and name buckets reproduce the observed order. The original names and the grouping of the four fields in saved remain inferred. [Prior independent port and reader evidence](../data2/REPORT.md) supplies the roles below.

| Unit | Base | Bytes | Support for emitted order and types |
|---|---|---:|---|
| mem | 0057ec48 | 72 | 62 fields, seven four-byte counters and Packet root at +28. Allocation adds 40 at 00424b9b, stores line at +36 and returns +40. Separate unknown at +68 |
| memblock | | 0 | Existing MEMBLOCK at 00501474, outside the interval. No second allocation |
| message | 0057ec90 | 144 external | PS1 unit 30 and both Mac builds support two 36-byte lines, type, count, two timers, two indices and four 12-byte MQs. PC masks indices with 3 |
| optdispl | 0057ed20 | 4 | display_row indexes the three display choices, 14 fields |
| opthelp | 0057ed30 | 4 | previous_mode saved as a dword at 00425e9b, low byte restored |
| options | 0057ed40 | 1128 | Movie has 260-byte filename and five final handlers, 1112 total. Level, skip release, resume test and float fade identify the four trailing words |
| optkey | 0057f1a8 | 8 | Capture flag then selection, also paired in Mac keyboard code and both Windows siblings |
| optjoy | 0057f1b0 | 53 | 32-byte live copy with six axes. Column, axis cap, saved joyon, row, button cap and byte limit repeat in both siblings |
| optload | 0057f1f0 | 76 | Six width/height pairs at stride eight. previewSave receives level, health, deaths and state addresses at 0042953b..0042954a. Mouse flag, last row and unsigned repeat timer follow |
| optmenu | 0057f240 | 4 | menu_row controls navigation and highlighting, 17 fields and Mac selection at +2df4 |
| optmouse | 0057f244 | 16 | Column, three axes, row, four buttons. open_mouse and navigation distinguish them in both siblings |
| optperf | 0057f260 | 80 | 56-byte matdef including texture pointer. Pause, frame count, allocation, elapsed and total floats, done flag. DirectDraw and material use support D47 |
| optsave | 0057f2b0 | 28 | Existing seven words. All five saved discharges retained |

[Five PE scans](siblings.json) verify the allocator evidence independently of the D3D gap. The 68-byte end is already 16-aligned in MDK95 and eight-aligned in DEM95.
The next record starts four bytes later, at 0054b7a4 and 0053672c. 3DFX moves msg elsewhere and puts the GIF accumulator at 00539878, again heap +72.
The only displacement inside the word in each image is at +71. The index is incremented before the store, including 0041852b in 3DFX and 00425802 in D3D.
3DFX has a live loadmto word immediately before its own msg. Together with [data4's DOS comparisons](../data4/REPORT.md) this supports an unused allocator-side DWORD.
unknown_after_heap is a placeholder. Its owner, name and type are unproved. No extra Packet field or message prefix was inferred.

**Unresolved placement.** [Order tests](order.json) compile an ordinary local MESSAGES msg. All 58 signed targets agree, including msg minus one at 00425806.
D15/D17 refuses that site and the three local readers become RELOC_NORMALIZED. D39 independently rejects the offset. The delivered combination keeps the accepted extern.
Only a conditional bss_order walk with the catalog base and measured 144-byte SEGDEF has zero excess throughout. Omitting the placeholder leaves +4 there.
Each omitted menu contribution leaves +8 to +1,140. Five queue entries overshoot by 16. Three fit the rounding but cannot serve index 3.

## Palette and adjacent storage

* **window.c** ends with text_font at 00581818. GDI32 CreateFontA returns EAX at 004740db and 004740e8 stores it. The same store follows the two handles in MDK95 and both demos.
  DEM3D keeps that slot at 00535ff8 even with palette moved to 005377f0. 3DFX has neither the import nor that store. The owner is inferred. Alignment alone would hide its omission.
* **palette.c** starts at 00581820 after four alignment bytes. [Retail and demo instructions](palette.csv) show count then start, reset together and set to 256 and 0 for a second update.
  The paired range is inferred. Two independent ints sort after the arrays. The pair, RGBQUAD array and remap array all have size rank five. dirty hashes to 44 before palette_rgb at 210.
  The remap first appears earlier in mdk.h. The four-byte callback has rank four. [Prefix probes](phase.json) and fresh PUBDEFs support this order.
* 00470afe..00470b24 reads 256 RGBQUADs at 00581828 with stride four. 00404827..00404840 preincrements by two through 512, reading words from 00581c28 via remap minus two.
  That displacement is internal offset 1030 and supplies no independent anchor. 0047408f and 0047429c install pack_rgb565 and pack_rgb555 at 00581e28. Five indirect calls include stream and both write paths.
  DEM3D repeats all four starts at 005377f0, 005377f8, 00537bf8 and 00537df8. Retail has 28 own and 50 external fields. direct_draw_palette remains initialized in ddraw.c.
* **d3d_execute.c** uses Windows renderer and COM types. D47 win_types.h raises its alignment from four to 16. The 1548-byte palette ends at 00581e2c. No extra variable is needed.
  00470de0 and 00470de6 clear the two execute counters at 00581e34 and 00581e30. The demo also ends its palette four bytes short of a 16-byte boundary. The original header split is unknown.

## Natural alternatives, mechanical steering and semantic controls

* [Scores](scores.json) include members.py on the original and proposed files. Pairing dirty fields alone moves set_palette_range_ from 0 to 358.
  [2,064 spelling tests](forms.json) found 48 zero scores. Plain assignments after the pack call preserve all three reads and remove the inferred shared channel temporaries.
* [bsearch_min.py](reduction.json) retained those three direct stores and left two unused locals, removed by hand. The held write body reduced unchanged. No mechanical form was kept.
* [Rejected controls](controls.json) include a larger Packet, swapped counters, five previews, swapped save outputs, shortened RGB arrays and exchanged dirty fields.
  The last two classes conflict at 0040482f and 004708c0. [Other trials](experiments.json) include the failed direct scalar layout. No semantic change proposed.
* [Stability](stable.json) ran tools/stable.py 120 times per file with two jobs. Each produced one variant. Compiler hashes were checked before and after each run group.
  A duplicate tentative declaration in an early memory probe was removed. Stability and all affected final gates were repeated.
  The joint gate recompiled all sources, retained 117 prior functions / 35,892 bytes in the 13 changed files and checked owned prefixes too. All `__LINE__` sites stayed fixed.
  Scratch drivers live in build/data5. Run `python -B build/data5/verify.py mem palette joint` at repo root. Only the review path and scratch directories are redirected.
