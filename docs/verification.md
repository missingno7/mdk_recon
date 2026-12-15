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
Only the screened external PUBDEF subset in the symbol database can bind library references.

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

## Lane workflow and attempt memory

`--scratch DIR` takes precedence over `MDK_SCRATCH`, then `build/infra`. Use a short
private directory for each lane. cc keeps its compiler temporaries under that root
and honors an explicit `-fo=` path. The source directory precedes the Watcom and
project include directories. Verify uses the canonical source directory. Try and
promote write `try.json` and `promotion.json` in scratch, overwriting their previous
receipts. xref writes `xref_VA.json` and tumap writes its named map there. The
canonical inventory, publication lock and ledger paths are independent of scratch.

```powershell
$env:MDK_SCRATCH = 'build/infra/example'
python tools/try.py candidates/pgif/gifread.c --tu src/share/gifread.c --placements candidates/pgif/placements.json --json --segments
python tools/parked.py build/infra/example/try.json --json
python tools/xref.py 0041f630
python tools/tumap.py
python tools/notes.py show 0041f630
```

A placement file accepts a list of `"public_=00400000"` strings or a public-to-VA
object. A multi-TU file maps the canonical TU path, filename or stem to either form.
Use hex strings or integer VAs. Exact OMF spelling is preferred. An unambiguous C
function name can omit the final underscore. Conflicting `--at` or duplicate JSON
keys fail. In promotion, --at and --placements are requested claims. Supply separate
--reviewed-placements for data sites and peer witnesses. A worker-only callee placement cannot survive
verification unless the accepted state independently resolves it.

Receipts give dependencies, OMF offsets, assumed or proven targets, unresolved
fields with addends for external references, and any held evidence. A placement
dependency identifies a peer address used during comparison. The peer may itself
fail. `--find` reports its whole hit set. `--segments` with `--json` includes raw
segment hex and public offsets. The source hashes and proof use the original bytes.
`--hide-unresolved` substitutes oracle bytes on the display copy at unresolved
positions. On a length failure the raw column is unlinked and all unlinked fields
are masked by offset in this view. `--stack-summary` groups pure ESP/EBP displacement
changes. These views never change proof, even for an apparently empty diff.

`parked.py` reads one or more receipts. UNPLACED and HELD flag placement and
boundary issues. SHAPE means unequal lengths. RELOC covers unresolved or field-only
differences. STACK-SLOTS requires differences confined to stack displacements.
HOMES compares normalized register and stack operand text with matching mnemonics.
SAME-SIZE covers other equal-length misses. These are investigation hints. Old
hash-only receipts lack enough information to separate operand classes.

Record one hypothesis family per attempt, including negative outcomes. Workers use
`python tools/notes.py add --lane LANE --va HEX --hyp "idea" --result "observation" --verdict dead-end`
with their own scratch root. Verdicts are `open`, `dead-end`, `invariant`, `fixed`.
Optional `--label`, `--before` and `--after` preserve names and byte counts.
`show` reads local, candidate and canonical logs plus pilot reports. The integrator
runs `python tools/notes.py merge build/infra/example/attempts.jsonl` with reviewed
logs. With no arguments merge reads candidate lane logs. This appends unique rows
to `docs/attempts.jsonl` without rewriting old entries. No attempt is proof.

## Symbol identity

`config/symbols.json` version 2 contains `oracle` and `symbols` keyed by C identifier.
Each record has `va` (hex), `kind` (func/data), `status`, `provenance`, `evidence`
and `aliases`. Optional `scope` is a canonical TU path for a static. `type` and
positive byte `size` describe known declarations. One identifier and VA identify
one canonical record. Aliases support lookup only. The current schema rejects
duplicate static names across TUs. Scope restricts linkage to that TU.
`python tools/symbols.py show NAME` also accepts an alias or VA. `check` validates
the schema, name and address uniqueness, imports, ledger identities and live
libscan evidence. The integrator can add a new record with `symbols.py add NAME HEX
--kind func --status label --provenance SOURCE --evidence DETAIL`. Add never replaces
rows. Use `--scope`, `--alias`, `--size` and `--type` as appropriate.

