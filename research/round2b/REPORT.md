# Near-miss round 2, lane b

18 targets in 12 TUs. Two STRICT functions total 1,276 bytes. One RELOC_NORMALIZED function and 15 UNRESOLVED functions contribute zero. No EQUIVALENT claims. All edits are proposals. No source, inventory, symbol database, verification rule or ledger was published or changed by this lane.

## Verified candidates

| Public | VA | Bytes | Fresh diff | Closure | Prior STRICT preserved |
|---|---|---:|---:|---|---:|
| CHUNK_ProcessBubble_ | 00406590 | 552 | 8 | pending-binding | 24/24 |
| animate_alien_ | 0043a89c | 724 | 6 | closed | 37/37 |

Use the two independent patches under `strict/`. Each has a complete source file and a minimal placement file. Treat CHUNK_CheckMoveAndChangeArenas_ as a reviewed peer only. The other seven diffs under `leads/` are separate experiments against the control. Do not combine them with the STRICT proposals. Full-TU receipts under `receipts/` cover all controls and all patches. The target metrics in `builds.json` use the lane placements within each TU. `integration.json` records in-memory replay with only the requested claim and any required peer.

### Combined gate verification

The final promote.verify_proposal dry run on the updated live ledger passed all 112 TUs, from 1,088 to 1,090 STRICT claims in memory. See \`batch_current.json\`. D39 discharged the bubble function's _BSS dependency. The peer hypothesis remains. Only animate_alien_ is closed.

An earlier combined run stopped on a source hash change in src/d3d/palette.c while the workspace was changing. Both that TU and src/main/picture_frame.c differed from their ledger hashes. Read-only inputs from HEAD reproduced the two earlier accepted hashes in scratch. That replay also passed, from 1,086 to 1,088 in \`batch.json\`. The final run needed no such substitutions. The two counts refer to separate ledger snapshots.

### CHUNK_ProcessBubble_

At +32 the oracle loads [esi+20h] before the x87 tick load. WCC reversed these. Trace w22 validates 132/132 scheduler choices. Block 6 ends in backward order 520, 510, 530, 500, 490. It chooses 530 over 500 at zero stall and height two. The association of this tie with the x load is a hypothesis. Moving the x conversion from the tick operand to the product changed that order. The first attempt still interchanged start and inter stack locations. Declaring end, start, inter restored them. The 2 by 2 asmshapes recheck in `shape_recheck.json` reaches the oracle only with both changes. The comment line above the function was left blank to preserve line numbering.

Mac B supports the signature. PS1 C supplies real point names and lists end, inter, start. Neither proves this declaration order or asymmetric widening. The latter is a WCC source hypothesis, potentially sensitive to floating-point evaluation on other compilers. The byte proof is specific to the pinned profile.

The peer has a Mac A traceback at +0004e6f0..0004e80c, the expected chunk and three point parameters, and a 203-byte PC extent. Independent disassembly from the oracle function starts gives calls at 0040626b (CHUNK_Process_) and 00406609 (CHUNK_ProcessBubble_) to 00407e2c. The raw rel32 encodings are in `integration.json`. The peer itself differs at +c. The staged catalog records a same-object hypothesis. Resolve that peer to close the remaining binding.

Ordinary replay using the old chunks data records flags a deliberate change in reader sites. The new claim adds four CONST and six _BSS sites. The in-memory promotion replay validated the replacement records with object_data.superseded, retained all old proven sites and reproduced the new records without provisional placements.

### animate_alien_

Trace w25 reports t42 at IR 651..740 and t45 at 820..850, both saving three with no available FP register. The model identified their home swap. The successful source assigns a float sound_frame on the first guarded comparison and reuses it on the next. An integer last_frame feeds both comparison and clamp. Both values have actual uses. Earlier conversion changed the early register order. Shard p25_2 found (2, 4, 0, 0). The cleaned names and declarations passed another build, the two-way asmshapes check and the minimal replay. Mac A and PS1 A support the function. PS1 has nfrms, enemy and alanim plus fixed-point temporaries. There is no independent proof of these exact PC locals.

## Other findings and next steps

* sample_joystick_ reached RELOC_NORMALIZED for 548 bytes. WCC spilled six independent macro values with savings six each. Reusing one function-scope float removes all 15 code differences. Independent storage and object-data proof is still needed for two joy_failures sites targeting 00492290 and six dead-zone constant sites targeting 00497dd0. No inferred bindings were installed.
* The STREAM trio reached two bytes off each. Saving origin across transformPoint moves it away from EDX and releases EDX for the index. The LightBlob follow-up trace in po.json shows that change. The reset still uses [esi+4] instead of [ecx+20h] at +9c. Investigate how the base pointer survives the call. arena_aliens_ reached five bytes off with an explicit length preincrement. The comparison and SW_DUMMY loop remain open.
* Confirmed symbols and original fields support exit_alarm_ticks at 00573af0, damp_snipergo at 00573a64 and bullet_view_mode at 00573b08. In the review diffs these reduce missing references to zero for destroy_alien_quiet_ and three for setup_alien_draw_. damp_lockalien at 00573a9c still has original-candidate status. stream_15 and tr_alien_38 change excluded CONST coordinates when their extents recover. Those proposals are unsuitable for acceptance.
* The only non-stack semdiff flags were in setup_alien_draw_. The 5c vs 60 hex frame allocation is real. Both instruction streams contain test cl,2 and test cl,4 with respective fields 1a8 and 1ac. Their starts are +1e5/+1f7 and +1eb/+203. Both also contain the 64/6c and 68/70 conversion pairs in order. The alignment paired different iterations. Explicit corner branches, split tilt, scoped slope locals and a shared return reduce 835 differences to 14. No field or mask substitution was warranted.
* Two FALL3D_GenerateLUTs_ trace attempts failed the compiler control comparison. Discarded those events. A fresh wcctrace.collect run in a dedicated directory passed all four controls, 56/56 register decisions and 31/31 scratch choices. The first spill at +7d uses -20h where the oracle uses -28h. Both t83 and t86 have no free register over the first loop. A further 48 pointer and table offset variants in u19 did not improve 12 bytes off. The cause of the earlier control failures is unknown. read_cycles_ needs RDTSC with EDX saved. The tested timestamp spellings produced calls. Investigate the original intrinsic or module provenance before further changes.

## Reproduction and limits

Read `results.csv` in size order for each prediction, experiment, residue, result, missing-site count, protected count and receipt. Indices follow research/small1/results.csv. The list label reset_colour_nodes_ corresponds to COL_Reset_. Fresh control source hashes agreed with round 1 except fall_3d. D33 evidence in `evidence.json` is extracted from research/evidence1/matrix.csv. Grades and locals constrain the hypotheses only. Missing Mac or PS1 records were left missing.

Run from the root with bytecode writes disabled. The small drivers in `experiments.zip` use build/r2b as their path. The archive also includes control and final try.json outputs, diagnostic disassembly, trace data, initial shape specs and results, and per-shard trial logs. The lane's final two direct checks were

```
python -B tools/try.py candidates/round2b/strict/chunks.c --tu src/main/chunks.c --at CHUNK_ProcessBubble_=00406590 --at CHUNK_CheckMoveAndChangeArenas_=00407e2c --scratch build/r2b/f22
python -B tools/try.py candidates/round2b/strict/tr_alien.c --tu src/main/tr_alien.c --at animate_alien_=0043a89c --scratch build/r2b/f25
```

Both target rows were STRICT. try.py returns 1 for the remaining unresolved publics in each TU. testint.py also calls promote.prepare with infer=False, verifies exact got/want and checks missing and problem lists. audit.py checks gate.protect against the ledger and the fresh controls, checks existing peer locations, and runs git apply --check on each patch.

The search sequence used these drivers with target IDs in ascending size batches.

```
python -B build/r2b/base.py
python -B build/r2b/run.py shapes 0 10 15 22 31 35 38
python -B build/r2b/run.py p 0 2 8 9 10 12 15 17 19 21 22 25 29 31 33 35 37 38
python -B build/r2b/q.py 8 9 12 15 31
python -B build/r2b/r.py 2 9 22 29
python -B build/r2b/bubble.py
python -B build/r2b/audit.py
python -B build/r2b/testint.py
python -B build/r2b/shape2.py
python -B build/r2b/batch.py
python -B build/r2b/current.py
python -B build/r2b/control19.py
python -B build/r2b/anchor19.py
python -B build/r2b/u.py
```

base.py runs try.py once per full TU with assigned placements, then semdiff.rebuild and differences, looks up the evidence and runs wcctrace except on the timestamp function. Diagnostic placements are for alignment only. The initial asmshapes samples covered the control and up to six variants per family. No initial sample reached the complete shape. That result applies only to the sample. See `traces.json` and the successful follow-up in `shape_recheck.json`.

The scratch driver uses permuter v4 --model with one job per shard and up to 24 parallel workers on 32 logical CPUs. It restricts the target selection to the assigned public, takes baseline model observations, supplies hand-written C proposal families and suppresses recursive proposals to avoid the previous generic search. Scoring and verification were unchanged. Across 90 shards the counters report 3,532 compiles including controls and repeated objects, 57 compile errors and 69 rejections. Errors include declaration scope failures. Neither errors nor rejected variants count as progress. The largest sum of shard elapsed times per target was 365.61 seconds. This approximates serial worker cost. CPU time was not measured directly. `search.json` retains predictions, stop reasons and ranked trials.

