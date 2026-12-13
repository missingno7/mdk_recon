# Infra 8 | Assembly in the gate and asm01 review

## Outcome

**Verified on canonical state** - 44/44 gate tests passed. The full rebuild before and after the change returns 98 TUs, 843 STRICT, 305,763 bytes, 24 RELOC_NORMALIZED, 229 closed, 614 pending-binding, 29 held-boundary and zero STRICT_RESTORED. All twelve asm01 candidates are still ineligible. No canonical source, configuration, inventory, symbol database or recovery ledger was edited. No publication or commit.

**Verified in scratch only** - With both proposed diffs, the source spelling changes in [rename.json](rename.json), and two new external hypotheses, a nine-TU dry batch rebuilt **855 STRICT / 309,126 bytes**. The increase is 12 functions / 3,363 bytes. Seven new functions are closed (1,325 bytes). Five are STRICT pending-binding (2,038 bytes). The resulting totals are 236 closed, 619 pending-binding, 29 held-boundary and 24 RELOC_NORMALIZED. The held count tracks separately accepted exceptions. None of the twelve use one. Publication was false. No data placement was promoted.

**Recommendation for review** - Approve [decisions.md](decisions.md) for all 12 entries with unchanged extents, [inventory.diff](inventory.diff) for the corresponding classification changes, and [toolchain.diff](toolchain.diff) for TASM32. These are proposals. Keep the two bias objects distinct and the four external data symbols provisional. The dry batch does not establish historical object cuts or close storage ownership.

## Tools and safeguards

- `tools/cc.py` resolves a per-TU override first, then `asm_default` for assembly, then the existing C default for C. Without the proposed profile an unconfigured assembly build fails closed. The C compiler driver stays C-only.
- `tools/asm.py` retains standalone diagnostic assembly. The gate path requires `tasm32-50`'s tool, exact options `-ml -m5`, and the reviewed executable hash through the install checks and an independent pin. The proposed installation is `C:/tools/tasm-5.0/expanded/tasm32.exe`, SHA-256 `ba50fe547863b96242d98cff54cdf95ab268a8682395afad172eedbfc46c5b26`. It assembles a private copy under a fixed filename with a minimal environment, requesting an object and listing. The version is a reproducing choice. The asm01 comparative probes report identical TASM32 4.0 output and a MASM 5.10A VGA match. I tested 5.0 here.
- `tools/gate.py` checks the source language against the TU suffix, validates `src/dir/file.asm`, rebuilds from source and records the source digest, profile, options, executable path and executable digest. The same OMF reader, extent, coverage, fixup, peer, data, witness, held and whole-state checks run. Assembly requires one CODE segment named `_TEXT` and an eligible inventory entry of kind `asm`. The final ledger checks enforce kind per language. C raw and preprocessed checks remain in place.
- The accepted assembly syntax is a small self-contained MASM-style subset covering these sources. Includes, macros, raw binary input, conditional assembly, text equates and unsupported directives are refused. DB/DW/DD/DQ/DT require a data segment or an explicit table label in CODE. PUBLIC entry labels cannot authorize a table. For CODE tables the TASM symbol listing supplies the offset, and the checked element widths supply their size. Any overlap with a claimed function needs existing embedded or owned data coverage. Naming a blob cannot turn instructions into a table. Future syntax extensions need their own review. The standalone probe does not confer acceptance.
- `tools/promote.py` uses its existing proposal and batch paths through the new profile selection and checked build. The CLI help now covers assembly. `tools/verify.py` replays the stamped units and reports the assembly subset when present. No edits to compare, object-data proof, symbols or inventory generation.
- `tools/test_gate.py` adds a real assembler proof and policy controls, including refused raw DB runs, a labelled DB replacing the single RET with the identical byte, valid DATA and labelled CODE tables, a wrong tool/hash/stamp, wrong kind, held entry, changed instruction and changed extent. The positive test changes eligibility only in memory.

## Boundary evidence

[decisions.md](decisions.md) gives individual decision text. [boundaries.csv](boundaries.csv) indexes all 12 candidate and proposed PUBLIC names, primary ranges, calls, relocated pointers, terminal instructions, RET sites, zero gaps, Ghidra ranges, sibling ranges, OMF offsets, segment sizes and alignment. All VAs are hexadecimal and ends exclusive. Blank Ghidra or MDK95 fields mean no range found under the stated test. [evidence.json](evidence.json) includes the raw reference scans, inventory evidence, adjacent bytes and sibling details. [omf.json](omf.json) records the actual assembler output.

