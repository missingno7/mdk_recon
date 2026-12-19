# MDKD3D layout dry run

The staged playable link differs from the locked primary in **142,694 of 671,232 bytes**, down from 592,033. All 1,117 game starts before the CRT and all 20 GAMEVARS addresses are now at their original VAs. The whole executable remains **UNRESOLVED**. The only section certificate is D34 for `.idata`.

## Handoff and reproduction

The base is `8fac2958d13f7e0862eb4e79a2bff61e27009b84` ([D63 tables integration](../tables/REPORT.md)), ledger `892bd7c11ea92ed0cc07d0042936af97d142ce121987db06ff68c241120d39a7`. [The candidate manifest](../../candidates/layout/manifest.json) lists 19 full copies with old and new SHA-256 values and two deletions, `play/st1.c` and `play/st2.c`. The symbol catalog and recovery ledger in the bundle are proposals for this exact base. The supervisor owns review and integration. This lane made no commits, publications or changes to canonical inputs. Apply the two manifest deletions with the replacements. The source definitions make both old files obsolete.

Run `python -B research/layout/dry_run.py` from the repository root with the installed pinned tools and extracted DX3 SDK. The script sets `MDK_SCRATCH=build/layout`, checks the base hashes and stages only under `build/layout/tree`. Two independent Python processes use the original and staged tool paths. They each run `baseline.snapshot()` through the real `verify.replay()`, including fresh D34, D32, D37 and D39 checks, then run `playbuild.build()` without UNDEFSOK. The second process also reconstructs the changed ledger entries with `promote.prepare`, checks the retired sites, audits the linked PE and relinks controls. Neither EXE runs. The compiler retains its 42-character working directory and the unchanged shared header path. Run `python -B research/layout/tests.py` on that staged copy for the 25 targeted controls.

[Summary](summary.json) records the comparison. The script regenerates it in `build/layout/summary.json` and the three CSVs in `build/layout/after-link/`. The diagnostic [MAP comparison](map.csv) gives oracle VA, linked VA, signed delta, length and raw differences at paired locations. It uses the two MAP tables and the image4 object and archive pairing method, with old overlay assumptions removed. The original addresses come from locked inventory, ledger records, the catalog and existing image research. No candidate bytes provide expected content.

## Gate results

| Scope | Before | Staged |
|---|---:|---:|
| Game and assembly STRICT | 1,266 / 523,379 B | 1,266 / 523,379 B |
| Closed | 1,197 | 1,201 |
| Pending binding | 69 / 127,372 B | 65 / 126,801 B |
| D39 discharges / placements | 278 / 41 | 285 / 42 |
| OBJECT_STRICT / SEGMENT_STRICT | 21 / 3 | 21 / 3 |
| Runtime STRICT | 307 / 37,988 B | 307 / 37,988 B |
| Runtime RELOC_NORMALIZED | 3 / 262 B | 3 / 262 B |
| SECTION_STRICT | 3,584 B | 3,584 B |
| Thunks and targets, separate | 109 / 654 B | 109 / 654 B |

`baseline.compare()` reports zero losses. The four newly closed consumers are `loading_draw_`, `loading_update_one_`, `CopyProgress_` and `STREAMER_InitStreamers_`. The seven new D39 records protect previously closed font readers. Of the 278 old records, 269 are identical and nine loadmats records change only the source digest and alignment. All old witnesses, extents and consumers survive. The D32 records and the full runtime ledger are identical.

## Proposed decision for supervisor review

### D34 order

Preserve the relative order and frozen fields of all 114 existing inputs. Insert seven Watcom inputs in the following zero-based FILE positions. The last two columns compare each correct address with the result of swapping that unit with its successor. Each deliberately wrong link still reproduces all 3,584 import bytes. The MAP establishes the distinction.

| Rank | Unit | Successor | Correct VA | Swapped VA |
|---:|---|---|---|---|
| 17 | draw_effect | drawobj | 0040d6c0 | 0040e2f0 |
| 27 | gamevars, first BSS public | fade | 00501474 | 00501480 |
| 46 | loadbsp | loading | 00422900 | 00422af0 |
| 71 | processor | ray_test | 0042db70 | 0042dd70 |
| 73 | password_shift | readbin | 0042e060 | 0042e570 |
| 78 | setupob | soundset | 00430cf0 | 00431760 |
| 84 | strikean | strmatch | 004398f0 | 004399d0 |

