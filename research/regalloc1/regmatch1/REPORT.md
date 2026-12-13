# Applying WCC386 allocation traces to MDK

## Outcome

One new STRICT function, **bullet_trace_airstrike_target_**, 224 bytes at 004641ac. All 19 prior STRICT entries in src/main/tr_bull.c survive. **sample_joystick_** at 0046e6a4 is RELOC_NORMALIZED for 548 bytes and excluded from yield. No candidate was installed.

I filtered the 100 rows in the two requested families by accepted VA in the 1,065-function recovery ledger. Eight were already STRICT, including the public formerly called pick_waypoint8_. The remaining 92 distinct VAs cover 45 TUs, with 69 register and 23 home rows. I ordered work by the original numeric diff_bytes, reusing a complete canonical build per TU. The CSV sizes and differences can describe older reconstructions. The fresh builds yielded 50 equal extents and 42 unequal. All 92 started as DIFF.

There were 218 trial source variants, 215 compiled, 13 of those lost at least one prior STRICT record and 202 survived peer checking. Each target had one to four attempts. I used follow-ups on the smaller and better aligned cases, including all three requested retries. I stopped at one probe on 39 targets, generally where instruction order or shape shifted, lengths differed or the first hypothesis lacked a clear follow-up. These are bounded tests, not exhaustive searches.

## Measuring a prediction

The oracle exposes machine instructions. Its compiler IR and the exact conflict record responsible for an instruction are unknown. Here a prediction names a source change and a desired register or stack home at the first corresponding instruction. I used final instruction order as the observable proxy for the decision. A matching register can have several owners. The trace is evidence for choosing a lifetime or tie to perturb, and cannot determine the inverse edit uniquely.

* I used 91 WCC386 base targets and kept the single MSVC 4.2 target _movie_wait_for_clock separate. Its four probes are in the receipts and never enter the WCC rate.
* I treated a WCC target as scorable only with equal canonical and oracle lengths and a corresponding divergent register or home instruction at the same offset, excluding push/pop. The first anchor comes from matching instruction shapes with register names and negative EBP displacements abstracted. This can skip earlier structural differences. Five functions had no usable shape anchor at all. On unequal lengths, same-offset relocation substitution can display misleading immediates. Those disassemblies are exploratory only.
* A flip requires the edited full TU to preserve all old STRICT records and the function extent, with the **entire targeted instruction** equal at that same offset. I rechecked every hit on raw resolved bytes with no unknown field intersecting the instruction. This is a retrospective, conservative score across attempted edits. A follow-up can retain the original flip while targeting a later decision.
* **7/38 scorable targets (18.4%)** flipped within budget, comprising 3/24 register rows and 4/14 home rows. **3/38 (7.9%)** flipped on trial 1. Counting every unscorable WCC target as a miss gives **7/91 (7.7%)**. Per trial, 15/123 attempts on scorable targets retained or achieved the requested instruction, including 15/79 among equal-size peer-safe builds. Repeated variants are correlated. Five of seven also matched through that instruction after masking unknown fields. Only one entire extent was STRICT.
* These are observed application rates. They do not measure prediction of unseen IR from C. Some source-order probes changed only declaration IDs, and some trial assumptions were contradicted by the output. The diagnostics include fruitless, non-equivalent and failed experiments. Only the two separate diff files are intended for review.

## STRICT candidate

Apply **bullet_trace_airstrike_target.STRICT.diff** to src/main/tr_bull.c for review. The change initializes the local node pointer to NULL and captures damp_arenashow in the short-circuit test. The fallback call still sees the selected arena. The initializer is dead before its first read and is relevant to compiler behavior. It is not evidence that the author used that exact spelling.

The first mismatch was at +0x98, mov ecx,eax versus mov ebx,eax. The long result candidate t5@0/4 had savings 3. EAX was unavailable. Both ECX and EBX were free with affinity 4, and ECX won the tie. I predicted that materializing the alternate arena in the condition would allow EBX for the crossing result. The combined edit produced a different long range t34@0/4, also savings 3, with ECX affinity 2 and EBX 4. The model and hardware observation agree on EBX. This range identification is supported by lifetime, IR and the changed uses, without an oracle-side trace. The combined change reduced 63 differing bytes to zero. The guard assignment alone added an EDI save and left 211 differences. The initializer alone left 63. This interaction matters for a choice file.