Watcom register convention gives `name_` for functions and `_name` for data. Check
actual OMF before assuming a different convention for a variadic function, __cdecl
or WinMain. Record exceptions via `--external` and `--abi-evidence`. A stdcall
`_name@N` public carries its own decoration evidence. Unique `__imp_` import names
resolve to the PE IAT slot, allowing an optional leading decoration and @N suffix.
This proves the slot address only.

* `label` and `original-candidate` reserve the VA and name without resolving fixups.
  The high-confidence original candidate wins an overlap and retains the old
  working label as an alias. Original PC spelling remains inferential.
* `lib` requires an inventory runtime entry and external PUBDEF with exact+sites
  in the pinned CLIB3R, MATH387R or EMU387 scan. Repeated or aliased signatures
  are excluded except for verified helper co-exports and the rel32 distinctions
  for sprintf, fprintf and sscanf.
  Local library names cannot bind global references. `import` requires the IAT.
* `confirmed` records independently reviewed evidence. `matched` requires a
  corresponding accepted public and TU. `hypothesis` records a binding implied
  by an accepted reference. Only promotion creates the latter two statuses.
  A matched target supersedes its hypothesis. Previous identity evidence is retained.

## Function proof

1. Read one supported OMF module. Reject truncation and invalid nonzero checksums.
   Zero checksums may be omitted. CODE publics including LPUBDEF delimit extents
   through the next public or segment end, subject to the independently delimited
   data rules below. Require full 32-bit coverage. No invented bytes or ignored holes.
2. Require the exact inventory start and end, including owned alignment. Normally
   the entry must be eligible. A held game entry without a Ghidra range conflict
   and with a recorded ret, retf or jmp end may also pass when a HIGHLOW points
   to its start, or when it has an aligned prologue immediately after the previous
   inventory terminal and its owned fill. Permitted fill is empty, 90, 8b c0 or
   8d 40 00. Record `held-boundary` with the evidence in the ledger. Unowned gaps,
   a prologue alone and a matching candidate size do not establish this exception.
3. For each non-overlapping FLAT offset32 FIXUPP (LOC 9 or 13), combine the OMF
   displacement and original object addend modulo 2^32. For a self-relative field
   subtract the address immediately after the field. For absolute fields require
   exact equality of all HIGHLOW sites intersecting the extent and the fixup set.
   Unsupported widths, frames, split fields, missing sites or extra sites fail.
4. Bind through same-object locations, import, lib, matched, confirmed or hypothesis.
   An external code address must identify a start. An object-internal label may
   address the current extent. Other code interiors cannot bind external calls.
   Placed initialized data must prove the whole segment including its fixups.
   BSS must prove zeros with no fixups. Inter-segment cycles and unplaced segments stay unresolved.
   A test fixture can place a segment for exploration only.
5. Inventory-owned embedded data is compared with the enclosing extent. An unowned
   relocated dword run immediately before a reader is a prefix obligation when its
   entries address the reader and its relocated indexed jump reads the run. This
   applies before the first public and between adjacent publics. Each switch cell
   needs a local same-CODE fixup, HIGHLOW and exact destination inside the reader.
   Multiple dispatches can share a run. Every dispatch field is compared as well.
   The structural partition requires full, nonoverlapping local table fields. If the
   reader is unplaced, the previous exact end and adjacent inventory table can
   establish only the partition. No reader placement or target proof follows.
   Wrong destinations fail the reader even if its predecessor matches. A missing
   table field prevents splitting. Embedded switch runs use the same local tests.
