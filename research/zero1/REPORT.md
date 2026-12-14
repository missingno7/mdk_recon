# Zero-difference targets, primary MDKD3D

## Decision for the integrator

The 16 requested extents total **6,253 B** across nine TUs. Fresh scoped builds give **13 RELOC_NORMALIZED / 4,693 B** and **3 DIFF / 1,560 B**. DIFF is the comparator diagnosis for an unresolved function. No behavioral equivalence is asserted.

**Unchanged source yields zero new STRICT.** None of 38 promotion preparations succeeded, including joint claims and the full 15-name catalog trial. Two isolated C patches plus the three guarded identities in [required.json](required.json) gave **five new STRICT / 2,064 B** under the existing whole-state verifier. This is a conditional dry run. No acceptance, publication or change to a canonical input was made.

| Replay | STRICT | STRICT bytes | Closed | Closed bytes | Pending binding | D39 receipts |
|---|---:|---:|---:|---:|---:|---:|
| Fresh baseline, 112 TUs | 1,080 | 375,325 | 1,002 | 244,688 | 78 | 127 |
| Two scratch sources, three bindings | 1,085 | 377,389 | 1,006 | 246,340 | 79 | 129 |
| Change | +5 | +2,064 | +4 | +1,652 | +1 | +2 |

All five new receipts have equal expected and linked bytes, no problems and no missing fields. No pre-existing function changed closure or lost STRICT. The verifier's separate normalized set went from seven to four. No additional unlisted function gained credit. See [summary.json](summary.json), [the five receipts](required_claims.json) and [input hashes](current_inputs.json).

| New STRICT public | VA | Bytes | Closure |
|---|---|---:|---|
| `create_bullet_` | 00461e88 | 1,276 | closed |
| `_enumerate_draw_driver@16` | 00473d20 | 412 | pending, no independent BSS start at zero |
| `shutdown_dd_` | 00474314 | 152 | closed |
| `lockFrame_` | 004743ac | 164 | closed under D39 |
| `unlockFrame_` | 00474450 | 60 | closed under D39 |

## How to read the measurements

[obligations.csv](obligations.csv) joins all 16 by VA, including the stale name `close_load_`. [fields.csv](fields.csv) lists every scoped unresolved field, its segment or external symbol, object offset and primary target. Of 71 entries, 69 have HIGHLOW, one is REL32 and one has no corresponding HIGHLOW. An invalid field has no inferred target. `still_missing` and `joint_amended` describe the unchanged-source, full-catalog trial. A resolved name alone leaves any byte or relocation mismatch in force. `projected` and `credit_bytes` reflect the five actual whole-state receipts. Other rows retain their diagnostic status.

[segments.csv](segments.csv) gives sizes, candidate bases, whole-buffer hashes, overlapping DGROUP occurrence counts, name roots, retained offsets and error text. `whole_buffer=STRICT` means only that the segment comparison at that base passed. Only claiming rows can supply a ledger record. Bases come from the tool or concordant primary fields less OMF offsets. A unique literal search for an unplaced buffer without fixups is diagnostic only. The locked PE supplies every expected byte. No overlap with another recorded contribution was found for the checked ranges.

[inbound.csv](inbound.csv) covers local object references including rejected readers. [strict_refs.csv](strict_refs.csv) enumerates freshly replayed STRICT references landing in each range, with foreign ownership flagged. [diagnostics.json](diagnostics.json) separates tentative placement from accepted-only obligations. [bss.csv](bss.csv) is the baseline. [required_d39.json](required_d39.json) is the staged DirectDraw analysis.

### Evidence rules used

