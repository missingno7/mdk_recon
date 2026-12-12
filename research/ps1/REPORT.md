# MDK Japan (SCPS-10052) disc and debug evidence

## Conclusion

**MAIN.SYM describes a closely related build. Its resident addresses are unsafe to apply directly to SCPS_100.52.** Even the entry differs. The overlays retain all 78 tested function boundaries relative to their file starts, with strong evidence for an eight-byte increase in load address. TEST.MAP is a third layout. None of these comparisons establishes STRICT equality or changes the PC inventory.

### Reproduce from the repository root

```powershell
python -B tools/psxiso.py
python -B tools/psxsym.py --audit
Get-Content extracted/ps1/SYSTEM.CNF
Get-Content research/ps1/summary.json
Get-Content research/ps1/evidence.json
```

Both programs use the standard library. Tested with Python 3.11.9. The first targets this split BIN/CUE, the second accepts an optional SYM path and output directory. Omit `--audit` for standalone symbol decoding. No original executable was run. Data tables use decimal JSON numbers, byte addresses and exclusive function ends. All addresses in the decoded tables are the original **SYM** values. Use overlay ID and address together. Only `checks.json` adds inferred disc addresses for overlay functions.

## Verified disc inventory

The cue starts with MODE2/2352 at index 01 sector zero. Track 01 has 45,798 sectors and SHA-256 `4e1cf30558bafd378a8460f7a957dd14a4ded149417dfb264527fcef66ce6eb1`. The MDK PVD at LBA 16 declares 274,384 logical blocks across the whole cue. Hashing the cue, 30 BINs and PC executable agreed with all 32 corresponding `config/asset_hashes.json` pins.

`files.json` records all 37 root files in LBA order. `size` and `sha256` describe the actual bytes under `extracted/ps1/`. `iso_size` retains the directory value. ISO version suffixes were stripped. Rehashing all 37 outputs agreed with the inventory. Checks included dual-endian ISO fields, bounds, duplicate XA subheaders, sector form and file number. No ECC repair or media error correction was attempted.

* Six ordinary files use the 2,048-byte Form 1 payload from offset 24 and the ISO length. They include SYSTEM.CNF, MAIN.SYM, TEST.MAP, CD.HED, CD.WAD and SCPS_100.52.
* NEWEND2.STR contains 1,965 Form 1 and 131 Form 2 sectors. MDKAGN2.STR contains 15,917 and 1,060. Each output preserves complete interleaved 2,352-byte sectors. `payload_size` and `payload_sha256` also describe the ordered 2,048/2,324-byte user portions. A flat 2,048-byte conversion would lose XA data. Both payload hashes were independently recomputed from the extracted streams.
* All 29 `.DA` entries point outside track 01. Each LBA and ISO length in blocks agrees with the respective AUDIO track's index 01 through EOF. The outputs preserve 2,352 bytes per CD-DA sector, excluding the 150-sector index 00 pregap. These are raw audio, without WAV headers.

SYSTEM.CNF gives `BOOT = cdrom:\SCPS_100.52;1`. A literal `PS-X EXE` scan of all 37 files found one occurrence, at byte zero of that file. Header PC `0x8008ff98`, load `0x80010000`, length `0xd5800`, GP 0. File length equals the 2,048-byte header plus the load length. SHA-256 `a7355b4563998c188cc2070877dbfc57869cc1d83faf942975c68a2ad543b844`. No other standalone executable or debug file surfaced. A signature scan cannot exclude compressed programs.

`wad.json` indexes all 262 CD.HED entries, including repeated names. The inferred encoding is a NUL-terminated name padded to four bytes followed by LE32 WAD offset and length. It consumes all 5,328 bytes, gives sector-aligned nonoverlapping extents within CD.WAD and recovers both SYM overlay IDs and lengths. All member slices were rehashed. Only the overlays were also materialized in `extracted/ps1/wad/`.

## MAIN.SYM format and coverage

