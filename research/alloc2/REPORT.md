# alloc2 | Watcom stack allocation

Both targets remain **UNRESOLVED**. The two full TUs under `candidates/alloc2/near/` are byte-identical copies of the requested starting sources.
All differing bytes after relocation are EBP displacement bytes. No result was promoted or placed in ready.

| Function | File | Score | Unequal bytes | Visible homes displaced | Gate | References resolved | STRICT peers kept |
|---|---|---:|---:|---:|---|---:|---:|
| DAMP_ControlSnowBoard_ | 0046ac4c.c | 158 | 90 / 4684 | 16 / 47 | DIFF +1d | 288 | 33 / 33 |
| calc_camera_ | 004174d0.c | 39 | 23 / 2584 | 4 / 28 | DIFF +154 | 211 | 57 / 57 |

[Results](results.json) include source hashes, full-TU B.confirm checks, resolved differences and stable.py results. Both had one object variant across 120 runs each.
Camera also reports an independent DIFF in a data-site peer. All 27 excluded CONST sites are inside calc_camera_ with equal actual and expected targets.
The camera body retains 119 newlines. Both files agree with the current source outside the requested function.

## Counter binding checked first

- [Binding](binding.json) records every PE relocation into the four counter bytes in each image. The primary accesses at +7cb, +7e8, +111b, +1130 and +1136 compare to 15, clear, load as signed int, store the incremented value and compare to 7.
- The catalog has no label at 004920d4. The present gate infers the object's four-byte zero-initialized `_DATA` at 004920d4 and resolves all five fields as segment references. No fixture, new storage or catalog change was needed.
- MDK95 0049bac8 and MDK3DFX 00492a18 also have exactly five references, all in this routine. PS1 MAIN.SYM TR_DAMP.CPP line 5416 identifies static int timeofffloor in block 1743 at 800b85cc.
- Mac update 38264 and CD 38260 have the guard at +c40 and the zero store at +c54. The same TOC-6588 word is read, cleared and accumulated with the two thresholds.

## Reading the evidence

Offsets, EBP magnitudes and usage flags are hexadecimal. Name IDs, sort indices, byte counts and compiler instruction numbers are decimal. Indices start at zero.
- [Accesses](accesses.csv) pairs each primary local operand with the compiled operand at the same instruction. The 274 snowboard and 168 camera direct accesses exclude two and three frame restores respectively. Both alternate PC builds agree on every EBP operand position, width, opcode and displacement.
- R and W mean read and write, A means address formation. x87 stores count as writes. The 63 additional indirect accesses identify string-copy operands and inferred call inputs or outputs. Intersection outputs are used on success. A possible wall output has no later read.
- [Homes](homes.csv) gives inclusive original instruction-offset ranges with a live incoming byte or a definition. These are backward byte-level dataflow over branch successors, cut at returns. Ranges include both paths at joins and can overstate correlated branches. A alone does not read the value.
- Blank original locations denote reservations without surviving accesses. No variable is assigned to an original gap by size. [Allocator](allocator.csv) separates all 109 compiled allocations, including shared users, from the 84 physical slots.
- Each key is ID@field-offset/size. Source names come from compiler symbols. Generated roles follow the load/store sequence, branch, lifetime and controlled source splits. Rough columns give input>output and conflict savings per pass. nc means no conflict, a dash means absent.
- Register ranges are from wcctrace. Zero in reg_choices means no assigned register. Final reusable intervals belong to a later numbering pass. A blank interval on a dedicated slot says nothing about the live extent in the executable.
- [Decisions](decisions.json) identifies each displaced value, its competitor and its actual size-sort exchanges. [Controls](controls.json) includes the competing early allocations in selected diagnostic variants. Each swap records gap, old index, new index and the other key.

## Replay

The pinned wc110 base compiler produced identical observed and ordinary OMFs within each trace directory. [Validation](validation.json) includes the wcctrace --full counts.
Stackslots replay reproduced every rough and final order, both frames and all 66 snowboard and 43 camera locations. Both functions save 20 bytes below EBP before locals.
The final size sort includes suppressed names and aliases. Equal-size names can cross indirectly. Address exposure and cross-block demand get dedicated storage. Reusable slots are tested newest first for disjoint closed intervals.
Replay the captured passes from the repository root with `python -B research/stackslots/predict.py research/alloc2/0046ac4c.json research/alloc2/004174d0.json`.
These files retain the comparator inputs and observed outputs for the target passes. The predictor consumes compiler events. The original executable supplies only the comparison targets.

## Natural source alternatives and evidence

### DAMP_ControlSnowBoard_