The target-only gate returned closed STRICT, identical resolved and oracle hashes, no provisional placements and no missing fields. gate.protect passes for all 19 peers. The original data obligations also passed on the canonical build. An unchanged-record check on the candidate correctly flagged CONST. Exactly one previously excluded site, 00464226, moves to sites when the new function joins the claims. gate.check_records passed after accounting for just that delta in memory. The supervisor should let promotion refresh the TU obligations. No ledger edits were made here.

## Stack result

**sample_joystick.RELOC_NORMALIZED.diff** keeps SAMPLE_AXIS and gives each expansion its own named float via token pasting. The first x store at +0xe2 needed EBP-0x24 in place of EBP-0x2c. The canonical homes for x,y,z,r,u,v had positive displacement magnitudes 44,36,28,40,24,32 decimal. Naming all six at function scope in that order yielded 32,36,40,44,24,28. Inverting that measured assignment gives declaration order v,x,y,z,r,u. Both the expanded and macro versions then emitted 36,40,44,24,28,32, the exact oracle order. The macro version retains the existing unresolved comment. Its reason should be updated if integrated.

All 15 diagnostic differences disappeared. The one accepted peer joystick_caps_ survived. Two _joy_failures sites and six CONST sites still lack independent evidence for _DATA and CONST. The receipt lists all eight sites and the gate dependency statuses. No candidate-derived addresses or test bindings were supplied. Seek independent data claims before counting this function.

## Requested retries

* **COL_Reset_** had the successor LEA at +0x17 in ESI. The tied 81 pair was t8 in EBX and t9 in ESI. Splitting the final reference moved the LEA into EBX but shrank 80 bytes to 76 and lost four peers. Two 80-byte variants retained all three differences. Hoisting the head grew the function to 88. This is excluded from flips.
* **draw_effect_** had the negative-depth store at +0xd6 in t26's EBP-0x1c slot. The requested EBP-0x10 belonged to t15 in the original home pass. Naming the negative depth left all three differences. Earlier negation, plane-local fractions and a separate near fraction produced 23 differences, 1059 bytes instead of 1060, and 22 differences respectively. No previously accepted peer in this TU.
* **destroy_alien_quiet_** needed ESI instead of EDI for the arena at +0x91. t4 already held ESI when the equal-savings 43 candidate t5 was colored. Grouping the two saved values and using a sizeof bound both retained four differences. A wound cursor disrupted the loop. A cached wound pointer shortened the function to 196 bytes. None met the criterion, all 37 peers survived.

## Other flips and negative controls

* **opthelp_action_** got EDX at +129 decimal, but the row and index assignment changed earlier. All four probes had 17 differences versus 10.
* **hit_vec_bbox_2_noz_** got EBP-0x18 at +11 on trial 4 with a float upper-bound comparison. Other homes changed, leaving 77 differences versus 19.
* **SOUND_ProcessConicSound_** split volume from gain, restoring the world address at +43. Trial 3 left 23 differences versus 69. The next mismatch at +191 involved dist and later double spills also moved.
* **SAVE_ReadTravData_** split the final arena traversal index and got ESI at +1253. Trial 2 reduced 311 differences to 24 but broke the earlier count load at +615. Reassigning the index declaration lost ESI. Swapping count and size kept ESI with 310 differences.
* **draw_hud_** reversed time and lasttime. The +41 store matched while +58 still used the wrong home. 643 differences remained.
* A fit to a single register is weak evidence when the prologue or branches change. CHUNK_DrawBlit_ obtained EAX at +92 at 840 bytes instead of 844. None of its same-size attempts did. The five unanchored cases were airstrike_anim_, GiveDampPickup_, CHUNK_SpawnStreamer_, DAMP_HandleLooking_ and optkey_action_. Treat them as structural investigations.

## Evidence and reuse

