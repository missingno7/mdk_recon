# Round 5 r5e

## Handoff

One new closed STRICT function, **gf_text_smallleft_ at 00415bd8, 364 bytes**, from 25 targets covering 8,576 bytes. The one change is `patches/gf_text.patch` against `src/main/gf_text.c`. `gf_text.c` here contains its exact result. The proposed TU has 14 STRICT functions and one DIFF. All 13 prior function records, the data obligations and the data map are unchanged. The only symbol record changed by preparation is gf_text_smallleft. No new binding hypothesis is required. No publication was performed.

The lane opened at 1,129 STRICT and 397,385 bytes. The first dry run reached 1,130 and 397,749. During verification the checkout independently accepted _movie_sync_audio and _movie_wait_for_clock, a total of 698 bytes. I regenerated the manifest with the updated tools and retested the two lane entries in mve_player. `rebase.json` records the separate gains. The final dry run in `promote.json` goes from **1,131 and 398,083** to **1,132 and 398,447**, with `published` false. Only the root-level manifest here is for the refreshed base. `initial/` holds superseded evidence for the original base.

The patch passed `git apply --check` in the real checkout. From that checkout the corresponding dry run is

    git apply candidates/r5e/patches/gf_text.patch
    python -B tools/promote.py --batch candidates/r5e/publish_manifest.json --scratch build/r5e/pa --json

The batch pins all sources after patch application. If more changes land first, the corresponding claim-preserving regeneration on the newly patched tree is

    python -B tools/pubmk.py candidates/r5e/publish_manifest.json src/main/gf_text.c=gf_text_smallleft_@00415bd8

## Verification and differences from publication

1. The final batch ran in `build/r5e/u`. All 196 source files, including all headers, were copied in the original layout. I copied the 59 tool files excluding Python caches, seven config files, accepted ledger, prior manifest inputs, inventory inputs, oracle copies and local toolchain files. Absolute checkout paths therefore have a longer prefix. Watcom itself is from the same C drive installation. No project symlinks or checkout index were used. The patch was applied with `git -c core.autocrlf=false apply --no-index` to preserve LF. An earlier scratch application converted line endings and was rejected before testing. Only the font TU differs from the checked source tree.
2. I ran the pubmk command above on the mirror, then `python -B tools/promote.py --batch <absolute manifest path> --scratch D:/Prog/mdk_recon/build/r5e/pa --json`. The mirror has its own working directory and lock. No live writer or publication step ran. `verification.json` gives the source hashes and protected functions. The manifest base agrees with the real baseline after substituting just the patched source hash.
3. I repeated the full verification from the **real checkout** with the manifest claims, `promote.prepare` and `promote.verify_proposal`, using `build/r5e/pb`. The sole source override was `candidates/r5e/gf_text.c`. The gate checked all 115 accepted TUs. All other sources came directly from the live tree. `real_gate.json` records the same counts and proposed entry and confirms the win is closed. This API check does not exercise the batch writer lock. The initial control in `initial/real_gate.json` used the then-accepted movie sources from the first mirror while the live movie edit was in progress.
4. The real checkout and mirror try.py receipts `final/00415bd8.json` and `final/gf_text.json` agree on all 15 rows, options, source and preprocessed hashes. Both use the compiler-relative name `main\gf_text.c`. In the live candidate check the source parent at the front of INCLUDE is `candidates/r5e`. To remove even this difference, I also ran WCC386 with the real `src/main`, Watcom h and h/nt, and real `src/include`, in that order. In `includes.json` the preprocessed hash agrees and GateComparison accepts the identical 14 records. Of 82 OMF records, only the module header and source dependency comment differ, both containing the randomized temporary source path. `crosscheck.json` and `audit.json` summarize the checks.

