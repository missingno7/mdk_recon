# Macintosh MDK evidence for MDKD3D

The two Mac applications contain **889 named PowerPC bodies each**, with 881 encoded parameter lists and 41 named types. Their name sequences agree exactly. The disc identifies itself as **1.0.1 OEM** in the application resource fork. There is no verified 1.0 application in this comparison.

[pc_names.csv](pc_names.csv) proposes 804 distinct PC entries across 75 PC translation units (TUs). Of these, 465 have no entry in the supplied PS1 crosswalk. Start with the shared strings and callers in the evidence column. The signature belongs to the Mac function. **All PC transfers are hypotheses.** This research gives no STRICT, RELOC_NORMALIZED or EQUIVALENT result. PC identity and ABI remain UNRESOLVED for purposes of this experiment. Nothing here changes an existing proof or canonical input.

## Reproduction and provenance

Run from the repository root with the pre-extracted update and Toast image. Python 3.10+ standard library only. Keep assertions enabled. No Mac code was executed. The scripts use isolated mode and add only their own trusted research directory to the import path.

```powershell
python -I -B research/mac/disc.py
python -I -B research/mac/pef.py
python -I -B research/mac/publish.py
python -I -B research/mac/verify.py
```

| Command | Observed result |
|---|---|
| disc.py | Two APM entries, 120 files, 20 folders plus root, 19 selected files |
| pef.py | Update 455,048 and CD 455,044 bytes in named bodies, 889 tables apiece |
| publish.py | 804 PC proposals, 643 high, 149 medium, 12 low |
| verify.py | Verified fork hashes, both section partitions and names, rejected malformed test inputs, checked one-to-one pairs and all DB differences |

[inputs.csv](inputs.csv) records the inputs and SHA-256 values. The two SIT hashes and the primary EXE hash were checked against config/asset_hashes.json. The extracted inputs came from the supplied unar output, without repeating archive extraction. [pef.json](pef.json) records the exact data and resource file hashes, section sizes, loader and entry vector. The Toast image SHA-256 is `a7de1fac8928d584e5cad7143d7760252e18676981e9afd0946a508fe155b028`. The update data fork starts with hash `936cdc9f5f7e1e1d`, the CD data fork with `922ca8b533d0d8b7`.

The live symbol DB changed during research. [db_snapshot.csv](db_snapshot.csv) freezes the names and statuses used for this comparison, keyed by PC VA. The exact DB hash is in inputs.csv. Rerunning publish.py updates all PC tables against the then-current DB. A later DB change produces a warning in verify.py.

## Verified Mac observations

### Disc and resources

[partitions.csv](partitions.csv) places the Apple_HFS partition at sector 36, length 488,048 sectors of 512 bytes. Its volume header at partition +1024 is H+ version 4, with 4,096-byte allocation blocks. The reader traverses the catalog B-tree leaf chain, checks record offsets, backlinks, header counts and parent chains, and reads both forks from inline extents. All forks fit. Classic HFS, wrapper volumes and overflow extents are outside this reader's tested scope.

[volume.csv](volume.csv) lists every path, Finder type/creator, both lengths and hashes, and the extraction decision. Under extracted/mac/cd/ the numeric prefix is the catalog ID. The three executable files are 22_DrawSprocketLib (68K and PowerPC fragments), 44_InstallMDK and 45_MacMDK, with raw .rsrc sidecars. The other 16 selections are text candidates including readmes and HMISETUP.INI. Finder TEXT also labels large binary level assets. The initial type-only selection was too broad. The final scan checked filenames, Finder types, PEF signatures, resource markers and source directives in data forks. It found no standalone symbol/map, separate debug application or convincing source fragment. This is a catalog and content scan, with no attempt to recover deleted files or unpack arbitrary game assets. The installer has its own names and is excluded from game counts.

