# Round 5 r5c | src/main/tr_damp.c

All seven targets remain UNRESOLVED. The useful new lead is **DAMP_CheckHang_ at 39 differing bytes**. Every difference is now a stack displacement. The same 27 peers are STRICT in all four full TU measurements. No promotion is proposed.

`tr_damp.patch` changes CheckHang alone. It is a diagnostic patch against the checkout and reproduces `tr_damp.c`. `experiment.c.txt` is a separate full TU that keeps the earlier speculative identities and includes a small movement improvement. Do not apply it over the patch. There were no edits to the real TU or the verifier.

## Fresh measurements

| VA | Target | Oracle B | Checkout | Round 4 replay | Patch | Experiment | Experiment B | Open fields |
|---|---|---:|---:|---:|---:|---:|---:|---:|
|0046bf40|DAMP_ControlBomber|1188|946|1107|946|1107|1192|1|
|00467a70|damp_debug_keys|1292|1185|405|1185|405|1292|2|
|00469868|DAMP_CheckHang|1536|1028|55|39|39|1536|0|
|00468db8|DAMP_HandleSliding|1796|1641|1268|1641|1268|1812|25|
|00466368|tmove_damp|3184|2839|2490|2839|2482|3176|0|
|0046ac4c|DAMP_ControlSnowBoard|4684|4427|3588|4427|3588|4644|5|
|004646a4|draw_damp|6032|5646|3255|5646|3255|6016|96|

Checkout through Experiment count unequal byte positions plus absolute length difference, including unresolved placeholders in the gate diagnostic stream. Open fields count four-byte references in the experiment. `results.csv` uses checkout and patch for before and after. The other columns keep the experimental measurements separate. Lower raw counts sometimes reflect a chance realignment. Aligned edits use Capstone text with jump and call targets omitted, Python SequenceMatcher with autojunk off and the longer side of each unequal span. Neither diagnostic metric proves equivalence. There are no RELOC_NORMALIZED or EQUIVALENT claims.

The checkout TU matches the round 4 publication candidate. I searched prior work by VA and consulted the round 3 and 4 r3c reports and results, core28d, r3bind and the D33 evidence matrix. I rebuilt `candidates/r3c/round4/experiment.c.txt` for all seven leads and checked the separate low-count bomber, aligned movement and round 3 sliding controls. The experimental TU removes both checkout field alerts from semdiff. It still has 22 global and seven immediate alerts, including shifted stores, altered frames and unmatched instructions. There is no evidence for a boundary correction or for an assembly implementation.

## 00469868 DAMP_CheckHang

The checkout builds to 1540 bytes. The 1536-byte round 4 lead has 37 stack alerts, two vertex-index conflicts and a late FLD. Neither it nor the new lead has an unbound field. I kept its edge orientation. In particular at +27f the fresh third endpoint and retained second endpoint occupy EBX and ECX. At +29f the order is second then third in EAX and EDX. I kept the double horizontal projections and the direct plane test.

PS1 MAIN.SYM lines 4590 through 4809 support start, end, hit and reach offset vectors, a saved pair of pointers, six scalar floats and a triangle count. Block 228 has two endpoint pointers and block 549 has two cylinder endpoints and a radius vector. The PC index locals and the precise scalar declaration order are hypotheses. I chose ordinary indexed pointer arithmetic and reused the two endpoint variables to follow that evidence. Each index drives an actual vertex access.

### Allocation and scheduling

* The round 4 trace (case 2) assigns t60, IR 1500..2100, to ESI and t215, IR 1840..2440, to EDI at equal saving 301. For the second vertex t85, saving 121, has EDI affinity 2. It and t214 obtain EDI before t84 can hold the vertex base there. The base falls to EAX. For the third vertex t103 takes ESI and t102 gets EAX. The oracle wants EAX for each index and the other register for the base.
* Splitting the vertex base from the addition for the new endpoint raised t212 to 341, ahead of the second endpoint at 301. This reversed their registers and left 129 differences (`v5`, case v). I predicted that starting with the second pointer as the shared base would raise its saving too. Reading the first vertex from that base and advancing it to the second restored both index windows (`vb`, case b, 66 differences). The intermediate declaration and scope trials reached 54, 53 and 52.
* The patch also reuses that pointer on the closing edge, names the third index separately and declares high, radius and low inside the cylinder block. In case f, t59 at 361 wins ESI, t210 at 341 wins EDI and t209 at 241 takes ESI later. The index ranges use EAX. Both [+25e,+26f) and [+2d3,+2e3) are now exact. Moving the grouped position stores ahead of the animation writes lets the FLD at +596 precede the priority constant. The same store move on the round 4 lead alone gave 47 differences. In the patch only the FLD displacement differs in that last window.
* Separately splitting distance and fraction lifetimes in the two-pointer formulation also bottomed out at 47. Additional index spelling, scalar order, vector order and block-scope variants did not close the gap. These choices follow D25a where several ordinary spellings were possible. They do not prove the original variable names or scopes.