**Verified** - The primary extents came from the pinned inventory and locked MDKD3D image. Independent 32-bit instruction walks cover every byte and reach every decoded instruction with no direct branch leaving an extent. Ten bodies finish with RET. The two line routines finish with backward jumps to separate restores. Each body contains one RET. All eight nonempty trailing gaps are ownerless padding, 61 zero bytes total through the next paragraph. Four entries have no gap, including the cut before the unaligned `combine_bytes` at 00470cdc. Nothing charges fill to a function.

The inventory and a scan of AUTO for external E8/E9 rel32 transfers plus all PE HIGHLOW pointers give three primary direct call sites and eight pointer sites. Seven starts have no such primary reference. An apparent E8 at 0041e4df falls inside `mov [ebp-18h],eax` at 0041e4dd. Its supposed destination 004160cd is inside a branch encoding. It is excluded. The scan does not rule out calculated transfers. The pinned Ghidra export covers exactly `scan_words` and `scale_words` among these entries. The other ten have no overlapping exported function range.

For each sibling, the search used the primary bytes outside the actual HIGHLOW fields and required exactly the same relative HIGHLOW positions. Each full hit passed the instruction walk. All 12 MDK3DFX and seven MDK95 hits are unique and agree with `research/tumap/functions.csv`. These are cross-build correspondences only. The raw sibling transfer signatures in the JSON are supporting observations. MDK95 has no full hit for either pixel lookup, scan_words, scale_words or combine_bytes.

**Supported hypotheses** - The MDK95 ranges 0046d780-0046d8e2 and 0046d8e2-0046d9c1 likely represent scale/combine variants. They have adjacent seven-save and four-save entries, 360-row loops, symmetric returns and call signatures at 00412883 and 00410070. Their code differs, including local storage and loads. Both ranges walk cleanly. They supply no primary extent override. The common six-save prefix alone is ambiguous for the lookup pair. No alternate MDK95 ranges are assigned to those entries or scan_words.

All nine fresh OMF objects have fully covered PUBLIC USE32 `_TEXT` CODE segments. Four units using `.model flat` and `.code` emit DWORD alignment (SEGDEF 5) and an empty `_DATA`. The other five emit PARA (3). The three pairs split at PUBLIC offsets 160, 96 and 412 respectively. Every PUBLIC-to-next-PUBLIC or segment-end length agrees with the primary extent. OMF supplies corroboration only. The 61 bytes of fill are absent from these segments. Historical assembler choice, exact object grouping and the origin of the fill remain open.

## Relocation proof and limits

[relocations.csv](relocations.csv) records each site, OMF offset, instruction, target, section, basis and both sibling targets. All eight are absolute 32-bit OMF location 9 fields with a FLAT group frame, zero displacement and zero stored addend, at PE HIGHLOW sites. Fresh replay resolves all 32 bytes. No fields were masked for STRICT.

| Primary field | Proposed external | Target | Binding witness |
|---|---|---|---|
| 0040101c | _remap_bias | 00490010 | New pixel_remap_ FLD witness at this site |
| 00401093 | _screen | 00574430 | Existing intro_frame_ 00421847 |
| 0040f9d4 | _raster_bias | 00490c90 | New raster_float_ FLD witness at this site |
| 0040fa4b | _screen | 00574430 | Existing intro_frame_ 00421847 |
| 0040fbc9 | _screen | 00574430 | Existing intro_frame_ 00421847 |
| 0040fc58 | _light_luts | 005738e4 | Existing traversal_init_ 0041bac4 |
| 0040fc74 | _screen | 00574430 | Existing intro_frame_ 00421847 |
| 00416109 | _screen | 00574430 | Existing intro_frame_ 00421847 |

The two existing BSS hypotheses have independent locked-image witnesses, with 14 and 29 total primary HIGHLOW references respectively. Each bias address has one primary HIGHLOW and contains the same four file bytes `00 00 c0 59` (single-precision 1.5 times 2^52). That pattern occurs twice in DGROUP in each of the three images. Both siblings also use two distinct targets. `promote.imply` records each primary site and target as a separate external hypothesis, replayed by the existing witness check. The five readers stay pending-binding. No unresolved field blocks function STRICT in the proposed state. Closing the bindings still needs independent storage proof for both BSS globals and both bias locations.

