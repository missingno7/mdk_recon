# MDKD3D import section and transfer code

## Result and scope

Verified in a scoped WLINK 11.0 link against the locked primary at revision `c11ba0d35dbea5ce93f65ee7dd6778522cf85ae1`. The candidate matches all **3,584 file bytes** of .idata and all **109 transfer stubs** in AUTO (654 bytes). All 109 operands select the expected named IAT slot and have the expected HIGHLOW site. No bytes were masked, rebased, copied from an executable or adjusted for comparison. Section SHA-256 on both sides is `01bc8f18ea935a476574aa0aa3467c282b5d08beda15a72e7b36d37d7c925975`.

This is a research witness for review under the proposed D34. No acceptance, inventory change, publication or credit in any ledger. The full game link remains UNRESOLVED. The diagnostic link had 780 W1028 messages. The separate scored link had no warnings or unresolved references. Neither image was run.

## Reproduction and evidence

Run from the root with the pinned installations. Each invocation uses a fresh subdirectory of `build/idata1` and prints its location.

- `python -B tools/pe.py check` verified the MDKD3D lock.
- `python -B tools/idata.py --derive` rebuilds from `inputs.json`, runs WLIB and both WLINK passes and writes a new order file before any oracle comparison. No input from either executable, the frozen output order or an earlier build directory is needed.
- `python -B tools/idata.py` repeated the derivation, verified the primary and inventory, and compared the regenerated order to `order.json`. Run `rujivewo4` produced `results.json` and order SHA-256 `7de74ed16b3208966a13ba8b18059aba37ad5c58314f189a697ccbe8bdcd0501`. Inspect its `trace.lnk`, `trace.map`, `trace.log`, `section.lnk`, `section.map` and empty `section.log`. Byte differences would list section offsets and both values, with null for missing bytes. Stub differences use VAs and full hex encodings.
- `python -B tools/test_idata.py` ran seven tests successfully. For speed these tests replay the independently generated order through the real import libraries. The full command above tests fresh derivation. See `controls.json`.
- Supplemental scratch commands `python -B build/idata1/variants.py rujivewo4` and `python -B build/idata1/rename.py rujivewo4` produced `variants.json` and `rename.json`. Substitute the fresh directory name on another run.

## What determines the order

**Verified inputs.** The 112 sources consist of 99 Watcom C files, ten assembly files and three MSVC movie files. The frozen manifest retains only source paths and hashes, minimum accepted function VA per unit, profiles, header hashes, the source ledger digest and extra tool and library pins. All 112 source hashes, first addresses and profiles were checked against the snapshot of `recovery.json` with SHA-256 `4439c61429871df3060dbe8e3b2d28e9604fe993ec3524a532aedb7c36a2e28e`. Reproduction uses the snapshot fields so integrator edits to unrelated ledger state do not select a different order. Existing toolchain pins cover the compilers, assemblers, linker and runtime. The manifest also pins WLIB and its DLL, three DirectX libraries and all 20 libraries named by cinit.

**Documentation.** The local Watcom 11.0 Linker User's Guide, extracted with `pdftotext -layout C:/tools/watcom-11.0/Pdf/linkeruserguide.pdf build/idata1/manual.txt`, describes import naming and recommends import libraries in section 3.27, pp. 68-69. Section 3.34, pp. 82-83 describes processing object files before searching listed libraries in order. Section 3.55, p. 105 places explicit libraries ahead of object default-library records and explains NODEFAULTLIBS. Section 3.75, p. 129 describes forcing a library reference with REFERENCE and issuing an error if unresolved. I found no documented guarantee for descriptor, hint or transfer-code traversal order. The following internal ordering observations are empirical for the pinned linker.

**Selection.** The trace uses minimum accepted VA order for FILE inputs. The separate compiler, cdecl convention, COFF format and distinct late code range of the movie units support treating them as an archive (see `docs/questions.md` Q8). WLIB receives the three C objects in that same order. WLINK extracts setup and player in the diagnostic link. Forcing context as well preserves all 109 positions. The two movie assembly units remain ordinary FILE inputs. This is a supported model of the library boundary. Original archive membership and exact build script remain unknown.

