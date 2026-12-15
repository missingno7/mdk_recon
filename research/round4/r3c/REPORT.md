# Round 4 r3c | src/main/tr_damp.c

## Integration

DAMP_ApplyGravity_ at 00469efc is STRICT for 1,436 bytes. Independent full builds preserve the resolved hashes of all 26 published functions in this TU, including the round-3 DAMP_HandleLooking_. The proposed TU has 27 STRICT and seven UNRESOLVED functions. The global batch dry run went from 1,111 / 387,885 B to **1,112 / 389,321 B**. No publication or commit was performed.

Use only `tr_damp.patch` for integration. It changes one definition. Applying it on a fresh copy produced the identical SHA-256 as `tr_damp.c`, the mirror source, the manifest and the dry-run receipt. The latter was generated on the reviewed base, so regenerate the batch if other accepted changes intervene. No symbol database, function extent, tool or verification adjustments are needed for gravity.

| VA | Function | Oracle B | Current diff | Round-3 lead | Round-4 experiment | Experiment size | Open references |
|---|---|---:|---:|---:|---:|---:|---:|
|004689c8|DAMP_HandleLooking|412|0|0|0|412|0|
|0046bf40|DAMP_ControlBomber|1188|946|927|1107|1192|1|
|00467a70|damp_debug_keys|1292|1185|902|405|1292|2|
|00469efc|DAMP_ApplyGravity|1436|1320|13|0|1436|0|
|00469868|DAMP_CheckHang|1536|1028|1028|55|1536|0|
|00468db8|DAMP_HandleSliding|1796|1641|1413|1268|1812|25|
|00466368|tmove_damp|3184|2839|2799|2490|3176|0|
|0046ac4c|DAMP_ControlSnowBoard|4684|4427|3733|3588|4644|5|
|004646a4|draw_damp|6032|5646|3285|3255|6016|96|

Difference counts use unequal byte positions plus length difference, including unresolved placeholders in the gate's diagnostic stream. Only the canonical STRICT result constitutes a match. The open references are four-byte fields. No EQUIVALENT or RELOC_NORMALIZED claim is made. In results.csv the after column is the proposed patch, so seven numbers are unchanged. The separate experiment columns describe `experiment.c.txt`, a diagnostic full TU. It also retains all 27 STRICT hashes. The lowest observed count can come from an inferior instruction alignment. See `other-leads.json` for the low-byte-count bomber and better aligned movement alternatives.

## 00469efc DAMP_ApplyGravity

**Verified.** Current source SHA-256 03dfc733b8bc63ad8d2ec9dbf30c1d337e4c21dadabbbabfdab82a77fe67d983 matches the round-3 publication candidate. I restored the unaccepted gravity changes from ../experiments.json on that base and reproduced 13 differing bytes at 1436. No unknown fields remained. The previous candidate already restored the rising-motion branch, landing clears and the existing FAN and platform members. traverse.c at 1978 identifies fan_sample. The assignments near 2901..2923 support damp_loc.attachment and the contact value at 00573a28. The four reference instructions are at +173, +21b, +225 and +3c9.

**Schedule.** Full wcctrace replay reproduced 355/355 scheduler decisions on p4. The backwards scheduling frontier after the loop comparison included IR 630 (integer increment, cost 2) and 621 (x87 store, cost 0). Choosing 621 first in reverse scheduling puts INC before FSTP in the final instructions. Loop form, explicit increments, casts, local tick capture and step expressions left the issue or changed other code. The key change was to integrate dz at the end of each chute branch. The identical arithmetic now occurs in each source arm. Watcom still emits one common tail at +b0. It stores dz before incrementing i at +c2. The second full trace reproduced 361/361 decisions. The two exact window classes are in shapes.json under 4. The separate arms alone changed stack allocation, leaving 28 differing bytes.