### Remaining work

The patch has the correct 0xcc frame. The stack tracer and predictor agree on all 34 allocated homes, including reuse, with identical traced and ordinary OMF hashes for each of the three controls. `stack.json` labels the old lead on the checkout ss, the shared-base control sb and the patch sf. This validates the model of the candidate compiler run. The oracle still differs.

All 448 decoded instructions agree in start address, size and instruction ID. `displacements.csv` lists every changed instruction with both encodings. Each changes one byte inside an EBP-relative displacement. The first is +5b. In hex the hit, from and radius homes move from oracle -98, -b0, -c8 to candidate -b0, -c8, -98. The two trig outputs use -50 and -4c in place of -54 and -58. The qword at +176 uses -8c in place of -84. Scalar homes inside the edge tests also differ. No byte was masked to claim a match.

The extracted final pass in `hang-trace.json` can be replayed directly with `python -B research/stackslots/predict.py candidates/r5c/hang-trace.json`. It is pass 23 isolated as index 0. Account for the five pushed registers by subtracting 0x14 from the model's signed locations to get EBP offsets. The seven 12-byte records currently finish in ID order 128, 127, 4, 129, 2, 5, 3. Mapping the differing addresses onto this trace, the desired order for these same roles is 4, 127, 2, 129, 128, 5, 3. In particular 4 is hit, 2 is from and 128 is radius. These are candidate trace IDs, which can change across builds. The seven records all have block 65535. Under the predictor they get independent homes. The observed split points to the sort order before allocation. Interval reuse cannot exchange these three vectors in this trace.

The next useful test is to follow the compiler's equal-size stack ordering for the three rotating vector homes and the short-lived edge results. Use the existing trace to predict the effect of grouping vector declarations across the collision and edge blocks before compiling. Protect both index windows and the FLD order. Merely changing the cylinder declaration order was insufficient.

## Other targets and binding proposals

Offsets below are hex oracle instruction offsets. The individual references and data observations are in `candidates/r3c/round4/xrefs.csv` and `data-evidence.json` there. These remain proposals for independent review. No target is blocked by binding alone.

### 0046bf40 DAMP_ControlBomber

The structural lead has 17 aligned edits at 1192 bytes. The cached-mount low-count control replays at 804 differences with 88 aligned edits. In case 0 the axes range IR 210..650 receives EDX before the entry mount load. I tried clearing axes earlier to free ECX. This recovers the opening through +2f but still uses EAX where EDI is expected at +63. That control gives 927 differences at 1184 bytes and 63 edits. Model declaration changes reach 1106 at 1192 with 34 edits. The bomb home is -1c versus -18. I retained the better aligned lead.

The +30c load reads 004920d8, a pointer to the DROP string at 0049758c. PS1 block 560 supports a local static name. Establish the data contribution and pointer relocation before binding.

### 00467a70 damp_debug_keys

The 1292-byte lead retains the correction from allow_flight to hotkeys_enabled at 005742ec (+7c, +161, +37b). optsave_init_ and optsave_finit_ write this flag. The grouped state view is still experimental. The +cf alert pairs shifted last-frame and velocity stores. In case 1 the range t5, IR 290..350, has saving 5 and a free choice of registers. It gets EAX where the oracle uses EDX for one at +ac. I split reset chains, changed toggle capture and moved animation updates to affect that choice. `dbga` reduces aligned edits from 43 to 36 but moves to 1276 bytes and 1029 differences.

At +337 and +349 the proposed force_edge_color is 00490c68. The draw_trilist_ loads at 0040b8db, 0040b8f6 and 0040b907 support the role. The zero data also fits dampobjlist. A reviewed drawbsp contribution would distinguish ownership.

### 00468db8 DAMP_HandleSliding

The 1812-byte lead has a 0x64 frame instead of 0x5c. I also replayed the 1796-byte round 3 control with 1413 differences and 108 edits. Case 3 shows scratch choices 191 and 200 taking EDI then EAX. I isolated sample reads to change scratch selection and tried separate and paired clears, shared rotation and speed update timing. `slida` gets EAX at +19, then EDI instead of EDX at +28. Its frame matches but it gives 1697 differences at 1792 bytes with 97 aligned edits. The later spill and reset schedule remain open.