The only explicitly listed libraries in the trace are DDRAW, DINPUT, DSOUND and the movie archive. Watcom 11.0 supplies DDRAW and DSOUND in lib386/nt. No DINPUT library was present there. DX5SDK supplies DINPUT, including the keyboard and mouse format definitions in dilib2 and dilib1. The trace still lacks some GUID data. The choice of SDK proves availability of suitable import records and does not date the original SDK. The main object's OMF 809f comments request clib3r, math387r and emu387. The selected clib3r member cinit requests the Windows libraries listed in `order.json`. The MAP reports GDI32, KERNEL32, USER32 and WINMM as the four used Windows defaults.

**DirectX spellings.** Each row below has a corresponding decorated symbol in the supplier's COFF archive index. The earlier three missing names were the first three rows. DirectDrawCreate already resolved.

| Resolution rank | First object | External in the trace | Source evidence |
|---:|---|---|---|
| 0 | main/optperf.c | _DirectDrawEnumerateA@8 | line 370 and later main/ddraw.c line 91 |
| 1 | share/wininput.c | _DirectInputCreateA@16 | line 196 |
| 2 | share/winsound.c | _DirectSoundCreate@12 | line 199 |
| 3 | main/ddraw.c | _DirectDrawCreate@12 | lines 60 and 103 |

For this trace only, compile-time definitions strip the reconstructed `_thunk` suffix from DirectDrawEnumerateA and DirectSoundCreate. This preserves first use at the actual calls. MSVC /Zl omits requests for foreign LIBC and OLDNAMES. Against the unmodified profiles, all six units retained their code bytes and external fixups by code contribution. The three MSVC objects changed numeric section indices when the directives section disappeared. No source was edited.

**First use and resolution.** `order.json` records each of the 109 symbols in MAP resolution order, with the supplier member offset from the archive index, first requesting module in MAP order, external index, actual fixup sites, later modules, DLL, hint, name RVA, IAT VA and stub VA. Ranks are zero based, external indices are one based and site offsets are relative to the named contribution. First use here means external encounter in the link, independent of runtime execution. Every first requester has a fixup. For the 105 indirect imports, stripping the external prefix `__imp_` identifies the decorated library symbol.

The MAP shows three increasing runs of (module rank, external index). The tool verifies monotonicity within each run after obtaining the sequence from WLINK. DirectX occupies 0-3. Ranks 4-53 run from qread's ReadFile to setenvar's SetEnvironmentVariableW. Ranks 54-108 run from wininput's joyGetNumDevs to lseekwnt's SetFilePointer. GetLastError first appears in statwnt at rank 91. VirtualProtect first appears in the archived player at rank 97. Deferred default library searches plausibly account for the wrap in requesting module order. The replay uses the actual linker trace and requires no hand-coded scheduling algorithm.

WLINK emits descriptors in reverse order of first DLL appearance in the MAP, and six-byte thunks in reverse symbol resolution order. Descriptor order with non-null slot counts is GDI32 (3), WINMM (4), USER32 (22), KERNEL32 (76), DSOUND (1), DINPUT (1), DDRAW (2). Hints start at one per DLL. WLINK supplies the actual intra-DLL name ordering. For example, GetCurrentThreadId precedes GetCurrentThread at hints 24 and 25. A generic lexical sort would be unsafe.

**Independence and limits.** The derivation is independent of the primary's .idata layout and of its thunk names and sequence. Its upstream VA anchors come from accepted game functions. The investigation was not blind. During model development I compared experimental positions with the sibling MDK95 and knew the earlier image1 results. MDK95 and MDKD3D have the same 109 transfer identities in order. Neither comparison supplies a list to the generator. Multiple library combinations can produce the same bytes. This witness demonstrates a sufficient build model, with no claim of historical uniqueness.

An additional replay, `python -B build/idata1/independent.py`, installed a Python open-event audit hook rejecting assets, the frozen output order, recovery.json, config/symbols.json and config/functions.json during derivation. Run `rj8kgmyq9` produced the same order SHA-256. This checks Python file inputs. The subprocess inputs can be audited in the compiler wrappers, WLIB invocation and generated response files.

## Placement and byte proof

