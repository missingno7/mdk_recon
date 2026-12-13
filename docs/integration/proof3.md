# Proof closure 3

## Verified results

| Published batch | Confirmations | Closed | Closed bytes | Game | Assembly | Pending | OBJECT_STRICT | SEGMENT_STRICT |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 0 | 542 | 107514 | 475 | 67 | 522 | 20 | 1 |
| one | 89 | 637 | 130279 | 565 | 72 | 427 | 20 | 1 |
| two | 139 | 703 | 138550 | 627 | 76 | 361 | 21 | 1 |
| three | 200 | 759 | 155276 | 672 | 87 | 305 | 21 | 1 |
| four | 201 | 760 | 155420 | 673 | 87 | 304 | 22 | 1 |

Publication moved 542 to 760 closed (+218 functions, +47,906 bytes), 20 to 22 OBJECT_STRICT, and 1 to 1 SEGMENT_STRICT. There are 304 pending functions and 281 remaining named hypotheses. The new objects are raster_float.asm (493 code bytes, one preceding fill byte, two fixups) and mdkinit.c (1,180 code bytes, 13 preceding fill bytes, 382 CONST bytes, 127 fixups).

The published ledger retains 1,064 STRICT functions (363,749 bytes). The 760 closed functions include 673 game and 87 assembly functions, up from 475 and 67. Seven RELOC_NORMALIZED functions stay separate. Closed bytes are already STRICT. Object and segment counts are separate.

## Objects blocked by exactly one unmatched function

Only src/share/blit_scale.c, 00404690 blit_scaled_to_frame, has one missing start and no other detected blocker after publication. Incoming and following fill pass at 12 and 1 bytes. Try a same-size matching pass first. The four scale_clip_* names in the source are absent from the current catalog, so a match may expose new binding obligations. This route is conditional until D32 replay.

near.csv isolates all 41 prior near objects. four-objects.csv covers all 121 groups including nine outside the live build. Each row gives missing starts, pending names or object BSS, unplaced contributions and neighbors, size or PUBLIC displacement errors, fill checks, and D32's first failure. Question marks denote uncatalogued starts. The additional diagnostics are routing aids. They cannot prove fixups in still-unmatched code. See routing.csv for the single clean route.

## Placement evidence and negative results

const.py compiled both modules afresh. Each complete CONST buffer occurs once in locked DGROUP. const.json records all inbound HIGHLOW fields. inspect_data.py replayed the current site maps. anchors.py added explicit inventory starts only for diagnostic inference. No new record survived the claim filter in object_data.obligations.

* opthelp at 00494f88 has 33 bytes. All three sites point at distinct offsets 0, 12 and 24. Without the action anchor, _TEXT+18f is unplaced. With the anchor, inference succeeds but only DIFF opthelp_action at 00425f60 uses it. Match that function first. Options also needs optkey CONST.
* optload at 00495254 has 99 bytes and 15 sites. The initial failure is _TEXT+a07. Reviewed starts expose six excluded references each in open_load and load_menu. D15 rejects insufficient independent claim sites. Prioritize open_load at 00428cfc and load_menu at 00429100 for distinct offsets. optload_finit at 00428f9c also differs. The missing record blocks optmenu.
* bss.csv covers 44 emitted contributions. The 41 recorded placements remain pending under D15. The other three ranges below are supported candidates only. bssproof.py verified non-overlap against existing records and enumerated the actual image fields in bss-probes.csv. See inference.json and anchors.json for exclusions.
* draw_tri at 00501450 has four bytes and only one site at 0040e7b0 in DIFF draw_tri. The inferred placement lacks a claiming function.
* fall_3d at 00501460 has 12 bytes. The six HIGHLOW references all belong to FALL3D_Action. First four fields agree, last two candidate offsets fall 17 bytes early. Quarantine removes the entire source. Match 004114a4.
* ddraw at 00582a90 has 2,960 bytes. The callback at 00473d20 references offset 2316 then base at 00473d2b and 00473d4f. With diagnostic starts inference finds 38 fields and the image has four more from external functions. No claiming record. Match the callback and init_direct_draw. The _DATA and CONST records are also absent.

## Binding evidence

