# Watcom 11.0 allocation and scheduling under base

## Result and first action

**One successful source prediction.** In `src/main/tr_alops.c`, function `find_jump_set_` (blockers1 label `pick_waypoint8_`, VA 00460a6c), apply this hunk to the type 1 branch around line 978.

```diff
     if (type == 1) {
         closest = 0;
         room = a->arena;
+        n = room->nhot;
         best = 999999;
-        for (n = room->nhot, h = room->hotlist; n > 0; --n, ++h) {
+        for (h = room->hotlist; n > 0; --n, ++h) {
             if (h->type != 8) continue;
```

**Verified in lane scratch.** From two differing bytes at +f4 and +ff to STRICT, 696 bytes, with no missing targets or provisional placements. All 34 prior STRICT peers remained STRICT. Candidate SHA-256 `939c729affe29889c31de73a949c5d01aed8fa157448e1d000846ede646690c4`. No source installed, accepted state change or TU claim. Regenerate with `--apps`. The integrator should rerun the gate at the default scratch root before promotion.

The cause is the rotating scratch selector. The first dword request (IR 60) advances from index zero to EDX. The second materializes float 999999 as 497423f0h for t12. With exclusion mask 64fffe30h, skip ECX and choose EBX. Moving the read of nhot before best extends EBX's live range at this point. At IR 110 the mask is 66fffe3ch. Skip ECX and EBX and choose ESI. The third request wraps to EAX in both cases. This predicts the immediate load and store changing together. The final scheduled code still reads nhot at +101, **after** the store at +fe. Final x86 order alone hides the interference. Scratch requests need not survive as instructions.

## Scope of the prediction

[model.py](model.py) takes compiler-generated variable and temporary lists plus IR and decision inputs. It predicts individual passes. Each pass receives compiler state from the start of that pass or decision. In particular later ranges reflect earlier compiler rewrites, and the scheduler receives the current ready set. No target bytes, chosen register, final stack location, sorted list or winning scheduler node are required by `predict`. `measure` checks identical output after explicitly removing answer fields. This is a **conditional prediction rate**. It does not measure source-only prediction, independent generation of entire functions, or the probability of solving a near miss.

[controls.json](controls.json) records [correct, total] counts, per-TU source hashes and exclusions, per-function extents and stats, a runnable input, probes, application diffs, receipts, and follow-ups. Only freshly STRICT functions listed in recovery.json under base enter the MDK counts. Each full source hash had to equal the ledger hash. The four application TUs are separate. A repeated request for the same temp is a separate decision. Empty passes contribute no decision successes.

| Test | Initial sample, 10 TUs | Fresh final test, 4 more TUs |
|---|---:|---:|
| STRICT functions | 71 | 26 |
| Register tree leaves, including refusal | 892/892 | 361/361 |
| Positive assignments | 684/684 | 290/290 |
| Two or more eligible choices | 647/647 | 292/292 |
| All leaves right in a function with leaves | 66/66 | 23/23 |
| First eligible alone | 741/892 | 280/361 |
| Stack locations, including reuse | 142/142 | 35/35 |
| All homes right in a function with homes | 28/28 | 12/12 |
| Frame counters | 71/71 | 26/26 |
| Post-adjustment savings, revised calculation | 1064/1064 | 533/533 |
| Complete conflict sort orders | 106/106 | 44/44 |
| Scratch decisions, first run | 278/279 | 160/160 |
| Scheduler selections, first run | 2748/2749 | 1203/1203 |
| Contested scheduler selections, first run | 837/838 | 356/356 |

The first sample tested the colour rule using observed prior assignments and the sort using measured priorities. Replacing the prior mask by a running union and reconstructing priorities reproduced those results. Two misses prompted changes. The word rover in intersect_bsp_node_ ran past a zero terminator, scoring 0 instead of AX. The scheduler in STREAMER_InitStreamers_ preferred IR 110 over IR 120 at cost zero and height two. The latter adjusts EAX, which the former references. After the fixes replay gave 279/279 and 2749/2749. The right column was run after these revisions on strmatch, gifwrite, optmouse and cyl_coll. Neither correction was trained on those four units. No generalization to all of MDK is assumed.

## Reproduction and safe use

Run serially at the repository root with 64-bit Windows Python, the project's Capstone and pinned Watcom. The command creates build/regalloc1. Diagnostic observation files there are overwritten on the next trace.