* D15 attempts all inbound fields first. On failure it can exclude independently differing readers on retry. `object_data.different` checks extent, HIGHLOW positions and ordinary bytes independently of relocated target values. For an excluded contribution the retry needs two nonoverlapping direct claim fields at distinct nonnegative offsets, or a confirmed named origin. It also needs whole-content proof, unique initialized content, no self-edge and global non-overlap. Multiple uses of one offset fail the offset test. A named origin does not waive uniqueness on retry.
* Two claims can contribute different offsets in the same TU. The implementation counts offsets in the claim set, without requiring different functions or withholding each function in turn. Each grouped candidate here first passed the independent byte and HIGHLOW checks. No excluded reader supplies a retry vote. Reviewed placements locate fields only. Foreign STRICT references corroborate identities but cannot replace local claim sites. The DirectDraw result uses an all-site agreement, with **no** retry exclusions for its two records.
* No new self-pointer, indexed-address, CODE or ABI exception was used. D16–20 and D24 stay in force, including the exact debug metadata filter. D39 separately withholds all fields of each BSS consumer. D39a's reviewed sound clear cannot apply here. D40 grades concern functional identity at the stated address. All spellings are reconstructed. No grade B suggestion rests only on a single witness.
* The comparison follows the analyses in `docs/integration/proof3.md`, `bss1` and `proof4` and the current decisions. In particular, opthelp's precedent does not license a single repeated offset for optload. A COFF/OMF label or visually similar literal alone never supplies a placement.

## Verified changes in the scratch replay

### DirectDraw, four consumers of one initialized record

The original 28-byte `_DATA` at 00492310 occurs **5,965** times in DGROUP. The callback needs +0 and the external thunk. Shutdown needs +0/+4/+8/+12/+20, lock needs +8/+16/+24 and unlock needs +16/+24. In the baseline `init_direct_draw_` at 00473ebc emits a primary-surface field at 00474062 where the image has no HIGHLOW. Its real field is 00474065. That one conflict removes all 24 of this reader's fields on retry. The other 20 fields cover every offset, but content ambiguity vetoes the record. Six confirmed roots and 26 foreign STRICT references corroborate the range, including `play_end_movie_` at 00477907 to +0, `_show_movie_frame` at 00477139 to +8 and `init_direct_draw_palette_` at 00470286 to +20.

[format.patch](format.patch) qualifies just the existing `pixel_format.size` store through a volatile typed lvalue before the COM call. This puts the size store before the surface read, returning the field to 00474065. **This is a compiler scheduling choice for review. There is no evidence the original author wrote volatile.** The 1,112-byte reader still differs in four ordinary bytes from +0x1a6, with ECX/EDX interchanged in the call setup. It is a reviewed field source only. All 44 initialized fields now agree with no excluded site. The initial all-site path checks complete contents and does not invoke retry uniqueness. No target function in this TU was edited.

The new `_BSS` record at 00582a90 covers exactly 2,960 bytes at alignment four. The claiming record has 38 local sites. Of four further image pointers, three are prior STRICT references by `optperf_diagnostics_` to `dd_hardware_caps` interiors at +2380/+2327. The range is zero, without touching HIGHLOW, and passes the order check after `src/d3d/d3d_init.c` with zero excess in an open interval. Ordering grants no credit.

* After withholding `lockFrame_`, fields 00473d4f and 00473d2b of the STRICT callback supply named starts +0 and +2316.
* After withholding `unlockFrame_`, 00473d4f and 0047441a supply +0 and +2208. Its own +2244 is interior.
* Withhold the callback and the only +0 witness disappears. The foreign interiors cannot replace it. A different STRICT reader of the start of `draw_drivers` would be needed. Shutdown does not require this BSS discharge.

The import binding is D40 A. Direct calls at 00473df0 and 00473f38 reach the six-byte jump at 0048e3b2 via 0048f434, the PE import for DDRAW.dll DirectDrawCreate. The fresh external is `_DirectDrawCreate@12`. The guarded name `DirectDrawCreate_thunk` keeps the callable jump distinct from the existing IAT symbol.

### tr_bull, one consumer and a refreshed CONST record

The current `create_bullet_` has 25 differing ordinary bytes from 004622ea, body +0x462. The receipt includes a 20-byte switch prefix, hence +0x476. Two external fields are also missing. [focus_int.patch](focus_int.patch) introduces a typed `alien_data *focus` temporary at the existing assignment and uses the integer declaration of `locked_object` seen in `traverse.c` and `tr_alien.c`. It preserves the focus value through the assignment. The new receipt verifies the full extent. The 352-byte CONST at 0049742c has one content hit. Existing STRICT `calc_bullet_camera_` fields 00461723 and 004619d2 witness +0 and +24. Eight sites return from exclusion to the record, increasing retained sites from 32 to 40 and reducing exclusions from 38 to 30. The base, size and digest are unchanged.

