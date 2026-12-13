# Proof 4 | Binding review at D39

Research only, on e7defab (brief following 5fb45ad). [Baseline hashes](baseline.json) pin the catalog, ledger, source and toolchain inputs. No publication or changes to protected state. All addresses below are primary image VAs in hex unless marked otherwise. Sizes and offsets in the tables are decimal.

## Verified baseline and ranking

The protected build reproduced all 1,077 STRICT game entries (374,673 bytes), including 879 closed (190,308 bytes) and 198 pending (184,365 bytes). All 121 D39 records agree. Seven RELOC_NORMALIZED entries remain separate. The only possible gain measured here is closure of already STRICT functions.

[ranked.csv](ranked.csv) counts 311 distinct obligations, comprising 30 TU placements, 41 function identities and 240 data identities. [pending.csv](pending.csv) is the inverse by consumer. Deduplicate references within each consumer and use its entire canonical extent once. Sort by sole users, then sole bytes, total users and name. A sole user has exactly one obligation of either kind. 110 such users cover 35,894 bytes. Total columns overlap. The BSS-only group has 49 users (10,364 bytes), the identity-only group 130 (65,566 bytes), and the mixed group 19 (108,435 bytes). A confirmed external identity suffices for binding. Matched status still requires a separate match.

| Obligation | Sole | Sole bytes | All users |
|---|---:|---:|---:|
| gfx_rle BSS | 6 | 1,761 | 6 |
| bni BSS | 5 | 180 | 5 |
| d3d_set_material | 4 | 2,476 | 4 |
| CHUNK_DrawBlit | 4 | 1,444 | 5 |
| mem BSS | 4 | 724 | 8 |
| winsound BSS | 4 | 408 | 5 |
| loading BSS | 3 | 483 | 3 |
| col_lut BSS | 3 | 168 | 4 |
| hit_vec_bbox_2 | 2 | 3,952 | 3 |

## D39 applied without changes

**No new placement or consumer qualifies.** [placements.csv](placements.csv) lists every contribution with an outstanding consumer or missing claim. The 24 failures are among 41 recorded claims. Six more claims have both passing and failing consumers (3d_sound, chunks, gifwrite, stats, tr_alcmd, cdcheck). Eleven are fully discharged. draw_tri, fall_3d and ddraw are three additional unclaimed ranges. The 68 outstanding rows in [withheld.csv](withheld.csv) show precisely what survives withholding each reader. Whole-TU starts in placements.csv are insufficient on their own.

The fresh gate checks D15, order and shape, computes offsets from the OMF, and admits only qualified fields. [fields.csv](fields.csv) compares 1,222 observed HIGHLOW fields against these results. There are 812 local and 32 foreign eligible fields, 14 further STRICT observations outside the admitted set, 363 in non-STRICT readers (including normalized cases) and one data pointer. An eligible field can still be interior, vetoed by order, or owned by the withheld consumer. Only qualifying starts count. The foreign route requires a unique nonlocal PUBLIC and confirmed data identity with no shadow. It adds six separate readers of gfx_rle at zero, one field in chunks, three in loading and 22 in d3d_init, all already considered.

| Failure group | Observations and next test |
|---|---|
| col_lut, findhit, gfx_rle, intro, mem, state_scale, winsound | Each object emits only one start at zero. More readers of that offset or of array elements cannot give a second start. mem already has 62 fields. See the separate span review. |
| cyl_coll, hud, keys, wininput | cyl_coll starts at 20, 48, 92 and wininput at 52, 60 in the admitted observations. hud has 20 fields but no qualifying start. keys has no emitted PUBLIC and dynamic split lengths. |
| winkeys | 004921f8 is a data pointer to 0057ffa0. Neither keyboard function supplies qualifying direct code evidence. |
| optutil, perfchec, readcfg, timer, window, d3d_execute | Each loses all starts when its only reader is removed. readcfg and timer have plausible matching leads. The other window observations hit +4 only. |
| abortcon and bni, d3d_device and d3d_init | Closed-order discrepancies of +12 and +4 bytes respectively defeat both endpoints. Audit contribution inventory, padding and order before considering additional readers. |
| loading, streamer | D39 quarantines both order inversions. loading_label and loading_extra at +20 and +32 lack matching fresh PUBLICs. Even a full clear does not cure streamer. |
| Six partial placements | SOUND_Init_ cannot use its own clear. chunks, gifwrite, stats and tr_alcmd lose the only effective zero. cdcheck retains one +32 field. |
| Three unclaimed ranges | Re-establish D15 before considering positive evidence. An inferred image interval cannot establish object ownership. |