```powershell
python -B research/regalloc1/model.py --predict research/regalloc1/controls.json
python -B research/regalloc1/model.py --trace src/main/col_lut.c --function COL_Reset_
python -B research/regalloc1/model.py --predict build/regalloc1/input.json
python -B research/regalloc1/model.py --apps
python -B research/regalloc1/model.py --suite
```

The first command runs just the portable g example. For a lane candidate add `--as-name main/col_lut.c` to preserve the canonical relative path. The second writes inputs and separate observations (including ordinary OMF disassembly relative to the public, with unresolved OMF operands). The third runs without the compiler. To test a scratch hypothesis, OR the mask of a newly live register into a request's exclude field, rerun predict and check subsequent rotations. For a sort hypothesis, use rank on the complete list of names and unsigned savings, or adjust the full weight list. An edit to one stage does **not** regenerate the downstream IR. Recompile the named edit to check this assumption. The last command reruns both samples, probes and applications and replaces controls.json. IDs derived from compiler pointers can vary between runs.

The observer extends [stackslots/trace.py](../stackslots/trace.py). Hardware execution stops on the spawned compiler, no disk or code patches. WCC386.EXE and WCCD386.DLL hashes checked before launch. The DLL contains the allocator. Every observed build must equal a same-context unobserved build byte for byte over the whole OMF. Seven passes in collect also have to agree on public disassembly, with matching pass counts. Mapping assumes compiler function order equals increasing code-public order. Treat mapping as provisional if static, folded, inline or reordered bodies intervene. OMF disassembly extends to the next public and may contain fill or tables. Gate extents alone define STRICT. `gate.rebuild` uses current bindings and the stated target VA, without adding test bindings. Masked difference counts only diagnose remaining bytes at equal extents. They confer no match status.

Flags were `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`. Full TU context matters. See [permsurvey](../permsurvey/REPORT.md) on merged copies, [align](../align/REPORT.md) on recycled label records and [questions](../../docs/questions.md) Q6 on packing and Q11 on scratch paths under base-d2. Keep packing, profile and paths fixed. The OMF check controls tracing within this lane. It cannot certify invariance under other paths.

## Mechanism and evidence