6. A reviewed `data-in-code` span with `object_prefix: true` immediately before an
   entry is a complete aggregate obligation. The reviewed D9 obligation
   applies to [00404b00,00404b30) from the locked x87 references, stride and loop
   bound. Require all bytes, coverage, sites and fixups. Other same-object readers
   must prove the data block before using its address. Prefix ranges are recorded
   in `owned_data`. They receive no extra public byte credit and never move the
   installed function start or end.
7. STRICT requires complete equality with every field resolved. RELOC_NORMALIZED
   requires identical extents and absolute sites and equality except for unresolved
   fixup fields. Even one wrong resolved target is DIFF. A failed placement or byte
   mismatch is DIFF. EQUIVALENT needs independent behavioural evidence. Otherwise
   the recovery remains UNRESOLVED.

## Same-object data and reviewed placements

Every new or renewed TU entry carries `data_version: 1`, a `data` object keyed
by OMF segment name, a `data_map` of public addresses for locating source
fields, and a `peers` object. Empty maps are valid. A data map does not
resolve any call. The inventory, external DB and accepted public placements
remain independent inputs. The following dry run requests only the caller.
The reviewed JSON can contain both the caller and the callee.

```powershell
python tools/promote.py src/share/gifread.c --tu src/share/gifread.c --at gif_load_=0041ffe4 --reviewed-placements build/infra/r4/gifread.reviewed.json --imply --json
```

The example manifest includes `gif_get_code_=0041f630`, `gif_read_=0041f8a8`
and `gif_load_=0041ffe4`. Check placement evidence before using a lane manifest.
The file format is the same as for `--placements`. Names must be publics of
this object and VAs distinct inventory starts. A reviewed entry has two
possible uses.

* It can locate incoming data fixups, including in an unclaimed body. This
  requires an address for each referencing public. The code need not match
  but each field must independently land on a valid oracle relocation within
  the corresponding extent. The source map is replayed only for data inference.
* If an explicitly requested caller actually references a reviewed same-object
  public at its exact entry, promotion can propose that address as a hypothesis.
  The peer's extent can differ. The caller must pass the full proof after linking.
  Store the peer's name and VA in the TU, its scope in the DB when static, and
  the caller, field site and target as a same-object witness. A provisional
  placement without a reference cannot introduce a binding. Review of a peer
  does not imply review of arbitrary externals. Those require `--imply` or
  existing bindings. A peer can become matched only through its own complete
  acceptance. Then its peer entry is removed and direct callers are reclassified.

The verifier checks peer presence and scope against fresh OMF and reproduces
the recorded field and dependency in the accepted caller. It never uses the
review file or raw trial placements. A batch dry run may stage several
`promote.prepare` results in memory. Those proposals have no proof status
until `gate.verify` recompiles the complete combined state and its peers.

### Contribution proof

These are the default rules. The narrowly scoped round 5 cases below are
proposed for decision review. They change no installed start, end or size.

1. Collect **all** OMF references into CONST, CONST2, _DATA and _BSS. Follow both
   segment targets and own EXTDEF to PUBDEF links. Compute the target offset
   from the public offset, displacement and original object addend modulo 2^32.
   Require a covered absolute FLAT dword field and an in-range target offset.
   Locate a code site by its exact offset from the source public. A source
   inside placed data uses its segment base plus field offset.
2. Require a HIGHLOW at every site. Subtract the target offset from the locked
   oracle dword. Every incoming field must give the same base, including
   references in unaccepted functions and other object contributions. Named
   anchors must agree. Propagate bases until stable. Missing, overlapping,
   out-of-range or conflicting fields block placement. No majority vote,
   nearby-site substitution, scanning for matching strings or fixture base is
   used in acceptance.
3. For CONST, CONST2 and _DATA require a complete initialized 32-bit contribution
   inside DGROUP. Apply all its own fixups, require the exact HIGHLOW set and
   compare every byte, including alignment and unreferenced tails. Follow
   nested references recursively. An unresolved field, cycle, coverage hole,
   wrong pointer or changed byte prevents proof. A proven initialized contribution
   closes its own address. Any pending dependencies needed by its contents still
   propagate. A _BSS contribution must lie entirely inside .bss and have no
   initialized bytes, outgoing fixups or overlapping oracle relocation. Verify
   the zero range, but keep every such dependency pending-binding.