### Conditional matching leads

[leads.csv](leads.csv) enumerates 41 TU/reader pairs. It intersects image offsets with fresh PUBLIC starts as a **search filter only**. A match must still supply an eligible fixup with the correct offset and symbol in a fresh replay. Matrix labels and results can predate D39. Eight candidate readers could help eight distinct current consumers (1,932 bytes), six without another dependency (1,728 bytes). Alternative readers overlap. These are potential gains on existing users, excluding the new reader itself.

| TU | Reader to investigate | Decisive offsets | Current potential beneficiaries |
|---|---|---|---|
| hud | 004210ac HUD_ReadBitmaps | 0 and 84 together, draw_hud has 84 alone | 00420bd0, 00420d88 |
| cyl_coll | 004093e0 cyl_bsp_coll or 00409680 bsp_sweep_node | zero and multiple further starts | 00409674, 00409c40 |
| readcfg | 0042e654 read_config | 0, 4 | 0042e9a0 |
| timer | 0043a58c profile_display | 0, 512 | 0043a4e4 |
| wininput | 0046e4b0 init_joystick or 0046e6a4 sample_joystick | 0, 24, 48 | 0046e8c8 |
| cdcheck | 00479160 check_cd, verify inventory classification first | 0047916b at 0 and 0047917c at 32 | 004791e8 |

* draw_tri 0040e770 has just 0040e7b0 at zero. A match alone cannot provide independent support. FALL3D_Action 004114a4 owns all six fields across 0, 4 and 8. There is no current PUBLIC. Investigate the two sites 17 bytes early after four agreements reported in [proof3](../../docs/integration/proof3.md).
* ddraw 00473d20 and 00473ebc each reach 0 and 2316 among other starts. Pursue both for independent witnesses after D15. The frame lock/unlock observations do not replace them.
* [span-review.md](span-review.md) gives exact bytes, endpoints, peer fields and counterexamples. The only promising additional operation for current users is SoundInit_ 0046eeb0 clearing all 6,144 bytes at 00580000 via D37 memset 004793c0. This needs a separate reviewed exception. [span-scan.csv](span-scan.csv) records the bounded search including rejected cases. D39 currently admits only SOUND_Init_ 00402b40.


## Identity evidence and limits

[identities.csv](identities.csv) covers all 281 current hypotheses. The proposed [guarded changes](amend.json) are 41 functions and 232 data slots. All retain their addresses and names. The proposal is for **binding identity**. Reconstructed labels remain reconstructed under D6. Original, original-candidate and label metadata are retained, and symbols.amend retains the old record. No new function-body match, original spelling, ABI, declaration size, array extent or object ownership follows from a confirmed address.

* **A, 125 distinctive observations.** Examples include exact resource arguments, diagnostic text, imports, SDK bytes, D37 members and combinations of typed signatures with distinctive PC use. Some are single-site inferences with independent information in the operand, callee or data. A is a review priority, never an additional proof class.
* **B, 148 convergent roles.** These rely on data flow, paired operations, parameter positions, producers and consumers or cross-image correspondence. Review grouped entries together, especially repeated values, aliases, single-reader fields and possible components of larger objects. The role may be narrower than the working label.
* **H, eight holds.** Excluded from the amendment. The flags also identify limitations on otherwise supportable proposals. No spelling correction is attempted.

The sole users unlocked from baseline appear in functions_unblocked, with potential_alone as the count. in_batch lists affected users that close in the full offer. Empty means none. Lists in different rows overlap. [transitions.csv](transitions.csv) gives one authoritative row per pending VA. [remaining.csv](remaining.csv) ranks the residual obligations.

### Evidence files and checks

