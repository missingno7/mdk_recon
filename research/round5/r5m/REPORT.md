# Round 5 movie player (r5m)

**Two new STRICT functions, 698 bytes.** The staged batch advances 1,129 / 397,385 to **1,131 / 398,083**. All 36 prior player, 3 context and 10 setup claims survived. No publication or changes to accepted inputs.

| Primary VA | Function | Checkout diff | R4 lead diff | Final diff | Resolved fields | Verifier result | Closure |
|---|---|---:|---:|---:|---:|---|---|
| 00486c60 | `_movie_wait_for_clock` | 2 | 0 | 0 / 53 | 5 | STRICT | closed |
| 004869d0 | `_movie_sync_audio` | 505 | 2 | 0 / 645 | 45 | STRICT | pending-binding |

Both have identical oracle and rebuilt hashes over the entire extent, valid relocation sites, zero unknown bytes and no provisional placements on replay. The pending audio labels are addressed below. All ten other entries are UNRESOLVED. `results.csv` follows the supplied VA order. It retains the assignment and actual TU separately because 00487720 and 00487970 are defined in `mve_context.c`.

## Integration

Use the single `mve_player.patch` and the supplied `publish_manifest.json` together. The patch also changes the private header, so the batch renews the unchanged context TU stamp. At the recorded checkout base the integrator can run

```text
git apply --check candidates/r5m/mve_player.patch
git apply candidates/r5m/mve_player.patch
python -B tools/promote.py --batch candidates/r5m/publish_manifest.json --scratch build/r5m --json
```

**Preserve `"profile": "msvc42"` on both items when merging or regenerating the manifest.** To rebuild it after applying the patch or after another integration, create the scratch directory if needed and run

```text
python -B tools/pubmk.py build/r5m/pubmk.json src/movie/mve_player.c=_movie_wait_for_clock@00486c60 src/movie/mve_context.c=_movie_close_context@00487be0 src/movie/mve_player.c=_movie_sync_audio@004869d0
```

Keep every old claim, set both profiles, and remove `_movie_sync_audio` from the player's `reviewed` map because it is now in `at`. The supplied manifest used this command at the pre-patch base and replaced just the two changed source hashes with the staged hashes. Its entire base equals the measured post-patch baseline. No held entries or test bindings are claimed.

### Why the round 4 promotion failed

`build/r4mv.json` from the failed integration and the staged R4 replay agreed on all five movie source hashes. The TU items matched `candidates/r3m/round4/publish_manifest.json` exactly once the two missing profile keys were restored. `tools/pubmk.py` emits TU, at, reviewed and imply. `tools/promote.py` batch selects `item.get("profile") or cc.default_profile(tu)`. The default here is `base` (Watcom 11.0 WCC386). The accepted movie C entries use MSVC 4.2 CL, `/O2 /Ob0 /G4 /Gy`. The ledger profile does not override this batch selection.

I reproduced `lost or changed STRICT extent _movie_set_graphics_mode (extent 4 != 3)` using the unprofiled R4 items. `repro.json` records the error. The R4-only batch with the profiles restored reached 1,130 / 397,438 (`clock.promote.json`). The same three-byte graphics stub survives the combined patch.

| Full player input | Profile | Graphics bytes | Clock size | Clock diff | Prior claims retained |
|---|---|---|---:|---:|---:|
| Unchanged checkout | base | 31 c0 c3 90 | 56 | extent mismatch | 0 |
| Round 4 patch | base | 31 c0 c3 90 | 60 | extent mismatch | 0 |
| Unchanged checkout | msvc42 | 33 c0 c3 | 53 | 2 | 36 |
| Clock pointer alone | msvc42 | 33 c0 c3 | 53 | 5 | 36 |
| Header order alone | msvc42 | 33 c0 c3 | 53 | 2 | 36 |
| Both R4 changes | msvc42 | 33 c0 c3 | 53 | 0 | 36 |

`clock_controls.json` includes the source and build stamps, include directories, scratch path, object dialect and differences. The staged R4 player kept the same preprocessed SHA-256 prefix `6701f36ce8b4` with the copied shared include directory, a different private source path and a longer scratch path. CL produced the same peer and clock in all four cases. Header order affects clock register allocation. The four-byte peer followed the compiler choice even with the original header.