4. Save the base, section, size and sorted incoming site VAs for each contribution
   used by accepted code, including transitive data dependencies. Initialized
   records also pin the SHA-256 of the fully resolved bytes. Verify derives all
   obligations anew and requires record equality. No two claimed contributions
   may overlap, including across TUs. Adjacent ranges are allowed. No data bytes
   are credited toward function progress.
5. Pre-migration entries without a data version can replay only their existing
   named data anchors, with complete content or BSS checks and overlap accounting.
   They cannot infer any new base. Renewing a TU installs the explicit obligations.
   Older BSS dependencies also count as pending.

The declaration model in `research/datalayout/layout_model.py` predicts relative
offsets from supplied names, sizes, alignments and declaration events. That is
useful for falsifying candidate order. The model has no independent source of
original declarations, completeness, linker ordering or absolute base. Multiple
inputs reproduce the same object layout. Agreement with the candidate OMF cannot
close a BSS dependency.

### Round 5 proof cases

**Unreliable field coordinates in differing peers.** A shorter or longer
function can put its OMF operand over unrelated oracle bytes. A different
ordinary byte or HIGHLOW set also establishes DIFF independently of the
operand value. First run the complete constraint check. Only for failed
contributions, retry without fields from such independently differing code
publics at known inventory starts. Keep those publics DIFF. Report every
excluded field in the JSON row (`excluded_sites`, computed coordinate, actual
HIGHLOW target or null, expected target if known, offset and reason).
Pin their sorted coordinates separately in the contribution obligation.
Unplaced sources, unsupported fields, unresolved peers that differ only by a
target value and conflicting retained sites still block. Never infer a new
source coordinate by scanning nearby instructions.

On retry require two non-overlapping direct code sites to **different offsets**
from requested or previously accepted functions, or an active confirmed
PUBDEF anchor. A review map only locates source fields. Trial placements
are prospective claims. Final verification takes the witness set from the
ledger and re-proves every member. A missing witness fails replay. Two uses
of one string do not qualify. All retained equations must agree with the
same base. Resolve the entire contribution as usual and, for initialized
data on this path, reject a second occurrence of the complete resolved
bytes anywhere in file-backed DGROUP, including an overlapping occurrence.
The uniqueness test only rejects, it never selects an address.

A conflicting _DATA owner cannot authorize a CONST placement. There is one
additional check for a separately anchored, fixup-free CONST leaf. When
_DATA has only code inputs, a unique observed offset-zero origin equal to
its provisional base and a base conflict elsewhere, still check **all** its
pointers into CONST at that origin. Require two distinct claimed CONST
offsets, byte uniqueness and exact pointer agreement. Record the origin in
`pointer_checks`. The conflicting owner remains unproved, has no reserved
range and cannot bind any code. This handles the name-pointer array in
fall_3d without blessing the incompatible radar offsets.

**Counterexample.** Two operands can both be off by the same amount if an
array declaration omitted its first element. With duplicate initialized
content even perfect field agreement could select the wrong object. Whole
content and uniqueness rule out that duplicate under the fixed contribution
model. They cannot establish that the C author recovered the original
declaration boundaries. A shifted all-zero BSS slice can still pass, even
with multiple distinct offsets. Each encoded operand must independently
resolve to the exact oracle address and the full zero interval must be
unclaimed. Such storage remains pending-binding. No layout or TU closure
is inferred. Global overlap is checked by `gate.verify`, including prior
and transitive obligations. Raw comparison alone does not reserve anything.