bindings.csv and remaining.csv rank by sole dependency count then total users. Each includes user VAs. Totals overlap. transitions.csv lists every closure change. 189 pending functions still depend on object BSS, 157 solely on that obligation. The highest such counts are 20 for 3d_sound and 12 for soundset. No relaxation of D15 was attempted.

The cumulative manifests record the evidence for each published identity. Batch one combines exact high-confidence crosswalk names with decoded PC users or callee bodies and individual reviews. Batch two adds paired storage uses, color masks and the two bias constants. Batch three uses video configuration, context save/restore, surface locks, decoders, other producer/consumer pairs and the project_point matrix, clipping and projection sequence. The fourth resolves the last single-store slot. These are reviewed identity inferences. Full replay verifies their effect, it cannot establish a name independently. Reconstructed names do not gain original-symbol provenance.

bias.py and bias.log show two copies of 0000c059 in each image. A short signature failed uniqueness. The longest relocation-free span uniquely identifies each sibling routine and the masked bodies and field sets agree. In both siblings only raster uses the copy followed by 16 zero bytes. This predicts raster_bias at 00490c90 and remap_bias at 00490010. No data object ownership is inferred. pixel_remap still lacks surrounding code witnesses.

alert.py and alert.log compare MDK_SetupGame at 00424194 with 0041b724 and 0041c584 in MDK95 and MDK3DFX. All 144 bytes agree except HIGHLOW fields and three E8 displacements. In both, the zeroed slot lies four bytes after level_index and four before town_ticks. The confirmed primary neighbors predict 0057426c, checked against the sole field at 004241e1. The original semantic name remains unknown.

## Logical segments

Only CONST2 at 00499bac..00499be8 passes. segments.csv, holes.csv and relocations.csv measure the locked image against ledger coverage using the projected boundaries in research/image1/REPORT.md. Gaps include potential fill. CONST lacks 3,106 recorded bytes and early _DATA lacks 7,392. The fully recorded 6,464-byte movie slice is part of _DATA. No slices were counted as segments.

XI and YI contain 10 and 3 six-byte records with HIGHLOW at +2 throughout. DATA32 has 72 fields in 692 bytes. The earlier diagnostic link found differences confined to those sites. Matching site sets and catalog lookups supply no independent member placements or target proof. D32 currently implements only CONST2. Next identify pinned archive members and prove each target and boundary before requesting scope expansion.

## Replay and checks

The original prepublication steps below describe historical inputs. The amendments require hypothesis status and must not be reapplied to the published catalog. Commands used PYTHONPATH=tools and MDK_SCRATCH=build/proof3 from the root.

* capture.py before, census.py before and study.py generate the baseline, dependency census and decoded extracts. Use the saved reviewed text manifests with trial.py one, two, three and four in order. Each cumulative run invokes symbols.amend and gate.verify with a baseline guard, including the full D32 audit. Batch three and four protect the additional raster_float pin. The phase audit JSON files contain the actual contribution, fixup and fill evidence.
* stage.py four checks existing pins, builds proposed-symbols.json and proposed-recovery.json, and runs objcert.protect against the fresh audit. census.py after, routes.py four and results.py generate final tables. after.json is a derived census view. The replay outputs are authoritative.
* python -B build/proof3/publish.py published four ordered D19 transactions from four-amend.json. The disjoint batches contained 89, 50, 61 and 1 amendments. Each fresh gate.verify checked every closure against its reviewed trial. objcert.protect checked all certificates. The writer lock guarded a second baseline comparison plus exact objcert.py byte checks. symbols.publish_pair journaled each write and both files passed readback. The new REVIEWED entries were added in batches two and four. See published-{one,two,three,four}.json for hashes and the corresponding published-*-audit.json files for evidence.
* python -B build/proof3/check_published.py published ran all six checks after publication, including readme.py in place. See published-checks.json and published-* logs. verify.py confirmed 112 TUs, 1,064 STRICT, 760 closed, 304 pending and 22 object certificates plus CONST2.
* check_result.py confirmed exact equality to the reviewed catalog and ledger, unchanged existing certificate values and unchanged ledger content outside certificates. The serializer reordered certificate keys. No commit.
