# Round 3 movie lane r3m

## Outcome

The batch dry run adds **2 STRICT functions and 1,775 bytes**. The project goes from 1,090 / 380,225 to 1,092 / 382,000. `promote.json` records `published=false`. The two patches preserve the 47 accepted movie C functions. No source, inventory, identities or ledger were published.

| Oracle VA | COFF public | Before diff | Staged diff | Bytes | Batch closure |
| --- | --- | ---: | ---: | ---: | --- |
| 00485d70 | _movie_program_vga | 54 | 0 | 195 | STRICT, closed |
| 004861b0 | _rmstepmovie | 1,294 | 0 | 1,580 | STRICT, pending-binding |

The remaining 12 targets comprise 10 held boundaries (1,267 bytes) and two eligible code generation misses (698 bytes). Only the two STRICT functions contribute to the yield. The 14 inventory extents total 3,740 bytes.

## Integration and reproduction

Both patches are relative to the repository root. `mve_player.patch` includes the header. `mve_setup.patch` only changes its C file. The unchanged context source also includes that private header and must be replayed. Each patch passed `git apply --check` and an application to an independent scratch copy. All three SHA-256 digests agreed with the staged manifest. The following commands are for an integrator's checkout at this baseline.

```text
git apply --check candidates/r3m/mve_player.patch candidates/r3m/mve_setup.patch
git apply candidates/r3m/mve_player.patch candidates/r3m/mve_setup.patch
python -B tools/promote.py --batch candidates/r3m/publish_manifest.json --scratch build/r3m --json
```

The manifest uses `tools/pubmk.py` with additions `src/movie/mve_player.c=_rmstepmovie@004861b0`, `src/movie/mve_context.c=_movie_close_context@00487be0` and `src/movie/mve_setup.c=_movie_program_vga@00485d70`. The context entry repeats an existing claim. I used the exact post-patch `promote.py --base`, pinned all three profiles to `msvc42`, retained every existing claim, set `imply` and added the reviewed COFF peer described below. The base has only three source hash changes. Rebase against a new accepted state if another lane lands first.

I ran the dry batch through `promote.main()` in a scratch copy of the project, with original tools, ledger, config, pinned research inputs and read-only access to the oracle and project toolchain. The working tree stayed untouched. For the successful run I set the compiler module's `cc.SRC` include root to the real checkout's `src` after asserting exact relative names and bytes for every file under both `src/include` trees. Each compiled source and its local headers came from the staged tree. Arguments were `--batch <manifest> --scratch <absolute build/r3m> --json`. All verifier code and comparisons were unchanged. A second movie-only replay from the lane copies through the checkout's own tools gave identical full entries for all three TUs.

Two all-staged include path trials had unrelated Watcom failures. The short scratch root changed `init_texture_pool_` from 144 to 176 bytes, reproducible on unchanged source. Extending scratch by a directory restored 144 but shifted `soundset.c` data sites. See docs/questions.md Q11. The canonical include path with the requested scratch root cleared both. Intermediate runs also identified two absent audit inputs in the copy, research/tumap/functions.csv and research/idata1/inputs.json. Both were copied unchanged for the successful run.

## Evidence and measurement

* D31 and the ledger give MSVC 4.2 with /O2 /Ob0 /G4 /Gy for the three C units. D38's MASM 6.00B decoder already has all 85 accepted functions. The separate VGA writer is accepted TASM. Neither assembly unit has a target. The two context entries in the list are now built in mve_context.c under D36.
* `history.txt` records a per-VA recursive text search in research, candidates and docs using Python because rg was unavailable. Starting points included movie01, movie02, movie03 and integ12 D36, the masm600b report, small1, regmatch1, round2a and proof4. The D33 matrix provided no original Mac or PS1 local names deciding these spellings. Names are reconstructions. D25a applies to the source choices below.
* Before tuning, I ran `python -B tools/try.py <source> --tu src/movie/<unit>.c --profile msvc42 --placements candidates/r3m/<unit>.placements.json --scratch build/r3m --json` on all three original TUs. I repeated this on the lane sources and used `tools/semdiff.py` via its rebuild and differences functions for both passes. The placement files contain diagnostic starts, including held functions. Only the batch manifest specifies claims.
* `*.before.json` and `*.after.json` contain the full try receipts. `*.replay.json` records each TU after prepare and replay without the diagnostic placement map. `post_batch.metrics.json` compares the 14 starts again using the staged symbols and diagnostic starts. The accepted totals are 36 player, 10 setup and 3 context. The manifest's reviewed peer is outside those 49 claims.
* `results.csv` counts unequal known byte positions in the overlap plus the absolute length difference. Unknown bytes are listed separately. Before uses the original database and after uses the submitted patch with staged bindings. A zero diagnostic difference alone cannot establish a match. The CSV's residue class identifies the problem investigated. `DIFF` rows remain UNRESOLVED. The player try run before inference reports one RELOC_NORMALIZED result. No equivalence claims are made.
* The WCC debugger and permuter v4 model cannot model CL.EXE. `tools/permute.py` explicitly rejects msvc42 or this player TU in model mode. I used its supported choices mode with one worker, plus bounded single-worker MSVC C searches with COFF comparisons and `asmshapes.shape`. `search_counts.json` records the scored trials. No Watcom allocator prediction is attributed to MSVC.