BUTSLIDE and BUTBRAKE support two sample pointers at 004920cc and 004920d0, with six and seven references including +14/+22 and +35/+3b. Slope X, slope Y and heading have three, three and six references at 0057ff8c, 0057ff90 and 0057ff94, including +bf, +b9 and +db. Prove the order of the static data and BSS contributions.

### 00466368 tmove_damp

The checkout field alert pairs the 64.0 store at [eax+48] at +fd with a shifted [eax+30] store. The experimental group preserves that 64.0 store. The immediate alerts at +7c7, +80a and +812 reflect shifted materialization of 180, 300 and 1, all present. I moved the priority clear before the camera store to shift scratch rotation, then captured mount motion at four boundaries. Capturing after vel.x changes the register for 100 at +c2 from EDX to ECX. The target needs EAX. The result is 2482 differences at 3176 bytes and 140 edits versus 2490 and 148. On the aligned control the earlier clear reduces 2799 differences and 86 edits to 2795 and 82 at 3164 bytes. No unbound fields remain. The reset stores, timing and instruction count still disagree.

### 0046ac4c DAMP_ControlSnowBoard

Case 5 excludes all registers for contacts (IR 40..4410) and can_steer (30..5510). I tried reusing a path vector after its last use to save twelve bytes, along with flag and sample declaration changes. `boarda` reduces the frame from 0x14c to the desired 0x140. The early store at +1b moves from -44 to -38 against -2c. Aligned edits improve only from 336 to 334, with 4262 differences at 4628 bytes. The path fallback timing and scalar lifetimes are uncertain.

The five sites +7cb, +7e8, +111b, +1130 and +1136 refer to 004920d4 between the proposed brake and DROP pointers. The comparisons and PS1 timeofffloor support an airborne counter. Check the initialized data placement before assigning this identity.

### 004646a4 draw_damp

The experiment keeps the previous correction to the indexed load at +ffc from +4 to -4. The 8.0 at +350 is emitted at +391 and 7 and 700 near +113e are reordered. Case 6 shows ifr (t3, IR 80..1470) blocked from EAX with EDX affinity 14. Capturing oldframe first recovers the entry including +1f. I varied muzzle clearing, chaining and selector timing around that change. `drawa` has 281 aligned edits versus 310 but gives 5641 differences at 6044 bytes. The experiment retains the provisional traversal_timer alias for the alternating step state at 00491f30. There are ten sites and a clear at 0041baac in traversal_init_. The name alone does not establish a timer role.

* The +be store and damp_sprite_draw_d3d_ read at 0040189b support sprite_depth at 004d0c08. Confirm the export at the end of the sprite_draw BSS.
* Muzzle X/Y, player sprite and muzzle sprite at 0057ff7c/80/84/88 have 8, 8, 43 and 9 references including +99, +93, +b1 and +9f. Another 21 frame accesses use 00492028. Confirm the static layout.
* Height at +e57/+e5e and horizontal offset at +e85/+e8c use 00491f34 and 00491f74 with 16 floats each. Jump comparisons at +110d and +11e1 use 00492030 and 00492074. Their 17- and 13-float sequences share the first 13 values. Independent table bounds would settle the identities.

## Reproduction and search limits

From the repository root, the main check is

```powershell
git apply --check candidates/r5c/tr_damp.patch
python -B tools/try.py candidates/r5c/tr_damp.c --tu src/main/tr_damp.c --placements candidates/r3c/placements.json --scratch build/r5c/t --json
```

`base.json`, `lead.json`, `final.json` and `experiment.json` are fresh try receipts for the checkout, prior experiment, diagnostic patch and broader experiment respectively. For the two .txt inputs copy the exact bytes into scratch .c files first. The names used in scratch were l.c and exp.c. The same TU path, profile and placements apply to each. Exit 1 is expected for seven DIFF rows. The paired `*-semdiff.csv` files use `tools/semdiff.py` rebuild and differences on the same inputs. `protected.json` contains the 27 resolved SHA-256 values checked against both oracle and candidate in all four receipts.

`wcctrace.json` contains the selected decisions and validation counts from full compiler traces. Cases 0 through 6 follow target list order on l.c. Cases v, b and f are CheckHang v5, vb and the patch. Both the old and new CheckHang scheduler replays agree on 421 of 421 decisions. The new allocation replay agrees on 129 of 129 colours. The stack check used `research/stackslots/trace.py` with `--as-name main/tr_damp.c` and predict.evaluate index 23. `shapes.json` records `tools/asmshapes.py` variants and shape comparisons on compiled full TUs. It uses fixed windows for the equal-length hang controls and unique bracketing instructions elsewhere. Missing markers are recorded as failures.

