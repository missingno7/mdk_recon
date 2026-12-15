# Round 6 stack homes

Both functions remain **UNRESOLVED** on 61c20a5. The patches reproduce the diagnostic TUs in `x/` from the unmodified checkout. Neither is ready to publish. The tracked sound TU is `src/main/3d_sound.c`. I used that path for the toolchain and proposals.

| VA | Function | Checkout | Round 5 seed | This patch | Extent vs D33 | Unchanged STRICT peers |
|---|---|---:|---:|---:|---:|---:|
|00469868|DAMP_CheckHang_|1095 raw, 1540 B|39|2|1536 / 1536|27|
|00403750|SOUND_ProcessConicSound_|69|15|5|812 / 812|30|

Before in `results.csv` means the staged r5c and r5d patches in the brief, rebuilt in `seed/`. Counts are unequal byte pairs plus the absolute length difference. The checkout CheckHang extent fails before full resolution, so its raw count from `semdiff.rebuild` differs from the r5c diagnostic count of 1028 and is unsuitable for ranking near matches. Both seeds and both final candidates have valid fields, zero unbound and unknown entries, and only EBP displacements differ. Each differing instruction accounts for one byte here. The CSV beside each full-TU JSON lists the operand comparisons. Instruction VAs differ from first mismatching byte VAs.

## Method and controls

I started from the r3c, r5c, r5d and stackslots work and the D33 evidence matrix. I remeasured both TUs with `try.py` and `semdiff` before looking at allocation. The initial patches already had the right instructions and non-stack operands. No binding, boundary or assembly change is indicated. The measured compiler is WCC386 11.0 with the repository profile.

The allocator rule below is from `research/stackslots/REPORT.md` and `predict.py`. I tested it on both full TUs and used it to predict a changed CheckHang layout. Indices below start at zero. Temporary IDs are local to one pass. Displacements are hexadecimal relative to EBP, including 20 saved bytes for CheckHang and 16 for ConicSound.

1. For each rough sort, clear flag 0x100 comes first. Within a group the compiler puts conflicts in descending savings order, then names without conflicts in descending ID order. Equal savings tie. The input to the next pass may gain split names and lose old ones.
2. The home sort takes the entire resulting name list including aliases, eliminated values and new temporaries. With the 0x200 override inactive here, smaller sizes come first. At equal size only fields of the same ID get an offset comparison, larger offset first. No additional key breaks ties between different IDs. Each sort starts with the list length, then halves the gap with integer division and adds alternately 0 and 1, starting at 0. At each gap it repeats left-to-right sweeps until no pair swaps, ending at gap 1. This sort is unstable. A different scope, split count or intermediate expression can change the positions of unrelated tied names.
3. Filter only after sorting. Skip aliases and assigned or unrequested names. Address-exposed, usage bit 2 and block 65535 requests take dedicated slots if retained. Unreferenced or removable single-reference requests can drop out. Other live block temporaries take the newest reusable slot with adequate capacity and no overlap with any occupant's closed interval. A fresh slot costs its size rounded up to four bytes. Subtract the saved registers from the reported location for these EBP operands.

| Full TU replay | Correct rough orders | Correct home orders and frames | Correct allocated names |
|---|---:|---:|---:|
|seed tr_damp|71|34|257|
|x tr_damp|71|34|257|
|seed 3d_sound|63|31|35|
|x 3d_sound|63|31|34|

All four traced objects agreed with the respective ordinary OMF. The per-pass results are in `replay_*.json`. This validates replay given compiler events. It does not infer a unique declaration order from assembly. Two STRICT controls are retained alongside the targets in `evidence/slots_x_*.json`.

* DAMP_ApplyGravity_ has lists of 79, 78, 78 and 114 names, 14 allocated names and 92 local bytes. Qwords t47, t29 and t21 occupy the same local offset -40 decimal. Their intervals [1770,1820], [210,250] and [380,420] are disjoint.
* SOUND_ProcessSound_ has lists of 83, 85 and 112, eight allocated names and 60 local bytes. The two Point3D groups t3 and t4 tie at 17 in rough sorting. Their fields participate in the sort. Vector masters t4 and t3 land at -48 and -60 decimal relative to the local area. This peer is also the best local evidence for the common positioning and distance code.

`wcctrace.py --full` validates 129/129 colour decisions and 421/421 scheduler choices in both CheckHang builds. ConicSound gives 24/24 and 257/257 on the seed, 22/22 and 252/252 on x. I used the stackslots debugger for the actual home pass and wcctrace for the preceding conflicts. `v4.py` invokes the v4 permuter with the previous campaign list treated as empty for these explicitly selected targets. Both one-worker `--model` runs made 97 compiles at seed 66 and stayed at 39 and 15 respectively (20.846 and 10.771 search seconds). The summaries include argv. Subsequent screens used in-memory sort models and batches of compiler probes. Only the separate full-TU builds below establish the reported counts.


## 00469868 DAMP_CheckHang_