**Initialized local pointer.** For _DATA with at least one independent
incoming code field, derive the base without using the self-edge. An edge
from the contribution to itself cannot start propagation. Require every
incoming equation including the self-edge to agree, with no excluded peer
for this contribution. Only while resolving that same buffer may a recorded
FLAT dword at the exact source offset use its already constrained in-range
local target. Store the map of absolute site to local offset under `self`.
No provisional success escapes the recursive call. All other references
still undergo normal resolution and propagate dependencies. The coverage,
HIGHLOW set, byte, hash and reservation checks include the whole buffer.
For keys the cursor at 00491174 uses 00491010 + 324 = 00491154. Recursion
through a second segment still fails.

**Indexed operands.** Only primary LOC9 own EXTDEF references to the local
offset-zero _BSS objects below may encode a pre-base displacement. Require
the exact reader, site, symbol, signed stride, HIGHLOW and oracle dword,
an independent ordinary offset-zero field and space for every access.
Never use the exceptional site to seed the base. The signed value is used
only at that fixup. Arbitrary pre-base pointers and wraparound fail.

* At 0042013e the store uses incremented EAX and _accum minus one.
  The ordinary base is 00574b30 at 0042010b. The counter at 00574c34
  starts at zero (004200c4 and 004203b9), increments before the store,
  and flushes at 254. The positive-count path resets it at 00420124.
  The locked counter references are the two initializers, flush reads
  004200db and 00420111, reset and the load/store at 00420137/00420143.
  Under normal sequential execution this writes offsets 0 through 253.
* At 00431dbb _text minus four uses EDX zeroed at 00431d99, incremented
  by four at 00431db1, preserved across 00415620 (saved at 00415625,
  restored on the return paths) and compared with 32 at 00431dbf.
  Eight dword stores cover offsets 0 through 31 from 0057f3a0,
  independently addressed at 004328cd.

**Pre-scaled dispatch.** The installed unowned span 00432dcc..00432de0
is exactly five relocated cells. ESI receives the input at 00432deb.
00432e82 copies it, 00432e86 shifts by two, __CHP preserves EAX and
00432e8e saves the scaled value at EBP-24h. Unsigned above four exits at
00432ed7. The reload feeds FF A0 at 00432edc. Require the exact inventory
span, five local targets, HIGHLOW dispatch, same-CODE OMF dispatch to the
prefix, both placements and the predecessor's 140-byte extent. Apply the
ordinary cell and reader proof. No prefix credit or generic FF A0 inference.

**Shared epilogue.** The only reviewed range-conflict case in this proposal
is 004153ec. Separate HIGHLOW entry pointers at 00490d90/00490d94 and the
matching EBP, EBX, ECX, ESI, EDI saves establish two entries. The branch at
00415417 lands at 004153d2, also reached by fall-through from 004153d0.
The nine bytes restore ESP from EBP-16, pop the saved registers and return.
Require adjacent same-CODE publics, claimed STRICT owner 00415368, exact
branch and return, full reader proof and carried owner dependencies. The
owner retains all 132 bytes including the tail. The reader adds only 240.
No new rule admits a start after an unsupported zero gap.

**ABI.** Keep explicit reviewed external overrides. A leading underscore
alone does not establish a calling convention. For example, 004778a4 calls
00485b80 with two pushed callbacks and an eight-byte caller adjustment.
The callee reads ESP+4 and ESP+8 and uses a plain return. Record the
corresponding OMF external, scope, type evidence and aliases through
`symbols.py`. Do not infer the remaining callbacks from that one setter.

### Reviewed runtime identities

`python tools/symbols.py amend FILE.json` previews a guarded JSON array. Add
`--apply` after review to take the shared writer lock and save once. Each change
specifies `name`, expected old `expect` status (or `absent`), `va`, new `status`,
`provenance` and `evidence`. Supply `kind` for new entries. Optional `rename`
preserves the former name as a lookup alias and the full old record under
`previous`. Stale VAs, conflicting names and attempts to author matched records
fail. Active bindings cannot be redirected.