The diagnostic transfer begins at 0x48bd78. Its image is used only to verify logical consistency with the MAP. The scored pass uses NODEFAULTLIBS, a REFERENCE for each decorated name in the derived order, the seven supplying import libraries, and two placement objects. WLINK resolves those references again. The tool requires the same MAP sequence, descriptor order, per-name hints and relative IAT slots across both passes.

The accepted decoder anchor at 0x487c2c is the offset-zero PUBLIC _movie_decode_dpcm_mono. The freshly assembled _TEXT is 0x6510 bytes, ending at 0x48e13c. The final function mve_set_line_compare_ starts at offset 0x64b8. An empty OMF SEGDEF reserves 0x8d13c bytes between AUTO start 0x401000 and this boundary. It has an entry label and no contents or fixups. A small compiled C data object with a pointer to uninitialized storage induces DGROUP, .bss and .reloc outside the scored spans. Neither object supplies transfer instructions, imports or section fill.

The clean MAP locates TRANSFER CODE at 0x48e13c for 0x28e bytes. The independently computed start and all 109 extents agree with the canonical inventory. WLINK aligns the next section to 0x1000 at RVA 0x8f000. Both PE headers give base 0x400000, 0x400 header bytes, 0x200 file alignment, identical AUTO and .idata section records and DGROUP RVA 0x90000. Raw .idata spans file [0x8d800,0x8e600). Its VirtualSize field is zero. No credit for the 512 mapped-only bytes beyond the raw end.

| Part | Raw offset relative to .idata | Equal bytes | Total |
|---|---:|---:|---:|
| Descriptors including null | 0 | 160 | 160 |
| ILTs including terminators | 160 | 464 | 464 |
| IATs including terminators | 624 | 464 | 464 |
| DLL strings | 1088 | 75 | 75 |
| Hints, names and padding | 1163 | 1940 | 1940 |
| File fill | 3103 | 481 | 481 |

The directory covers the first 3,103 bytes. File-backed fill is entirely zero and was compared byte for byte. Bounded parsing checks ILT and IAT entries and terminators, named slots, unique identities and hints. Each FF 25 stub's absolute operand equals its independently generated slot address and the primary's slot for the same DLL and name. There is exactly one HIGHLOW at +2 per transfer and no active relocation overlapping .idata. No .reloc bytes or other AUTO ranges are claimed.

## Controls, failures and next steps

- The real swapped-reference link preserved 3,504 raw bytes and 107 stub encodings, with only 106 verified destinations. One wrong hint or IAT byte left 3,583 equal bytes. On a structural parsing error the verifier withholds all destination checks. Reducing SizeOfRawData to the directory length left 3,103 equal bytes and all 481 fill bytes missing. Flipping one transfer operand left 108 correct stubs. Changing a relocation site alone failed with all section and stub bytes identical.
- The diagnostic variants in `variants.json` compare resolution ranks with the baseline. Explicit Windows libraries preserved only four ranks. Loose movie objects preserved 96. Reversing the three SDK library search positions or forcing extraction of movie context preserved all 109. The latter also shows why the baseline's unselected context object cannot explain the success by a missing import.
- The movie player uses the reconstructed data label _set_file_pointer_thunk as a range endpoint. It remains unresolved in the diagnostic link. The actual import is supplied through lseekwnt and independently lands at the decoder end. Adding a command-line alias for the endpoint moved SetFilePointer to rank zero, changed all 109 positions and produced a 3,104-byte directory. A future full link must bind that endpoint without creating an early import request. The scoped proof covers the thunk and its target, excluding incoming game-code references.
- Earlier exploratory links in `build/idata1` included an unsuccessful whole-game link (`err.log`, E2028) and MSVC library warnings before /Zl. A placement probe with just the empty reservation (`ref.exe`) had the right RVA and a raw offset 512 bytes too early, with only two sections. OPTION RELOCS failed with E3033 (`s2.log`). The compiled data object fixed the section count and header size naturally.
- Open questions include historical archive membership, original DX SDK version and whether resolving missing game and GUID data changes extraction. Re-run the trace as those inputs become available. Have the integrator review `build/idata1/D34.md` before counting any image bytes. Keep relocation-section proof open until the complete site stream and ordering can be reproduced.