[resources.csv](resources.csv) lists type, ID, name, attributes, size, hash and decoded version/fragment information. The update .rsrc is AppleDouble, with the actual resource fork in entry 2 at file offset 82. Reading it as a bare resource map gave invalid offsets. Each game fork has 82 resources. Both cfrg ID 0 entries specify a pwpc MacMDK data-fork fragment at offset zero, length field zero. Neither has a CODE resource. Both include 17 eight-byte PaSc records. The version strings from vers ID 1 are 1.0.1 and 1.0.1 OEM. The CD filename alone was insufficient to date that build.

### PEF and traceback extent

Both data forks are Joy!peffpwpc version 1. Section 0 begins at file offset 3,440. The update has 525,764 bytes of code-section storage. Section 1 expands from 20,081 packed bytes to 32,947 initialized bytes in a 715,162-byte allocation. Section 2 is a 3,300-byte loader. The readers implement the encountered formats and reject unsupported variants. [imports.csv](imports.csv) contains InterfaceLib 134, MathLib 7, DrawSprocketLib 19 and QuickTimeLib 13. Export count is zero. The 67 relocation words expand to 1,797 data-section fixups, comprising 173 imports, 575 code references and 1,049 data references. [relocations.csv](relocations.csv) records the site, target section or import, unbased addend, generating word and opcode. One-past-section references are permitted. The main transition vector at data +12920 yields a TOC base of +32768. Its code target is in the unnamed tail, distinct from the named .main body.

[functions.csv](functions.csv) uses hexadecimal **section-0 offsets** and decimal code sizes. The end is exclusive at start + size. [tracebacks.csv](tracebacks.csv) gives that end, aligned table end, flags and declared length. The CD has corresponding cd_ files. At each aligned zero word the observed header is 00 09 20 40 or 00 09 20 41 followed by four more bytes. The two parameter-count bytes are zero. The big-endian word at marker +12 is the backward distance to the body start. A 16-bit length at +16 precedes the dot-prefixed name. The reader validates alignment, non-overlap, complete names and padding boundaries. A broader independent scan for the offset and name flags finds the same 889 sites. Every __F occurrence in code is accounted for. A plain printable-name regex was unreliable because following instructions can start with printable bytes.

The update section partitions into 455,048 named body bytes, 41,672 table and padding bytes and 29,044 other bytes in nine [gaps](gaps.csv). The last 27,044 bytes include startup and apparent import glue. Gaps are deliberately unassigned. No extent was expanded to reach the next name.

[compare.csv](compare.csv) groups raw code hashes in occurrence order by mangled spelling. There are 888 distinct spellings. Both get_inter occurrences have different bodies from each other, and each agrees with its CD counterpart. **886 of 889 bodies have identical raw code bytes** (885 spelling groups). Only main, MacInit and MDK_Main differ. The initialized data hashes differ too. Raw code equality across Mac versions alone says nothing about referenced data or PC machine code.

## PC hypotheses and controls

The PC domain is the 1,170 function and 97 asm-candidate entries in config/functions.json, covering every row in research/tumap/functions.csv. The remaining 501 runtime-library and 109 import-thunk entries were excluded. [summary.json](summary.json) records coverage. Proposed entries span 411,140 of 524,043 inventory bytes. That measures the extents receiving names, with **zero new bytes proven**. [unmapped_pc.csv](unmapped_pc.csv) retains the other 463 entries. [order.csv](order.csv) includes the 85 Mac bodies without a PC assignment.

