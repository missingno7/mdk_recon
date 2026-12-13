# D33 Mac PPC expression evidence

## Outcome

No new STRICT function or byte. Nine lower scores, six with fewer differing bytes at that score. All nine remain DIFF (UNRESOLVED). No equivalence claims. No canonical edit or commit.

The matrix supplied 119 unmatched A/B rows including STREAMER_Update_, excluded by name. I screened 118 bodies (103 A, 15 B). Current builds identified SAVE_RecordGame_ under its updated name and two other existing STRICT results, optdispl_drawbar_ and alien_target_fire_. None entered search. Six RELOC_NORMALIZED controls already have zero bytes off and 1 to 12 missing bindings each. Mac expressions cannot establish PC link targets. Of 109 DIFF functions, gf_rect_, read_config_ and read_cycles_ have divergent graphics, settings and timer implementations respectively. I found no transferable choice for those three.

106 targets searched in their full TUs, 34 with a second round. The 140 v3 runs ended with stop_reason choices, 616 nonbaseline trials, 50 rejected for changing or losing a STRICT extent. Nine targets had only rejected trials. Another 88 had no gain. Duplicate objects are included in trial counts. See results.csv for per-target negatives and runs.json for the protected counts, rejected peer names, exact command arguments and scores. The sidecars use the row ID, with b for round two. Each .diff is the best scoring trial for one improved function, in isolation. Do not combine without rebuilding. Direct assignments leave unused declarations and blank lines to isolate the expression change and preserve line numbers.

## Observations and hypotheses

|ID|Function|Score|Bytes off|Interpretation|
|---|---|---|---|---|
|56|gfx_makefade_|1965 to 478|153 to 118|65ab0 to 65ac0 adds the inverse term first, shifts then stores directly. Destination advances first at 65afc.|
|58|gfx_setfade_|1465 to 452|165 to 168|Same pattern at 659d0 to 659e0. Worse byte distance.|
|61|gfx_makecrossfade_|1733 to 473|181 to 177|65b74 to 65b84 and 65bc0 support direct expression and destination step order.|
|48|muse5_plane_|457 to 455|177 to 175|16618 and 1661c share a store value. Chaining assignments is plausible.|
|67|SAVE_ReadTravData_|959 to 173|311 to 29|Changing j < 4 to j <= 3 dominates. Mac has four separate single stores at 77c54 through 77c80. The compare at 77eb4 belongs to a different loop.|
|89|optkey_action_|4462 to 4442|548 to 544|Two row tests changed to > -1. The immediate at 6ceac follows a separate sign extension.|
|85|draw_hud_|2629 to 2252|645 to 652|60bbc and 60bc4 divide singles directly. Reciprocal removal helped score only. PPC also subtracts in single precision at 60bcc and 60bd0.|
|97|tinertia_alien_|2968 to 2967|868 to 867|41ae8 through 41af4 square x then accumulate z and y in single precision.|
|113|draw_arena_|12188 to 12172|1636 to 1728|Hotlist bound rewritten as >= 1. Immediate association unproven and byte distance worse.|

The fade data flow supports operand order. PPC register allocation cannot prove the absence of a local temporary. Two stores of the converted weight at 65a90/65a94, 659b0/659b4 and 65b54/65b58 motivated the repeated-conversion experiment. All three winning variants kept a single conversion. The compare-before-decrement PPC form did not require a change to the PC loop. No literal suffix, redundant test or order choice produced STRICT. Treat 67, 89 and 113 as numerical leads only. No causal credit to the PPC immediate search.

## Audit and limits

From the repository root, python -IB build/mac2/scan.py reads the update PEF through research/mac/pef.py and checks traceback names and end offsets. Capstone PPC32 big endian only, no execution. prep.py resolves current identifiers and reads TOC-relative floats. refresh.py recovers baseline metrics after name changes. facts.py checks the opcode for fcmpo where Capstone skipped a word. Run each with python -IB in that order. Scratch contains numbered .ppc and .c listings. The scripts use installed Capstone and repository tools. No Mac code was imported.

brief.json indexes per-body observations and proposed probes. facts.json records precision instructions including frsp, immediates, tests and branches including apparently redundant ones, call sites in address order, stores, candidate back edges and canonical C tokens. loads.json gives address, s or d and decoded value. Pool loads may include conversion biases and globals. Signed and unsigned compare opcodes and load widths are evidence for machine operations. They cannot uniquely recover C literal spelling. Call entries give instruction, traceback name if resolved, and last linear writes to possible argument registers since the preceding call. These may include temporaries and miss live-through values. Back edges can include shared exit paths. Store lists include compiler spills.

I prioritized by fresh bytes off within batches, not globally across batches. first.py, auto.py go, more.py and second.py generated scoped, line-count-preserving alternatives and invoked run.py. The automated pass grouped matching magnitudes or integer bounds within a body and tested up to three independent sites per product. Sidecar comments describe hypotheses. An address match alone does not establish correspondence. This is partial coverage of source disagreements, especially for large bodies, indirect calls, control-flow joins, and stores hidden by macros. I did not reconstruct all argument lists or prove all dead branches. No platform-specific API was transplanted.

To replay a sidecar, use python -B tools/permute.py followed by its runs.json argv with a fresh --out under build/mac2. Set MDK_SCRATCH to the absolute build/mac2 directory. python -IB build/mac2/finish.py checked all 140 summaries against baseline costs and distances and checked rejection reasons. python -B tools/permute.py --clean build/mac2 returned 0.

Next, inspect the remaining 29 bytes in 67 against the PC disassembly and align the four separate stores. In 85 test single subtraction together with direct division in a future lane. For the fade functions compare the three loops together for register and stack allocation differences before adopting any changes.
