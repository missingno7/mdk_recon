# MDK matching and verification

Run Python 3 from the repository root. This port uses the CyberStorm PE, OMF, Watcom,
alignment and library readers, with MDK-specific boundaries, comparison and publication.
Tested with Python 3.11, Capstone 5.0.7, Ghidra 12.1 and base Watcom 11.0.
The provisional primary is MDKD3D. Decision D4 and research/toolchain/REPORT.md
explain the reproducing toolchain. Exact historical build inputs remain an inference.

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
python tools/funcmap.py
python tools/review_inventory.py
python tools/progress.py --proposed
python tools/show.py 00421128
```

The first command creates or replaces the derived MDK project in `build/ghidra` using a
hash-checked scratch copy. Pass `-ExportOnly` to re-export the saved project without analysis.
`ExportMdk.java` writes the input hash, function body ranges (inclusive) and instruction
addresses and sizes. The inventory generator checks the hash and writes `build/funcs.json`
and `build/infra/functions_proposed.json` as identical proposals, plus the scan
in `build/infra/libraries.json`. The review command writes inventory_changes.md,
the complete JSON diff, original hold dispositions and dispatch.json in build/infra.
`funcmap.py --check` also compares the proposal against the installed map and
returns nonzero while differences await review. Only the supervisor can install a reviewed snapshot as
`config/functions.json`. No scratch file is a verifier input. Regeneration needs Ghidra output,
verification of an installed snapshot does not. Boundary or verifier corrections require a
justification in `docs/decisions.md` and review. Never tune boundaries to a candidate.

All inventory VAs are hexadecimal. All extents are half-open. The denominator is the
file-backed AUTO range, including its raw tail. The virtual alignment gap before .idata is
outside this range. Sorted `spans` exhaust AUTO once. Code, runtime-library, import thunk,
asm-candidate, padding, data-in-code and unknown spans are separate. A span with an `owner` belongs to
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

The default CODE scan uses 11.0 NT CLIB3R, MATH387R and NT EMU387, plus NT.LIB,
NT PLIB3R/PLIBMT3R, CLIB3S, MATH387S and MATH3R as controls. The NT import
archive has no candidate CODE. Separate COFF import libraries are outside the OMF scan.
An exact+sites candidate has full initialized coverage, equal non-fixup bytes and the
same HIGHLOW locations. Initial anchors have at least eight fixed bytes. Short wrappers
need a corroborating relative target. A supplemental pass checks holes between hits
using incoming or outgoing library references, short signatures with seven fixed bytes
and a fixup, or companion data records. In particular, EMU387 requires two relocated
priority-one XI/YI pointers to the consecutive returns. The supplemental search requires
a single qualifying gap placement per member. Multiple members at a VA remain hypotheses.
No scan result binds an external target for acceptance.

The proposal separates `asm-candidate` entries from C and holds them out of promotion.
This includes the frameless raster at 00401010 and packed copy and display routines.
Some are dispatch labels. These hypotheses do not establish original assembly authorship.
Only the primary has a function map. The MDK95 span-renderer addresses do not transfer.
Unclassified functions count under game and may still include third-party code.

## Cross-references and TU hypotheses

```powershell
python tools/xref.py 00403cf8
python tools/xref.py 004240a0 --proposed
python tools/tumap.py
python tools/tumap.py --proposed
```

The default view uses the installed map. The proposed view uses the reviewed scratch
format and cannot change acceptance. xref reports direct caller sites and owners,
decoded calls, IAT names, unresolved indirect calls, relocated code and data operands,
printable NUL-terminated DGROUP candidates and mdksrc C paths. Site addresses in
data records are the HIGHLOW fields. Calls use instruction addresses. Indirect call
targets and arbitrary pointer chains are outside the direct graph. The TU mapper
writes `build/infra/tumap_installed.json` or `tumap_proposed.json`. A run requires
adjacent half-open extents each referencing exactly one common source path. Functions
without a path and physical gaps split runs. Multiple paths are reported as conflicts.
These runs bound observed evidence only. They are insufficient to establish the full TU.

## Worker loop

```powershell
python tools/try.py build/infra/idle.c --profile base --at idle_=00421128
python tools/cc.py --profile base build/infra/idle.c '-fo=build/infra/idle.obj'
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

The default `base` profile runs the 11.0 WCC386 C front end from
`C:\tools\watcom-11.0` with `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`.
The Updates directory is excluded. Each invocation verifies the EXEs, compiler and
linker DLLs, linker configuration, libraries and recursive h and h/nt digests.
Each directory digest covers sorted lowercase slash-separated relative paths, a space,
file SHA-256 and LF per file. The compiler runs in a private short directory with
SYSTEMROOT, WATCOM, INCLUDE, BINNT PATH and private TMP/TEMP. Source and preprocessed
hashes are recorded at acceptance.

For a TU-specific option set, add a named profile with a complete flags list in
`config/toolchain.json` and map a canonical path in `tu_profiles`, for example
`{"src/dir/file.c":"debug"}`. The experimental debug profile includes -d2 and -od.
The default mapping is empty. Explicit --profile overrides this lookup in try and
promote. cc uses --as relative to src. Verify replays the profile recorded at promotion.
The 10.6 controls are wc106-frame, wc106-reg and wc106-stack.

## Toolchain controls

`python tools/probecheck.py` copies research/toolchain/probes.c into build/infra,
groups its nine snippets in a single C object, and invokes try.py twice with base.
The switch is first and the aligned absoluteOffset is last so the compiler emits
all required alignment bytes. This tests placement per public. Grouping makes no
claim about original TU order. The ordinary pass expects four STRICT functions and
five RELOC_NORMALIZED. The second pass uses `try.py --test-symbols` with the
unproven addresses in `build/infra/symbols_proposed.json`. The nine conditional
STRICT results test fixup arithmetic only and confer no symbol identity or ledger
credit. The worker's --json format gives SHA-256 for the want and got buffers.
Promote and verify have no test-binding option.

## Function proof

1. Read one supported OMF module. Reject truncation and invalid nonzero checksums.
   Zero checksum bytes are permitted as omitted. CODE publics including LPUBDEF statics
   delimit candidate extents through the next public or segment end. No trimming, invented
   filler or ignored holes. Ambiguous same-offset public aliases are unsupported.
2. Place the extent at an eligible inventory start. Require the exact extent length and
   complete 32-bit segment coverage. No candidate can supply the expected bytes.
   When an unowned relocated dword run immediately before a function points into
   its body and a relocated indexed jump reads the run, the reader must also prove
   the complete table. The supported form has this entire table before the first
   CODE public. Check all entries, including their HIGHLOW sites and target offsets,
   together with the dispatch reference. Ambiguous prefixes fail. The table remains
   outside the credited public length. An ordinary isolated function missing even
   one owned padding byte still fails.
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
python tools/promote.py build/infra/idle.c --tu src/probe/idle.c --profile base --at idle_=00421128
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
functions remain under other. The --proposed view uses an empty acceptance set and
rescans library evidence against the proposed boundaries only. Only function proof is implemented. Contiguous object layout,
all data and BSS ordering, sections, re-link and whole-image identity remain open.