**Homes.** PS1 MAIN.SYM, research/ps1/functions.json, DAMP_ApplyGravity__Fv at lines 4838..5069 records be4gravloc, zvel, zorig, check_alien, fanvel, i at block 2 and dloc, minspd at block 524. Applying this order as before, dz, old_z, landed, air, i with diff and tolerance inside the soft-landing block immediately solved the remaining differences. In the first trace the scalar order by EBP displacement had been landed, old_z, dz, tolerance. The final order is tolerance, landed, dz, old_z at -18, -1c, -20, -24 hex. The chute qword is at -2c, the later one at -34, and diff, air, before are at -58, -64, -70. The three 92-byte frames each replayed all 14 allocated records, with identical traced and ordinary OMFs for each control. A v4 search starting with both arm updates alone reached 18 differences but missed the full lexical layout. Mac +37574..37b30 supports the signature. Per-arm repetition is the natural spelling chosen by the D25a byte test. The PC variable names and exact original spelling remain inferred.

## 00469868 DAMP_CheckHang

**Verified lead.** The current 1540-byte candidate has a 0xc0 frame and 1028 differences. Round 3's 1544-byte lead tied the byte count. The current diagnostic has the correct 1536-byte length and 0xcc frame with 55 differing bytes, no unbound fields, 37 stack-operand alerts and no other semdiff categories. The first byte difference is +5f. This is the best remaining lead.

The oracle passes the freshly computed third vertex in EBX and the retained second in ECX to the line_intersect call at +27f. The second call at +29f takes the second in EAX and third in EDX. Tracing +1e0, +1f1 and +260 shows why simply advancing a=b between edges gives a misleading field alignment. The diagnostic now rotates the two endpoints and preserves the asymmetric order for that pair. I tested the direct fabs operand and double comparisons, changed the low cylinder and final horizontal projections to double arithmetic, and moved both animation writes together. Those projections recover the two extra qword stack slots and the x87 sequence around +4d6. The PS1 evidence (4590..4809) supports two endpoint pointers in block 228 and the cylinder in block 549. The diagnostic's additional vertex pointer and explicit index reads are source hypotheses.

The baseline trace had b saved at 481 in ESI, tri at 203 in EDI and the first a at 201 with both registers unavailable. The changed edge traversal produces two live endpoints tied at 301. With the last endpoint named separately, b precedes the competing split range and gets ESI, leaving EDI for the other. The triangle now spills as required. Explicit vertex-array and index reads reached 66 differences. Model run z5 found 55 by declaration ordering, confirmed in the full experiment. The reordering is experimental. Attempts with extra scopes, swapped count and index, pointer addition, inner temporaries and alternate reset placement failed to close it. Twenty mixed-declaration probes in the ej series failed the C89 compiler when a declaration followed an assignment. The ek series moved declarations to block entry and retested the alternatives.

**Next test.** Inspect the two index extensions at +25e and +2d3 before another declaration search. The oracle extends into EAX and loads the vertex base in EDI then ESI. The candidate uses EDI then ESI for the indices and EAX for the base. Also inspect the order of the cosine load and priority materialization at +596..59d. The remaining mismatches are primarily homes. Hold the corrected edge orientation fixed during further searches.

## Other targets and binding evidence

All offsets below identify oracle instruction starts relative to the function, in hex. See `xrefs.csv` for the individual instruction VAs and operands. The r3_label column retains the old proposed name for comparison. `missing.json` records separately the candidate fixup positions, which move with the code. These are identity proposals for integrator review. No remaining target is blocked by binding alone.

### 0046bf40 DAMP_ControlBomber

Mac +395bc..39b08 and PS1 movedflags plus the scoped ray and bomb variables support separating the axes and drop logic. Trace l2 gives axes in EDX over IR 10..650 and an EAX/EDI mismatch at +63. Limiting the axes lifetime and decrementing the count before copying the origin let the compiler retain the bomb count across the vector math. The 1192-byte experiment is only 17 aligned instruction edits away versus 63 for the earlier lead, but its early shifts give a worse raw count. The first mount load uses EDX for ECX and clearing axes is too late. The bomb slot is -1c instead of -18. Caching mount and one acceleration produced 804 differences at the cost of a 0x44 frame, 88 aligned edits. I kept that variant in other-leads.json.