Compiler helpers can carry a literal OMF `external` with `abi_evidence`.
For example the lib identity `__CHP` at 004797c0 uses exactly that external.
The old label `round` is a lookup alias only. A helper's optional `abi_aliases`
can bind multiple literal PUBDEFs when the pinned library scan independently
finds them at one address in the same member, as with __I8M and __U8M.
These require exact+sites and an inventory runtime entry. The checker recomputes
the helper identities. Data-only linker markers are outside the CODE proof.

## Implication, publication and progress

`promote.py --imply` starts only with explicitly requested RELOC_NORMALIZED
functions. Every other byte must already match, including resolved fields. For
each remaining external, recover the destination from the oracle dword, adding
the field end for rel32. Subtract the OMF addend and displacement to obtain the
symbol base. Calls must resolve exactly to inventory starts. Both data base and
effective target must be inside DGROUP or .bss. No imported, unknown-segment or
cross-function interior address can be invented. Repeated references must agree.
Reject conflicts in either direction, including inactive names, aliases and static
scope. Rename the candidate to the canonical DB name when necessary. Rebuild and
require STRICT before retaining any proposal. Record the TU, referencing public,
site, destination and addend evidence. Verify must rediscover that witness in an
accepted function. This is a conditional identity argument. A consistent but
semantically mistaken name can still need review.

STRICT splits by **direct** dependencies. `pending-binding` means at least one
hypothesis or BSS dependency. The remaining STRICT functions are `closed`. A matched callee closes the caller's reference
even if the callee itself has pending references. Verify and progress compute this
split again on every rebuild. Only accepted STRICT functions enter the total.
Held is a separate review flag. Never add the two subcounts to the STRICT total.

The following example illustrates integrator commands after review of the source,
name, TU, inventory and proposed bindings. The pilot itself is a fragment. First
run a dry proposal using the candidate and inspect `promotion.json`. Publish only
from reviewed canonical files. Preserve any existing TU when integrating a fragment.

```powershell
$env:MDK_SCRATCH = 'build/infra/review'
python tools/promote.py candidates/popt/optkey.c --tu src/main/optkey.c --at close_keyboard_=00427a88 --imply
# For a new, reviewed TU only. Stop if the destination already exists.
New-Item -ItemType Directory -Force src/main | Out-Null
if (Test-Path src/main/optkey.c) { throw 'Integrate into existing TU first' }
Copy-Item -LiteralPath candidates/popt/optkey.c -Destination src/main/optkey.c
python tools/promote.py src/main/optkey.c --tu src/main/optkey.c --at close_keyboard_=00427a88 --imply --publish
python tools/verify.py
python tools/symbols.py check
python tools/progress.py --json
```

Only promote writes `recovery.json`. It never installs source or headers. Version 1
pins the oracle, inventory digest, profile, options, source and preprocessing hashes,
and STRICT publics with VA, size, local scope and any boundary/data obligations.
Publication and symbol additions share an exclusive writer lock. Each file is
atomically replaced. An ordinary ledger write error restores the prior DB. The two
files are not one filesystem transaction. After an interrupted writer, reconcile
both against the reviewed proposal before clearing any stale lock. No accepted
record may vanish, change scope, move or shrink. All peers rebuild without search,
temporary placements, fixture bindings or cached objects. Missing ledger means
zero accepted TUs.

The raw and Watcom-preprocessed policy scans reject assembly, byte emission,
pragma aux code bodies and byte-array/blob patterns. The only exception is D45: the six routines of
`src/include/inasm.h` at the SHA-256 in `config/inline_routines.json`, matched as exact statements. Standalone gate checks raw
text only. Review remains necessary for genuine data, macros and artificial steering.
There is no assembly publication path. Library signatures do not earn STRICT credit.
The proposed progress view uses an empty acceptance set. Whole-object layout, BSS
ordering, section proof, re-link and image identity remain open.

## Group publication and recovery

