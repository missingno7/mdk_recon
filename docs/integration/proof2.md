# Proof closure 2

## Verified outcome

The two publications confirmed 129 of 132 distinct named targets in the 20-object queue, comprising 113 data and 16 function identities. Five separate object BSS placements remain pending. D32 certified eight more objects. Every object returned by the full D32 audit is now pinned. No source, inventory, boundary, proof algorithm or existing certificate changed. No commits.

| Metric | Baseline | Batch 1 | Batch 2 |
|---|---:|---:|---:|
| STRICT functions / bytes | 1062 / 363125 | 1062 / 363125 | 1062 / 363125 |
| Closed / bytes | 430 / 72529 | 463 / 79411 | 542 / 107514 |
| Pending binding / bytes | 632 / 290596 | 599 / 283714 | 520 / 255611 |
| Game closed | 366 | 396 | 475 |
| Assembly closed | 64 | 67 | 67 |
| RELOC_NORMALIZED / bytes | 7 / 3276 | 7 / 3276 | 7 / 3276 |
| OBJECT_STRICT | 12 | 18 | 20 |
| SEGMENT_STRICT | 1 | 1 | 1 |

The gain of 112 closed functions covers 34,985 bytes already STRICT. No closed function regressed. Nothing from EQUIVALENT or UNRESOLVED counts toward STRICT. Counts are separate across proof levels. See summary.json and changes.csv for the exact delta. The damp_only column identifies the ten previously blocked solely by damp_loc, all now closed. This is a dependency count from before.json checked against final replay, not an extra ten on top of 112.

## Publication and replay

From repository root with PYTHONPATH=tools and MDK_SCRATCH=build/proof2, run Python with -B. The following records describe completed transactions. Reapplying amendments to already confirmed symbols will fail their preconditions.

* base.py before replayed the starting state. scan.py joined pending.csv to current live keys by VA and scanned locked PC HIGHLOW references. targets.json retains old and live spellings. refs.json covers direct references in decoded function ranges, excluding implicit addends and assembly outside those ranges.
* In queue order, one.txt covers the first 16 distinct confirmations through the timer selector. full.txt covers the remaining 113 with damp_loc last. Each phase ran trial.py, review.py and publish.py with its phase name. The trial used symbols.amend and gate.verify, including objcert.audit. The reviewed scope files contain only publication pins. Publication repeated gate.verify with the expanded certificate ledger, required identical closure, checked the baseline under promote.writer, and used symbols.publish_pair with readback. The files beginning with two- are an unpublished intermediate trial before the independent calc_camera check of detail_toggle. That trial produced input alone.
* Batch 1 certified fade, mdkfopen, d3d_overlay, draw_scan, message and pause. Batch 2 certified input and password. Input has 531 code bytes, one preceding fill byte and 45 fixups. Password has 3290 code bytes, three preceding fill bytes, 535 CONST bytes and 286 fixups. See one-audit.json and full-audit.json for all contributions, neighbors, fixups and segment evidence. The two publish logs record catalog and ledger hashes.
* results.py checked closure and produced bindings.csv, changes.csv, queue.csv and summary.json. delta.py compared HEAD with the working files. The eight scope entries are the only objcert.py difference. The ledger outside new certificates is identical and each updated symbol retains its exact previous record, VA, class and witness.
## Evidence and interpretation

* lib.py verified the pinned wc110 CLIB3R hash, parsed both OMF members, checked public offset zero, total coverage and absence of fixups, and compared the whole initialized contributions to the oracle. The 257 bytes of istable at archive offset 504784 occur only at 004923f0 in DGROUP. The 525 bytes of iob at 108560 occur only at 00492500. This establishes targets without granting library code credit.
* evidence.py verified the unique level mapping, resource strings, direct relocation counts for the three withheld identities, and the six high MAIN.SYM crosswalk records for camera, damp_varflags, player, arena_list, damp_arena and damp_loc. The last has 49 shared users and score 0.961 versus 0.791. PC traversal_load writes three floats through relocated stores at 0041b359, 0041b365 and 0041b371 to 005739c0, +4 and +8. The earlier witness was SAVE_WriteTravData. Existing Mac and PS1 spellings were preserved under D6.
* one-amend.json and full-amend.json record evidence per target. To inspect instructions use python -B build/proof1/show.py with a live symbol or hex VA, for example calc_camera check_passwords. The camera path reads and tests 00490db0 at 00417955..90 independently of the password writer. For slide_time, multiple operations inside options_action distinguish the float slot, including fadd at 00426a72, fstp at 00426a7e and loads at 00426aa7, 00426ac8 and 00426ae4, beyond the initial store.
* A previously closed function cannot have a direct dependency still classified as hypothesis. bindings.csv lists final closed users by VA for 125 confirmed identities. These are replay checks, not circular evidence for the original decision. Four have no closed direct user yet. camera_noroll has a triangle gate and traversal writers, last_time_left and town_duration have ordered timer resets and paired serialization, and zoom has a camera field offset plus independent floating-point users.

## Supported hypotheses and speculation

Confirmation establishes the binding at its VA. Descriptive labels do not establish original spellings or every proposed gameplay meaning. In particular the triangle flag and gate are distinguishable, but floor classification and roll suppression remain interpretations. The two timer slots have known ordering without definitive semantics. Medium crosswalk names were corroboration only. No speculation about single-use globals or original object ownership was used to close a proof.

## Negative results and next steps

queue.csv preserves all original secondary layout blockers even where the live audit stops at an earlier pending binding. Twelve objects remain blocked.

* The only HIGHLOWs to remap_bias and raster_bias are 0040101c and 0040f9d4. Both 00490010 and 00490c90 contain the same four-byte float. They are the only two occurrences in DGROUP. The value cannot select either origin independently. pixel_remap also lacks surrounding code witnesses. The sole alert_level reference at 004241e1 is the original MDK_SetupGame witness. No independent global crosswalk identifies it. Seek a map or independent initialized contribution for the constants and another build with corroborated global identity for mdkinit.
* BSS remains pending for findhit, perfchec, gfx_rle, keys and optsound. D27a governs replacement of placement proofs and does not discharge D15. Their secondary blockers respectively are unplaced fall_3d BSS, unknown processor data, missing external PUBLIC reference, unplaced hud data and a held boundary. No D29 boundary change was made.
* raster_line lacks an external reference to an object PUBLIC. readbin still lacks the password_shift CONST neighbor. Confirming a function does not establish a rebuilt object. options and optmenu lack placed opthelp and optload CONST neighbors. neighbors.py ran promote.prepare on the existing claims. The 33 and 99 byte CONST contributions, 104 byte hud _DATA and 12 byte fall_3d _BSS all lack the corresponding obligations in that replay. See neighbors.json. Prioritize matching functions that actually reference the opthelp and optload constants to establish both neighbor placements under existing rules.

## Final checks

python -B build/proof2/checks.py final ran the following tools from the repository root. All six exited zero. See final-checks.json and individual final-* files.

* python -B tools/test_gate.py passed 63 tests.
* python -B tools/verify.py verified 112 TUs, 1062 STRICT, 542 closed, 520 pending, 20 objects and one segment (CONST2).
* python -B tools/symbols.py check validated 2339 entries including 183 confirmed and 484 hypotheses.
* python -B tools/funcmap.py --check verified 1877 inventory entries.
* python -B tools/status.py reported 475 closed game functions and 498 game pending. The separate assembly group contributes 67 closed and 22 pending.
* python -B tools/readme.py refreshed the game breakdown and D32 count. git diff --check passed.