The R4 solution reads and updates the same deadline through a local pointer and groups three existing Win32 imports before the COM structures. The two original clock differences at +0x27 and +0x2f involve EDX versus ECX. Semdiff found no changed operands. These ordinary C choices and the audio choices below are D25a reconstructions. The D33 matrix offered no independent local names deciding their exact spelling.

## Audio comparison at 004869d0

The checkout builds 672 bytes against 645. Semdiff reports opposite sides of the play/write comparisons at 00486a88 and 00486a9e and the queue indices at 00486c23 and 00486c28. The R4 `audio_trial` fixes these operand orders without changing any address identity. I started from its full C and headers. Its fresh build had 645 bytes, no semdiff findings and just two changes at +0x22 and +0x23. The deciding instructions were

| VA | R4 lead | Oracle and final CL output |
|---|---|---|
| 004869f1 | `3b c8 cmp ecx, eax` | `3b c1 cmp eax, ecx` |
| 004869f3 | `7d 15 jge 00486a0a` | `7e 15 jle 00486a0a` |

The oracle shifts a signed quarter-period, calls the clock at 004869de, then reloads the period into ECX, negates and shifts it before comparing the EAX return. `movie_configure_timer` stores a negated tick interval in an unsigned 32-bit variable. The final C keeps the unsigned timer storage and deadline arithmetic. A read-only pointer to the corresponding signed type expresses the signed shifts for the frame offsets. The clock return is compared directly to the half-period. The pointer also supplies the restart adjustment. The original loop break is retained. The rest of the audio reconstruction uses a checked GetStatus result, target before cursor locals, a single signed margin for the wrapped distance and clamp, and queue declarations in write/read order with write position adjacent. The unused `movie_audio_bytes` declaration was removed.

### Tests and rejected alternatives

The working prediction was that exposing the signed period through its address could retain the reload after the call, while a direct comparison could keep EAX on the left. Reduced CL controls in `reduced.json` show the same expression using ESI before the call in isolation and ECX after it when another function in that TU reads the signed object through its address. Both function orders gave the latter result. This supports an address-use effect. It does not establish CL's internal algorithm or prove the exact original source.

| Full TU control | First comparison | Size | Audio diff | Prior losses |
|---|---|---:|---:|---|
| R4 lead | ecx, eax | 645 | 2 | none |
| Remove unused declaration alone | ecx, eax | 645 | 2 | gradient |
| Direct call, integer casts | eax, esi | 642 | 631 | gradient |
| Direct call, unsigned pointer and casts | eax, esi | 642 | 631 | none |
| Save return, signed pointer | ecx, eax | 645 | 2 | none |
| Save quarter-period, signed pointer | eax, ecx | 645 | 0 | none |
| Submitted direct call, signed pointer | eax, ecx | 645 | 0 | none |

`audio_controls.json` gives the source prefixes and instruction traces. I selected the direct comparison over an extra quarter-period local because the expression only needs that value once at the call. The full-TU search log `audio_trials.csv` contains 397 trials. These include 56 initial variants, 168 function or declaration placements that kept `cmp ecx,eax`, and 108 parameter/expression variants that gave ESI. A mixed scratch sweep stopped on C2166 from assigning a const object. No result from that interrupted sweep is credited. The successful signed read was followed by 40 simplification and 24 cleanup tests including the header grouping. Matching the comparison alone can lose `_movie_build_gradient`.

The MSVC profile makes WCC386 allocator traces and the v4 Watcom model inapplicable. `tools/permute.py` explicitly rejects `--model` for this TU and profile. I used the supported one-worker `--choices-only --profile msvc42` search and inspected CL COFF output with `asmshapes.shape` and full-TU gate comparisons. `search/` contains the experimental baseline with matching headers, guide, summary and trial log. Its 54 compiles including the baseline recorded 13 rejections and 40 duplicates, with no improvement. The separate controlled CL experiments supplied the final source.

### Binding evidence

The gate counts audio as STRICT and records `pending-binding` separately. Two existing data hypotheses keep that closure open. `_rmstepmovie` reads `movie_drop_frame` at 004866ef (field 004866f1, target **00499ed8**). Audio writes it at 004869fe and 00486a0a (fields 00486a00 and 00486a0c). The dispatcher sets `movie_previous_frame_dropped` at 004866ff (field 00486701, target **00499edc**). Audio tests and clears it at 004869f5 and 00486a16 (fields 004869f7 and 00486a18). These additional accesses support the identities for supervisor review. The names remain reconstructed. The dry run stages only the two new code records. No config edits were made.