1. [cross.csv](cross.csv) links evidence1 matrix users for all 281, 34 matrix targets, 12 Mac mappings with PPC traceback names and parameters, 18 PS1 mappings (five function graph rows and 13 global correspondences), and 28 typed MAIN.SYM hits including name-only hits. Use the actual confidence and mapping direction. The PS disc candidate in global_refs and the symbol build have different addresses. Same spelling alone, PC addresses inferred from a port, and reused catalog references are insufficient. Port and demo pointers are routing information.
2. [uses.csv](uses.csv) has 1,944 observations including the original site for every symbol, exact-target HIGHLOW fields, incoming calls or jumps, and selected body edges and literals. HIGHLOW and incoming sites denote fields, body sites denote instructions. Two seed fields point inside objects, dd_hardware_caps +0x3c and draw_flags +2. Other sites may be in the same function and do not automatically constitute independent evidence. The annotations are linear Capstone output. Embedded data, coincident addresses and printable bytes can mislead. The **instruction, operands and relationships**, rather than displayed catalog labels, are the evidence. Non-STRICT code can support a semantic identification only.
3. [siblings.csv](siblings.csv) records 8,345 observations including controls. Search AUTO in MDK95 and MDK3DFX for the unique longest stable run (minimum six bytes), then require at least 20 unmasked bytes, full extent agreement outside HIGHLOW and decoded E8/E9 displacements, and the same relative relocation set. [anchors.csv](anchors.csv) has 156 data targets mapping uniquely per sibling across retained uses, 71 with confirmed neighbors on both sides within 256 bytes retaining both deltas. One-sided or absent anchors are visible. These builds share code. This is diagnostic corroboration only, with no transfer of names, proof credit or D39 offsets.
4. [reviews.txt](reviews.txt), [more.txt](more.txt), [movie.txt](movie.txt) and [followup.txt](followup.txt) hold the manual rationales. The last supersedes 23 initial holds. identities.py adds literal checks, exact site evidence and cross-references. A proposal with zero other_direct_sites needs inspection of the defining instruction context, distinct data or body. The replay verifies binding effects and cannot establish the semantics by itself.

### Priority reviews

* d3d_set_material 00471290 indexes materials at 004712b0, follows +34h and +a4h, calls load_texture_surface at 004712dc and packs RGB. Triangle, fan and line callers agree. CHUNK_DrawBlit 00407048 has five creator callback writes at +10h, projects from +20h onward and submits triangles. Mac +0004d758 takes bsp_object *, PS1 8002f258 is a stub with the corresponding callback signature. These two proposals alone address eight sole users.
* hit_vec_bbox_2 and hit_vec_bbox_2_noz have the same five-pointer shape with BoundBox * third. Preserve the separation by caller sets. The first is used by FALL3D pickups, missiles and bullet creation, the second by push and wall checks. For damp_vars, selector zero at 004409dc, four words to flags and the PS flixed[4] type agree.
* 29 anim_ destinations at 004671bc are checked against consecutive EDX destination, EAX exact K_ literal and lookup call to 0040463c or 004312a0. CLIP and DRAW at 0041d8f3 and 0041d902 yield different timer stores. show_raw gates the Raw format at 0042b02e. The pair of equal window strings is separated by registration and argument position.
* FF25 jumps at 0048e3b8, 0048e3c4 and 0048e13c resolve through IAT slots 0048f424 (DirectSoundCreate), 0048f438 (DirectDrawEnumerateA) and 0048f3d4 (SetFilePointer). A boundary reference to the last stub gives no evidence of invocation. DX5 SDK INCLUDE/d3d.h lines 32 and 42 give IID_IDirect3D and IID_IDirect3DTexture. Both 16-byte encodings are checked at 00499c58 and 00499c78. INCLUDE/dinput.h line 1077 gives DIK_TAB 0x0f, matching byte 1 bit 7.
* D37 identifies malloc and free at 0047adcb and 0047aeb8 via clib3r/nmalloc and clib3r/nfree. Keep _stricmp and atoi at B for their functional aliases only. The jump to 0047afbc and decimal loop around 0047942e support the roles. Archive alias choice remains unresolved, including atoi versus 32-bit atol. No library status proposed.
* on_floor denotes a standing face pointer, incompatible with a Boolean interpretation. At 0041db09 the code dereferences the object for a BSP diagnostic. 0042ff83 installs 00491afc. See PS damp_standface. enable_motion supports the gravity gate, exit_alarm_ticks the destruction countdown. movie_frames_shown counts attempts including skips and movie_decoder_unprotected is an attempt guard. Inspect these narrower senses before adoption.

### Remaining identity questions