Early mirror runs exposed unrelated issues. A run with scratch `build/r5e/cc1` failed the unchanged tr_alcmd.c CONST and _BSS site checks. With `build/r5e/pa`, three isolated rebuilds protected 27 claims each (`screen.json`). This is an observed sensitivity, with no established cause. Two later attempts exposed missing local MASM inputs and research/tumap/functions.csv. I supplied those inputs unchanged before the passing runs. No change was made to the gate.

## Small font at 00415bd8

The current file builds a 360-byte body with 223 positional differences. The closest recorded control is round 4 h, 364 bytes with 17 displacement errors. I rechecked h, e and a in `tests/00415bd8q.csv`. The global warning in `semdiff.csv` at 00415c79 pairs the fontsml base load with a table access. The winning spelling retains the same table and removes the warning.

* In a, the homes line up, but the destination starts at IR 800. The screen address uses EBX and the ordering changes. That leaves 28 differing bytes.
* In e, scaling the glyph index separately keeps the destination at 820 with EDX and ECX available. The loop counter takes EBP-0c instead of EBP-1c and moves other homes. That leaves 19 differing bytes.
* The prediction was to keep the latter destination timing while giving the index, destination row calculation and optional highlight lookup distinct lifetimes. Reusing the counter in the highlight block did not solve both constraints. Trial 260 of `tests/00415bd8o.csv` did. Scale k by four before looking up the byte offset, compute the row and multiply by the pitch in separate statements, then use a block-local ch for the single-character highlight lookup. All three are read for their ordinary values.
* The winning trace has t18 at 820 through 1130, t35 in EDX and t34 in ECX at the address calculation. The loop counter is at EBP-1c. `traces/00415bd8o` records all 64 colour and interference decisions, 16 scratch choices, 16 rotations, 77 savings, three order decisions and 142 scheduler decisions replayed exactly. The .home.json files are supplementary stack-slot traces. The final source differs from the winning lead only in the stale extent comment.

D33 evidence in `research/evidence1/matrix.csv` gives the Mac gf_text_smallleft signature with three ints and a char pointer. It does not establish the PC local names. The nearby matched bigleft uses separate row and index variables. I chose the spelling above under D25a. The source change stays inside the function and its address comment. It preserves all existing bindings and line-sensitive assertions.

## Remaining C leads

The files under `leads/` are whole-TU experiments only. A label such as 00415d8cp names the corresponding test CSV, source and aligned listing. Do not apply these to the batch.

### Zoom and video positioning

* **00415d8c gf_text_bigleft_zoom_** went from 328 differences in the checkout to 315 in the round 4 control, 207 in n trial 117 and 192 in p trial 555. The last body has the correct 612-byte extent and preserves smallleft. In the control, t28 and t25 both save 11640. EAX for the absolute font load shortens that instruction by a byte. Reusing offset as the character index flips the font base to EDX. Keeping above, reading below inline and splitting the line base from the x addition helped. The PS1 locals suggest index and height staging but its scaling arithmetic is different. The remaining immediate at 00415d91 is the stack reservation, 50h against 54h. There are ten stack reports and an early width load before the top conversion. The next useful test is the lifetime of the converted zoom and top, with the table base held fixed.
* **0046f460 move_video_view_** started at 141, with 132 in the prior alias lead. The apparent global substitutions were reordered accesses. The traces show a save-3 tie. Moving the old top read into the second arm and staging the target at selected calls gave 113. Rectangle assignment order gave 109. Computing the right edge before both vertical cases with target aliases on the first three calls gave 107 and t3 in EDI over IR 60 through 1170. In r trial 257, bottom, top, right, left in one arm and left, right, bottom, top in the other gave 103. The body is 472 bytes against 468. No operand differences remain in semdiff. The first byte difference is at 0046f517. The vtable setup still differs and the oracle shares the tail via 0046f618 to 0046f546. Investigate the shared call block before more assignment orders.

### Triangle and binding review