PS1 MAIN.SYM lines 4590-4809 support the four early vectors, saved endpoints, count, t/u roles, the two loop pointers and the block containing low, high and radius. This is cross-build evidence. The PC order in x and six distinct result names are a D25a hypothesis. In particular the PS1 locals do not independently justify that interleaving. I preserved the r5c shared vertex base, second edge orientation, grouped position writes and double horizontal projections.

### Predicting the edge and vector changes

The seed has 145 names in the first rough sort. The u and t masters (IDs 12 and 15) each score 180. After splitting they and the four fresh results 203..206 each score 60. In this example the new IDs are u3, u2, t3, t2 in that order. The three qword comparison temporaries also score 60. The compiler prepends eight split names and drops t168 before the second sort. The nine tied names occupy ranks 17..25 of 152. After another 61 names are prepended, positions 78..86 are u1, t1, u2, u3, q3, q1, t2, t3, q2. Here qN is the qword used in the corresponding edge's range check. The unscored direction names c and s enter at 189 and 190. Exchanges during the size sort put s and c at 82 and 83 ahead of two of the results.

I predicted that naming all six results would let them enter the first tie at 60 and avoid four new split records. Reusing the index i for the third vertex drops j and adds one index split. This gives 148 first-pass names and 148 + 5 - 1 = 152 in the second pass. The final length stays 213. I screened declaration and scope choices by replaying the two rough sorts and then assigning the six interchangeable roles to the resulting dword positions. I required the observed endpoint register choices to survive. On x, t63 (b, saving 361) takes ESI, t210 (341) takes EDI and t209 (241) reuses ESI. The triangle pointer t8 still spills. Those are colour-pass savings, distinct from rough sort keys.

`replay_checkhang.py` records the resulting model. It transfers the seed's requests and intervals, changes declaration IDs, splits and savings, and opens the x trace only to check its predictions. It reproduced every ID/offset/size in both rough orders and the final home order, the 204-byte frame and all 34 allocated names. This is a retrospective check of a specific change with the same surviving uses and split strategy. It assumes those properties and does not model arbitrary C edits.

| EBP magnitudes in allocation order | Seed | x |
|---|---|---|
|18..38|index conversion, turn, tri, best, first, arena, second, fraction, count|same|
|3c..5c|u1, t1, u2, u3, s, c, t2, t3, yaw|u1, t3, u3, t1, t2, u2, c, s, yaw|
|64..8c|local, q3, q2, q1, local, plane|same|
|98..e0|radius, high, hit, low, from, offset, to|hit, high, from, low, radius, offset, to|

All visible dword and vector operands now agree. The two remaining instructions are **004699de** (fst at +176) and **004699f7** (fcomp at +18f), both wanting -0x84 and getting -0x8c. The plane qword t54 at IR 831..870 gets no register at colour rank 64, saving 86. Its rough key is 3, tied with yaw. During the final sort t54 moves from 88 to 194, 208 and 201 on gaps 106, 14 and 7. The local t136 at sorted index 173 and t137 at 190 share -0x64. Their intervals [3620,3621] and [3640,3790] both overlap t134 [3570,3710] at 193, forcing a second local slot at -0x84 before t54. The disjoint t133 takes that same -0x84. Missing the short t136 overlap made early model scores too optimistic. The desired placement would allocate the plane before the second local slot with the other visible qwords intact.

### Limit on reordering this shape

`order_space.cpp` tests necessary conditions on **final-sort inputs**, not source compilations. I held x's 213-name size pattern and local intervals fixed except for these choices.

* Choose three qword positions among the nine 60 ties and either order of plane/yaw.
* Allow any of four master positions in the offset group. In the cylinder block allow any position for radius among three groups and four possible master positions in each of the two aliased vectors.
* Place s and c among the three other vector groups in any two of five positions and allow four master positions within each vector group. The test ignores identities within interchangeable groups and ignores the earlier dword prefix. Only unused true aliases exchange within an ID at equal size here.

Out of 84 x 2 x 4 x 48 x 10 x 64 = **20,643,840** patterns, 3,764,330 put the plane fifth. Only 14,415 also put the three edge qwords second through fourth, in any order. **Zero** of these kept all six edge dwords before both direction values and yaw last. See `order_space.txt`. This excludes reordering within those groups for x's fixed input shape. It leaves changes to scope across groups, number or size of intermediate names, conflicts and live ranges open.

Negative probes include reusing i alone (94 differences), restoring simpler declaration order (extent changed), naming the reach as a float (four extra frame bytes), naming a double plane value (still a rough key of 3), and naming the angle before the 90-degree adjustment (no better projected layout). Multiplication by 1.0 or moving the cast to the other operand of the low projection stayed at two. A named double horizontal offset added eight frame bytes. The next useful test is to change the construction or scope of the cylinder endpoints enough to move a local qword across the plane in the final sort. Check the two short intervals as well as the long ones.


## 00403750 SOUND_ProcessConicSound_

The Mac name provides identity evidence. I found no PS1 local list for this function. The closest STRICT peer is SOUND_ProcessSound_. The type and scope choices below are hypotheses. In particular only the x component has a named partial transform in this experiment, so I would not infer the original matrix source from this result.