All hexadecimal addresses below are RVAs in the pinned 11.0 WCCD386.DLL. These can be checked with Capstone on `pefile.PE(path).get_memory_mapped_image()` starting at the named RVA in x86 32-bit mode. The experiment used the Rayman 10.6 model (D:/Prog/rayman_recon/docs/COMPILER.md lines 358-513 and tools/cgtrace.py) to choose hypotheses. The descendant [regalloc.c](https://raw.githubusercontent.com/open-watcom/open-watcom-v2/master/bld/cg/c/regalloc.c) and [conflict.c](https://raw.githubusercontent.com/open-watcom/open-watcom-v2/master/bld/cg/c/conflict.c), plus local D:/Prog/cyberstorm_recon/build/ref/ow/bld/cg/{c/regsave.c,h/savcode.h,c/inssched.c}, suggested where to separate accounting, placement, and scheduling. All counts here come from 11.0.

### 1. Savings and ties

**Verified.** There are several different numbers called savings. The provisional rough score on a temp, the block sum at 68994, and the actual priority before 70d6e can all differ. The earlier rough sort controls which records reach later stages. Using the first number as the final one gives wrong predictions even on tiny loops.

* At 68994 the quick rejection paths include flag 4, missing availability without 240h exceptions, and a degenerate range. At 68ec5 and 68eda each block contributes separate unsigned benefit and cost totals. Weight both by `20 ** min(depth,5)` (68974, table 9ffc4). Reduce each sum modulo 2^32. At 68f09 keep the positive excess capped at fffffffeh. The weight trace reads the two **unweighted** inputs at 68ec5, before multiplication. The per-opcode accounting, dataflow loads and stores that produced them are still inputs.
* 52808 builds links between constant temporaries on eligible moves. At 5288b follow links for newly scored constants, adding downstream scores until the end or an already accumulated record. Compute the maximum valid constant score P (528eb..52932). Add P to newly scored, nonzero ordinary records (52932..52973), preserving previously scored entries. The first implementation without this adjustment failed on loop_b, loop, nested and many real loops. For example loop's t4 raw 42 was sorted as 83 because P was 41. The revised model consumes pre-accumulation links, freshness, validity and block triples. It never uses the observed end-of-sort savings to compute priorities.
* 70d54 uses unsigned `seta`, comparing savings only. 70d6e calls 824b4. Use the existing [Shell exchange implementation](../stackslots/predict.py) with decreasing gaps, starting from the count. Halve with integer truncation, adding alternately 0,1,0,1 and forcing at least one. At each gap repeat a left-to-right pass until unchanged, then finish after gap one. A strictly larger value swaps forward. Distant exchanges can reverse equal values. A stable descending sort predicted only 63/106 and 27/44 whole lists. Zero and low scores matter even when never assigned.

**Controlled evidence.** In [probes.c](../stackslots/probes.c), call sample once, conditionally pass b to use and return b. Numbers are taken from the value reaching use (anonymous t4 at depth zero, t3 in the depth series).

| Variant | Rough | Weighted raw | Sort priority |
|---|---:|---:|---:|
| cost0 | 3 | 5 | 5 |
| cost_twice | 4 | 7 | 7 |
| cost_thrice | 5 | 9 | 9 |
| cost1 | 22 | 43 | 43 |
| cost_loop_twice | 42 | 83 | 83 |
| cost2 | 402 | 803 | 844 |
| cost3 | 8002 | 16003 | 16884 |
| cost4 | 160002 | 320003 | 337684 |
| cost5 | 3200002 | 6400003 | 6753684 |
| cost6 | 3200002 | 6400003 | 13473684 |

Here rough is 2 + weighted uses, raw is 3 + twice weighted uses. The depth cap holds even when final priority rises again at depth six. **Supported interpretation.** Lowering use(b) to a register move gives both the ordinary use credit and an extra first-operand credit, consistent with savcode.h. These two formulas apply to this family only.

### 2. Interference, affinity and allocation

**Verified on the samples.** A leaf is a visit to 70915 through 70a42. Labels tN@offset/size are function-local. Non-temp names such as class1 are coarse labels. Sort validation uses record identities to distinguish them. A register is a bit set with subregister overlap. The full dword list was EAX, EDX, ECX, EBX, ESI, EDI, EBP, ESP (hex masks 1000003, 80000c0, 4000030, 200000c, 10000100, 20000200, 400, 800). EBP and ESP are normally excluded. **ECX precedes EBX in 11.0**, reversing the relevant 10.6 preference. Byte order AL AH DL DH BL BH CL CH, word rover AX DX BX CX SI DI. There are also restricted lists and floating-point choices. Preserve the observed list.

1. Model the effective edges to physical registers at allocation time. 70db0 scans the conflict range after its first instruction through its last. The observer tests the conflict's four global live words and local word against each IR live set, treating a missing ID as active. `interference` adds live physical sets while active, excluding known copies. Track moves both ways and invalidate overwritten copies, clearing copy tracking at calls and block boundaries. Include result and zap sets when live into the next instruction or exposed by usage, with an indexed-result exception. Include fixed reservations, and exempt the tracked source for a constant copy. See the exact predicates in code. The resulting masks equalled the held-out masks at every tested leaf. This computes physical conflicts incrementally. Front-end live-range construction, alias trees and transformations after each choice remain observed.
2. Reject physical overlap and nonzero greed. 7076c scans instruction constraints, including whether another available register can satisfy an instruction when this candidate would be taken. 7095a captures that veto. Omitting it left 888/892 and 352/361 correct. It is an explicit input to the model. The predictor does not yet build those instruction constraints.
3. 70320 scores the eligible entries. In the compact IR, -1 denotes the owner or its alternate as tested by pointer equality, -2 an index-compatible temp, zero other. This includes the 11.0 null-alternate equality case. For MOV (41 decimal), a move between owner and candidate or compatible temp earns the tree width. Otherwise overlapping physical destination earns half. For other operations the paired result and eligible operand earn half. Half rounds down. 70973 gave 2902/2902 and 1322/1322 matching candidate scores. Sorting by affinity alone misses reuse.
4. 70979..70995 breaks a tie in favor of a register **fully contained** in the running union of prior assignments. Keep the first list entry on the remaining tie. Running union from zero matched the observed prior mask for all 1253 requests. Disabling affinity gave 800/892 and 302/361, disabling containment 860/892 and 360/361. These ablations hold other decisions' inputs fixed.
5. The ordinary worth test at 5276c..527fc subtracts P modulo 2^32. A constant uses unsigned priority divided by 20 and pays an extra two times the depth weight. In the tested profile charge two for a newly used save-mask register with no prior overlap. The binary reads type-dependent cost arrays. Two is the tested approximation. Mandatory requests bypass this test. Accept equality. The mask comes from the function save convention at 52783. Skipping worth gave 870/892 and 340/361. Zero output means this attempt declined, with possible later splitting, retry, rematerialization or memory. It does not imply a stack home.

**Tiny control.** For `int g(int a,int b){int x=a+b;return f(x)+a+b;}` with external f, t1 and t2 score four. a moves from EAX to ECX across the call, b remains EDX and x uses EAX. The OMF saves ECX, adds EDX to EAX, calls, adds ECX then EDX, and restores ECX. In the 97 STRICT publics the observed leading push lists were all subsequences of EBP EBX ECX EDX ESI EDI. All 126 decoded plain ret sites had the matching reversed pops. This tests order conditional on membership. Thirteen functions had no decoded plain ret. The model does not infer a complete prologue from leaf assignments.

**Pressure control.** With seven overlapping sample results in pressure, five receive EDX ECX EBX ESI EDI and t14/t15 have homes. Two extra use(g) calls raise t15 from five to nine, give it EDX and move the spills to t14/t12. optimized has no home for a, escaped has local -4. These examples separate value lifetime, profit and address exposure. They do not prove a universal split rule.

### 3. Stack homes

**Verified reuse of prior work.** [stackslots](../stackslots/REPORT.md) supplies the traced name schema and predictor. Rough sorts first separate flag 100h, then use conflict presence and unsigned savings or descending ID for two names without conflicts. Final sorting uses the full list, with the flag 200h partition and direction, ascending signed raw size and descending offset for fields of the same ID. It uses the same unstable gaps. Filter true aliases, nonrequests and prior assignments only after sorting. The trace supplies saturated reference counts in sorted order, the single-reference retain predicate, initial frame, bias and block-local intervals. If changing hypothetical name order, permute the corresponding reference inputs too.

The allocator gives exposed addresses dedicated storage. Cross-block homes can be dropped if unused. Local intervals use the newest sufficiently large slot disjoint from all existing closed intervals. Otherwise round new space up to four bytes and return minus cumulative size minus bias. To get the final EBP displacement subtract the bytes pushed after setting EBP. Pre-cleanup requests can disappear from final assembly. Same-ID split fields can get separate homes. 149/149 and 53/53 rough lists, all final orders and all local offsets agreed.

In abc the three address arguments use -12,-8,-4. Reversing declarations alone (cba) gives -4,-8,-12. Reversing uses alone (use_cba) also gives -4,-8,-12 in **call order**. The mapping by ID stays t4,t3,t2 at -4,-8,-12. Neither declaration nor first use is a universal final sort key. In split_pair see the separate field keys in controls. Across all 48 prior probes there were 227/227 leaf decisions, 82/82 homes and 774/774 scheduler selections.

### 4. Scratch and instruction order

**Verified.** The load/store pass resets its cursors around 7e320. At 7dfb1..7dffb the unavailable set combines live, zap and physical result. Advance a cursor **before** testing, wrap at the zero terminator, skip overlap, remember the winner. Model one cursor per distinct list per function. A new unconstrained byte request thus starts at AH. Distinguish this from allocation by savings. The current reader captures the first eight entries, sufficient here.

The post-allocation path calls the scheduler at 55629 before compression at 5563a. 7f894 skips very short blocks. 7f5b8 builds a suffix from the bottom of a block. The model predicts which ready instruction goes next, using the ordered candidate list observed at 7f66d and testing the selection at 7f710. Minimize signed cost, maximize height, then give an adjusting instruction a chance to override the incumbent if it affects the incumbent's references. Prefer higher stall field. On equality a candidate matching the prior line can displace a different-line choice, otherwise larger instruction ID can still win. This is a sequential comparison with an asymmetric line test. The adjust branch calls 7ee10. The register-overlap approximation handles the observed miss but lacks full memory dependency and alias checks. No unmodeled empty-ready fallback arose in the two samples. Block scheduling is separate from IR creation, later peepholes, layout and alignment.

### Input contract

Use the self-contained tiny.input in controls.json as a worked example. JSON numbers are decimal masks. Function-level fields are optional when testing an individual stage.

* weight contains pre-adjustment rounds with conflict ID, name, [depth,benefit,cost] triples, link and flag predicates. Alternatively pass sorts with name and unsigned savings. Results are ordered name lists.
* leaves are in visit order. range rows are [opcode,result,source,live,active,zap,indexed]. Positive operands are physical masks, -1 identifies the conflict. ir has [opcode,result,arg0,arg1] for scoring. choices, width, reserved, usage, greed, needs, constant, depth, saved, penalty and current savings describe the particular visit. A compact manual leaf can substitute exclude for range and reserved. Omit saved only when investigating ranking without the worth test. Registers are returned as [name,mask] pairs.
* rover requests contain choices and exclude. sched is blocks of steps with ready rows [node,cost,height,stall,instruction ID,line,previous line,adjust mask,reference mask]. Schedule returns selected node handles in selection order, not assembly offsets. home contains the before list and the metadata described above. Output keys are ID@offset/size. Addresses and IDs have meaning only within the corresponding trace.

## Application experiments that stayed DIFF

The first predictions and their exact source edits are in applications, with independent results for followups. No previously STRICT peer was lost in the first trials. These are negative results for the proposed source edits, even where an intermediate prediction worked.

* **00407f38, COL_Reset_** (reset_colour_nodes_). The 80-byte baseline has EBX/ESI reversed at +18,+1b,+24. Priorities in input order are 81,81,59,0,21,41,102,103,122. The exchange sort puts t8 destination ahead of t9 successor, so destination gets EBX. Naming the successor first was predicted to give it EBX. It replaced the owner without changing the order by role. Still three bytes off. A follow-up used i for the terminal subscript to introduce another conflict. A 43 entered at the front. The model now puts the successor first, and the OMF has exactly the desired loop pair, but the terminal store changed and the function shrank to 76. Naming the destination left one 81 and 14 differences. A loop base and computing next from the current pointer gave 64 and 68 bytes.
* **0043d7bc, destroy_alien_quiet_.** The 200-byte baseline has four differing bytes after masking. The two saves across memset tie at 43. Declaring arena before next was predicted to give arena ESI. IDs reversed, yet the input order by role stayed next then arena. Still four. Reversing loads left eight. Reversing stores changed the conflict order, put arena in ESI as wanted, and changed the actual store order, leaving six. Naming model produced 196 bytes. The baseline also lacks a binding for _commander_death_delay. **Supported interpretation.** In this family the later use sequence controls the tie input more strongly than the IDs do.
* **0040d6c0, draw_effect_.** Three displacement bytes at +d8,+dd,+352 are e4h instead of f0h. Two saves take eight bytes. The t26 negated depth has local -20, hence EBP-1Ch. t15 fraction has local -8 and no final EBP-10h reference. Prediction was to reuse fraction after its last use in the near clip, moving the negative value into this apparent free slot. It changed the request set, moved t15 to local -36, reduced the frame from 88 to 84 and gave 1067 vs 1060 bytes. A separate neg_z in the outer or inner scope preserved 1060 but put t16 at the original -20. Both left three differences. The baseline also lacks project_clipped_point_ and emit_effect_line_ bindings. Final disassembly understated the live storage requests.

## What to do next

First classify a mismatching instruction as a global decision, scratch request, stack reference or later scheduling effect. Use the complete list around a tie and identify owners by def-use, then check whether the proposed edit changed the correct stage. Preserve the full TU and every STRICT peer. For draw_effect seek a change that exchanges the early lifetime of the negative depth and the disappearing fraction home while retaining the other frame requests. For COL_Reset seek the extra low-priority conflict without retaining i at exit. For destroy_alien_quiet vary the lifetime of the saved values while preserving both load and store order. These are **untested hypotheses**.

The biggest remaining limitation is predicting which IR a particular C edit creates. One of four initial source-level interventions succeeded. The most useful next instrumentation would map symbol creation to conflict ranges before and after splitting, reconstruct the instruction-specific veto at 7076c, and regenerate ready sets and latency costs from dependencies. Revalidate on new units before treating any such extensions as predictive. No claim is made for independent C-only allocation, binary identity outside the tested functions, or authorship of the source.

