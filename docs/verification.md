# MDK matching and verification

Run Python 3 from the repository root. This port uses the CyberStorm PE, OMF, Watcom,
alignment and library readers, with MDK-specific boundaries, comparison and publication.
Tested with Python 3.11, Capstone 5.0.7, Ghidra 12.1 and the local Watcom 10.6 install.
The primary oracle and compiler profiles are provisional.

## Read-only checks

```powershell
python tools/pe.py check mdkd3d
python tools/pe.py census mdk95
python tools/pe.py census mdk3dfx
python tools/test_gate.py
python tools/verify.py
python tools/progress.py --json
```

Every `pe.load` reads the file again, checks size and SHA-256, parses PE32 and compares the
entire derived lock in `config/oracles.json`. This includes the headers, raw sections, layout,
imports count, exports and base relocations. The ordered and sorted multiset hashes cover
little-endian VA32 plus type8 pairs, including type zero padding. The relocation set hash
covers sorted unique little-endian HIGHLOW VA32 values. Other nonzero types fail. WLINK's
.bss has raw pointer zero and no file bytes. `census` checks for gaps, overlaps and overlays.
The unpinned PE constructor is a parser only. Proof tools always use the locked loader.
No lock update command exists. Never run or change assets.

## Inventory

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/ghidra/analyze.ps1
python tools/libscan.py
python tools/funcmap.py --check
python tools/show.py 00421128
```

The first command creates or replaces the derived MDK project in `build/ghidra` using a
hash-checked scratch copy. Pass `-ExportOnly` to re-export the saved project without analysis.
`ExportMdk.java` writes the input hash, function body ranges (inclusive) and instruction
addresses and sizes. The inventory generator checks the hash and writes `build/funcs.json`
and `build/infra/libraries.json`. Only the supervisor can install a reviewed snapshot as
`config/functions.json`. No scratch file is a verifier input. Regeneration needs Ghidra output,
verification of an installed snapshot does not. Boundary or verifier corrections require a
justification in `docs/decisions.md` and review. Never tune boundaries to a candidate.

All inventory VAs are hexadecimal. All extents are half-open. The denominator is the
file-backed AUTO range, including its raw tail. The virtual alignment gap before .idata is
outside this range. Sorted `spans` exhaust AUTO once. Code, runtime-library, import thunk,
padding, data-in-code and unknown spans are separate. A span with an `owner` belongs to
the function at that VA. Its extent includes **all** owned spans through `end`, including
internal tables and alignment after `code_end`. Counts by owner therefore differ from the
raw span totals. Zero linker fill outside a body stays unowned. Unclaimed bytes stay visible.

The map combines Ghidra entries and ranges, decoded direct calls, relocated pointers,
recursive descent, aligned frames and terminal/prologue pairs. A relocated FF 25 jump
through a known IAT slot identifies an import thunk. Consecutive relocated code pointers
outside the initial listing suggest tables. Forward edges and Ghidra ranges help bridge
internal tables. The indexed 256-record table has a separate structural check. Watcom
nonzero filler includes NOP, register self-moves and no-op LEA forms. Each record retains
start and end evidence, callers, pointer sites and any signature names. Eligibility requires
a call, Ghidra entry, PE entry, library public, import thunk or relocated reference, a final
return or jump, and no Ghidra body range outside the proposed body. Weak and conflicting
records remain in the denominator. Eligibility is a screening rule. Ownership, game origin
and TU identity still require human review.

The pinned CLIB3R/S, MATH387R/S and MATH3R/S scan searches CODE segments using unmasked
anchors. Short anchors need corroborating relative targets. An exact+sites hit requires
covered segment bytes outside fixups and the same absolute sites. Multiple names, releases
or members can explain the same range. These signatures never bind external targets.
Unclassified functions are grouped under game for progress. This can include unidentified
runtime, third-party or assembly routines. No asm origin is assumed.

## Worker loop

```powershell
python tools/try.py build/infra/idle.c --profile frame --at idle_=00421128
python tools/cc.py --profile frame build/infra/idle.c '-fo=build/infra/idle.obj'
python tools/omf.py build/infra/idle.obj
python tools/compare.py build/infra/idle.obj --at idle_=00421128 --diff
```

The scratch example contains `void idle(void) {}`. The name is a test label. Specify
`--tu src/dir/file.c` for the intended compilation path and static scope. Repeat `--at`
with exact OMF public names. `--find` searches for a unique equal-sized extent ignoring
fixup fields for placement only. The worker loop searches automatically without placements.
A search hit alone cannot establish provenance or publish a match. Diff columns align
decoded instructions by their bytes, oracle on the left. Unknown fields retain their
object bytes on the right. Disassembly of embedded data is diagnostic.

`config/toolchain.json` selects the default profile, install, executable, includes and
flags. Each invocation checks all pinned key files including the NT loader, BINW payload,
linker and libraries. The compiler sees a private short directory, relative C filename,
SYSTEMROOT, WATCOM, INCLUDE, BINNT PATH and private TMP/TEMP. The source and preprocessed
translation unit hashes are recorded on acceptance. This detects changes in included
content. It does not certify every file in the install or the historical compiler version.

## Function proof

1. Read one supported OMF module. Reject truncation and invalid nonzero checksums.
   Zero checksum bytes are permitted as omitted. CODE publics including LPUBDEF statics
   delimit candidate extents through the next public or segment end. No trimming, invented
   filler or ignored holes. Ambiguous same-offset public aliases are unsupported.
2. Place the extent at an eligible inventory start. Require the exact extent length and
   complete 32-bit segment coverage. No candidate can supply the expected bytes.
3. For each contained non-overlapping FLAT offset32 FIXUPP (LOC 9 or 13), combine target
   displacement and the original object field addend modulo 2^32. Resolve a segment target
   by its owning public or placed data segment. For a self-relative field subtract the
   address immediately after the field. For an absolute field require a HIGHLOW at the
   field VA. All HIGHLOW sites intersecting the extent must equal the absolute fixup set.
   Unsupported widths, frames, split fields or extra sites fail.
4. Bind exact extern names via the accepted ledger, the optional supervisor-owned
   `config/symbols.json`, or a unique oracle IAT name for `__imp_` imports. The DB format is
   `{"oracle":"mdkd3d","symbols":{"_label":{"va":"00490000","kind":"data","status":"confirmed","evidence":"..."}}}`.
   This is a schema example only. Kinds are `func` at a mapped start and `data` in DGROUP
   or .bss. Only evidenced confirmed or matched rows bind. Scope locals as
   `src/dir/file.c::name` and explicit segment bases as `src/dir/file.c::segment:CONST`.
   No inference from the oracle operand being compared. Same-TU initialized data must
   prove the complete placed segment including its fixups. BSS must prove zeros with no
   fixups. Cycles, unplaced data and exterior code interiors remain unproved.
5. Compare every byte, including owned padding and table contents. **STRICT** requires
   complete equality and all targets resolved. **RELOC_NORMALIZED** requires the same
   extent and site checks and equality everywhere except unresolved fixup fields.
   A known wrong target fails even if another field remains unresolved. **DIFF** means
   a failed comparison or placement. Unsupported or malformed inputs can fail earlier.
   Neither DIFF nor normalization establishes behavioural equivalence. EQUIVALENT needs
   separate behavioural evidence. Otherwise the recovery remains UNRESOLVED.

## Acceptance and progress

```powershell
python tools/promote.py build/infra/idle.c --tu src/probe/idle.c --profile frame --at idle_=00421128
```

The example is a dry run. The integrator reviews actual TU ownership, source and symbol
evidence first. Publication requires running the same command with the reviewed source
already at its real `src/dir/file.c` path and adding `--publish`. No source copying or
symbol DB editing occurs. Only promote writes root `recovery.json`, by exclusive writer
lock and atomic replacement. Missing ledger means zero accepted TUs. Version 1 stores
the oracle, inventory SHA-256 and TUs keyed by canonical source path. Each TU stores a
profile and options, source and preprocessing hashes, and STRICT publics with VA, size
and local scope. No accepted record may vanish, change scope, move or shrink. Duplicate
ownership, conflicting names and non-game claims fail. No loss override exists.

The raw and Watcom-preprocessed policy scans reject assembly, byte emission, pragma aux
code bodies and byte-array/blob patterns. Standalone `gate.py FILE.c` checks raw text only.
These are conservative lexical checks. Review remains necessary for genuine data,
macro tricks, fabricated constants and unnatural steering. There is no assembly publication
path yet. It requires separate evidence of original assembly origin.

Promotion rebuilds the proposed state including all peers, using ledger placements without
search. Verify repeats that step from fresh objects and checks all oracle locks. Progress
rebuilds again, counts only accepted STRICT functions and bytes, and reports normalized
peers and complete fixup-bearing library public ranges with matching masked bytes and
sites separately. It never credits a library signature as STRICT. Unplaced or unaccepted
functions remain under other. Only function proof is implemented. Contiguous object layout,
all data and BSS ordering, sections, re-link and whole-image identity remain open.