The pinned ledger and symbol catalog correspond to commit 3a6494e. The live files changed concurrently and briefly produced an unbacked mve_block_a_7 binding. I used the original committed recovery.json and config/symbols.json in memory via gate.context(state, catalog=...) to finish and repeat the flip checks. proof.json includes the ledger digest and exact commit. All canonical source hashes were rechecked. The shared tree may have advanced since the receipts were generated.

The base flags were -zq -bt=nt -mf -5r -s -oaxt -of+ -fpi. For ordinary trial builds I used gate.rebuild on the complete copied TU with the ledger data map and placements for accepted and blocker publics in that TU. I compared gate.accepted with the original function records and rejected changed or missing peers. I kept line counts stable where feasible around assertions and used full peer checks even for changes to later code. The baseline trace reused the read-only compiler observer in research/regalloc1/model.py and research/stackslots. Register entry, return, scratch and pass end were sampled at DLL offsets 70915, 70a42, 7dfd0 and 555e4 hex. A first pass encountered returns with no pending sampled leaf. I guarded the return pairing and reran missing traces. Public/pass counts had to agree. Home predictions use the observed home-pass input. The scratch replay is a shortlist and can be ambiguous.

For the permuter and choice-file lanes, import research/regalloc1/model.py and call model.trace_first(gate_row, reg_events, rover_events, home_pass). The last three inputs are optional. Select the matching OMF public from each model.observe run, taking events for reg and rover, and the complete home pass for home. The helper also accepts already decoded streams via model.first_divergence. Save the original source hash and wanted offset and instruction as a fixed goal. If busy is true, change the overlapping lifetime or priority first. With equal free choices, test copy affinity and creation order. For homes, measure the permutation with named values then invert it. A None result supplies no anchor. Always rebuild the entire TU and check the gate. The helper skips frame saves, and a textual shape alignment alone cannot prove semantic correspondence.

Reproduction from the repository root with the pinned tree and a short scratch directory follows. The diff files use paths relative to the repo. Start with an empty lane. Reapplying both patches to scratch copies reproduced the tested full sources byte for byte.

```powershell
git apply --check candidates/regmatch1/bullet_trace_airstrike_target.STRICT.diff
git apply --check candidates/regmatch1/sample_joystick.RELOC_NORMALIZED.diff
New-Item -ItemType Directory -Force build/regmatch1/src/main,build/regmatch1/src/share
Copy-Item src/main/tr_bull.c build/regmatch1/src/main/
Copy-Item src/share/wininput.c build/regmatch1/src/share/
git apply --directory=build/regmatch1 candidates/regmatch1/bullet_trace_airstrike_target.STRICT.diff
git apply --directory=build/regmatch1 candidates/regmatch1/sample_joystick.RELOC_NORMALIZED.diff
Copy-Item build/regmatch1/src/main/tr_bull.c build/regmatch1/v36_1.c
Copy-Item build/regmatch1/src/share/wininput.c build/regmatch1/v24_4.c
python -B tools/try.py build/regmatch1/v36_1.c --tu src/main/tr_bull.c --at bullet_trace_airstrike_target_=004641ac --scratch build/regmatch1 --json
python -B tools/try.py build/regmatch1/v24_4.c --tu src/share/wininput.c --at sample_joystick_=0046e6a4 --scratch build/regmatch1 --json
```

Both patch checks succeeded. The two try.json files record the full TU results with test_only false. proof.json includes the raw rechecks for all 15 positive trials and both target-only proofs. results.csv is ordered by blocker rank. Offsets are decimal, VAs are hex, and blank difference fields mean a size mismatch or no eligible build. Best is the lowest diagnostic difference count among edited equal-size peer-safe builds, preferring the later trial on ties. It can be worse than canonical. receipts.json records each baseline, trace summaries, predictions, actual edits, build stamps, next anchors, errors and peer rejections. Register rows contain name, savings, first and last IR positions, then observed register or raw mask. Individual trial notes correct discrepancies between the intended and actual diagnostic edits. Three compile failures involved missing local movie headers, an invalid batch type and an invalid mid-block declaration. All were retried within budget. The buffer-size experiment on damp_debug_keys_ is unsafe to adopt. There is no behavioral equivalence claim for failed probes.