There is no claimed local contribution or unique content inference under D15. The duplicate constants cannot identify an owner by content alone. No D16 self edge, D17 indexed exception, D18 shared return or table exception, D24 debug witness or D27 supersession is used. D19 whole-batch checks run with writing disabled. D20 ABI rules are unchanged. [controls.json](controls.json) records all 12 holds with the original inventory and the results for each field after removing the corresponding binding (RELOC_NORMALIZED) or shifting it by four (DIFF at the field). The perturbations are in-memory only.

## Dry-run procedure and negative results

[original.json](original.json) records the untouched candidate builds with proposed eligibility and profile. Seven are STRICT by comparison and five RELOC_NORMALIZED. These raw labels are unsuitable for direct publication under the current symbol conventions. The scratch copies use the existing function spellings `blit_transparent_pixels_`, `blit_skull_row_`, `draw_scan_pixels_` at the three previously named addresses, ordinary trailing underscores for the other PUBLICs and leading underscores for the four data externals. [rename.json](rename.json) lists all substitutions. The controls compare the complete assembled segment bytes and fixup descriptors before and after renaming. No instruction or field layout changed.

After renaming, ten compare STRICT before inference. Only pixel_remap and raster_float need `imply`. [manifest.json](manifest.json) is bound to the scratch tree. [batch.json](batch.json) contains the nine stamped entries and publication flag. [proof.json](proof.json) captures the actual whole-state replay, per-function digests, resolved sites, closure and proposed symbol changes. All 12 compare STRICT, including the eight fields. Neither the old nor the proposed state is published by these scripts.

The scratch copy under `build/infra8/s` has copied tools, config, sources, a scratch ledger with the proposed inventory digest, and absolute references to the original read-only oracles. Using the copied C include paths directly caused two reproducible Watcom failures despite equal source and preprocessing stamps. With scratch under `infra8/work`, `intersect_itrilist_` measured 188 instead of 152 and its data obligations changed. With scratch under `infra8`, `init_texture_pool_` measured 176 instead of 144. [paths.json](paths.json) gives isolated controls. The explanation for the path sensitivity is unknown.

The successful run uses `build/infra8` for compiler scratch. The dry harness passes the canonical C source paths read-only via the existing `gate.verify(sources=...)` interface and sets the C include root accordingly. It checks all canonical source hashes against the scratch copies before and after replay. The wrapper captures the real verifier return and catalog changes. Every C TU rebuilds. All new assembly sources, profile, inventory and proposal state come from scratch. No claim is skipped or accepted from a receipt. A second run reproduced 855 STRICT.

## mve_decode survey only

[movie.json](movie.json) records 85 held entries totalling 25,866 bytes within 00487c2c-0048e13c. Nineteen entries have direct callers and 53 have pointer references. The interval contains 396 HIGHLOW sites to 92 distinct targets (55 AUTO, 14 DGROUP, 23 BSS). DGROUP tables at 0049b140 and 0049ba00 contain runs of 32 and 16 relocated code pointers. The listing-end conflicts at 00488609, 0048a084 and 0048b1d8 need review first.

Map dispatch destinations, shared state and overlapping tails before deciding which labels deserve independent extents or PUBLICs. Check returns, unconditional jumps, alignment and data ownership against the sibling builds. Prove table and internal targets through the existing OMF checks, separating data contribution proof from provisional externals. Review any extra assembler syntax with controls. The VGA match gives no assurance that the codec used the same tool. No matching or eligibility change was attempted here.

## Reproduction and supervisor action

PowerShell from the repository root, with the original 843-claim baseline and local toolchains. See `baseline.log`, `tests.log`, `verify.log` and `dry.log`.

~~~powershell
$env:MDK_SCRATCH = "build/infra8"
python -B tools/test_gate.py
python -B tools/verify.py
python -B build/infra8/dry.py
python -B build/infra8/review.py
python -B build/infra8/controls.py
python -B build/infra8/paths.py
git apply --check build/infra8/toolchain.diff build/infra8/inventory.diff
git -c core.whitespace=cr-at-eol diff --check
~~~

Both patch checks pass. The proposed toolchain patch preserves CRLF and the inventory patch preserves LF. The scripts regenerate scratch evidence only. The profile lacks canonical approval until reviewed. After review, encode the approved entries in the inventory generator, regenerate and compare the inventory, update the inventory pin through the supervisor process, review the renamed assembly and two hypothesis witnesses, and create a fresh canonical batch base. Do not reuse the scratch manifest for publication. Include the previously untracked `tools/asm.py` when integrating.
