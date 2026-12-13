# Integration round 10 | Interplay MVE

## Verified changes

D31 adds only provenance. With MDK_SCRATCH=build/integ10, `python -B tools/funcmap.py` generated functions_proposed.json. Removing the 63 third-party-mve fields in memory reproduced the previous config/functions.json exactly as parsed JSON. Installed the generator output verbatim. D28 at 00485e40 and D30 remain assembly. The subtotal is included once in game C. Both reporting tools use the same provenance filter and progress.metrics on fresh gate results.

`python -B tools/promote.py --repin-inventory --publish` changed the pin from c248e96aa586e717ef83b0a88f3da1d1b1a6d72112d5ad8d3ef1d8a988b7ee06 to 9b58eb379655224f9e507d5e427e53484e5f5e2f3dbc8f1b986275669d9c34e2 after replaying 109 TUs, 1,008 STRICT and 357,340 B.

`python -B tools/symbols.py amend build/integ10/abi.json --apply` retained the three reconstructed rm names with COFF cdecl decoration. The stack-cleaning caller at 00477870 reported in movie01 and the generated publics support this interpretation. rmstepmovie remains a label.

`python -B build/integ10/stage.py` compiled the installed sources, staged promote.prepare in memory and wrote batch.json, delta.json and bindings.csv. `python -B tools/promote.py --batch build/integ10/batch.json --publish` published once. See published.json. The manifest records the pre-publication base and is intentionally stale now.

`python -B build/integ10/audit.py` checked the inventory and all 109 prior TU records against HEAD, the exact 44 requested addresses against movie02 and the staged delta against the installed catalog. No peer claims. See functions.csv and audit.json. Of 63 entries and 7,584 B, 44 are STRICT (3,282 B), seven eligible entries differ (3,081 B) and 12 remain held (1,221 B). The latter two groups are UNRESOLVED. No EQUIVALENT claim. No gap bodies, tables or merged boundaries credited. No commit.

## Split evidence and supported hypotheses

`python -B build/integ10/compare_split.py` repeated movie02's controls using scratch copies and checked the installed player/context objects against the unsplit draft. Both cuts before movie_play and movie_open_context preserve 51/51 code contributions and all 16 literal payloads in sequence. Comparison covers ordinary bytes, relocation offsets, kinds, symbolic targets and addends, accounting for the thunk rename. This tests consistency across builds. Only the gate proves individual claims against the oracle. The cut before movie_error_string changed movie_step_context (50/51). See split_controls.json and sections.json. A separate additional include changed register allocation in movie_write_audio at +0x88 and changed the context dispatcher. Combining player declarations and Win32 types in mve_player.h preserved all 51.

The signature at 00499f0c and StepMovie/PrepMovie text at 00499f78 support the Interplay MVE family. The 20-byte signature is a checked .data#19 obligation. The reviewed address 00487670 locates error string references for data checks only. The error routine remains held. The VGA assembly separates setup from playback. I chose src/movie/mve_setup.c (9 claims), mve_player.c (32) and mve_context.c (3). The last cut at 00487720 keeps the five context operations together and leaves playback wrappers, teardown and errors with the player. The alternative cut at 00487520 before movie_play remains open. These are descriptive reconstructed paths. Original filenames, object membership, library release and exact historical compiler remain speculative. The pinned msvc42 configuration reproduces these extents.

## Binding review

Every one of 48 implied entries has a zero-addend HIGHLOW witness whose original word equals the proposed address. bindings.csv lists each field, public and older movie01 reference count. audit.json includes additional sites in the range. All match the proposed movie02 addresses. These are reviewed identities with pending proof of ownership.

- Setup stores support allocator, release, input, display and palette callbacks, DirectSound, dimensions, video flags, initialization and bank switching. Equal initial width and height copies leave the screen/display naming distinction tentative.
- Preparation, header and chunk operations support DirectDraw, coordinates, track mask, stream, chunk state, buffer, preparation/hold flags and frame counters. Context transfers corroborate the shared state and decoder buffer.
- The unprotection guard and range calculation use 00486104 -> 0048e13c. The latter is the D30 exclusive end and the inventory's KERNEL32 SetFilePointer thunk (FF 25 through 0048f3d4). Used set_file_pointer_thunk for its address instead of reserving a function identity as movie_decoder_end. No call inferred.
- Timer polling and start support the started flag, period and deadline. Buffer operations support the sound object, caps, queue indices, packet size, positions and write cursor. Three flags lacked a matching named movie01 row. Stereo, sample width and compression stores at 00486881/87/8c have corresponding PCM/DPCM reads at 00486e6e/20/61 respectively.
- Video allocation, swapping and palette delivery support the surface pair, block dimensions, height and gradient storage. No independent proof of all external storage or whole-object link closure.

## Bounded negative experiments

`python -B build/integ10/probes.py` tried small source changes across all seven differing eligible bodies. probes.json stores emitted lengths and diagnostic disagreement scores (ordinary mismatches plus absolute site differences and length delta, never proof). Naming the VGA total intermediate grew 195 to 198 bytes. A const opcode, reversed timer equality, reversed clock addition, reordered pitch/divisor declarations and reversed gradient locals produced no gain. A clock local regressed the accepted audio writer and left 16 gradient differences despite reaching its length. Reordering the audio wait condition gave 671 bytes against 645. Kept the original forms. No held-body search.

Next, investigate the timer CMP operand order and clock register selection in the fixed player TU, checking the audio writer on each trial. Seek archive or map evidence before revising object membership. Any boundary review stays separate under D31.


## Validation

- `python -B tools/test_gate.py` passed 53 tests (test_gate.log, exit 0). PowerShell wrapped the unittest stderr stream in a NativeCommandError heading.
- `python -B build/integ10/checks.py` ran the five commands below with MDK_SCRATCH=build/integ10. All exited zero (checks.json).
- `python -B tools/verify.py` rebuilt 112 TUs, 1,052 STRICT, 360,622 B, 10 RELOC_NORMALIZED. COFF contributes 44 STRICT, 3,282 B (verify.log).
- `python -B tools/symbols.py check` validated 2,303 symbols including 660 hypotheses. The increment is 47 data identities and one function address (symbols.log).
- `python -B tools/funcmap.py --check` reproduced 1,877 inventory entries (funcmap.log).
- `python -B tools/status.py` reported 963 STRICT game C functions, 340,717 B. MVE includes seven closed (69 B), 37 pending-binding (3,213 B) and zero RELOC_NORMALIZED (status.json).
- `python -B tools/readme.py` regenerated 68.8% overall and 43.3% MVE by bytes. The overall denominator remains 524,043 B.
- `git -c core.whitespace=cr-at-eol diff --check` passed. Plain diff --check flagged CR on the four added lines in the existing CRLF funcmap.py.

The first standalone verify, status and readme runs used separate nested scratch roots and failed in the unchanged tr_alcmd.c data checks. See long-*.txt. Replaying under the same short root as publication passed without changes to the verifier, inputs or ledger. This supports the existing Q11 observation in docs/questions.md. The compiler mechanism is unknown.