`controls.json` preserves selected alternative bodies, including braces. Substitute the body into its stated checkout (base) or prior experiment (lead) and use LF and Latin-1 to verify the recorded source SHA-256. The stats array holds difference count, compiled length, unbound **bytes**, first difference offset and a diagnostic stream hash prefix. These are exploratory controls.

`trials.csv` records 3058 guided measurements. These used permute_build.Compiler with full TU sources and Comparison.evaluate for the target. Duplicate source was skipped within a series. A repeated hash can represent different source. c0 through c6 are controls. h, ec, ep, eb, flip, slot, dcl, homes, clean and tailfix cover the hang endpoint, type, scope and scheduling trials. bm, dbg, slid, move, board and draw cover the other targets. The unknown column counts bytes. A plus in notes indicates byte identity for the corresponding half-open window. Hang uses 25e..26f, 2d3..2e3 and 596..59e. Bomber uses b..30, 63..85, 2f5..300 and 3c1..3d7. Only the full receipts check peers.

The original tail run was interrupted by scratch reuse. I retested the store orders in isolation as tailfix. I dropped the malformed edge series and invalid scope cases in homes and dcl. An attempted wider declaration sweep stopped when a generated form redeclared turn and yaw. I retained the valid cases and ran the separate clean series. None of those failures supplied a result.

`model.json` records the v4 model arguments, counts, stops and best steps. A scratch wrapper supplied an empty exclusion list to permute_model.listed for previously listed regmatch1 targets. All tool files and evaluation rules were unchanged. The seven runs used one worker each, seed 509, a 96-iteration cap and 70 seconds each. Five exhausted early. A second CheckHang search from slotb used 157 iterations and a 90-second cap. It reached 52 differences. No model run reached STRICT.

## Integration control

No new claim qualified for a publish manifest. `peer_manifest.json` is a **peer-only diagnostic** made with pubmk by naming the already accepted DAMP_ApplyGravity_. It retains 27 claims and 34 reviewed placements. It must not be used to publish the unresolved source.

I checked the patch against the checkout and applied it under `build/r5c/m` using git apply with --no-index and a directory prefix. The complete src tree includes all 196 files and 75 headers. The mirror uses the same relative source and include layout, tools, config, ledger, Watcom installation, pinned local MASM files and the existing manifest inputs used by pubmk. Only the root directory and scratch location differ for the build. The assets path in the mirror is a read-only use of a junction to the checkout. Python caches and unrelated checkout contents are omitted. The patched file has SHA-256 `caf12c30f68007c870f348cf2d7ced5b62e36c3d25df43facf48f64f3bfa2614` against original `f67827e32d16d47ba365f673a0c26602213a6af3ffbe0263f6b183f315df64f4`.

The first two attempts used nested relative `build/r5c` and then the absolute checkout `build/r5c`. Both stopped on unchanged tr_alcmd.c CONST and _BSS data obligations. See `nested-scratch-failure.log` and `real-scratch-failure.log`. Direct rebuild, check_records and protect controls for this TU in `alcmd-controls.txt` include both a pass and a failure at the identical pa path. This is consistent with docs/questions.md Q11. Path length alone does not explain it. The next preflight caught changes to the movie files, pubmk, symbols and ledger during the lane. I refreshed those files and regenerated the batch. One subsequent attempt lacked the local assembler (`missing-masm.log`). I copied and hash-checked the pinned project-local ML.EXE and ML.ERR files before retrying. The next run reached the object audit and lacked the TU membership CSV (`missing-tumap.log`). I copied `research/tumap/functions.csv` and `research/idata1/inputs.json` and verified each against the gate pin.

`mirror-try.json` independently recompiles the patched file at `src/main/tr_damp.c` inside the refreshed mirror with the original placements and separate scratch `build/r5c/mt` under the checkout. All 34 status, got and want entries agree with `final.json`. The final gate command in the mirror uses a separate absolute scratch directory under the same lane.

```powershell
python -B tools/pubmk.py peer_manifest.json src/main/tr_damp.c=DAMP_ApplyGravity_@00469efc
python -B tools/promote.py --batch peer_manifest.json --scratch D:\Prog\mdk_recon\build\r5c\a --json
```

The final full dry run **passed** with `published=false`, **1131 STRICT / 398083 bytes**. `peer-promotion.json` contains the result and `mirror.json` records the command, paths, counts and differences verified before and after the gate. The refreshed ledger gained two movie functions during this lane, _movie_sync_audio (645 bytes) and _movie_wait_for_clock (53 bytes). Those account for the entire increase from the supplied 1129 / 397385 baseline. The lane added zero functions and zero bytes. No publish flag or commit was used.