- The direct short assignment and explicit short cast both cost 158. In the 483-name pass the late dword conversion t588 enters at 23 and never swaps. Its short alias is at 22. It claims -18 ahead of loop time t, even though its final interval is 9670–9680.
- The gap-241 exchange of t131 with the first pitch clamp moves forward Y from 413 to 172. Y, fine lastd and recovery Y reuse the conversion slot. Recovery X overlaps recovery Y and opens -74. The oracle requires all four visible Y/conversion users at -58.
- Loop time leads the rough order with 130 savings. Fine and coarse d tie at 61, fine first. Hitflags precedes onfloor at nine, and oldy trails oldx and target_vup at seven. Moving only the conversion would still leave these ties wrong.
- The six visible double mismatches involve both pitch clamps, the pitch wrap, steering, neutral decay and uphill speed. The wrap crosses from 164 to 405. The first clamp crosses with forward Y. Those decisions couple the two width groups.
- PS1 places t with path and puts pos, lastd, d, dx, dy inside the search. Mac +ed4 converts f28 and +eec stores a word. like.py found three similar sequences including animate_blit_alien_ at 0043a807 with an int cast. Converting through int alone gives 481 names and score 1574. The shared slot goes to -68.
- Mac +9b8 and +9e0 reload the pitch independently. FALL3D_CityGrindVolume_ uses an explicit double for a comparable qword comparison. Capturing just the first clamp in a double restored the steering instructions lost in reason2/path.c, but the third reusable float slot grew the frame to 324 bytes.

### calc_camera_

- In the 278-name pass t153 from the v projection crosses an eight-byte name at gap 139, from 160 to 21. Its interval 4710–4711 opens -18 even though no direct use survives. The positive pivot split t225 moves from 118 to 48 and reuses it.
- Both precede zang, which moves from 97 to 62 and takes -1c. Address-taken sinta has no conflict savings and moves 275 → 205 → 187 → 169 → 151, taking -5c. In this trace even removing the first scratch claimant alone leaves another before zang.
- The negative pivot zero split t226 enters the second rough pass at 2. It and upper both have three savings and finish at 15 and 21. The final sort leaves them at 103 and 109. The oracle reverses their -30 and -40 homes while preserving lower, the n projection and halfWidth between them.
- PS1 TRAVERSE.CPP line 297 has zdiff, lookval, zang and hgt, d2 in blocks 590 and 819, cd in 819, magnitudes in 2220 and startpos in 2705. Mac +1fc shares the pitch sum, +264 and +2e4 build zang, and +380 and +3f4 distinguish the pivot arms.
- Writing two scoped d2 locals and a separate cd yields a 180-byte frame. Reusing hgt for screen height with PS1 scopes restores 176 but scores 1424. Naming the pitch sum or the promoted decay comparison ties 39. like.py at 00417622 found four generic patterns including tfire_score_. BirdsEyeView_ supports the scale expressions.

## Mechanical diagnostics

- [Experiments](experiments.csv) records 55 controls and alternatives. Scores use B.inplace. Instruction-form comparison ignores jump targets and EBP distances through the last return. Offset pairs are reported only when the EBP operation and width sequences align.
- The order.py input for shared slots was separated by lifetime. In build/alloc2/sdiraligned.c the first clamp snapshot, inline pitch step, int conversion and diagnostic declaration order put t377 at 278 → 157 across pitch. Forward Y moves 413 → 173. The entire -58 and -74 groups and both search loops agree.
- That lead scores 304. Unused dy at -7c precedes costa and wall. Both wall LEAs widen from -80 to -84, adding six bytes before two fewer padding bytes. The point and double orders also differ. Moving pos after dx/dy or moving both deltas out loses the joint result.
- Camera coverage witnesses co1 and co2 recover upper and sinta separately. co3 recovers zang with wrong magnitude widths. No generated order or synthetic member grouping was adopted.
- members.py retained 158 and 39. Plain source moved 7616 → 7600 and 11508 → 11086. One short round.py call per function tested 12 bodies each. The two starts per target stayed at 158/304 and 39/121. No exact hit required reduction.

## Semantic exclusions

No semantic change was accepted. In particular a division in place of reciprocal multiplication, extra rounding points or double magnitudes cannot be justified by matching a home.
Snowboard +882 and +989 can bypass the only newvpn write at +a01. The ground read at +ad4 and unconditional use at +b28 remain. Both Mac builds also bypass the f29 definition. PS1 records an automatic local.
The live-in result flags this unresolved path. No initialization was invented. Neither diagnostic source has an EQUIVALENT or STRICT claim.