The load at +30c targets **004920d8**. Its relocated pointer is 0049758c, the string DROP. This and the PS1 local static char pointer name at block 560 support a TU-owned bomb sound name. A local static initializer changed data layout and raised the unresolved count to 36 bytes. The pointer/string evidence is recorded in data-evidence.json. Prove the containing contribution and relocation before accepting the identity.

### 00467a70 damp_debug_keys

Mac +34fcc..35488 names DAMP_HandleSpecialKeys. No PS1 counterpart was assumed. The trace's first substitution was ECX versus EAX for 100 at +ca. I varied flag reads, reset placement, consecutive toggle captures and grouped state. Earlier reset placement and buffering both toggles recovered the entry save and the 1292-byte size. The first difference is now at +85. A global alert near +cf reflects shifted stores. The grouped main-state view from round 3 remains an experimental alias hypothesis.

The confirmed hotkeys_enabled at **005742ec** replaces allow_flight at +7c, +161 and +37b. optsave_init_ and optsave_finit_ write this flag in optsave.c at 69 and 87. The two remaining reads/writes at +337/+349 name **force_edge_color** at **00490c68** in the diagnostic. drawbsp.c declares that exact role. draw_trilist_ loads it at 0040b8db, 0040b8f6 and 0040b907 for the three triangle edges. This agrees with research/zero1 and candidates/r3bind. The eight zero bytes shared with dampobjlist remain ambiguous under content-only placement. Review independent drawbsp data ownership.

### 00468db8 DAMP_HandleSliding

Mac +3638c..36ab8 and PS1 push and facing scopes guided change capture, shared rotation precision, branch-local animation and sample reset order. Trace l6 still aligns the initial EDI test with EAX. Moving the slide change before speed improved raw difference to 1268 but increased the frame from 0x5c to 0x64 and produced 192 aligned edits versus 108. The precise +18a spill remains open. Retain the prior 1796-byte variant as the structural control.

The six slide_sample and seven brake_sample accesses at **004920cc/d0** include +14/+22, +35/+3b, +4b/+5e and +63/+76. BUTSLIDE and BUTBRAKE identify their roles. Three references each to **0057ff8c/90** and six to **0057ff94** supply slope X, slope Y and heading. See +bf/+b9 and +db. Verify static placement using the actual ordered data and BSS contributions. The role of movevpn is supported by PS1. The two zero-initialized pointers are indistinguishable by contents.

### 00466368 tmove_damp

Mac +335e0..341fc and PS1 tmove_damp1 support separate sine/cosine and collision locals. Trace l7 shows the scratch register sequence drifting by +c2. Repeating idle animation priority in both branches restores the store at +959, but the earlier constant is still in EDX instead of EAX. Saving the flags in an unsigned local, using explicit priority branches and testing inner point order reached 2490 differences. The isolated byte-oriented flags experiment scored 2489. The 86-aligned-edit alternative with the original integer update and swapped point declarations is in other-leads.json. There are no remaining unknown references. The calls and preview accesses retain the previous clear_key_bits and save_preview corrections. No variant is suitable to publish yet.

### 0046ac4c DAMP_ControlSnowBoard

Mac +38264..39494 and PS1 timeofffloor and path locals guided five fallback timings, path probe reuse, fine sample precision and timer storage. Trace l8 aligns the +20 store at -44 versus -2c. Reading BOARD_HEADING at the start of the path query recovered the opening load order and 3588 differences. The frame remains 0x14c versus 0x140. The fallback timing remains a hypothesis, with a defined value on all paths. The five references at +7cb, +7e8, +111b, +1130 and +1136 point to **004920d4**. The threshold comparisons, reset and tick accumulation support a static airborne counter between brake_sample and the DROP pointer. Verify the initialized data order before binding.

### 004646a4 draw_damp

Mac +316dc..32f30 and PS1 ifr/oldframe informed frame capture and nested declaration trials. l9 first pairs EDX with EAX at +1f. Capturing oldframe first recovers the entry window but increases size to 6044. The retained experiment instead improves the 6016-byte version. traversal_init_ clears **00491f30** at 0041baac. The ten alternating footstep selections and stores refer to the same address. Using the existing hypothesis traversal_timer instead of step_pair resolves 40 more bytes. Its generic label does not prove a timer role. Keep the identity provisional. Existing stereo_eye and footstep1..4 members account for the nine references resolved in round 3.