For GAMEVARS, `storage_only` marks `first=004148a8` as the **exclusive end of findhit**, an ordering key only. No code VA or function is assigned. The initial trial immediately before gf_text was 12 bytes late. WLINK aligns even fade's empty BSS segment to 16. The four bytes at 00501470 from findhit put GAMEVARS immediately after it and before fade. The last input remains mve_decode. D54's wrapper and span move to ranks 30 and 35.

The new input digest is `89c3d4e9956eb84748343486fcaa7b01037735b22ddd37128f93e9029f815a3d`. Only the digest and first-module ranks change in `order.json`. The seven insertions predict +3 for optperf and +7 for later requesters. The first attempt failed the frozen comparison on 12 ranks. Comparing the complete trace MAPs shows one additional permutation. The password shift requests tolower ahead of readcfg's strtol. In the D34 trace, tolower goes from rank 186 to 157, before old ranks 150 through 185. Thus 12 first uses move by +8, 96 by +7 and one by +3. The script checks this transformation independently of the new link. D34a through D34d comparisons are intact, including both diagnostic movie-header notices. All 109 first identities, external indices, targets, libraries and DLL order survive. The scoped link retains transfer 0048e13c and matches the 3,103 directory and 481 fill bytes and all 654 transfer bytes.

### Shared storage and D39

[GAMEVARS evidence](gamevars.csv) records the 20 starts, sizes, relative offsets and direct HIGHLOW counts for MDKD3D, MDK95 and MDK3DFX. Each build references every start. The primary contribution is 4-aligned, spans [00501474,00574413) and ends with the packed player. Both siblings have a 670-byte config instead of 682, shifting only the last two starts by 12. This supports the layout. The PC unit name, grouping, exact historical inputs and include order are inferred from the layout and PS1 GAMEVARS.CPP. Omitting the early declaration of stream keeps the 470,943-byte size but moves stream to offset zero.

A data-only input cannot be an empty accepted code TU. Keep the 120 code TUs and D32 membership intact. The proposed `object_data.py` change recompiles the pinned unit during full D39, reserves it against all game and runtime contributions and inserts a storage step after findhit in the BSS walk. It requires pure unbacked BSS, no fixups, exactly 20 unique globals at confirmed addresses and a direct STRICT witness to each start. The field check sees 5,524 references from 390 STRICT readers, including 520 references to starts. No D39 discharges, object certificate, bytes or code membership accrue to GAMEVARS itself. Negative tests reject either former reservation, an offset change and duplicate ownership.

Retire the 36-byte loading and 101,632-byte streamers reservations and their old inversion exceptions together. All 26 and five old local HIGHLOW sites respectively reappear as resolved externals with the same oracle targets. Loading was confirmed. The only proposed catalog amendment changes streamers from label to confirmed at 00501574, retaining its provenance and prior record. The clear size of 18d00 hex, 63 links at stride 634 hex followed by a null in the 64th entry, free-list assignment, PS1 name and sibling placement support D40 identity independently of file ownership.

The three font pointers now live in gf_text. Distinct offset-zero and peer references survive each reader exclusion. D47 Windows type visibility in gfx_rle and loadmats puts screen at 00574430 and materials at 0057ec10. The latter preserves the line numbers used by memory diagnostics. The same 16-byte alignment in bni restores archive at 004d3a40 and the downstream pool base. The interval after selection remains unclaimed. The two x87 scratch values at 004d3a38 and 004d3a3c are still supplied late in st4. See [the cross-build evidence](../round7/r7align/REPORT.md).

The sole 56-byte stream light material occupies 0057f870 between state_scale and timer. I grouped it with streamer rendering data as an inferred shared definition. All nine references come from stream.c. Defining it there instead made four closed functions depend on a single PUBLIC and would fail the zero-loss requirement. The streamer contribution has no claiming D15 record, receives no placement credit and consumes its real size in the D39 minimum walk. The interval stays open. The empty strikean BSS segment aligns timer to 0057f8b0. A timer.c video header trial produced two profile_display variants in 40 builds and failed a fresh replay. A smaller type include was also unstable. Both edits were dropped.

The assembly-only clip600 contribution previously started at 004160b8. Declaring its paragraph alignment before the flat model reopens the segment puts it at 004160c0, with its original 416 bytes and FLAT fixup. Segment forms without the flat model produced 415 or 417 bytes or an unsupported frame. Reopening with a conflicting alignment after the model timed out. No filler or instruction changed.