**0040e770 draw_tri_** has 36 known differing bytes and four unknown bytes in a 3,880-byte body. The Mac signature supports three point pointers, three UV pointers and a material. At the clip-buffer calculation near 0040f169, t215 and t390 save 103 over overlapping intervals ending at 5500. The emitted EDX and ECX roles and the address schedule differ from the oracle. Variants of pass type, loop form, first pointer assignment and buffer aliases gave 40 peer-safe trials without a gain. The other 164 failed peer protection involving draw_line_3d_ and its CONST references.

The call at 0040f65c has an unbound rel32 at **0040f65d**. The proposed identity is `d3d_submit_polygon_` at **00471ea4**. `binding.json` shows the non-triangle count path at 0040f650, the only inventory caller, ECX count use and the save of EBX at 00471eb2. The callee reloads material at 00471f55 before calling d3d_set_material_ at 00471f58. This supports a role, without proving the reconstructed name. An independent callee match or an original symbol would resolve the identity. Even with it, the clip-buffer difference remains.

### Structural tests

The nine `shapes/` files record the source choices and groups from `tools/asmshapes.py`. None reached the oracle group. This limits the conclusions to those construct families.

* **0046dd38 mat3_mul_vec_** has a useful arithmetic lead in round 4 c. Nine explicit double products reproduce the x87 grouping but cost a 48h frame reservation. The lower positional control in p trial 1 is 74 differences in 84 bytes. Product reuse, folding, storage order and staged expressions did not combine the grouping with the right frame.
* **0046dcd4 transformPoint_** gave 86 differences in 96 bytes from the round 3 control and 89 in 100 bytes from round 4 b. The oracle is 100. Translation scheduling still differs. **0046e1e8 project_point_** retained round 4 e at 104 in 244 against 248 wanted. Cached coordinates, scale, float and double variants and reversed result stores did not improve it.
* **00416d00 draw_shaded_line_** is held and also differs in code. The trace replays 68 colours and 222 scheduler choices. Sharing the shade variables improved 449 to 447, with 625 bytes against 631. The first two parameter homes remain reversed, and there is a branch difference. Sharing the error or changing the end test was worse.
* **0046fa3c showBitmap_** and **0046fae0 expand_video_pixels_** save EBP inside the body and use it for the palette at 0046fa6e and 0046faf1. The forced-frame C builds use EBP for the frame. The palette and field reports reflect the hoisted palette and cursor advances. The immediate in showBitmap is the frame size. Local palette, countdown, grouping and postincrement forms missed. **0046f6b8 present_indexed_frame_** has a two-pixel subtract and carry branch. The unsigned borrow form improved 352 to 350 while growing from 508 to 512 bytes against 488. The remaining reports are stack operands. Hand-coded loops are plausible, especially for the two EBP cases. The evidence cannot establish provenance.
* **0042db70 processor_type_** uses PUSHFD and POPFD and has CPUID at 0042dbe2 and 0042dc23. Local vendor and family staging cannot replace the placeholder calls with those instructions. **0042dc90 cyrix_type_** uses flag saves and direct port I/O. The C2 versus C3 report pairs different parts of the port sequence. A conio inp/outp control eliminated 48 unknown bytes but produced 469 bytes against 457, with 445 known differences. The ordinary external calls are structurally wrong. Intrinsics and assembly remain possible explanations. No assembly was added.

## Held entries and library member

All twelve held starts lack direct callers and pointer references in the inventory. `boundaries.json` records the prior terminal, intervening bytes and the current entry and tail. The terminal and zero fill are evidence for review. They do not authorize any boundary changes.