* `airstrike_available` at 00573bd8, D40 B. The call at 0041f1fd passes confirmed `strikeTarget` as output, stores success at 0041f203 and retests at 0041f23d. Creation tests the result at 00461ea2.
* `locked_object` at 00573a8c, D40 B. A one is stored at 0043bc0d beside the focus update at 0043bc06. Tests at 0043b99f and 004678da corroborate the gate at 00462040. This is also `damp_loc` +0xcc, the lock flag in the reconstructed DAMP layout. The proposal identifies a functional alias and makes no claim of separate allocation.

## Remaining eleven functions

### Single-offset retries

* `cyl_pt_in_tri_` lacks just 00409e07 to 00493510, double 0.1 at +40 in the unique 48-byte CONST at 004934e8. The two cylinder BSP peers fail extent checks. No independent STRICT CONST reader or named origin survives. The separate 24-byte `_DATA` at 00490578 is unique and passes with 00409e19 and 00409e2d to +0/+4. There is no accepted new consumer for that record.
* `close_load_` is now `optload_finit_` at 00428f9c. The old ordinary-byte objection has gone away. The reviewed `load_menu_` at 00429100 supplies placement for an otherwise unplaced peer. Both it and `open_load_` fail extent checks. The unique 99-byte CONST at 00495254 has three remaining references to **one** path at +8, fields 00428fd7, 00429009 and 0042905c. Five proposed data identities resolve the other nine fields. The allocation and nine-byte qsort at 00428e53 distinguish `save_names` and `save_count`, preview result storage at 0042955f identifies `save_status`, the 0x1500 allocation and palette restore identify `save_luts`, and six slots cleared with stride four identify `previews`.
* `setup_all_ob_` has just 0043105d to 00496164, the overflow diagnostic at +92 in the unique 115-byte CONST at 00496108. `setup_one_ob_` at 00430cf0 emits 720 vs 728 bytes. Its placement suffices for the call but its excluded fields cannot witness data.

For each of these records, restore a second distinct claim offset from a matching peer, establish an independently confirmed own origin, or repair every inbound field for the all-site pass. Unique content alone did not pass.

### Repeated initialized contributions

* `draw_trilist_` and `draw_bsp_node_` independently pass the normalized checks. Their joint `_DATA` fields reach +0 and +4 of eight zero bytes at 00490c68. The former supplies three edge-color reads and the latter eight `dampobjlist` uses. `BSP_PlaceObjects_` emits 2,012 vs 2,008 bytes. Retry finds **7,332** content hits. The `force_edge_color` root is supported by three line draws and the toggle at 00467da9/00467dba. The sole `reverse_bsp_order` field at 0040ba2f has a distinctive D40 A use pattern. The branch at 0040ba38 selects opposite plane comparisons at 0040ba46 and 0040bbcf and reverses child traversal. This identity is reviewable independently. Keep the four `draw_trilist_` calls placed together with the node. First restore the excluded peer's data fields.
* `init_joystick_`, `joystick_available_`, `sample_mouse_` and `shutdown_direct_input_` share 24 bytes at 0049227c. The same bytes occur at 00490da4 and 00492500. Initialization uses +12, availability +16 and a call to initialization, mouse +4, shutdown +0/+4/+8. `poll_keyboard_` has three prior STRICT fields to confirmed `di_keyboard` +8, starting at 0046e388. This corroborates the middle placement. Retry still fails uniqueness. `sample_joystick_`, `sample_mouse_` and `init_direct_input_` are excluded. The latter emits 480 vs 484 bytes and has the conflicting fields. Prioritize it for the all-site check. Existing BSS placement does not guarantee closure. The prior STRICT starts at +52/+60 lack +0. Recheck after new claims.
* `sample_mouse_` also differs in 91 positions outside the candidate field mask from 0046e911. Its candidate buttons field at 0046e9d3 is invalid. The image field is 0046e9d0. Restoring `LONG result` before `MouseState state` in a control returns RELOC_NORMALIZED, leaving the data ambiguity. The five mouse proposals use CreateDevice and the 16-byte state read, Acquire and the `window.c` +12 guard, window button stores and centered motion accumulators subtracting 320 and 200. Exact role evidence and field VAs are in [amend.json](amend.json) and [identity_sites.json](identity_sites.json).