## Dispatcher at 004861b0

The prior movie03 dispatch draft addressed the major differences from the 1,552-byte baseline. The oracle reads a dword at data + 6 and masks the low 16 bits for the legacy case. I retained that access width, reloaded palette words across calls, split the two resolution failures and kept a common result exit. This removes the apparent field, call and stack divergences in the aligned operand diff. The direct MOVIE_END path skips cleanup, while errors pass through movie_finish_playback. D36 assigns the three alignment bytes and 18 HIGHLOW table entries at [00486794,004867dc) to the dispatcher. They are included in the 1,580-byte proof.

With those corrections alone the remaining instruction differed at +270 hex (00486420), a comparison with the mode operands reversed. Three timer peer bytes also differed. I checked 1,280 combinations of meaningful flag and packet declarations, field access, scope and private ownership. No member of that pass solved both issues. Moving movie_current_mode and movie_control from the shared header to their sole user recovered the comparison. Assigning MOVIE_SURFACE_LOST at lock failure sites and using the existing playback_error exit restored the timer peer. The error string supports the name. An enum member disturbed the timer again, so the patch uses a named macro. These are natural reconstructions. There is no independent evidence for the original declaration location or error spelling.

The first clean try left four unbound fields (16 bytes). Batch inference gives movie_current_mode at 00499ef8 from 00486422 and 00486445, movie_drop_frame at 00499ed8 from 004866f1 and movie_previous_frame_dropped at 00499edc from 00486701. In addition the same-object call at 004862b8 has rel32 field 004862b9 targeting 004869d0. Its destination agrees with the prior proof4 PC review. The initial batch without a reviewed peer could not bind that COFF section reference. The manifest now lists _movie_sync_audio there as a peer only. The final replay has exact bytes, all fields resolved and four hypothesis dependencies. See `new_symbols.json` for their actual witnesses. Independent evidence is still needed for closure.

## VGA at 00485d70

The movie03 near draft had four immediate differences in overflow extraction and disturbed the mode peer. I measured 1,944 forms covering masks, high-byte extraction, grouping and term order. A further 644 forms tested used CRTC register constants and scope. The reduced winner names the 28-byte array bound locally and builds register 7 in ascending output bit order. This is a D25a reconstruction. It gives the same 195-byte extent as the original with all bytes equal and preserves all nine prior setup claims. No assembly changes were involved.

## Eligible misses

* **00486c60, movie_wait_for_clock.** Correct 53-byte extent, no semantic operand change. The period load and deadline update use EDX instead of ECX at byte offsets +27 and +2f hex. The prior 256 movie03 cases covered ordinary loop and signedness variants. I predicted separate deadline and period lifetimes might free ECX. Of 128 choices including assignment loops, early return, an explicit timer function pointer and period reuse, 44 lost a protected peer and 34 tied the best two-byte result. Moving the helper nearer related functions also failed. In 512 additional live-range, time type, pointer and returned-value variants, the best 64 tied at two. A useful next test would isolate CL's post-call register preference using another matched timer from the same library.
* **004869d0, movie_sync_audio.** The original emits 674 bytes, the submitted TU emits 672 and the oracle has 645. The raw offset difference rises from 464 to 505 on this unresolved function even though its body is unchanged. Semdiff flags opposite loads for read/write indices 0059a228 and 0059a6ac. Both compare the same pair and advance the read index. In the submitted TU a similar swap occurs between the stack play position and 0059a26c. The branches reverse with the operands. I found no evidence for changing the field identities. The generated back edge duplicates GetStatus around 00486ad5 instead of jumping to 00486a39. The distance and margin lifetimes differ as well.
* Audio trials included 1,536 declarations, test orders, explicit status and frame forms, 48 further interval forms, 1,024 loop/size/lifetime variants and 512 private queue declaration cases. Inverting the wrap spelling to first > end improved the branch layout. The best diagnostic offset score with protected peers was 441 at 671 bytes. `audio_trial.json` records that recipe and its receipt for follow-up. It still duplicates the status refresh. I kept the extra audio declaration move and macro changes out of the STRICT patch. A future pass should target a single shared GetStatus loop header before retrying ring comparisons.

## Held starts and identity proposal

All ten records have eligibility false, empty caller and pointer lists, and the verifier problem `boundary needs review`. D36's matching secondary builds and aligned extents support layout. An independent caller, pointer, export or original object map for each outer start would support eligibility review. No boundary or inventory edits were made.

* With the staged bindings, 00485be0, 00485d40, 00485e80, 00485ec0, 00487670, 00487720 and 00487970 have zero unknown bytes and no differences. The dispatcher resolves 00485e8c in the mode initializer. The context measurements cover all 207 and 610 bytes, including the latter's two tables.
* The remaining setter and two playback wrappers share a proposed MovieControl pointer at **0059a584**. The setter stores its argument through absolute field 00485eb5. The calls at 0048754e and 004875b9 use fields 00487550 and 004875bb. A separate `try.py --test-symbols` check with `control.test_only.json` gives equal got/want hashes at all three starts and still returns DIFF for their boundaries. `control.test_only.receipt.json` contains those three diagnostic rows. This binding is absent from the batch. A reference from an independently established function or the original data map would corroborate it outside this held group.