For an ordered group, run `python tools/promote.py --base` after reviewing
source and header changes. Use that JSON object as the value of `base`.
The other top-level key is `tus`, a nonempty array. Each entry has this shape.

```json
{
  "tu": "src/main/keys.c",
  "profile": "base",
  "at": {"close_keys_": "0042196c"},
  "reviewed": {"init_keys_": "00421920"},
  "imply": true
}
```

Only `tu` and a nonempty `at` are required. Address maps use hex strings.
The example illustrates syntax only. Include every necessary witness.
Run `python tools/promote.py --batch manifest.json` for a dry run. Add
`--publish` to install the group after review. One lock covers checking
the ledger, DB, inventory, toolchain and complete src tree hashes, staging
fresh objects from canonical sources, one final fresh gate over every
proposed and prior TU and a second hash check. Each TU appears once.
Ordering can matter for later consumers of earlier bindings. A conflict
or a failure at the last TU leaves the group unpublished.

The two canonical paths cannot be replaced in a single filesystem operation.
Group publication uses a logical transaction. Before replacing either file,
write `build/infra/promote.journal.json` with both prior byte strings and
intended new SHA-256 values. Canonical readers in symbols.py fail closed
while the journal exists. Check both replacements before removing the
journal, which commits the group. Exceptions trigger immediate rollback.
Raw file readers outside this protocol can observe intermediate files.
Do not delete scratch containing an outstanding journal. After a process
death, first establish the writer has exited, clear only its orphaned lock
and run `python tools/promote.py --recover` if a journal exists. Recovery
checks both files before restoring either, tolerates already restored
files and stops on unrelated changes. Re-run verify and symbols check.
This covers process interruption, without a power-loss durability guarantee.

## Oracle restoration study

The optional reviewed file `config/oracle_patches.json` is absent by default.
The initial format deliberately admits only the Q1 opcode. A reviewer
must supply their identity. This example is illustrative.

```json
{
  "version": 1,
  "oracle": "mdkd3d",
  "reviewed_by": "reviewer",
  "patches": [
    {"site": "00402945", "patched": "b8", "original": "e8",
     "evidence": "tumap:00479160"}
  ]
}
```

The independently mapped check function, unchanged displacement and
following test/branch in each of the three locked images support an
original call. Pristine retail bytes remain unavailable. Reject duplicate,
stale or unsupported sites and evidence. After normal comparison only a
fully resolved body with a sole byte mismatch may qualify. Require the
exact resolved call target at the following field, an opcode outside all
fixups and equality of the entire extent against the reviewed expectation.
Keep the original want bytes and mismatch diagnostic. `STRICT_RESTORED`
is a separate result, ineligible for promotion or STRICT totals. Run
`python tools/oracle_patches.py` for unreviewed candidate sites only.

## Dashboard and controls

`python tools/status.py` rebuilds the ledger, groups accepted bytes by
direct closure and ranks distinct pending dependencies by sole-blocker
bytes. BSS uses TU and base as identity. The held list includes already
accepted exceptions. Historical lane reports can include fixture results.
Only explicitly described dry runs get `reported_dry`. Supply `--dry file.json`
with a map of normalized tumap lane to reviewed dry hex VA list to compare
deduplicated dry, unpublished and published bytes. Missing dry evidence
is unknown. Neither dry input nor a worker report is a gate input.

The cost snapshot uses research/process/sessions.csv UUIDs and the three
usage counters to join research/efficiency/usd_by_session.csv. Alias rows
do not multiply cost. Unmatched or ambiguous exports are listed separately,
with no invented session assignment. The session snapshot may include open
sessions. Figures use the research estimates, not billing records.

Run `python tools/test_gate.py` without selectors for the full suite.
The mandatory interior switch and aggregate controls compile small tracked
fixtures in tools/fixtures derived from the two pilot C examples. The suite
requires both their completion markers. The optional draft inventory
test remains separate from those controls.
