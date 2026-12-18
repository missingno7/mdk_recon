# MDKD3D whole-image diagnostic link

**UNRESOLVED.** WLINK produced a 646,144-byte PE from all 120 source units at the requested 1,240-function snapshot. Against 671,232 oracle bytes, **593,549** differ at raw file offsets including 25,088 absent bytes. **593,444** differ by section. Only .idata matches at its original file offset and VA. WLINK reported 612 undefined names. No executable was run, no input was patched and no acceptance is claimed.

## Reproduction and scope

Run `python -B tools/image.py` from the repository root. The script refreshes the CSV and JSON files here and prints a fresh directory under `build/image2`. Inspect `image.lnk`, `image.exe`, `image.map`, `image.log`, `sources.json` and the separate `trace.*` there. The reported run is `rzxesgm0e`. [summary.json](summary.json) records both SHA-256 hashes, inputs in compile order, header fields and totals. The primary is hash- and PE-lock-checked by `pe.load`.

- The tool snapshots initial HEAD `7879c0afdd54b97ab3207e0c1048253b3897c3d1` with git archive. Other lanes changed the working tree and advanced HEAD during the run. The snapshot contains 117 ledger TUs and three additional C files. All 120 appear in the MAP. The build uses ledger profiles or the pinned default for those three. It checks all shared snapshot headers at the original absolute include path. A newly added unused header is outside this revision.
- The build reuses D34's frozen 112-unit input ranking, DX spellings, /Zl, movie archive, library search and stack setting. It uses the snapshot's pinned MASM 6.00B decoder profile, appends the other eight units by path before library search and requests `_movie_open_context` to pull the third archive member. WLINK 11.0 uses `format windows nt`, verbose MAP and UNDEFSOK. Compilation is serial. The link has no synthetic objects, reserved extents, linker aliases, forced VAs or oracle-sorted additions.
- After linking, the tool checks the 112-unit trace against D34 for first requesters, ranks, libraries, hints and relative slots. The 120-unit link preserves the 109 import identities in sequence. Neither the primary nor the comparison maps supply linker inputs. D34's inherited order already encodes accepted source anchors. Historical order remains an inference.
- Two fresh builds with the same profiles gave identical sections. Only three timestamp bytes changed between builds `rdhsurnr0` and `rzxesgm0e`. Header counts and the candidate hash can vary with link time. Directory and size figures below are decimal, addresses hexadecimal.

## Measured byte accounting

Each view compares all bytes unmodified, counting a missing byte as different. The raw view uses the oracle's file boundaries. The section view starts each side at its own section offset. Both PE censuses have no gaps or overlay. [differences.csv](differences.csv) records disjoint mismatch runs with decimal oracle offsets, lengths, cause and view. There are 593,002 offsets in both views, 547 raw only and 442 section only.

| Region | Oracle file | Linked file | Raw differences | Section differences |
|---|---:|---:|---:|---:|
| Headers | 1,024 | 1,024 | 220 | 220 |
| AUTO | 578,560 | 578,560 | 512,355 | 512,355 |
| .idata | 3,584 | 3,584 | 0 | 0 |
| DGROUP | 48,640 | 43,520 | 41,976 | 42,001 |
| .bss | 0 | 0 | 0 | 0 |
| .reloc | 39,424 | 19,456 | 38,998 | 38,868 |
| **Total** | **671,232** | **646,144** | **593,549** | **593,444** |

For each section mismatch, first compare the oracle byte with the linked byte at its paired symbol and offset. Charge a differing or absent peer to content. Otherwise charge placement. Open bodies keep all internal changes together, including operands. Unpaired ranges have separate owners. For .reloc use the oracle record's site and for headers use corresponding fields. This priority avoids double counting. The raw view applies the same tags plus raw-offset-only differences. Blank table cells mean zero. A byte can depend on several repairs. The ranking measures affected bytes under this priority.

| Exclusive cause | Headers | AUTO | DGROUP | .reloc |
|---|---:|---:|---:|---:|
| DOS stub and e_lfanew / resulting PE shift | 37 + 160 | | | |
| Timestamp / entry / sizes and offsets | 4 + 2 + 17 | | | |
| Downstream game placement / appended units / early shift | | 359,693 + 4,022 + 532 | | |
| Runtime placement | | 43,740 | 3,145 | |
| Movie placement | | 30,612 | 6,207 | |
| SDK placement / different mouse flags | | 3,230 + 7 | | |
| Transfer placement | | 575 | | |
| CONST / other game data placement | | | 24,754 + 2,747 | |
| Undefined target in .bss | | 22,451 | 284 | 15,046 |
| Undefined target in DGROUP | | 4,452 | | 2,999 |
| Undefined transfer endpoint | | 3 | | 2 |
| Resolved absolute target in .bss | | 7,061 | 6 | |
| Resolved absolute target in DGROUP | | 9,211 | 526 | |
| Resolved absolute target in AUTO | | 1,501 | 400 | |
| Relative code displacement | | 8,035 | | |
| Open source bodies and their sites | | 16,080 | | 2,052 |
| Unpaired initialized ranges and their sites | | | 3,576 | 64 |
| Alignment and file fill | | 1,150 | 88 + 268 | 232 |
| Moved / stationary sites at different stream offsets | | | | 14,946 + 2,230 |
| Page headers / ABSOLUTE padding | | | | 1,159 + 138 |
| **Total** | **220** | **512,355** | **42,001** | **38,868** |

