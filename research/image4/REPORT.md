# image4 | MDKD3D whole-image diagnosis, 19 December 2026

**UNRESOLVED.** The playable PE has exactly 671,232 bytes. 83,126 agree at file offsets and 588,106 differ, including one GOG opcode. Placement dominates. The 577,004 paired AUTO bytes and 48,116 paired DGROUP bytes contain **zero unexplained changes outside fixups**. One eight-byte initialized range lacks a counterpart. No game was run, no PE patched and no acceptance gate invoked.

## Snapshot and reproduction

Run from the root with the pinned installations and extracted DX3 SDK. The lane scripts use the existing build functions and keep scratch under build/image4, including the 42-character WC11 cwd.

1. `python -B research/image4/build.py` invokes tools/image.py rebuild at current HEAD in place of its image2 revision, then tools/playbuild.py build on disk. It checks all src and play hashes across both builds.
2. `python -B research/image4/controls.py` relinks the working objects with the source-only command and runs four isolated controls. `python -B research/image4/report.py` reads both MAP tables, fresh objects, locked runtime archives and hash-checked images via pe.load.
3. These are snapshot-specific scripts. [summary.json](summary.json) records hashes, sections, experiments and revision 938eb6d815577e3d3aa52308b098b19fdccbbbc5. Concurrent edits continued after the build. Use the recorded hashes when replaying.

All 120 units compiled. The stock source-only diagnostic in r9oibob2d uses UNDEFSOK and has 205 undefined names. The working tree includes newer mem, message, optdispl and opthelp. Replacing just those four objects in live/ drops _msg, _display_row and _previous_mode. The heap gains a four-byte unreferenced suffix. The play tree already omits those three definitions.

The current **202 unresolved names** comprise 111 storage objects (82 BSS, 29 initialized), 81 aliases, one decoder endpoint and nine DX3 GUIDs. [undefined.csv](undefined.csv) records both lists and counts external uses in the playable link. UNDEFSOK output is unsuitable for execution.

The successful p/MDKD3D.EXE link uses DX3 and play/, no UNDEFSOK. WLINK reported 32 W1027 duplicates and two W1008 requests for LIBC and OLDNAMES from DINPUT .drectve. No foreign CRT was needed. D34's local movie header notes did not invalidate its order checks.

## Accounting

All corresponding section header records, raw offsets, sizes, flags and mapped extents agree. No overlay or file gap. Fixed offsets therefore give the same counts as section-relative comparison. For AUTO and DGROUP the last three columns use corresponding payloads at their own addresses, excluding unpaired ranges. Masking covers absolute and self-relative four-byte object fields and thunk operands. It conveys no STRICT credit.

| Region | File bytes | Fixed differences | Paired bytes | Paired differences | After masking |
|---|---:|---:|---:|---:|---:|
| Headers | 1,024 | 220 | | | |
| AUTO | 578,560 | 512,409 | 577,004 | 52,472 | 1 GOG |
| .idata | 3,584 | 0 | 3,584 | 0 | 0 |
| DGROUP | 48,640 | 40,614 | 48,116 | 1,304 | 0 |
| .bss | 0 | 0 | 1,043,134 virtual | | |
| .reloc | 39,424 | 34,863 | | | |
| Total file | 671,232 | 588,106 | | | |

[causes.json](causes.json) groups disjoint decimal [file offset, length] runs by cause. Replay verifies every differing byte exactly once. These are exclusive accounting assignments, not independent savings. A changed operand at its own position takes priority, then the displaced original span, then fill. For rel32 the larger endpoint movement wins ties in favor of the destination. Relocation words follow their original sites. Header and page structure are separate.

[regions.csv](regions.csv) decomposes every VA delta into origin, preceding paired order, width and unpaired space. Width is zero throughout. [gaps.csv](gaps.csv) completes both partitions, including extra linked objects. Alignment means the next recorded alignment predicts the gap. Zero gap means zero bytes without that proof. VAs are hexadecimal, lengths decimal.

[functions.csv](functions.csv) covers all 1,878 starts. [modules.csv](modules.csv) gives all 346 MAP ranks and AUTO totals, [contributions.csv](contributions.csv) the emitted segments and [references.csv](references.csv) both targets for all 25,885 paired fields. Counts in contribution rows apply to paired bytes only. Raw equality at different addresses can occur with unchanged relative distances.

## AUTO and runtime

| Inventory | Starts | Same VA | Equal at own VA | Both | Changed bytes |
|---|---:|---:|---:|---:|---:|
| Game functions | 1,170 | 172 | 168 | 35 | 49,033 |
| Assembly | 97 | 1 | 29 | 0 | 854 |
| Runtime | 502 | 0 | 267 | 0 | 1,702 |
| Import transfers | 109 | 0 | 109 | 0 | 0 |

