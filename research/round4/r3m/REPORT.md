# Movie matching, round 4

**One new STRICT function, 53 bytes.** The claim for `_movie_wait_for_clock` at 00486c60 is closed. The full dry run advances 1,111 / 387,885 to **1,112 / 387,938** with `published=false`. The two round-3 matches, 00485d70 and 004861b0, remain protected. The other eligible target, 004869d0, improved from 505 differing bytes to two in a separate full-TU trial. Ten more starts remain held.

## Integration

Use only `mve_player.patch` and `publish_manifest.json` for publication review. The patch changes player C and the private header. The unchanged context TU also includes the header, so the manifest renews its build stamp with the same three claims. All 36 prior player claims, the 3 context claims and the 10 setup claims survived. The MASM 6.00B decoder already had its 85 claims and no target on this list.

In an integration tree at the current base, run

```text
git apply --check candidates/r3m/round4/mve_player.patch
git apply candidates/r3m/round4/mve_player.patch
python -B tools/promote.py --batch candidates/r3m/round4/publish_manifest.json --scratch build/r3m --json
```

I regenerated the manifest with `tools/pubmk.py` using `src/movie/mve_player.c=_movie_wait_for_clock@00486c60` and `src/movie/mve_context.c=_movie_close_context@00487be0`. I pinned msvc42 for both TUs, preserved the existing reviewed audio peer and used the post-patch hashes for the two changed files. No identity amendment is required. `new_symbols.json` contains the staged matched record.

The dry run applied the patch to an independent copy of src under build/r3m/check. I invoked the checkout's unmodified `promote.main()` with the batch, scratch and JSON arguments above. For isolation I pointed `gate.ROOT`, `gate.SRC` and `promote.SRC` at that tree and `symbols.LOCK` at build/r3m/promote.lock. Shared includes, toolchain, config, inventory and ledger came from the checkout. The complete staged base matched the manifest before verification. A separate fresh prepare and replay of each changed TU reproduced the full entries in `promote.json` and both `*.replay.json` receipts. No write to the accepted tree or publication took place.

## Clock evidence

The original 53-byte body used EDX at +27 and +2f hex for the period load and deadline update. Semdiff found no changed operands. I compared the matched timer tick, isolated the polling loop and tested two natural source choices separately and together. The local `unsigned *deadline` points to the timer state read before polling and advanced afterward. Its two uses recover ECX. Moving the existing three Win32 import prototypes together next to the ABI types, before the COM structures, restores the poll-call register assignment. These choices are D25a reconstructions. The original source spelling is unknown.

| Full player input | Clock differences | Prior peer losses |
| --- | ---: | ---: |
| Published round 3 | 2 | 0 |
| Deadline pointer alone | 5 | 0 |
| Win32 declarations alone | 2 | 0 |
| Both changes | 0 | 0 |

The isolated probe also showed that adjacent functions can change code generation. I used full-TU comparisons for every reported result. `experiments.json` includes the controls and changed instruction sites. The clock references the confirmed timer flag 00499ed4, deadline 0059a6a4 and period 0059a698. The deadline read at 00486c7a and update at 00486c8e use the same address.

## Audio lead at 004869d0

`audio_trial/` holds an independent complete player source and headers including the clock fix. Keep it separate from the publication patch. The three `*.audio_trial.json` receipts verify the trial in the context of all movie C units. The audio extent is 645 / 645, with 45 resolved fields, valid relocation sites and no unknown bytes. The two differing bytes are 004869f2 and 004869f3. The next comparison target is the signed half-period frame-drop test.

| Instruction | Oracle | Trial |
| --- | --- | --- |
| 004869f1 | cmp eax, ecx | cmp ecx, eax |
| 004869f3 | jle 00486a0a | jge 00486a0a |

The current source produces 672 bytes and 505 differences. The saved round-3 trial reproduced 671 and 441. Semdiff's four global reports paired opposite sides of the play/write and queue-index comparisons. I retained the identities. Capturing the HRESULT from GetStatus removed the duplicated call at the loop back edge. Placing the target before the play and write cursors, putting write before read in the queue declarations and grouping the write state in the C file recovered the compares and loads. Reusing one signed long for the wrapped distance and available margin recovered the EDX calculation and ECX clamp. The final trial has no semdiff operand findings.

