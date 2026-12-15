# r7conic | SOUND_ProcessConicSound_ at 00403750

**Full-TU STRICT, promotion blocked by D39.** The new C matches the entire 812-byte inventory extent, including the final alignment byte. All 32 fields resolved. All 30 prior STRICT functions have the same VAs, sizes, byte hashes and resolved fields. The real-root proposal reports 31 STRICT rows, then exits 1 with `lost D39 consumer 00402c1c (withdrawal requires a decision)`. No new acceptance is claimed.

The repository, D33 matrix and ledger all use `src/main/3d_sound.c`. The brief said `src/share/3d_sound.c`. The patch targets the tracked main path on b59848b. Only `SOUND_ProcessConicSound` and its old UNRESOLVED comment change. No line-dependent assertions occur in this file. `git apply --check candidates/r7conic/3d_sound.patch` passed. The checkout and accepted state were left to the integrator.

| Measured full TU | Target bytes off | Frame | STRICT rows | _BSS alignment |
|---|---:|---:|---:|---:|
| Checkout | 69 | 80 | 30 | 4 |
| Round 6 copy in seed/ | 5 | 84 | 30 | 16 |
| Proposal in x/ | 0 | 84 | 31 | 4 |

The before column in `results.csv` uses round 6. The primary supplied all expected bytes. The exact target SHA-256 is `fec670ce4a301c59caedc5b2cda1b1d018f9ff3f24d535a2c7b821fd0df2df37`. See `verification.json` for hashes, changed bytes, layout checks and primary-image sites. The full `try.py` receipts and `semdiff` CSVs are named `{base,seed,x}_3d_sound.*`. The candidate is byte-STRICT with closure pending binding. No relocation masking enters this result.

## Why promotion stops

The final object has the same 7,888-byte, four-byte-aligned _BSS as the checkout. The real proposal gets through protection of the function claims and reaches the D39 order veto. See `promote_3d_sound.json` and `d39.json`, which captures the derived placements at failure. The latter comes from reading the verify frame after an unmodified proposal throws. No verifier inputs or logic were changed.

* The primary `SOUND_Init_` at 00402b40 loads EBX = 0x1ed0 at field 00402b4b and EAX = 004d1b58 at HIGHLOW 00402b50. The call field 00402b5c resolves to `memset_` at 004793c0. This is the reviewed D39 full-span clear of [004d1b58,004d3a28). The replay still recognized that span.
* The next emitted contribution, `abortcon`, starts at 004d3a30. Eleven HIGHLOW words point there, starting at 00403c9c and 00403cc3. Its fresh SEGDEF requires four-byte alignment. 004d3a28 is already aligned. No HIGHLOW points into the eight-byte interval. `research/image1/gaps.csv` independently lists it as unowned game BSS needing a decision.
* With the last sound function now STRICT, the two complete groups (31 and 6 functions) close the interval used by `tools/object_data.py::bss_order`. It reports +8 with `open_interval=false`, rejecting both anchors. All 19 published sound consumers lose their D39 proof. The first is `SOUND_UnInit_`. No unresolved call or symbol identity in this function explains the failure.
* The following `abortcon -> bni` interval has a separate +12 error. Its unclaimed 004d3a38 and 004d3a3c have 56 and 7 HIGHLOW references respectively. That evidence is outside the +8 interval. A transient replay during concurrent integration stopped earlier on `tr_damp.c` CONST records. The repeated stable CLI run and independent diagnostic both reached D39, with identical sound proposal rows and error across the integration.

**Next review for the supervisor.** Check original storage or incoming alignment between the sound buffer and `abortcon` against independent object or link-map evidence. A genuine incoming 16-byte alignment would explain this +8 numerically, but the current `abortcon` emits alignment 4 and the gap alone cannot justify changing it. Growing `sound_mode` would contradict the reviewed full span. No padding, invented owner, source edit in another TU, withdrawal or gate change is proposed. D39 requires a decision before any loss of a published consumer.

## Source and allocator evidence

Read the r3d round 3/4, r5d and r6stack history before the new tests. The D33 matrix supports the Mac name and `s3d *` argument, shared timing operand and PC calls. It supplies no local declaration order or trustworthy PS1 locals for this body. Under D25a the chosen C spelling is an inference. It promotes the first partial sum of each transformed coordinate to double for the remaining additions, names the Doppler shift and the two projection scales, and gives the shared radius reduction an initialized block-local `const double`. The two correction products return to float before subtraction. The same source pattern is used for all three rows. There is no exceptional X-only accumulator. The exact PC output establishes the selected spelling's fit, without uniquely recovering the original text.