All 1,169 game bodies other than WinMain agree after masking. MemError at 424540 differs only in two bytes of a relative field, with the same 16-byte extent. The image.py "open" tags reflect the snapshot ledger. This diagnostic leaves D58 and all existing proof classes intact.

D58 accounts for **only 402945**, B8 distributed versus E8 linked. The preserved displacement points at verify_cd (479160). playbuild redirects that field to play_disc_present (47f900), changing two more bytes. Its 12-byte helper and alignment move the transfer start from 48e138 in the historical-main control to 48e148, versus 48e13c expected.

Of 18,937 HIGHLOW and 6,948 rel32 pairs, 25,503 follow paired contributions and addends, 281 land at IAT slots and three use the YI end. The other 98 are the call above, 96 movie storage references and one decoder endpoint. All 566 DGROUP pointers are included. No residual target discrepancy under these pairings. The WLINK MAP contains 2,246 publics. The overlay supplies aliases through extra PUBDEFs in play-only object copies, with the views table excluded from the link. Catalog hypotheses and arithmetic matches remain conditional.

The movie_make_decoder_writable operand at 486104 binds to 47f8f8, **5,056 bytes past** the decoder end 47e538, covering the six appended units and gaps. Moving decoder_end immediately after mve_decode in a scratch link bound exactly to 47e538. The original decoder ends at the transfer boundary. Do not equate the current synthetic label with a real import.

AUTO has 1,556 zero bytes outside original pairs and 1,544 linked zeros plus the helper. Final fill shrinks 54 to 42. clip600 starts eight bytes earlier than the prevailing shift would predict. Its dword alignment consumes one byte after gf_text versus nine observed. masked_pixel restores paragraph alignment.

## Input order and libraries

The 114 frozen sources keep D34 input rank. Explicit FILE modules retain order, with three movie C members extracted separately. Six units follow by path. Evidence from original starts gives these insertions, never used to order the measured build.

| Unit | Oracle start | Linked start | Next affected unit |
|---|---|---|---|
| draw_effect | 40d6c0 | 47e540 | drawobj |
| loadbsp | 422900 | 47f450 | loading |
| processor | 42db70 | 47ea10 | ray_test |
| password_shift | 42e060 | 47e970 | readbin |
| setupob | 430cf0 | 47f560 | soundset |
| strikean | 4398f0 | 47ed00 | strmatch |

The downstream game shift grows from -1,072 to -5,056. This family accounts for 414,811 fixed differences including dependent fields and records. The order also moves strikean data and game constants. Earlier storage movement is cumulative. In particular the stream category includes the preceding shared-pool shift as well as late stream_light. See the delta columns for the individual contributions.

209 Watcom members appear, all 206 with D37 placements plus dosseg, _istricm and atoi. Wrapper identity and atoi/atol remain evidence questions. No extra strcmpi wrapper this time. The 48420e bridge comes from math387r/__mtherr. The 10 XI and 3 YI records retain order at 49b7fc and 49b838 versus 499be8 and 499c24.

The only game tolower user is password_shift. Its late request lets readcfg pull strtol first, deferring the 14-byte tolower past eight members. Moving only password_shift before readcfg puts tolower at 481547 before strtol and preserves .idata. No CRT source repair indicated.

OMF VGA and decoder total 25,912 bytes before the runtime. memset and the CRT entry move +25,936. COFF context is pulled first by the explicit reference. Then come DINPUT, setup and player. The oracle shows CRT, DINPUT, setup, VGA, player, context, decoder. Historical archive boundaries and section classes still need evidence.

.idata at 48f000 matches all 109 imports, 3,103 directory bytes and 481 fill bytes. DX3 mouse and keyboard tables in AUTO match after 261 pointers. The nine 16-byte GUIDs keep order. The old DX5 descriptor discrepancy is absent.

## Initialized and zero-fill storage

_DATA starts at 490004, but the first game contribution sprite_draw is 16 early. st3 groups otherwise scattered initializers at 493910. Decoder _DATA (6,464 bytes) moves 49a100 to 491fb0 ahead of CONST. Movie globals start in st4 at 493db4 instead of 499cc8. The 60-byte setup block also exists in COFF .data.

All 27,716 paired CONST, 60 CONST2 and 144 .rdata bytes agree at own positions. CONST starts 494b24 versus 492f18. The two build strings come from st3, with pointers corresponding to 4923e4/8. DGROUP excludes 148 alignment, 100 other zero, 268 tail and eight missing bytes on the original side. Linked extras are 305 repeated bytes including DROP, 155 zero gaps and 64 tail bytes.