1. features.py decodes relative PowerPC bl calls to named starts, direct TOC-relative addi string addresses and lfs/lfd loads. For PC calls it verifies each used canonical caller site against E8 and the resolved rel32 target. It reads PE HIGHLOW sites pointing into DGROUP for ASCII strings and common absolute x87 memory forms. The exported [Mac](mac_features.csv) and [PC](pc_features.csv) features use section offsets and PC VAs respectively. PC data sites identify the relocated operand. There are 4,393 Mac and 5,246 PC internal call sites. Tail calls, indirect calls and computed pointers are missing. FP values use six significant digits, excluding common values, and are supporting clues only.
2. cross.py records hand-reviewed runs from changes in Mac function families and PS1 source stems, correlated with the TU map. It checks every PS1 crosswalk mangled name and file against research/ps1/functions.json. The main run uses 407 anchors from exact PS1 or DB spellings within groups and 31 reviewed pairs. The latter include entry/exit roles, port backends and code inspections. The literal VA list and reasons are in REVIEW.
3. Within a proposed group, dynamic programming maximizes a one-to-one increasing alignment with free skips. Weights reward shared strings, rarer FP constants and mapped callers/callees, with penalties for implausible size or direct-call ratios. Supported pairs inform subsequent graph passes. main, strmatch and winsound use explicit anchors only. The mem comparison allows one inspected reversal. Shared strings contribute to 130 rows and FP constants to 152. Thirteen rely only on order and shape. A graph neighbor is itself a proposal, so correlated errors are possible.
4. High indicates strong support under these rules, such as a distinctive diagnostic plus context, multiple graph edges with compatible placement, or a supported PS1 anchor. Medium includes a single good link, constrained position, or a port-specific role. Low includes ambiguous stubs and weak positional analogies. The exact grading and caps are in grade(). Confidence concerns correspondence, never proof of a historical PC spelling or parameter list. A Mac role such as MDK_Main at PC 0040272c may replace a platform entry point.

**Control.** [withheld.csv](withheld.csv) repeats the alignment without explicit PS1, DB or reviewed pairs. Its 769 assignments agree with the corresponding production pairs. Of 339 PS1 crosswalk entries it returns 332 exact base names, four divergent names and three omissions (rndint, CHUNK_DrawBlit and strmatch). The run retains the reviewed groups and PC TU map, which already incorporate PS1 information. Treat it as a sensitivity test. It cannot estimate accuracy independently. [ps1_check.csv](ps1_check.csv) shows 239 exact manglings after removing the Mac dot, 96 additional equal base names and four spelling differences. PS1 substitutions such as T0 can encode repeated types more compactly, so differing encodings need individual interpretation.

### Translation units and order

[groups.csv](groups.csv) records 94 contiguous runs including unassigned runs, with zero-based inclusive Mac indices, the proposed PC file, its PC rank and PS1 filename counts. [tu_compare.csv](tu_compare.csv) includes all 119 PC TUs. No Mac object paths were recovered from these tracebacks. Boundaries are supported hypotheses. A dash in order.csv leaves a run unassigned.

The strongest order test bypasses alignment. The 335 exact unique PS1-to-Mac base names give **zero inversions among 3,345 within-PC-TU pairs**. For example, traverse maps 54 Mac entries in order among 59 PC entries, tr_alops maps 39 of 39, and tr_bull maps 25 of 25 in the full proposal. In contrast, ordering the 75 represented PC TUs by their first proposed Mac run reverses 1,377 of 2,775 TU pairs. Global link order is a poor predictor. The full alignment reverses 17 of 8,214 within-TU pairs, all in main, mem and winsound. Monotonicity is imposed for most groups, so this latter figure is descriptive only.

Two copies of get_inter illustrate why local context matters. The copy at Mac +0004f7b4 corresponds to PC 004213e8 in interbsp, called by intersect_bsp_node. The copy at +0005caa4 corresponds to PC 0040bd54 in drawbsp, called by BSP_PlaceObjects. Keep separate file-local candidates.

### Conflicts and examples

[conflicts.csv](conflicts.csv) compares exact current primary names at the same VA, excluding aliases. The snapshot has 189 identical names, 286 proposals without a DB function name and 329 differing names. The differences include 192 matched functions, 81 labels, 55 hypotheses and one original-candidate. A matched function can have a reconstructed label. A difference alone is no reason to revoke a match or replace a name.

