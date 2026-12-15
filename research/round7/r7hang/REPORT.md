# r7hang – DAMP_CheckHang_

**STRICT on 00469868, all 1,536 bytes.** The two remaining differences from r6stack are gone. The full translation unit has 28 STRICT functions out of 34. All 27 previously STRICT functions retained their addresses, sizes, result classes and both hashes. The real-tree proposal kept their ledger records exactly and added just this function. At b59848b this projects 1,134 functions and 400,803 bytes after integration. Nothing was published.

## Deliverables and verification

- `tr_damp.patch` applies to the untouched `src/main/tr_damp.c` at b59848b. It changes only CheckHang and its obsolete status comment. The TU contains no assert or __LINE__ sites. `x/tr_damp.c` is the proposed complete source. `seed/tr_damp.c` is byte-identical to `candidates/r6stack/x/tr_damp.c`.
- `base_tr_damp.json`, `seed_tr_damp.json` and `x_tr_damp.json` are fresh tools/try.py receipts. Corresponding CSVs come from tools/semdiff.py on fresh rebuilds with matching source and function hashes. The original source produced 1,540 bytes and 1,095 raw differences including length. The seed produced 1,536 bytes with 2 differences. The proposal produced 1,536 bytes with 0 differences and no unresolved targets.
- `promote.json` is the real-root, single-TU dry run, exit 0, published false. The strict resolved function SHA-256 in both final receipts is `e69a3296bbdff4a03025542c24e746d0bae83f3bd2eb939b02594494096ed84c`. Both resolved hashes equal the primary oracle hash. WCC386 11.0 used the accepted base profile and D42 fixed working directory. No path selection or verifier changes.
- `proposal.py` ran tools/pubmk.py with `src/main/tr_damp.c=DAMP_CheckHang_@00469868`, kept all claims, and changed only the manifest base source pin for `main/tr_damp.c` to the proposed LF file SHA-256 `c9132b64572f8fcc3f9aac0569e61014cbfc74c789b798273945abc99bb5fb66`. The placement files are the manifest's 28 claims and 34 reviewed placements. The integrator can use `publish_manifest.json` **after applying the patch**, subject to the other base pins remaining current. No batch publication was attempted.

Checks from the unpatched repository root

```powershell
git apply --check candidates/r7hang/tr_damp.patch
python -B candidates/r7hang/check_receipts.py
python -B candidates/r7hang/replay.py
python -B research/stackslots/predict.py candidates/r7hang/evidence/slots_seed.json candidates/r7hang/evidence/slots_x.json
```

Fresh measurements and the exact dry run

```powershell
New-Item -ItemType Directory -Force -Path build/r7hang
python -B candidates/r7hang/measure.py base seed x
python -B tools/promote.py candidates/r7hang/x/tr_damp.c --tu src/main/tr_damp.c --placements candidates/r7hang/at.json --reviewed-placements candidates/r7hang/reviewed.json --imply --scratch build/r7hang --json
```

## Evidence and source judgment

The Mac traceback and PS1 TR_DAMP.CPP lines 4590–4809 in research/evidence1/matrix.csv support the identity and signature. PS1 supplies start, end, hit, reach offset, saved vertex pointers, arena, node, triangles, direction and intersection locals, two loop pointers and cylinder vectors. Its arithmetic uses flixed. Exact PC scope, precision and order remain inferred. I kept the prior edge and index reconstruction from r6stack, following the r3c and r5c work. The patch against accepted source includes that work. The new changes relative to r6stack are the declaration groups and scope of high, low before radius, and `to.z - (double)offset.z` alongside the existing X and Y double subtractions. All locals carry real values. Of the orders that compiled STRICT, I chose one pairing the two results for each edge, direction components, angles, best and fraction, and saved pointers. This is a D25a choice, with no claim of recovering the original declaration text.

## What moved the plane

The initial semdiff found only `fst` at 004699de and `fcomp` at 004699f7. Their EBP displacements were -0x8c instead of -0x84. Every other operand agreed. wcctrace showed that the plane had no eligible register in either version, savings 86 and IR endpoints 831–870. It predicted all 129 colour decisions in each and all 421 seed / 422 final scheduler decisions. The reduced wcctrace receipts preserve validation and the plane register event. The stack-slot traces retain the complete target pass, originally public index 23. Both rough sorts, the final sort, 204 local bytes and all 34 homes replay exactly in each.

The final home sort uses zero-based positions below. EBP displacements include the 20 saved bytes.

| Value | Seed ID, position, EBP offset | Final ID, position, EBP offset |
|---|---|---|
| Cylinder 3620–3621 | 136, 173, -64h | 136, 174, -64h |
| Three edge qwords | 115/98/81, 177/181/192, -6ch/-74h/-7ch | 116/99/82, 184/188/190, -6ch/-74h/-7ch |
| Cylinder 3640–3790 | 137, 190, -64h | 137, 196, -64h |
| Cylinder 3570–3710 | 134, 193, -84h | 134, 200, -8ch |
| Cylinder 3550–3551 | 133, 195, -84h | 133, 210, -8ch |
| Plane | 54, 201, -8ch | 55, 199, -84h |