| Pending reader | Hold and next evidence |
|---|---|
| 00408334 | damp_jumping at 00573a44 conflicts with PS use. MAIN.SYM separates damp_chuting 800bccdc from damp_jumping 800bcd08. draw_damp, DAMP_HandleJumping and DAMP_ApplyGravity favor chuting. Compare actual transition writes. |
| 0040b558 | movement_or_cursor resembles PS damp_inertia flixed[4]. Resolve the component at +8 (verticalSpeed) and distinguish cursor storage. |
| 0041afcc | previous_anim resembles damp_sproff. Sniper reset and the integer conversion at 00464ba7 cast doubt on an animation identity. enable_control guards collision code. Seek an independent control writer. |
| 0041ba68 | traversal_timer behaves like a 1/0 sound latch near 00465059, 00465070 and 0046533a. Check all writes before assigning timer semantics. |
| 0043e690 | mortar_frames is a threshold table for thumper stages at 0043e6be..0043e6fc. The mortar association lacks support. |
| 00465e34 | air_radius and ground_radius are alternative triples selected by a displacement test at 00465e53..00465e63. Ground contact and the polarity of the two names remain uncertain. |

## Dry run and review order

| Scenario | Closed | Closed bytes | Pending |
|---|---:|---:|---:|
| Canonical baseline | 879 | 190,308 | 198 |
| A only, dependency arithmetic | 930 | 210,176 | 147 |
| Initial 250, full replay | 992 | 240,019 | 85 |
| **Final 273, full replay under D39** | **1,003** | **248,873** | **74** |
| Final plus separately reviewed winsound, arithmetic only | 1,007 | 249,281 | 70 |

[First pass](first.json) and [final summary](summary.json) record the runs. All 124 additional closures (58,565 bytes) equal the prediction from complete obligation sets. Every original STRICT entry retains its name, TU and size. All 121 D39 records agree byte for byte as structured values. No existing field disappeared. [Twelve additional fields](projected-fields.csv) appear in the hypothetical catalog. None are used for present-day D39 credit. window gains +4 alone, d3d_device and d3d_init still fail order, and ddraw has only additional interiors without a claim. The residual is 68 BSS-only consumers (118,799 bytes) and six identity-only (7,001 bytes).

Review the two largest identity counts first, then the remaining A entries, then B with special attention to the flags. For placement work, prioritize HUD_ReadBitmaps and the cyl_coll pair. Independently review winsound. If approved, rerun the protected gate with that decision before claiming the four extra closures. No rule change was used here.

The final preview reported 648 confirmed, 1,077 matched and eight hypotheses among 2,342 catalog records. Regeneration reproduced the amendment SHA-256 fed2e8b3ccbd3408faef0b626fdd2b1a964124d794ff3c1f45a929517c824e80. The 32 proposals without another direct site outside the defining body and the catalog seed deserve particular scrutiny. Filter identities.csv for other_direct_sites = 0 and exclude the separately checked anim_ group. A truncated PowerShell output pipeline terminated a results.py check early. The full unfiltered command passed.

## Reproduction from repository root

Use the project's Python environment with Capstone. Output stays under the two assigned directories. The argument --scratch build/p4 is resolved **inside build/proof4** for idata. Watcom itself uses MDK_SCRATCH=build/proof4. A nested compiler path caused tr_alcmd to retain only 24 instead of 27 accepted rows and fail D15 despite unchanged input stamps. probe.py isolates that negative result. No production scratch directory was reused. The trial uses the same in-memory symbols.amend and promote.verify_proposal as the protected promotion path and checks promote.baseline before and after. No writer lock, --apply or --publish is used.

~~~powershell
$env:PYTHONPATH='tools;research/proof4'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONIOENCODING='ascii:replace'
New-Item -ItemType Directory -Force build/proof4 | Out-Null
python -B research/proof4/replay.py --scratch build/p4
python -B research/proof4/rank.py
python -B research/proof4/decode.py
python -B research/proof4/cross.py
python -B research/proof4/siblings.py
python -B research/proof4/placements.py
python -B research/proof4/identities.py
python -B tools/symbols.py amend research/proof4/amend.json
python -B research/proof4/replay.py --scratch build/p4 --trial
python -B research/proof4/results.py
~~~

Stop on a nonzero exit. To reproduce the earlier offer use identities.py --first before the preview and trial, then restore the final outputs with the default command and subsequent steps. The optional inspect_pc.py takes a symbol regular expression, maximum reference count and context radius. Raw disassemblies and gate objects are derived scratch. A later canonical change requires a new baseline and review.