### CODE ownership

* `FALL3D_SetupRadarModel_` has one unresolved external, 00412fb3 to 0040fec0. The existing CONST at 00493870 and `_DATA` at 00490cbc already pass. There is no required new BSS record. The radar template lies in CODE, outside the data symbol domain.
* `open_d3d_` has **zero unresolved fields** and all 32 body bytes agree. A 24-byte prefix before the first public is unowned. The actual promotion check rejects it. See [the review proposal](PROPOSAL.md) and [prefix measurements](prefixes.json). Neither case contributes projected bytes.

## Negative controls and limitations

Ordinary pointer and bounding-box temporaries failed to recover the bullet extent. A sound declaration experiment could change code generation but broke the reconstructed typed aggregate, so it was discarded. Including `tr_damp.h` directly collided with BSP declarations. Ordinary size/status expressions did not restore the surface field. Qualifying the entire pixel format risked qualifier loss at API calls. Only the single-store variant went forward. Experimental sources and drivers remain under `build/z1/` including `controls.py`, `focus.py`, `dtest.py`, `d2.py` and `dcheck.py`. The precise historical C spelling remains unknown for both proposed patches.

An earlier whole-state attempt encountered concurrent source changes and a partial snapshot omitted a local movie header. The earlier 1,077-row results are superseded. The final unmodified and staged replays use the same protected 1,080-row baseline. All 16 raw and scoped target rows also compared equal across the two measurement sets. Three unrelated additions are included only in the baseline. The scripts reject drift between baseline measurements. Refresh everything if those inputs move.

## Reproduction and handoff

From repository root, with the pinned compiler available, run the following in order. The first command invokes `python -B tools/try.py <source> --find --json --scratch build/z1` and repeats with `--tu <source> --segments` for each TU. A nonzero try exit on incomplete TUs is expected. Scoped stamps include preprocessed hashes. Unscoped path-dependent preprocessing can differ, so the script checks source hashes and flags across modes and full stamps within the scoped mode.

```text
python -B research/zero1/remeasure.py
python -B research/zero1/current_prior.py
python -B research/zero1/audit.py
python -B research/zero1/evidence.py
python -B tools/symbols.py amend research/zero1/required.json
python -B tools/symbols.py amend research/zero1/amend.json
python -B research/zero1/current.py
python -B research/zero1/check.py
git apply --check research/zero1/focus_int.patch
git apply --check research/zero1/format.patch
```

`audit.py` uses the existing `promote.prepare` and object-data path on 16 singletons and three joint sets, twice. [dry_runs.json](dry_runs.json) records the errors. A separate CLI control, `python -B tools/promote.py src/d3d/optd3d.c --tu src/d3d/optd3d.c --at open_d3d_=00475fe8 --json --scratch build/z1`, produced `build/z1/promotion.json`. `current.py` stages source copies and catalog changes in scratch and memory, prepares the two TUs in order and calls `promote.verify_proposal` for the full gate. No publisher or batch lock is needed. `check.py` compares actual receipts, closure sets, D39 records, field counts and byte totals.

* [required.json](required.json) is the minimal guarded amendment set used for replay. [amend.json](amend.json) is the **alternative** 15-entry review set, including those same three. Both passed amendment preview separately. Do not stack them.
* [proposed_records.json](proposed_records.json) holds the two new DirectDraw records and one refreshed tr_bull record in ledger data format by TU. [proposed_entries.json](proposed_entries.json) gives the enclosing TU entries. [d39_additions.json](d39_additions.json) contains the two additional per-consumer proofs. These are replay outputs for comparison.
* [batch_template.json](batch_template.json) uses the promotion manifest schema with anticipated **post-review** LF source and minimal catalog hashes. It is not a manifest for the unchanged checkout. Check source review, including the volatile store and the flag alias, then regenerate the guarded base and receipts if any input differs. No decision or inventory edits are part of this batch.