**Missing 4900f0..4900f7.** Two floats 12582912 and 103079215104 follow the same 144-byte allocenm table in all three locked images. The pair is unique in each DGROUP. MDK95 has 21 FADD dword references to 499aac, each followed by FSTP qword, consistent with a 16.16 conversion bias. MDKD3D and 3DFX have no HIGHLOW target into the pair. Four bytes differ at fixed offsets. Investigate shared x87 storage between allocenm and chunks. Exact owner and first float use remain unproven.

.bss has 1,043,968 declared bytes from 49c000. [catalog.csv](catalog.csv) projects all 425 active BSS names (422 confirmed, three hypotheses) and 209 DGROUP names. Six BSS names keep their VA. [variables.csv](variables.csv) includes locals and hidden duplicates. Windows run to the next non-alias declaration or segment end and may contain fill. No catalog contradiction on directly paired declarations.

Only sprite_draw, main, 3d_sound and abortcon BSS contributions stay put. bni begins 12 early after the unowned word at 4d3a34 and two x87 scratch slots supplied late by st4. chunks rounds to -16. D39 proves individual consumers only.

memblock/control belong before streamer by address. The 367,900-byte st1 pool exactly spans 51a274..573f90 but links at 53f6a0 in another variable order. loading precedes streamer in the MAP, opposite the storage evidence. st2 conflates 501474 with config, state, player and font slots after loading. stream_light is absent from the state_scale/timer interval.

Movie BSS precedes CRT in st4 and follows it in the oracle, with many four-byte slots including byte variables. CRT BSS moves +2,524. Original BSS gaps total 834 including 492 final bytes. Linked gaps total 820 plus 14 repeated bytes. Unreferenced zero runs cannot establish types, omitted storage or alignment alone.

## Relocation stream and packaging

[relocations.csv](relocations.csv) pairs every original site. Physical intersection is 2,620 addresses, only 1,763 stationary by identity. 1,931 retain rank and 1,969 retain directory offset. Three extra sites are 493d20 (duplicate DROP pointer), 493fdc and 493fe8 (movie callbacks).

Original versus linked counts are 147/148 blocks, 71/80 ABSOLUTE pads, 39,192/39,224 directory bytes and 232/200 tail bytes. MAP module and object fixup order, descending transfer sites and per-page groups of 256 emitted last group first reproduce **every linked directory byte**. Sorting fails.

After undoing grouping, only mve_decode changes within-module section order, 376/396 code and 48/48 data ranks. Original runs descend, current MASM 6.00B order ascends. Investigate assembler record emission and library format before changing WLINK. No loader effect established for these permutations.

Both PE headers advertise 2.18. WLINK's "this is a PE executable" replaces "this is a Windows NT windowed executable". e_lfanew falls 128 to 112. Of 220 differences, 213 follow the stub and shift. Aligned headers differ only in four timestamp bytes, two CRT entry bytes (47974c to 47fc9c) and one relocation size byte. Stack reserve stays 80,000. Historical stub selection and timestamp provenance remain packaging questions.

## Recommended sequence

1. **Source cleanup.** [overlay.csv](overlay.csv) covers every play definition and view. Remove 37 duplicates against traverse (5), tr_bull (5), tr_damp (11), main (1) and mve_setup (15). Five silent ones are jump_speeds and jump_speeds_2 (interior views of jumprate and rjmprate), both slide slopes and slide_heading. st4 wins all 15 movie names, redirecting 85 player, six context and five setup references. Clean scratch removed these duplicates and 12 unused aliases, linked without W1027 and restored 18,937 sites. Directory still 39,220 bytes.
2. **Link safety and source closure.** Keep the decoder label adjacent until the verifier supports end symbols. Omit nocd for historical builds. Select DX3 GUID providers. Recover the 111 real definitions in evidenced groups and retain date/time metadata. Replace the remaining 81 aliases through shared declarations under the gate, including 17 already backed by src. Two are whole-object synonyms. No new storage for aliases.
3. **Order and evidence.** Review the six additions before revising D34. Resolve movie archive extraction, decoder segment placement, clip600 alignment and BSS inversions independently. Recheck all imports, D39 obligations, movie callback targets and paired sizes at each step. No body search is indicated by this measurement.
4. **Packaging last.** Reassess gap ownership, fixup order, stub and time after layout stabilizes. Padding, unreferenced copies, timestamp and relocation serialization have no demonstrated gameplay impact. Keep D58 separate. This static diagnostic cannot certify playability, unknown zero owners or historical tool identity.