The seed uses five dwords, five qwords and two 12-byte vectors. The first three retained dwords are gain (rough 8), dist (5) and factor (5). They take -0x14, -0x18 and -0x1c. A distinct volume (4) gets -0x20, and reduction gets -0x24. The radius_squared dword is discarded. The qword for the factor comparison is first at -0x2c. A local qword at -0x4c has no visible EBP use. The goal is to exchange those roles while putting dist first and keeping scaled volume in the gain home.

**Sharing gain and volume works with an 84-byte frame.** A single gain variable is sufficient. The two values need no interval coalescing. The competing constraint is the full list of other retained homes.

* Merging the two uses alone raises gain's rough key to 12, leaves a frame of 80 and gives 65 differences. A float side for q.x squared plus q.y squared before dist restores 84 but changes the extent to 816. At equal colour saving 3 the late instance load t125 at IR 1870..1890 now takes EBX at rank 15 before t11 gets ESI at rank 20. This introduces an EBX save and restore. In the seed t11 and t126 use ESI in that order at ranks 18 and 19. See `evidence/wcc_off.json`.
* A double reduction with the two products cast back to float can restore 84 with the original 812-byte extent. The `double-` control gives 27 differences. I tested the cone factor, radial length and ratio, Doppler shift, and partial transforms as named intermediate expressions with different scope and order. The `n7` combination with a function-scope double dx reached seven. The x build scopes dx to OFFSET_POS, uses double radius_squared and reduction, and names the float cone factor. It preserves the ESI order at ranks 16 and 18 (t11 and t130).
* This predicts a different partition of the same 84 bytes. Three dwords, six qwords and two vectors give 12 + 48 + 24. The rough sorts have 117 names each. The 34 new records give a final length of 151. Gain, dist and factor enter at 43, 44 and 45. Gap 19 exchanges dist with the qword at 25. Gain and factor stay put. Thus the dwords become **dist -0x14, gain including scaled volume -0x18, factor -0x1c**. Both vectors are still correct at -0x58 and -0x64.
* The four rough-key-3 qwords t101, t72, t61 and t8 move from 46..49 to 121..124 on gap 75. They get -0x24, -0x2c, -0x34 and -0x3c. The last two agree. The retained single-reference doubles dx and reduction finish at 147 and 148, taking -0x44 and -0x4c with no surviving EBP operands. The factor comparison wants -0x4c at **0040385a, 0040398b**. The q.z comparison wants -0x44 at **004038c1, 004038c6, 00403a07**. All five are stack operands.
* A next test should aim for two retained qwords earlier than the four comparison requests while preserving the gap-19 exchange. For example, check a different pair of live intermediate expressions in the attenuation block. Permuting only the four tied comparison identities cannot move either into the last two slots on this layout.

## Reproduction and gate

Run from the repository root with a fresh lane scratch directory. `measure.py` invokes `tools/try.py` and `tools/semdiff.py` via its rebuild and differences functions. It verifies the rebuilt target digest against try and compares every checkout STRICT peer's status, VA, size, wanted and actual hashes. The stage inputs and the two placement maps accompany the receipts. `probes.csv` retains separate compiler measurements of negative controls. CheckHang `ij` reuses the index, `d33` groups the six scalars in PS1 role order, `absd` names the double normal, `angle` names the angle, `diN` folds vertex indices selected by bitmask N into their uses and `turn` reuses u. Counts for changed extents are raw.

```powershell
$c = 'candidates/r6stack'
$b = 'build/r6stack'
New-Item -ItemType Directory -Force $b
python -B "$c/measure.py" base seed x
python -B "$c/replay_checkhang.py"
foreach ($s in 'tr_damp','3d_sound') {
    $fn = if ($s -eq 'tr_damp') { 'DAMP_CheckHang_' } else { 'SOUND_ProcessConicSound_' }
    foreach ($stage in 'seed','x') {
        $src = "$c/$stage/$s.c"
        $prefix = if ($stage -eq 'seed') { 't' } else { 'x' }
        $out = "$b/$prefix$s"
        python -B research/stackslots/trace.py $src --as-name "main/$s.c" --out $out
        python -B research/stackslots/predict.py "$out/trace.json"
        python -B tools/wcctrace.py $src $fn --tu "src/main/$s.c" --out "$b/w${stage}_$s.json" --scratch $b --full
    }
    python -B tools/promote.py "$c/x/$s.c" --tu "src/main/$s.c" --placements "$c/target_$s.json" --reviewed-placements "$c/reviewed_$s.json" --imply --scratch $b --json
}
```

The real-tree proposal dry runs both exited 1 with `published: false`. `promote_tr_damp.json` reports an independent DIFF in a data-site peer and the first mismatching byte at +178 hex. `promote_3d_sound.json` reports +10c hex. No manifest is warranted. I used the requested `build/r6stack` for final verification. No path-dependent match was observed or claimed. The real source, ledger and verifier are untouched.