### Symbol and extent checks

- [symbols.csv](symbols.csv) covers all 1,807 MAP publics and 457 additional local definitions. For the MAP symbols, 153 positions match, 521 windows agree and 29 have both. The windows overlap the function view. Each mapped OMF or COFF definition was checked against its contribution base and object offset. Data windows end at the next distinct public or contribution end and may include padding. Four boundary markers have zero length. Absolute `__DOSseg__` has no PE location. [functions.csv](functions.csv) compares all 1,878 inventory starts. Local symbols use object offsets within their MAP contributions.
- Of 1,240 accepted starts, 167 have the original VA, 172 have identical bytes at their own VA and 28 have both. All 49,757 changed bytes across their 502,925-byte extents lie in fixup fields. Of 501 runtime starts, 242 have identical content and none the original VA. All 109 transfer encodings agree at their respective positions. The transfer start moved from 48e13c to 48df78. The import RVA remains 8f000 and raw offset 8d800.
- All 28 open starts have counterparts. 27 are in source and the remaining five-byte bridge at 48420e is supplied by `math387r/__mtherr` at 48a58e with two displacement bytes different. Its bytes count under runtime placement and relative code. Open extents total 21,315 versus 20,849 bytes, with 16,654 own-position differences. Only 485d40 agrees throughout, at another VA. WinMain differs at 248 bytes including the supplied GOG patch site 402945 (B8 versus E8). Nothing was excised.
- [pairs.csv](pairs.csv) partitions paired payloads, including prefixes, SDK tables, runtime members, COMDATs and transfer code. At own positions AUTO differs at 69,601 bytes and DGROUP at 1,219, counting unequal lengths. This separate comparison excludes unpaired space and the extra wrapper. Each resolved operand outside the 27 open bodies was checked against a paired destination, boundary or IAT slot, including relative origins and addends. No masked comparison earns equality.
- [gaps.csv](gaps.csv) completes both partitions. AUTO contains 577,004 paired oracle bytes and 1,556 zeros outside them. The link has 576,538 paired bytes, 2,017 zeros and a five-byte second jump wrapper. DGROUP has 43,067 paired bytes per side, 134 oracle alignment bytes, 268 oracle file fill and 5,171 bytes in 28 unmatched ranges (1,865 nonzero). Linked DGROUP has 453 bytes of zero slack. The largest unmatched DGROUP interval is 1,744 zeros from 490598. The date and time at 4994bc have pointers at 4923e4 and 4923e8.
- .bss has raw pointer zero. Declared zero-fill falls from **1,043,968 to 571,904** (472,064 short), the start falls from 49c000 to 49b000 and page extent from 1,044,480 to 573,440. All 58 paired contributions move. Both sides contain 571,297 paired bytes including 2,216 runtime bytes. Unpaired space is 472,671 versus 607 including alignment and tails. Equal zeros alone establish no owner.
- [undefined.csv](undefined.csv) records 612 W1028 names and 9,868 uses, including 29 relative calls. The MAP and fixups distinguish 18 same-name local uses with real relocations. Of the 612, 392 point to .bss, 180 to DGROUP and one to AUTO by catalog or paired operand. The other 39 occur only in open bodies. Twenty-five data addresses land inside paired storage. For example, `_g_frame_dt` has 106 uses at an address in timer's paired _DATA. Check visibility and aliases before adding storage.
- The relocation directory shrinks from 39,192 to 19,384 bytes, 147 to 143 blocks and 71 to 60 ABSOLUTE entries. HIGHLOW falls from 18,937 to 9,060. Of these, 1,162 stay at the same paired site and 7,563 move. Lost sites comprise 9,138 undefined operands and 32 unpaired data sites. Open bodies have 1,042 versus 335 sites, a net loss of 707. This accounts for the full 9,877-site decline. Raw site intersection is 1,539, including coincident addresses. DGROUP shrinkage advances the .reloc file offset by 5,120.
- The stub text changes from "Windows NT windowed" to "PE", moving the PE signature from 80 to 70. Both linker fields read 2.18, both checksums are zero and both stack reserves are 80,000. The entry changes from 47974c to 47fac4. SizeOfImage falls from 1,724,416 to 1,228,800.