The long cylinder interval overlaps both users of -64h. It therefore needs another slot. The short interval can share that new slot. The plane requires a separate home. The successful edits left all four intervals intact. Promoting Z changed the two rough sort lengths from 148/152 to 151/155 and the later prefix from 61 to 63, giving 218 names instead of 213. Moving high to function scope let it participate in a different declaration group. Reordering those declarations changed equal-size tie order so the plane reached the allocator immediately before the long interval. This achieved the intended effect without forcing a different live range.

`replay.py` starts with the earlier, still failing lifthighfz probe. It renames the declarations and aliases, replays both savings sorts and maps the surviving requests, references and intervals to the new order. It reads the final trace only for the assertions. It predicts the exact three orders and all 34 locations including the two decisive positions. The compiler traces describe allocation only. All byte judgments come from the project verifier.

To regenerate traces, substitute seed or x for STAGE and use separate output names.

```powershell
python -B research/stackslots/trace.py candidates/r7hang/STAGE/tr_damp.c --as-name main/tr_damp.c --out build/r7hang/STAGE
python -B tools/wcctrace.py candidates/r7hang/STAGE/tr_damp.c DAMP_CheckHang_ --tu src/main/tr_damp.c --out build/r7hang/STAGE.json --scratch build/r7hang --full
```

## Experiments and exclusions

1. The r6stack 20.6M fixed-layout exclusion applies to its modeled groups. I targeted changed allocator inputs. Several arithmetic spellings from round 6 also appeared as controls in the generated axis sweeps, including the alternate low cast and unit multiplier. They reproduced the two-byte result and were not pursued as fixes. Guided permuter v4 identified owners 54 and 134/133 and proposed the swap 54/134. Its relative source mapping to arena and node at line 1704 yielded no edit, exhausting after the seed. The lane wrapper redirects only the historical regmatch1 exclusion list for this explicit revisit. See `evidence/v1_summary.json` for argv, seed 707, one worker and the prediction.
2. Dropping the low X or Y conversion freed the desired slot but cut the frame to 196 and gave 349 or 312 raw differences. Dropping both cut it to 188. Using an integer zero for the plane comparison also cut the frame to 196. Naming the plane earlier, before fabs, or inside fabs changed length. Neither narrowing the plane comparison nor explicitly casting the same plane fixed the tie.
3. I tested named float and double direction, base, product, sum and difference values across one or both axes, including projections shared with the final stores. Many floats folded to the seed. Extra doubles often grew the frame to 212 or 220. The final X cast affected arithmetic order. Removing the final Y cast preserved the operation sequence after accounting for stack and branch distances but yielded 208 names and 1,548 bytes. Combining that edit with double Z returned to the starting two differences. Changing turn tests, constants, hit and reach arithmetic, edge expressions, Z chaining or yaw produced no direct solution. Some precision variants lost peer matches and were rejected.
4. Moving high or low alone gave 639 or 80 raw differences. Moving radius moved initialization. Double Z alone gave 57. Combining double Z with outer low gave the right plane but 90 differences. Outer high with double Z first gave 1,540 bytes, plane -7ch. That layout permitted the needed simultaneous order across qwords, scalars and vectors.
5. The small C++ search replayed the two rough orders and the size sort, checking the original ordering against each input. It screened cylinder overlap, the six distinct qword slots, scalar order and seven vectors. The six edge results can be assigned in their required slot order u1, t3, u3, t1, t2, u2. These are search predictions only. After pilot samples the logged runs used 220k orders per input on 12 layouts and 510k on 17. See `evidence/search/a1.log` and `a2.log`. For lifthighfz, 5,693 passed the qword test, 39 of those passed the scalar test, and none passed the vector test. The first adjusted order compiled with only 50 vector displacement differences. The corresponding low variant missed length. Searching nearby orders from the high result reached a full predicted solution at iteration 193833. Probe near compiled STRICT. Further searches favored adjacent related declarations among predicted matches. The final order is the last line of lifthighfz.group12, seed 12, iteration 292425. Its score measures grouping only. The real build confirmed it.
6. A separate two-factor choices-only run with 27 peers protected confirmed the final source factors. With only scope and declaration changes it gave 87 differences. With only double Z it gave 57. Together it gave zero with a fresh confirmation. This mode reports permuter version 3. See `choices.json`, `evidence/v2_summary.json` and `v2_trials.jsonl`. Both permuter runs used `python -B candidates/r7hang/v4.py` followed by the recorded argv. The trials retained the seed's stale comment, which was removed for the final full-TU receipts.

`evidence/probes.csv` records 140 direct measurements including controls and repeated spellings, 138 distinct sources. Each uses semdiff.rebuild on the full TU. The diff column is a raw count including length and can grow sharply after an encoding length change. The plane column is the magnitude of the first matching qword store displacement, a diagnostic. The strict column counts STRICT functions across the TU. Twenty-two trials lost peer matches. `probes.json` gives the exact edits keyed by name. Apply each list in reverse order to the seed's LF lines with zero-based half-open ranges [first, end, replacement text]. All resulting source hashes were checked. Two initial generator errors in combined XY substitution and the outer back_x declaration were corrected before scoring. The lane used serial search jobs and left no active workers.
