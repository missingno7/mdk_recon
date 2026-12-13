# Choice round 2

## Verified results

Two new function-level STRICT results cover 624 retail bytes. Both receipts have matching got/want hashes, valid relocation fields, no missing entries or target problems, and pending-binding closure. This is the current ledger result. Neither placement closure nor integration is claimed.

|Retail function|VA|Bytes|Control → best cost|Replay|STRICT rows before → after|
|---|---|---:|---|---|---|
|STREAMER_Update_|004392a4|432|398 → 0|15/hit3|8 → 9|
|SAVE_RecordGame_|00430870|192|429 → 0|19/hit1|30 → 31|

The Mac Update body divides in double precision at f264, rounds at f278 and multiplies in single precision at f27c. Changing only 1.0f to 1.0 restores this sequence. The transformPoint_ dependency still has a hypothetical placement. Three successful products represent one function. The saved diff uses the single literal edit.

The Mac recording routine compares against 3 at 78790. Both paths pass THMB and the same pointer to the same callee at 787a4 and 787b8. Retail +44 compares the byte at 00574262 against 3 immediately before one THMB packet. Restoring both calls in separate arms reproduces the redundant comparison. The line-preserving spelling is intentional. SAVE_ReadTravData_ remains independently DIFF in the TU. The source explanation for the duplicated arms remains unknown.

## Scope and evidence

The selection joined evidence1/matrix.csv to plan.csv by VA, sorting insert/delete and reorder rows through 1536 bytes by descending matrix score, preserving input order for ties. DAMP_ApplyGravity_ was excluded as prior ps1loc1 work. Of 48 remaining rows, alien_target_fire_ and optdispl_drawbar_ already replayed STRICT. The 46 unresolved rows received 55 unique v3 enumerations, including nine second rounds. No canonical files were edited.

Use results.csv for each fresh retail control and the lowest admissible cost including control. A lower nonzero cost remains UNRESOLVED. Fifteen non-exact targets improved and 29 retained the control score. The earlier permtool3 and choice1 costs are context, not the current source baseline. Numeric sidecars follow the CSV id. A b suffix indicates round two. Each comment records port coverage and each span records the applicable observation. facts.json includes PS1 line sequences within the mapped unit and span. Line records can repeat and do not establish C statement counts by themselves. PPC addresses refer to the Update code section. For targets with no mapped port, the alternatives are hypotheses based on retail instruction order and storage. Register scheduling does not uniquely establish source order.

## Commands and checks

Run from the root with Python -B. The scratch helpers are in build/choice2. h.py gathered evidence, current.py resolved renamed symbols, and pp.py decoded the Mac bodies. The numbered .asm, .ppc and .txt files there retain retail instructions, PPC instructions and aligned differences. Relocation operands in a shifted DIFF are unreliable. The verifier and the receipts decide exactness.

The command python -B build/choice2/plan.py 15 19 illustrates the driver used on fresh run ids. The driver deliberately rejects existing run folders. Each build/choice2/<id>/summary.json records the actual tools/permute.py arguments and compiler profile. For an independent replay use its argv with a fresh --out under the same root. The runs used --find --choices-only --choice-cap 1024 --iterations 1024 --patience 1024 --jobs 2. They compiled full TUs and protected previously STRICT peers. The two minimal .diff files here accompany unmodified confirmation receipts. No accepted state was changed.

python -B build/choice2/finish.py checked target hashes, trial source hashes against direct demo inputs, and the two prior controls. There were 198 compiler trials including controls and 143 noncontrol records in trials.jsonl. Eight compile errors came from an accidentally duplicated dx/dy declaration in 0. The independent 0b scoped and corrected declaration tests did not improve the control. Comments for 0, 8 and 25 were clarified after review without changing the alternatives. In 8 the t3/t2 order was in the final call, not the earlier face loop. Testing the call directly in 8b also lost. Five trials failed peer protection in 21, 25, 40, 45 and 45b. See trials.jsonl for diagnostics. No rejected score was used. The required python -B tools/permute.py --clean build/choice2 reported zero remaining recognized scratch entries to prune.

## Demo cross-check and next steps

python -B build/choice2/dos.py 2 2b 3 8 8b 25 26 27 33 37 used the demo2 normalized byte LCS Dice measure and Watcom 10.6 -bt=dos -mf -s -5r -d2 -of -fpi87. An initial helper reread the control from disk. Those scores were discarded and all variants rechecked using actual edited bytes. The eight pairs came from correspondence.csv by VA. demo*.json records individual scores or errors. Higher is better. The demo_best column is independent of retail selection.

The direct 25 and 26 TUs failed under 10.6, including controls. python -B build/choice2/compat.py completed diagnostic comparisons with the same profile for both. It supplied the packed ColourTree layout from main/col_lut.c in traverse.c and removed unsupported __inline in gifwrite.c in scratch only. These supplemental scores are marked compat. No demo result is a STRICT claim.

DAMP_HandleLooking_ improved demo similarity from 0.738532 to 0.782037 with separate arm writes and repeated step math but did not improve retail. The two code generators can reward different forms. The separate 768-byte palette counter in open_load_ reduced retail cost from 1070 to 383. Inspect its remaining address calculations and the saved count reload in password_shift_ before considering further search. Check binding evidence for the two exact hits first.