## Inferred causes and dependencies

Ten largest section charges grouped by remedy, including each undefined target's relocation entries. Placement estimates require earlier lengths and alignment to be right as well. In `pairs.csv` the VA delta equals section-origin change plus the change in preceding paired payload at original lengths, preceding size changes in link order and the net change in gaps. This arithmetic uses the MAP after linking.

| Rank | Affected bytes | Evidence and dependency |
|---:|---:|---|
| 1 | 363,715 | Game order and downstream displacement. The eight additions represent 5,836 original code bytes. Moving draw_effect out of line first puts drawobj 1,072 bytes early. At tcmd_alien the shift is -5,836 order, -224 earlier lengths and -68 spacing. The earlier four-byte ENDLEV shortfall affects 532 separate bytes before realignment. |
| 2 | 43,740 | Runtime code placement. The VGA and decoder OMF code contribute 25,912 bytes ahead of the runtime. memset moves from 4793c0 to 47f738 after -466 in lengths and +18 spacing. The internal order changes too. For example, tolower moves +27,154. |
| 3 | 37,781 | Undefined .bss references and lost entries. 7,619 aligned operands lack a target. The gap 51a274-573f90 spans 367,900 bytes with 110 catalog bases and 4,264 uses. A further 89,728 bytes lie at 583620-5994a0. |
| 4 | 30,612 | Movie code placement. WLINK groups OMF _TEXT ahead of COFF .text. Decoder starts at 477b98 instead of 487c2c. Forcing context extracts it first among the movie members. Setup moves +26,768. |
| 5 | 24,754 | CONST placement. First CONST at 4937bc versus 492f18 follows 6,464 bytes of early decoder data less 4,252 net gap bytes. CONST2 remains 2,028 late. Fix initialized contributors and group order together. |
| 6 | 18,132 | Open source bodies and relocation entries. DAMP_ControlSnowBoard, check_connect and calc_camera alone differ by 4,393, 3,081 and 2,414 bytes at their own starts. Eleven size deltas total -466. See the `open` group in [functions.csv](functions.csv) for every size and content count. Transfer code ends up 452 early after +14 other bytes. |
| 7 | 17,176 | Relocation stream displacement for surviving entries. Both site movement and missing earlier records change later offsets. Recompute after fixing symbols and layout. |
| 8 | 9,737 | Absolute DGROUP operands. 4,923 paired address fields resolve into initialized contributions whose positions depend on missing data and segment order. |
| 9 | 8,035 | Relative code fields. The 6,657 paired displacements depend on both endpoints. Moving both equally preserves the distance. |
| 10 | 7,451 | Undefined initialized references and lost entries. The SDK tables alone need 259 GUID pointers, including 256 keyboard entries. Seven additional mouse descriptor flag bytes differ outside fixups. |

### Limits and negative controls

The 27 open source pairings use ledger names, TU evidence and COFF slots. The 45-byte processor CONST appears once at 495934. Its ownership, three unused RETs, SDK table identities and some padding boundaries are inferences. D37 leaves wrapper aliases ambiguous. The selected `_stricmp_` wrapper agrees with 4793e0 while `strcmpi_` at 481a18 differs in four bytes against that alternative identity. The extra five bytes are counted once on the link side. Historical archive boundaries, exact SDK version and owners of the unpaired data remain unresolved.

An initial snapshot include path changed setup_one_ob by -16 bytes and tr_alcmd's total by +4. The original verified include path restored the accepted extents. A relative path of equal character count did not. A runtime windows directive kept the short stub. Changing subsystem version to 4.0 also failed to restore it. Truncated OMF inputs and a MAP PUBLIC shifted by one byte were rejected. A separate replay of all runs against direct byte comparisons found no missing or duplicated offsets in either view.

## Proposed first work

1. Recover independent ordering evidence for the eight additions and movie archive split. Check the first shift at drawobj and the runtime boundary on every relink. Keep the 109-import sequence as a regression check.
2. Resolve high-use data owners and aliases, starting with _damp_loc (1,904 uses), _camera (781) and the existing timer storage. Restore missing initialized ranges and separate the decoder's `_DATA`. Check .bss order independently, especially streamer and loading.
3. Close the size-changing open bodies, starting with calc_camera (-144), processor_type (-92) and traversal_load (-84). Relink before assessing residual runtime order, relocation blocks or header metadata.