| VA | Function | Previous terminal | Zero bytes before | Full-TU finding |
|---|---|---|---|---|
| 004232b0 | mto_file_ | ret | 13 | Equal |
| 00424540 | MemError_ | ret | 4 | Equal |
| 00485ba0 | _movie_timer_elapsed | ret | 12 | Equal, MSVC 4.2 |
| 00485ef0 | _movie_frame_counts | ret | 3 | Equal, MSVC 4.2 |
| 004082f0 | parse_ctl_init_ | ret | 14 | Equal |
| 00485ed0 | _movie_set_horizontal_divisor | ret | 6 | Equal, MSVC 4.2 |
| 00420040 | gif_write_bytes_ | ret 0xc | 14 | Equal |
| 0046ec70 | dsb_volume_ | ret | 11 | Equal |
| 004217a0 | intro_init_ | ret | 8 | Equal |
| 00479160 | check_cd_ | jmp 00478e56 | 4 | Equal |
| 00415540 | raster_triangle_clipped_ | ret | 10 | Equal with the alias control |
| 00416d00 | draw_shaded_line_ | jmp 00416ce2 | 11 | Code also differs |

At 00415609 the raster wrapper calls 0040f9c0. Field **0041560a** is unbound as `raster_triangle_sorted_`. The already matched `raster_float_` supplies independent evidence for the target. Rebuilding the prior alias control closes all 212 bytes, leaving only the boundary hold in `final/00415540.json`. I propose using that existing symbol if the entry is reviewed. No configuration change or alias was added.

For **0048420e __matherr**, `runtime.json` identifies the pinned `math387r/__mtherr` member. There is no C TU for try.py. I extracted the member, applied the single self-relative fixup at 0048420f with matched matherr_ at 00402ab8 and compared all five bytes. The pointer at 00492e00 also names the start. D37 scope still needs review. All held entries and this member remain UNRESOLVED.

## Reading the evidence

* `results.csv` follows the prior lane format. Before is the source checkout. After includes only the proposed patch. The probe columns show diagnostic alternatives, including prior-round controls. A smaller positional distance does not establish equivalence. `UNRESOLVED` covers every row without a STRICT claim, including byte-equal held entries. The standalone field reports tool status.
* Counts include unequal known positions and the absolute extent difference, with unknown bytes separate. For unequal extents I used the diagnostic evaluation from `tools/semdiff.py` to resolve fields for comparison. Raw try.py records can have unresolved fields in those cases. `baseline/summary.json`, `semdiff.csv`, `final/summary.json` and `final/semdiff.csv` record the diagnostics. Fresh full-TU receipts are under `baseline/` and `final/`. A nonzero try exit for a mixed TU is expected. Zoom remains DIFF in the proposed font TU.
* `history.json` lists the per-VA searches of research, candidates and docs. I used the round 3 and 4 r3e reports, results and improved sources. `queue.csv` gives the 13 v4 inputs. Byte-equal, alias-only and library rows had no C search to perform. The command was

      python -B tools/permute.py --queue candidates/r5e/queue.csv --root build/r5e --out p --model --jobs 1 --iterations 180 --seconds 65 --patience 70 --seed 515 --keep 3

* `permuter.json` records no new matches. The regmatch1 skips for draw_tri, move_video_view and zoom were followed by directed full-TU searches. Smallleft and present_indexed_frame reached the iteration cap. The rest exhausted the model. `tests/` has 4,384 logged trials including controls, errors and peer rejections. Those searches used the project compiler and GateComparison with existing peer protection. There were 49 invalid step declarations and 32 invalid new_top declarations in the first zoom and positioning sets. The later sets included corrected versions. Errors and peer losses received no scores. The logs keep the negative results.
* The lane scratch directory and both mirrors were removed after verification. All evidence needed for the proposed change is under `candidates/r5e/`. No live source, ledger, inventory, configuration or project tool was edited by this lane.

The final TU and trace commands, with paths relative to the project root, were

    python -B tools/try.py candidates/r5e/gf_text.c --tu src/main/gf_text.c --scratch build/r5e/s --json --at gf_text_smallleft_=00415bd8 --at gf_text_bigleft_zoom_=00415d8c
    python -B tools/wcctrace.py candidates/r5e/gf_text.c gf_text_smallleft_ --tu src/main/gf_text.c --out candidates/r5e/traces/00415bd8o --scratch build/r5e/t --full