LBA 19098, 6,339,501 bytes, SHA-256 `a2285af7b11fe2ab68251a3abe9c56af5cfb48c1b79980c21af7ef176df1b935`. The first eight bytes are `4d 4e 44 01 00 00 00 00`. This is SN Systems/Psy-Q MND **version byte 1**. The four zero bytes do not establish an SDK release. The common record grammar agrees with [PSX-SPX's PsyQ SYM description](https://psx-spx.consoledev.net/dev/ps1/cdr/cdromfileformats/executables/). The overlay interpretation below also uses local file sizes, first words, names, selection changes and call targets.

`summary.json` counts all 429,733 records, 18 distinct kinds, zero unknown, exact EOF. Each starts with a little-endian 32-bit value then an 8-bit kind. Strings have an 8-bit length. No record alignment. The reader counts and rejects an unknown kind immediately since there is no general length field. An in-memory test with kind FF at offset 8 reported one unknown and failed. Truncating the second overlay definition to byte 32 failed. Flipping one duplicated subheader byte in memory also failed extraction.

* `symbols.json` preserves 3,416 untyped name records. Kinds 01 and 02 give 245 values and 2,407 addresses. Kinds 05 and 06 give 199 values and 565 addresses consistent with local constants and labels. These include compiler names and assembly labels. They are not a function inventory.
* `lines.json` contains 30,969 address/line events including file starts. Kind 88 establishes file and line, 80 advances one, 82 and 84 add unsigned 8/16-bit deltas, 86 resets the line. Repeated addresses and backward lines are retained. `units.json` numbers the 75 end markers (8A) in stream order. Multiple file switches can occur per sequence. Four markers have no preceding file in their sequence. Unit numbers scope subsequent type records, without claiming one source translation unit per marker.
* `functions.json` pairs 987 starts (8C) with 987 ends (8E). The start payload is frame register u16, frame bytes u32, return register u16, save mask u32, signed save offset i32, start line u32, file and name. The end carries the final line. All 987 match one typed declaration by overlay, address and exact name. There are 983 distinct spellings. Return types include 636 void and 221 int. Names retain original C++ mangling. Seven class-6 labels have explicit function context.
* 90/92 delimit 102,460 balanced blocks. All are within their functions. 86,841 are zero-length. Block and parent indices are zero-based. The line fields appear function-relative and remain raw. Optimized scopes are poor evidence for exact variable lifetimes. `tcmd_alien__FP10alien_data` alone has 7,517 blocks.
* Parameter records comprise 1,242 register and 394 stack arguments. Local records comprise 14,384 automatic, 5,830 register and 100 function-static entries. The 135 register records before the first block all repeat stack argument names. `same_name_param` links them without asserting a lifetime. Stack offsets are signed, register numbers are raw MIPS indices. `globals.json` holds 755 external and 151 file-static typed data records. Do not equate record counts with unique live objects.
* 94/96 carry COFF-style class u16, type u16 and debug size u32. Kind 96 adds rank u16, u32 extents and tag before the name. The low nibble selects the base type. Successive two-bit pairs encode pointer, function or array from the outer level inward. Sizes on declarations and variables are raw, often zero or the pointee's size. `storage_size` is computed for the PS1 data model. For example `free_alien` is a four-byte pointer with debug size 928. `aliens` is a 30-element array of 27,840 bytes.
* `types.json` resolves tags per unit, including forward references. It groups repeated definitions by kind, name or anonymous typedef names, size, member names, codes, dimensions, offsets, widths and recursively refined referenced layouts. Origins retain unit, raw tag and record offset. Synthetic `anon_*` names use an alias or first record offset. Identical anonymous layouts can collapse together. A normalized definition represents observed layout, not proven source identity.
* 10,576 struct, 269 enum and 27,260 typedef records reduce to **311 structs, 15 enums and 402 typedefs**. No union tags or union members occurred. All 10,845 closing records match tag and size. Struct members carry byte offsets and computed byte widths, or absolute bit offsets and widths for class 18. All 3,121 normalized struct fields, including 51 bitfields, fit without overlap. Examples include `alien_data` 928 bytes, `arena_struct` 1,248, `chunk` 604 and `bullet_data` 240.
* `types_render.h` renders these data types for reading. Source text, macros, comments, exact qualifiers, original typedef choices, full function-pointer prototypes and complete library debug scopes cannot be reconstructed from these records. Header paths for types are generally absent. The header does not prescribe PC packing.

### Independent layout control

The following PowerShell check passed 6,466 compile-time assertions on MinGW GCC. Omitting `-mno-ms-bitfields` failed the size of `struct anon_GsOT_TAG`, whose adjacent 24-bit unsigned int and 8-bit unsigned char occupy four bytes here. C offsetof cannot verify individual bitfields. This tests the rendering under a compatible layout, without running a generated program.

```powershell
@'
import json
print('#include "research/ps1/types_render.h"')
for t in json.load(open("research/ps1/types.json")):
    if t["kind"] == "typedef": continue
    n = t["kind"]+" "+t["name"]
    print(f'_Static_assert(sizeof({n})=={t["size"]}, "{n}");')
    for m in t["members"]:
        if "size" not in m: continue
        a = m["name"]
        print(f'_Static_assert(__builtin_offsetof({n},{a})=={m["offset"]}, "{a}");')
        print(f'_Static_assert(sizeof((({n}*)0)->{a})=={m["size"]}, "{a}");')
'@ | python -B - | gcc -m32 -mno-ms-bitfields -x c -std=c11 -fsyntax-only -
```


## Executable comparison

`checks.json` gives every function's file offset and test outcomes. `evidence.json` aggregates them. Resident offset is `0x800 + address - 0x80010000`. Overlay offset is `address - SYM overlay base`, including the ID word. The checks look for `jr ra` (word 03e00008) at end minus eight, exact negative stack allocation in the first five instructions for nonzero frames, and every mask-predicted register store in the first 32 instructions for nonempty masks. Null means inapplicable. These are diagnostics. Individual hits can be accidental, and legitimate functions need not use those instruction patterns.

| Image | End returns | Stack allocations | Save sets |
|---|---:|---:|---:|
| Resident, original SYM addresses | 27/909 | 39/648 | 114/610 |
| ID 7, overlay.bin | 69/69 | 65/65 | 62/62 |
| ID 8, movies.bin | 9/9 | 8/8 | 8/8 |

**Verified mismatch.** `__SN_ENTRY_POINT` is `0x8008ff1c` in SYM and `0x8008fea8` in MAP. The disc starts at `0x8008ff98` and calls `0x800105c8` at `0x80090038`. This agrees with SYM `main`'s start, but the predicted return at `0x80010624` is a JAL (0c004946). The actual return is at `0x80010634`. The first seven resident functions pass the return check at zero shift. Searching shifts from -256 to +256 in steps of four finds runs of 316 successive matching returns at +180 starting at SYM `0x800356dc`, 161 at +88 from `0x8006e4f0` and 211 at +124 from `0x8007a87c`. No single displacement works. These runs are evidence for related code, not a transfer rule.

`map_comparison.json` joins the address-ordered half of TEST.MAP to public records 01/02. Both sets have the same 2,652 names. Only 144 values agree, including constants. MAP lists the overlay base as `0x800e58c8`, 104 bytes below the SYM value.

**Overlay evidence.** `overlays.json` preserves both 98 definitions (base, length, ID) and 146 kind 9A switches (value selects ID, zero restores resident context). Both definitions use `0x800e5930`.

| ID | WAD offset | Length | Debug function sources |
|---|---:|---:|---|
| 7 | 0x299000 | 0x16cb0 | FALL_3D.CPP 38, STREAM.CPP 30, STREAM.H 1 |
| 8 | 0x2b0000 | 0x81834 | TUTO1.CPP 9 |

The WAD first words are 7 and 8. SCPS_100.52 calls `0x8008aba8` at `0x800112cc` and `0x80011740` with strings `movies.bin` and `overlay.bin`. Each loads its second argument from `0x800bb700`, containing **0x800e5938**. Startup's zero-fill loop also stops there. The movie call immediately following the loader targets `0x800f7678`, eight above SYM `PlayMovie__Fi`. Internal JALs landing on the respective debug starts change from 1 to 126 for ID 7 and 0 to 8 for ID 8 after adding eight.

**Supported interpretation.** Both overlay files use the SYM-relative code layout at disc base `0x800e5938`. This conclusion covers the named ranges tested. It does not prove every instruction or data byte, and library routines such as MDEC helpers may have only bare names. No runtime tracing was performed. **Unknown** which development revisions produced these files, which came first, or what caused each resident shift.

## Source relationships

`sourcefiles.json` maps the 69 literal paths to functions and line counts. A single directory appears as `C:\psx\mdk` (57 CPP, seven H) and `C:\PSX\MDK` (five S). Of the typed functions, 970 cite CPP and 17 cite headers. The five assembly paths MTH_FIXD.S, MUL.S, MDKASM.S, MIPS.S and ADDRESS.S have line events but no 8C functions. The seven headers are TRAVERSE.H, CONTROL.H, MDK.H, CHUNKS.H, DRAWTRI.H, 3D_SND2.H and STREAM.H.

`pc_paths.json` records a case-insensitive ASCII search of `assets/gog/MDKD3D.EXE` for `..\mdksrc\<directory>\<stem>.c`. Of 25 distinct paths, 19 are in main, five in share and one in d3d. Four main stems match CPP filenames (chunks, fall_3d, tr_alcmd, traverse), as do two share stems (allocenm, setupob). No match for d3d/optd3d.c. Embedded strings sample the PC tree. Missing stems cannot establish missing modules. The PS1 directory flattens those observed names. Sharing a stem supports comparison, without establishing identical source, offsets, platform ABI or implementation.

### External cross-check

`reference.json` records the comparison at checkout `bef8ed8845d2e3b925657655a7ce217707b4a9e4`. `README.md`, `docs/FEASIBILITY.md` and `game.toml` target **Europe SLES-00599**. Load base agrees. Entry `0x800933d4` and text size `0xb4000` differ. `symbols.toml` has a single guessed BootEntry, reproduced in `psx_symbols.h`. `tools/sync_symbols.py` handles this progressive map. No MAIN.SYM parser was found in the checked project. The 1,146 distinct auto-scanned seeds include only six exact numeric overlaps with Japanese SYM function starts. Even the shared first address `0x8001004c` cannot establish that the European routine is LoadJapFont. All Japanese names, types and addresses came from the disc.

```powershell
git -C refs/external/mdk-recomp rev-parse HEAD
git -C refs/external/mdk-recomp grep -il -E 'MAIN\.SYM|TEST\.MAP|Psy-?Q' -- '*.md' '*.py' '*.toml'
Get-Content refs/external/mdk-recomp/symbols.toml,refs/external/mdk-recomp/psx_symbols.h
@'
import json, pathlib
seeds = {int(x,16) for x in pathlib.Path("refs/external/mdk-recomp/seeds/ghidra_funcs.txt").read_text(encoding="utf8").splitlines() if x.startswith("0x")}
print(len(seeds), [f["name"] for f in json.load(open("research/ps1/functions.json")) if f["address"] in seeds])
'@ | python -B -
```

## Next work

Start PC comparison with CHUNKS and TR_ALCMD. Test candidate identities against call graphs, strings and field-access patterns before applying any names. For a Japanese resident address map, anchor independently at call targets and verify each proposed extent with frame saves, return sites and neighboring routines. Keep the original SYM coordinates separate. No PC matching verdict follows from this research.