## Ten boundary holds, 1,267 bytes

All ten have `eligible=false`, no recorded caller or pointer reference and `boundary needs review`. Seven have every byte resolved at their current extents, namely 00485be0, 00485d40, 00485e80, 00485ec0, 00487670, 00487720 and 00487970. The last two retain their D36 extents including dispatch data in the 610-byte step body. No source search can establish eligibility.

For the other three, the only unknown field in each is the proposed callback slot `movie_control` at **0059a584**.

| Entry | Instruction | HIGHLOW field | Operation |
|---|---|---|---|
| 00485eb0 | 00485eb4 | 00485eb5 | store callback |
| 00487520 | 0048754e | 00487550 | indirect call |
| 00487590 | 004875b9 | 004875bb | indirect call |

These are all the HIGHLOW references to the slot. The same three uses select 00550014 in MDK95 and 00553eb4 in MDK3DFX. A separate final-player run with `--test-symbols candidates/r3m/round4/control.test_only.json` gives identical hashes for the three extents, all still held (`mve_player.control.test_only.json`). A data map or independent use outside the held group could corroborate this identity. The fixture was excluded from both promotion runs.

I extended the R4 HIGHLOW and E8/E9 scan (`candidates/r3m/round4/secondary.json`) with bytewise entry VA and RVA searches, export checks and scans of executable sections for external short branches and near Jcc. I used the D36 code translations +0x3de0 and -0x4c50 in the secondary images. `held_evidence.csv` has all 30 cases. The only apparent incoming branch, `71 3c` at 00487932 targeting 00487970, lies inside `89 71 3c mov [ecx+0x3c],esi` at 00487931 when decoded from the STRICT save routine at 004878b0. The secondary hits at 0048b712 and 00482ce2 have exactly the same explanation. `validation.json` records all three decodes and slot references. No independent entry witness emerged. Computed transfers remain possible. A map identifying these starts, an independent caller or an entry pointer could support boundary review. I propose no inventory change.

## Verification scope and receipts

- `history.txt` lists per-VA text search results under research, candidates and docs. I used a Python search because rg was unavailable. I consulted the round 3 and 4 reports, results, leads and related movie evidence before testing.
- Fresh `tools/try.py` receipts are named `mve_*.before.json` and `mve_*.after.json`. I used `--tu src/movie/UNIT.c --profile msvc42 --placements candidates/r3m/UNIT.placements.json --scratch build/r5m --json`. The R4 and lead receipts isolate the two starting points. `tools/semdiff.py` rebuilds verified the same stamps and row hashes. The corresponding metrics and CSVs report known byte mismatches by offset plus absolute size difference. Unknown bytes are separate. A zero diagnostic diff confers no claim.
- `git apply --check` passed in the checkout. I copied and byte-compared all **196** source files including headers, then applied the patch under `build/r5m/check`. Only `movie/mve_player.c` and `movie/mve_player.h` changed.
- `promote.json` is the final dry batch from the checkout's unmodified `promote.main()` using the integration arguments above. For isolation, `gate.ROOT` pointed to `build/r5m/check`, `gate.SRC` and `promote.SRC` to its `src`, and `symbols.LOCK` to `build/r5m/promote.lock`. The full batch used the staged private source paths and original relative layout. The shared include root, compiler installation, flags, tools, ledger, configuration and inventory came from the real checkout. No verifier logic was altered.
- `player.promote.json` is a separate **exit 0** run from the real checkout with the unmodified CLI, using the command below. Only the player source and adjacent header came from staging in this run. The accepted context source used its original checkout header. The staged batch above rebuilds both consumers against the new header. The two runs produced identical player entries. The actual checkout remained unpatched.
- Fresh `promote.prepare` replays of both staged units reproduced both batch entries exactly. See `mve_player.replay.json`, `mve_context.replay.json` and `validation.json`. Neither promotion published. The direct command can be repeated after recreating the staged copy and applying the patch to it.

```text
python -B tools/promote.py build/r5m/check/src/movie/mve_player.c --tu src/movie/mve_player.c --profile msvc42 --placements candidates/r5m/at.json --reviewed-placements candidates/r5m/reviewed.json --imply --scratch build/r5m --json
```
