# Small near misses

## Verified results

Three independently replayed STRICT functions cover 652 bytes. Two have closed dependencies (528 bytes). One has a pending binding (124 bytes). No canonical changes or promotions. The other 37 targets remain UNRESOLVED. No normalized or equivalent result contributes to the total.

| VA | Public | Bytes | Protected peers | Closure | Patch and receipt stem |
|---|---|---:|---:|---|---|
|0041f4a0|gf_rect_|160|3|closed|0041f4a0_0|
|004210ac|HUD_ReadBitmaps_|124|5|pending-binding|004210ac_0|
|00477088|_show_movie_frame|368|13|closed|00477088_0|

Each stem has a .diff and .receipt.json. Run commands from the repository root. The helper scripts and search logs are in build/s1.

- Running python -B build/s1/base.py joined the two platform hints by VA before searching, asserted disjointness with zero_targets.txt, rebuilt the full TUs and called trace_first on the gate rows. The script caches b0 through b39. Use a fresh cache for a new census. See evidence.json and anchors.json. The latter records 21 register and 12 home divergences, with seven absent anchors. The v4 adapter separately reported a differing trace object for FALL3D_GenerateLUTs_. Treat its prediction as unavailable.
- The 40 listed extents sum to 23,042 bytes. All controls were DIFF. Fourteen difference counts changed since the list, nine compiled lengths differ from listed extents and 16 controls have missing bindings. A fresh gate.rebuild of src/main/readcfg.c at 0042e654 confirmed that read_config_ compares 824 code bytes plus 36 owned bytes in the leading table. Both comparison buffers have length 860. No boundary edits.
- Running python -B build/s1/run.py and the remaining indices 31 through 39 in a second invocation scheduled smallest extents first across 24 of 32 logical CPUs. Each process used --jobs 1 --seconds 900, a wall limit approximating a single CPU budget. All 40 reported exhaustion and fresh review. The 27,777 primary compiles include controls. The launcher bypassed the historical model list exclusion for explicitly assigned rows only. It left scoring and verification intact. Thirty-nine used --model. The MSVC42 clock function used v3 because the model targets Watcom.
- Running python -B build/s1/supp.py 2 3 4 5 7 8 9 10 11 12 13 14 15 19 21 22 23 25 26 28 32 33 36 37 39 added 10,305 v3 compiles. Separate hand-directed trials are outside these totals. Some scratch probes failed to compile, including C89 declaration placement and incorrect member names. These count as no evidence for a match.
- Running python -B build/s1/audit.py checked each patch with git apply --check, reconstructed the actual patch in scratch, verified source hashes, rebuilt controls and candidates with gate.rebuild and ran gate.protect. All three had exact unmasked equality, no missing targets, problems or provisional placements and retained every protected peer. Running python -B tools/permute.py --clean build/s1 reported zero remaining items to clean.
- Running python -B build/s1/collect.py cross-checked baseline differences, source hashes and protected sets against search summaries. results.csv separates inventory and current labels, listed code length and comparison length, primary and supplementary scores, and final audited outcome. Scores mask unresolved fields and include length differences. Only the receipts establish STRICT. inputs.json records input hashes.

## What worked

- gf_rect_ was listed as outline_box_. Mac grade A gives five int arguments. No PS1 locals. The fresh control had 112 differences and the guided best had 109. The body in build/mixB/gfx_rect/r26.c informed the separate height and width calculations, inclusive dimensions and direct palette reads. Trial 84 in python -B build/s1/extra.py 6 recovered the home order with height, width, pitch.
- HUD_ReadBitmaps_ has Mac char ** and PS1 names. The control was four bytes short. The supplemental nine-byte result used an unnecessary pointer conversion and was rejected. Trial 7 in python -B build/s1/hudtest.py put the named case first and chained the three dimension clears, followed by the separate graphics pointer clear. The D39 closure issue is the object-BSS segment:_BSS binding. The called binfile_get_bmsz_ is matched. Review BSS placement separately before claiming closure.
- _show_movie_frame had no platform hints. Guided trial 114 reached RELOC_NORMALIZED from 16 differences with out, in, pt, from, to and reversed chained rectangle initialization. The chain alone and a rectangle swap with the chain failed. The existing symbol ledger independently identifies game_window at 00581814 and expand_video_pixels at 0046fae0. Using those declarations and references resolved both fields. Keeping a blank line in place of the obsolete comment preserved finish_start_flic_, which regressed when the line was deleted.

## Negative evidence and next tests

The following observations come from scratch trials in manual.py, fast.py, extra.py, new.py, shapes.py, floats.py and movie.py. The register and lifetime explanations remain hypotheses. Neither the order of historical declarations nor the original expression spellings are proven.

- texture_set_frame_ improved from 226 differences to six using the archived picture_frame/r10.c body. Declaration and scope permutations and float variants left the x87 scratch slots reversed. convert_palette_rgb444_ improved from 14 to six with unsigned short narrowing before masking. Count and temporary homes still exchange offsets. Try changing where the first temporary becomes live.
- STREAM_HandleLightBlob_ and STREAM_HandleGunter_ stayed seven bytes off with position, origin and layer variations. STREAM_HandlePower150_ remained four bytes short. GiveDampPickup_ retained 11 differences near the final store. Branch and switch alternatives diverged further.
- d3d_submit_fan_ resisted 240 declaration permutations for material and temporary offsets. Some alternatives also lost d3d_reset_batch_ with ambiguous data placement. Preserve that peer on any retry.
- The clock function retained its EDX/ECX disagreement after 96 time-expression variants. read_cycles_ needs independent evidence for the hardware operation. No synthetic instruction bytes were used. _WinMain@16 still has ten missing bindings despite a one-byte masked score.
- For integration, replay the three patches separately on the current source hashes, then review the HUD object binding. Prioritize independent symbol evidence for the missing fields in anchors.json before further masked searches. The six-byte manual leads warrant targeted lifetime tests. There is no evidence that simply extending exhausted searches will resolve them.