The checkout's only non-stack operand reported by semdiff is the frame allocation (0x50 vs 0x54). The seed has only five EBP displacement bytes. Factor uses -0x2c instead of -0x4c at +10c and +23d. The q.z comparison uses -0x24 instead of -0x44 at +173, +178 and +2b9. Offsets are hex. No field, numeric constant or global needed repair.

The key prediction was to keep three dwords and six qwords, but move both retained qwords ahead of the four comparison homes. That frees the deepest two positions while keeping distance and radius in the middle. Removing the early named partial transform, computing reduction at its use and leaving the cone expression inline changes which temporaries survive. Symmetric partial-sum promotion and named float intermediates then change the size-sort gaps without adding stack slots. The search checked both distance-before-gain and the resulting qword order.

| EBP home | Round 6 | Final |
|---|---|---|
| -14, -18, -1c | dist, gain/volume, factor | dist, gain/volume, factor |
| -24, -2c | q.z, factor | reduction, retained t127 |
| -34, -3c | distance, radius | distance, radius |
| -44, -4c | dx, reduction | q.z, factor |
| -58, -64 | world, q | world, q |

Offsets are hexadecimal and include the four saved registers. The two retained slots have no direct EBP uses in the final instructions. Their existence and order come from the compiler trace. The assignment of t127 to a particular subexpression is unproven.

* Seed, 151 names, prefix 34. Gain, dist and factor start at indexes 43, 44 and 45. Gap 19 sends dist to 25, already the right dword order. Gap 75 had sent the four savings-3 qwords to 121 through 124, ahead of the retained dx and reduction at 147 and 149. This leaves q.z and factor too shallow.
* Final, 161 names, prefix 35. Dist starts at 45 and moves to 4 at gap 41. Gain goes from 44 to 24 at gap 20. The four comparison qwords go from 47 through 50 to 127 through 130 at gap 80. Gap 20 moves factor t81 from 128 to 148, behind q.z t110 at 130. By gap 11 the two retained qwords are at 103 and 104 ahead of distance t68 and radius t92. Later passes preserve these orders.
* `trace.json` contains debugger observations and the intermediate positions reconstructed with the stackslots comparator. The replay's sorted array was checked against the captured order. Both rough sorts, all 11 homes and frame size agree for seed and final. The traced and plain builds agreed. wcctrace validated 22/22 colors and 252/252 scheduler decisions in the seed, 23/23 and 255/255 in the final. The ESI allocations are t11/t130 at ranks 16/18 and t9/t140 at 18/19, respectively. Register allocation was not the deciding conflict.

## Experiments and negative results

1. **Ordinary edits in v4.** The model-guided seed run considered 39 edits, compiled 161 times in 24.95 seconds on one worker, and stopped at the iteration limit with five bytes still off. `v4.py` points the old campaign's already-listed check at an empty lane list for this explicit follow-up. It leaves scoring and verification alone. `v4.json` records the run.
2. **Move one retained home earlier.** Scoping only reduction to its use moved it from index 149 to 91, but put factor first and cost 27 bytes. Dropping dx while retaining a named float cone left a 76-byte frame. Leaving the cone expression inline recovered an extra qword but often produced 816 bytes. Named double depth, range, radial, square or axis scales often gave 92-byte frames. Varying radius, Doppler terms, conversion points, declaration scopes and order without row promotion got the comparisons right once but swapped gain and dist (13 bytes off).
3. **Change the early names without additional homes.** Matrix and owner pointers changed little. A position pointer added one name. Caching x/y/z grew the frame by 12 bytes and gave 832 bytes of code. A reference-matrix pointer shortened the code to 784, while caching flags or last distance gave 820. Three per-row partials added 12 bytes as floats or 24 as doubles. Reusing one double row accumulator gave 816 with extra x87 stores. Writing a partial back to world gave 824.
4. **Promote partial expressions.** Varying the operand, product, first sum and subset of rows changed the temporary order. The first two-byte cases preserved the dwords and left only factor displaced. Refining those cases found three zero screens, first at near 501 with only two rows promoted and only xscale named. I discarded the uneven spelling and searched for matching treatment of all three rows and both axes.
5. **Preserve symmetry.** The broad all-row search stopped at two. Concentrating on float shift, xscale and yscale with float squared radius and double reduction found seven zero screens. On a matching declaration order, promoting the middle product or the first sum both worked. The first sum describes double accumulation of the rest of each row. Promoting the initial operand gave 25 differences, promoting the last product gave 23, omitting promotion gave 68. Preparing both scales before applying either produced a 92-byte frame and 816-byte extent.
6. **Keep the accepted BSS shape.** A mutable double version passed byte checks but both target-only and full-claim proposals lost D39 consumers. Like the seed, its _BSS had ACBP 3 (alignment 16), invalid at 004d1b58. Simple initialization and `register double` retained that alignment. Float and inline reduction recovered alignment 4 but gave 80- and 76-byte frames. Further float splits failed to restore the complete instruction shape, often introducing an EBX save. An initialized `const double` restored ACBP 5 (alignment 4). Keeping gain inside attenuation then left six bytes off. The function-scope gain order from core 349 gave zero and retained alignment 4. The remaining +8 veto is separate.