The remaining 96 fields have the following evidence.

- The +be store to **004d0c08** and damp_sprite_draw_d3d_ load at 0040189b identify sprite_depth. sprite_draw.c defines it at 22 and writes the vertex depths at 257. The address is the last four bytes of that TU's placed _BSS (0049c010 plus 216060 bytes). A reviewed external symbol export would let the consumer bind this field.
- **0057ff7c/80/84/88** correspond to muzzle X/Y, player sprite and muzzle sprite at +99/+93/+b1/+9f. There are 8, 8, 43 and 9 accesses respectively. The other 21 frame reads and writes target **00492028**. A separate static layout proof would distinguish these fields.
- The indexed height differences at +e57/+e5e use **00491f34** plus 4 and plus 0. Horizontal offsets at +e85/+e8c similarly use **00491f74**. Each array has a 16-float span. The two jump comparisons +110d and +11e1 use **00492030/74**. The observed 17- and 13-float sequences share the first 13 values. data-evidence.json records the values read from the oracle. The overlapping numerical pattern is a reason to require independent table boundaries.

## Reproduction and limits

I rechecked src/main/tr_damp.c and reused the prior lane history and D33 evidence. Rebuilt the previous experimental TU from ../experiments.json and verified its original SHA-256. All fresh try receipts use the base profile and the original nine placements. From the repository root, an example check is

```powershell
git apply --check candidates/r3c/round4/tr_damp.patch
python tools/try.py candidates/r3c/round4/tr_damp.c --tu src/main/tr_damp.c --placements candidates/r3c/placements.json --scratch build/r3c/t --json
```

The TU still has DIFF rows, so try returns 1. See base.json, r3.json, final.json, experiment.json, peers.json, measurements.json and the corresponding semdiff CSVs. The diagnostic source can be copied to a scratch .c file and rebuilt with the same arguments. No test-only bindings were used.

The private mirror under build/r3c/m kept the candidate, locks and scratch writes inside the lane. It held copies of the current source, tools, config, recovery ledger and pinned assembler files, with read access to assets and research. Only the candidate TU differed. From that mirror, the following commands describe the final manifest and dry run.

```powershell
python tools/pubmk.py ../regenerated.json src/main/tr_damp.c=DAMP_ApplyGravity_@00469efc
python tools/promote.py --batch ../../../candidates/r3c/round4/publish_manifest.json --scratch D:\Prog\mdk_recon\build\r3c\pa --json
```

pubmk on the patched mirror reproduced the submitted manifest, including all 27 claims and 34 reviewed placements. The successful full gate is promotion.json with published=false. The initial attempt under s failed on unchanged tr_alcmd.c data obligations. A direct rebuild there both passed and failed at 103868 vs 103864 bytes, consistent with docs/questions.md Q11. The pa directory passed two peer checks and the entire gate. No changes were made to tr_alcmd or to verification.

wcctrace.json contains selected allocation events and loop scheduler excerpts. stack-replay.json records stackslots.trace controls and predict replay. shapes.json contains asmshapes window tests, including negative marker results where a different register removed an anchor. The gravity windows separate the two schedules. model.json covers 17 single-worker v4 model runs. As in round 3 a temporary wrapper supplied an empty exclusion list to permute_model.listed to explore previously listed regmatch1 targets. All search and comparison logic was unchanged. Each run was capped at 88 iterations and 80 seconds. Most insert/delete cases exhausted quickly.

trials.csv records 2640 compiled diagnostics including replays, negative results and duplicate code generation. Series lp and ga are gravity loop and declaration changes. hg through el are the hang edge, scope, precision and order trials. bm, bn, bc are bomber, db debug, sl sliding, mv movement, br board and dr draw. The frame column is a decoded instruction in earlier series and the decimal immediate in later hang tests. The gravity schedule column records six probed displacement magnitudes and the four bytes at +bf for quick inspection, meaningful only at matching offsets. All trial scores are diagnostic. Only the gravity patch is proposed.