I compared 1,163 loop forms, 24 cursor declaration orders, 521 margin forms and 525 frame-drop variants in the respective searches. Directly embedding the clock call in the comparison let CL load the threshold before the call and produced a comparison with ESI. A separate threshold variable generally folded back to the same reversed comparison. Subtraction introduced SUB and TEST. A reduced expression sweep also failed to recover the correct orientation. Of 127 full-player permuter choices, 63 tied at two bytes and 64 lost a protected queue or gradient peer. The choices, trials and summary are under `audio_trial/`. The unresolved function has no claim. The most useful future lead would be a same-compiler comparison with a returned time value and a post-call shifted limit, to isolate when CL keeps the return on the left.

To replay the trial independently, run

```text
python -B tools/try.py candidates/r3m/round4/audio_trial/mve_player.c --tu src/movie/mve_player.c --profile msvc42 --placements candidates/r3m/mve_player.placements.json --scratch build/r3m --json
```

## Held entries and identity evidence

I checked all 14 original extents in MDKD3D, MDK95 and MDK3DFX using the D36 code translations +3de0 and -4c50 hex. All agree on ordinary bytes and HIGHLOW offsets. The ten held starts have no HIGHLOW pointer to the entry and no E8 or E9 rel32 candidate targeting it in executable sections in any of the three images. The scan does not rule out computed transfers. The builds may share a library. A map identifying the start, an independent caller or an entry pointer is still needed for review. No inventory change is proposed.

Seven held bodies have all bytes resolved. They are 00485be0, 00485d40, 00485e80, 00485ec0, 00487670, 00487720 and 00487970. The last two belong to mve_context.c and cover all 207 and 610 bytes respectively, including the latter's D36 dispatch data.

The other three agree on one proposed identity, `_movie_control` at **0059a584**, a function-pointer slot. The setter at 00485eb0 stores its argument at instruction 00485eb4, field 00485eb5. The wrappers at 00487520 and 00487590 call through it at instructions 0048754e and 004875b9, fields 00487550 and 004875bb. These are all three HIGHLOW references to the slot. The same three uses select 00550014 in MDK95 and 00553eb4 in MDK3DFX. A separate `--test-symbols` check gives three identical hashes and still reports boundary review. An independent reference outside this held group or a data map would corroborate the identity. It is absent from the batch.

The existing STRICT dispatcher has four pending identities. The following references, including uses outside the original dispatcher witness, are for supervisor review. The candidate alone cannot establish the labels.

| Proposed identity | Primary target | Primary evidence |
| --- | --- | --- |
| movie_current_mode | 00499ef8 | Default-mode initializer clears it at 00485e8a. Dispatcher compares and updates it at 00486420 and 00486443. |
| movie_drop_frame | 00499ed8 | Audio sets or clears it at 004869fe and 00486a0a. Dispatcher reads it at 004866ef. |
| movie_previous_frame_dropped | 00499edc | Dispatcher sets it at 004866ff. Audio tests and clears at 004869f5 and 00486a16. |
| movie_sync_audio | 004869d0 | Dispatcher calls at 004862b8. Its destination calls the now-matched clock at 004869de, then invokes DirectSound status and cursor methods. |

`binding_sites.csv` lists each translated instruction, field and destination. `secondary.json` records the entry scans and extent checks. The unproven fixture has its own receipt, `mve_player.control.test_only.json`.

## Measurement notes

`results.csv` lists all 14 targets. The after-diff column is the best full-TU result, with a separate patch-only column. The diagnostic count compares known bytes by offset and adds any absolute length difference. Unknown fields are listed separately. Every held or differing entry is UNRESOLVED. The two already-STRICT entries contribute zero new credit.

I reread the current sources and refreshed the per-VA history in `history.txt` with a Python file search because rg was unavailable. The round-3 reports, D31, D33, D36, D38, D41 and evidence1 informed the choices. The current toolchain is MSVC 4.2 /O2 /Ob0 /G4 /Gy. The v4 model explicitly rejects the msvc42 profile and this TU. wcctrace drives WCC386. I used CL.EXE with COFF comparisons, asmshapes and the supported one-worker permuter choices mode. The before, after and audio_trial receipts come from fresh `tools/try.py` builds with round-3 diagnostic placements, and the matching semdiff CSVs use `tools/semdiff.py` rebuild and differences on those same sources.