| Diagnostic scan | Cases | Best stack byte count | Zero screens |
|---|---:|---:|---:|
| a, named terms and scopes | 2,582 | 13 | 0 |
| s0_, row variations | 3,200 | 2 | 0 |
| near, selected row cases | 781 | 0 | 3 |
| balanced, uniform rows | 5,949 | 2 | 0 |
| core, uniform shift and scales | 1,657 | 0 | 7 |
| bss3, float alternatives | 2,599 | no eligible shape | 0 |

`experiments.json` records histograms and representative parameters. `probes.txt` records individual trace screens. The 16,768 counted cases were screened as renamed functions in short scratch batches against primary bytes outside the known relocation fields. They carry no STRICT credit. Score 999 indicates extent mismatch (including possible trailing alignment), 998 indicates another instruction difference. The home signature is dist, gain, factor, distance comparison, radius, q.z, factor comparison, world and q. In probe keys, f/d mean float/double, M/F/X indicate product, operand or partial-sum promotion and 0/1/2 denote the column. Row suffixes restrict the operation to those coordinates. A scratch-object collision interrupted s0_ during batch 81. Only its 80 complete batches are summarized. Later runs used separate scratch files. The final candidate was recompiled in its own full TU through the D42 compiler path. No scratch-path selection was used.

## Reproduction from the repository root

```powershell
python -B candidates/r7conic/measure.py base seed x
python -B candidates/r7conic/v4.py candidates/r7conic/seed/3d_sound.c SOUND_ProcessConicSound_ --model --tu src/main/3d_sound.c --root build/r7conic --out v4 --placements candidates/r7conic/3d_sound_at.json --iterations 160 --seconds 99 --seed 71 --jobs 1
python -B research/stackslots/trace.py candidates/r7conic/seed/3d_sound.c --as-name main/3d_sound.c --out build/r7conic/t
python -B research/stackslots/trace.py candidates/r7conic/x/3d_sound.c --as-name main/3d_sound.c --out build/r7conic/tc
python -B tools/wcctrace.py candidates/r7conic/seed/3d_sound.c SOUND_ProcessConicSound_ --tu src/main/3d_sound.c --out build/r7conic/w.json --scratch build/r7conic --full
python -B tools/wcctrace.py candidates/r7conic/x/3d_sound.c SOUND_ProcessConicSound_ --tu src/main/3d_sound.c --out build/r7conic/wc.json --scratch build/r7conic/wc --full
python -B tools/promote.py candidates/r7conic/x/3d_sound.c --tu src/main/3d_sound.c --placements candidates/r7conic/at.json --reviewed-placements candidates/r7conic/reviewed_3d_sound.json --imply --scratch build/r7conic --json
python -B candidates/r7conic/diagnose.py
```

`measure.py` runs `tools/try.py` and an independent `semdiff.rebuild` and compares all prior STRICT peers. The three stage receipts were identical on a second pass. `seed/3d_sound.c` is byte-identical to the r6stack copy. The diagnostic replay used the ledger and symbols hashes in `verification.json` under `d39_replay`, after the concurrent tr_damp update. After the stream update, I regenerated the manifest and reran the real-root CLI on the stable inputs recorded under `final_cli`. The JSON matched the earlier receipt, including the D39 error. The candidate itself is pinned by SHA-256 `cb274b78eadea91ca3e9040a6e66fd7b1fd410876b578ef6519231e1fd99ef45`.

The claim-preserving `publish_manifest.json` was produced with `python -B tools/pubmk.py candidates/r7conic/publish_manifest.json src/main/3d_sound.c=SOUND_ProcessConicSound_@00403750`. Only its base source digest for `main/3d_sound.c` was updated to the patch result, since batch reads the integrated tree. It retains all 30 old claims and adds one with no new reviewed placements. The manifest is staged for review and cannot pass until D39 is resolved. Regenerate its base if integration inputs change. No batch publication was attempted.