## Overlay, native build and image limits

Removed the 37 duplicate definitions from image4, including the five silent ones, and 12 unused views. During the first dry run the supervisor added seven initialized definitions to the source. The hash guard detected the change. I rebased the proposal and removed five further duplicates from play. The port now omits the same five definitions (`level_order`, `haze_blend`, `fall_intro_view`, `fall_world_up`, `mortar_frames`). The other two definitions in allocenm now account for the previously unpaired eight initialized bytes. st1 and st2 have no remaining definitions. The port now compiles GAMEVARS, gf_text and streamer directly without new conditional code. Native storage also loses both unused jump arrays and the three slide variables already supplied by tr_damp. Its remaining initializers have no common accepted source owner. The native build has no dependency on play, research or Watcom. MinGW CMake with SDL3 and `MDK_WERROR=ON` built the application. All four data-free CTest tests passed. No original data or executable was run.

[Overlay inventory](overlay.csv) gives a reason and consumers per retained item. Of 86 storage definitions, 84 have active references and two retain the original date and time metadata. The 81 views have 289 live uses. Two are whole-object spelling aliases and the others are member addresses. The first cleanup accidentally removed glass.h, which still supplies RGBQUAD. Restoring it allowed the palette view to compile. The decoder endpoint now equals the actual linked decoder end at 0047f8f8. The helper is used only by the playable path. An additional historical-main link omits it, preserves the verify_cd displacement and differs in 143,305 bytes.

| File region | Before | Staged |
|---|---:|---:|
| Headers | 219 | 219 |
| AUTO | 512,371 | 96,874 |
| .idata | 0 | 0 |
| DGROUP | 40,713 | 40,477 |
| .reloc | 38,218 | 5,124 |
| Extra file bytes | 512 | 0 |
| Total differing | 592,033 | 142,694 |

The final end-to-end run reduced the raw difference by **449,339 bytes**. An earlier D63 run measured 592,034 and 142,695, the same reduction. The staged images differed only in the COFF timestamp at file offsets 120 through 122, with one more byte matching the oracle on the final run. All counts include headers.

The pre-D63 image4 baseline and our first independent run before the tables integration both differed in 588,106 bytes. With the layout changes on that same base, 142,670 differed and pending bindings fell from 72 to 68. A second unmodified link differed in 589,172 bytes. Watcom sometimes generated a 1,076-byte STREAM_Draw_ instead of its accepted 1,040 bytes. Relinking only that one unchanged source object from the staged build reproduced the 588,106 count. Both baseline links had 18,940 relocations. The [first control](stream-control-initial.json) records the function hashes. Run `python -B research/layout/stream_control.py` after the dry run for the same isolation check on the current base. It links a separate diagnostic and never contributes to verification.

The D63 tables plus the old play copies grow the baseline DGROUP raw size from 48,640 to 49,152 bytes. The unmodified file has 671,744 bytes. This table counts differences at fixed oracle file offsets. The 591,521 differences within the original extent include the shifted relocation data. The 512 extra file bytes count once, bringing the total to 592,033. The staged file restores the 671,232-byte extent and every original section header record. The [current control](stream-control.json) reproduced the baseline count with the same 1,040-byte STREAM_Draw_ in both builds. W1027 falls from 37 to zero. Two W1008 DINPUT requests for LIBC and OLDNAMES remain.

The 345 modules and 2,231 MAP publics reconcile with the staged objects. Of 67 src BSS contributions, 66 start at the expected VA. d3d_init is four bytes early at 00581e94. The gap lacks an evidenced owner. No padding was added.

The comparison accounts for all 18,937 HIGHLOW and 6,948 relative fields. Of 25,885 bindings, 25,599 follow the paired objects, 281 are IAT references, three use the YI end, one uses the decoder endpoint and one is the playable redirect. Across 577,004 paired AUTO and 48,124 paired DGROUP bytes the sole difference outside fields is D58 at 00402945. This diagnostic grants no STRICT credit. CRT and movie order, scattered initializers, movie and runtime storage, transfer placement, relocation order and header packaging remain open. The playable transfer is 0048e148 and the historical control gives 0048e138.

All 25 targeted tests passed, covering D54 order, BSS proof, initialized tables and imports. Each changed accepted unit produced a single variant over 120 builds. The GAMEVARS checks included its PUBLIC offsets. The three remaining changed play sources each gave a single variant over 40 builds.