| PC VA | PS1 name | Mac name | Evidence and limitation |
|---|---|---|---|
| 00417480 | mickDISTANCE | DISTANCESQ | Between DISTANCE and DISTANCE2, shared callers in traversal logic. DB label distance_sq. |
| 0042c5f0 | PauseCode | check_passwords | Shared NODIE and SW_* strings and pickup calls. DB status matched. |
| 0045fec4 | xtpush_alien | tpush_alien | Between get_free_alien and troll_alien, calls cyl_bsp_coll and BSP_RegisterHit. PS1 has an extra leading int and fixed-point types. |
| 00466368 | tmove_damp1 | tmove_damp | Shared control diagnostic, XSNOWB and SKILAND, between pushdampcallback and dampanim. DB original-candidate. |

Other useful checks include 0040dc2c DRAW_ReleaseVertexSpace, which shares both vertex-release diagnostics, and 00440bc8 tcmd_alien, with the same unknown-opcode format and 542 versus 540 internal direct calls. At 0046e2e0 and Mac +00070138 both projection routines test the field at +8, zero +12/+16 on the zero path and otherwise dispatch indirectly. At 00477248 and Mac +0006b4f4 both finish_init bodies set mode 8, store 1 and store the logical negation of the argument. Conversely, 0043a0d8 folds case in its bounded comparison while Mac strnmatchul compares bytes directly. Keep that correspondence at role level.

## What the types support

[types.csv](types.csv) counts 575 named-type occurrences, including repeats and callback arguments. [pc_types.csv](pc_types.csv) indexes 35 of those 41 names by proposed PC function. The reader consumes length-prefixed identifiers, pointers, references, qualified primitives and nested function-pointer types. An encoded v alone means no arguments. The eight plain names have blank parameter fields. The outer return type, typedef spelling, struct versus class, layout, packing, calling convention and parameter names are unavailable. A nested callback does encode its own return type.

| Candidate PC header family | Mac evidence | Use in PC review |
|---|---|---|
| Gameplay | alien_data 106 uses, arena_struct 50, bullet_data 12, chunk 17 | 00436440 STREAM_MoveAlienToLayer takes alien_data * and int. 00440bc8 tcmd_alien takes alien_data *. 00464474 bullet_fn_to_index takes void (*)(bullet_data *). |
| Geometry | Point3D 160, Point3D2D 24, bsp_object 18, Triangle 17, Plane3D 15, TexUV 15 | 0040b4e8 ENDLEV_DrawPoly takes bsp_object *. 0040e770 draw_tri takes three Point3D2D pointers, three TexUV pointers and int. Preserve distinct geometry names pending field checks. |
| Collision | BoundBox, BspNode, Plane3D and Triangle | 004093e0 cyl_bsp_coll ends in Plane3D ** and void (*)(Plane3D *, Triangle *, Point3D *, int). Check the indirect call and output writes. |
| Loading | matdef, BspNode, Triangle, Point3D | 0042e394 read_bin_file_hd_mem has char *, unsigned char ** and unsigned char * (*)(int). Check allocator result use and pointer depth on PC. |
| Sound | s3d, ssam, Point3D | 00402db0 SOUND_Start3DDup has s3d **, ssam *, int, two Point3D *, float *, int and two floats. PS1 uses flixed in this family. |

**Supported inference.** Shared names and pointer depths are good leads for PC forward declarations. The float signatures are especially useful where the PS1 port uses fixed-point arithmetic and PC evidence includes x87 operations. Actual register, stack and field accesses still decide PC declarations.

**Speculation and open work.** File-local duplicates may reflect copied helpers. Their linkage is unknown. Mac-specific FSSpec, Rect and StandardFileReply should stay out of shared headers absent independent PC evidence. The software rasterizer and platform-specific UI paths have weak or missing counterparts. Review the tmove_damp1 and PauseCode differences first, then test callback arity, structure offsets and low-confidence stubs against PC call sites. A separately authenticated retail 1.0 data/resource pair is required to establish what changed before the two supplied 1.0.1 builds.
