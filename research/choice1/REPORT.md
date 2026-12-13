# Scoped choices for 20 near misses

## Verified results

Two function-level STRICT matches cover 608 bytes. Neither has been promoted. The 20 targets include the requested ten and the next ten positive score_after entries through the tie at 512. The next untested target is do_bullet_camera_ at 527.

* alien_target_fire_ (448 bytes, run 33 trial 19) moves rate after vpns and uses dvpn to hold the selected angle. The replay has 33 protected peers. Closure is pending-binding. Investigate binding before object certification.
* draw_color_test_ (160 bytes, run 1 trial 100) changes local order, initializes x before first, and advances the coordinates before the counters in both loops. Four protected peers remain STRICT. Closure is closed.

The two .diff files and matching .receipt.json files are copies from the confirmed runs. A separate Watcom rebuild of every subset of each winning combination found only the two full combinations STRICT. All 18 proper subsets differed and all protected peers stayed STRICT. This establishes minimality at the selected span level. See audit.json. No claim of whole-object identity or behavioral equivalence for any near miss.

results.csv separates canonical baseline, prior v3 score from research/permtool3/rows.csv, scoped minimum including baseline, and combined minimum. Trial zero means the baseline held. Five targets improve on v3 including the two hits. runs.csv covers 33 distinct pool runs, 2,413 reported compiles, 1,880 duplicates, 89 rejections, 47 filtered cases and 21 compile errors. Counts can overlap. No retained sidecar produced compile errors. Run 16b inadvertently had five local alternatives. Run 16c reduced that to four, added alignment expressions and reproduced 240. All 20 final files meet the span and alternative limits.

## Evidence and reproduction

From the repository root, use tu, target, va and sidecar from results.csv and a new output directory for reproduction. The pool size was selected automatically.

    python -B tools/permute.py <tu> <target> --tu <tu> --at <target>=<va> --find --choices candidates/choice1/<sidecar> --choices-only --iterations 1024 --choice-cap 1024 --patience 1024 --root build/choice1 --out <new-run>

The following local commands produced the evidence under build/choice1. The numbered text files show oracle instructions on the left and masked candidate instructions on the right. Masked addresses in shifted code are diagnostic only. The comparison reports and replay receipts determine STRICT.

    python -B build/choice1/h.py 33 27 45 49 38 11 16 1 13 0 12 5 8 39 34 24 2 32 46 29
    python -B build/choice1/audit.py
    python -B build/choice1/collect.py
    python -B tools/permute.py --clean build/choice1

Each run directory holds summary.json, trials.jsonl and the corresponding choices.json. The collector checked trial source hashes where recorded against the archived options. The audit checked the winning source hashes and each receipt's target and protected peer status, extent and address against the rebuild.

## Instruction evidence and hypotheses tested

Offsets are hexadecimal from the baseline function. The stated differences were observed. The C explanations are hypotheses about code generation, not recovered original spellings.

* alien_target_fire_ at +4e swaps angle slots. At +b9 the oracle loads and stores the indexed angle through the FPU. The local and assignment edits together reproduce both.
* restoreWorld_ (SAVE_ReadTravData) branches to a shifted destination at +10e. The fan and bullet loops around +4e5 still allocate cursors differently after declaration reordering.
* gf_text_bigleft_ branches differently at +1a. The +38 glyph lookup has a separate scaled address calculation. Metric, pointer and index forms failed to reproduce it.
* draw_text_ has shifted argument slots at +e and different highlight registers near +75. Combining local, glyph metric and lookup changes reached 598. Neither text function beat v3.
* muse5_plane_ diverges at the +1b branch. Reordering camera and animation state assignments tied v3.
* CHUNK_GetBlit_ branches at +1d and reloads the cache at +1f where the oracle copies a register. Caching, dimension order and count updates did not help. Some variants disturbed CHUNK_UnInit_. Run 11b had six invalid else combinations. The final guard and store choices exclude incompatible combinations.
* arena_parse_world_ spills outputs differently at +8 and reverses the names test at +1d. Pairing counts with pointers and using the zero-first conditional helped. The best extent is 258 bytes versus 259 at baseline. Run 16 had 15 errors with undeclared NULL.
* draw_color_test_ swaps loop slots around +22. Both coordinate updates and initialization order mattered alongside declarations.
* convert_palette_rgb565_ shifts the brightness value in a different register at +63. Changing level initialization, increment order and mask expressions did not help.
* STREAMER_Update_ diverges around the transformPoint arguments at +31. Loop and point-copy forms did not recover the induction registers.
* password_shift_ spills length and source differently at +9. Reverse reads and end pointers helped against baseline only. Character signedness needs independent semantic support.
* trun_pickup_ exchanges dx and dy homes at the +1a3 sincos_deg call. Declaration and animation ordering did not resolve it or the later flag differences.
* ENDLEV_Init_ differs at +1f4 in the EndPoly free-list links. Index, cursor and terminal null forms failed. Tail indexing assumes a nonempty pool.
* FALL3D_FadeToBlack_ reserves four fewer bytes at +6. FALL3D_FadeToWhite_ first diverges at +1f. Around +2f and +3f respectively the oracle stages a conversion while the candidate calls fall_round. Temporary and clamp variants helped slightly. Investigate the shared conversion definition next.
* saveGame_ (SAVE_RecordGame) exchanges name and thumbnail registers at +b. Copying cipher fields helped. The oracle comparison with 3 near +44 before PK_THMB remains unexplained. Look for an actual game-state condition in related save paths.
* CHUNK_SpawnStreamer_ lacks an apparent 0x600 copy near +15a after STREAMER_AddSection. Stream capture and bounding-box copies failed. The apparent same-address copy needs alias evidence.
* _window_proc@16 differs near +183 in mouse coordinate extraction and SetCursorPos arguments. Cast and temporary variants failed. Some affected init_instance_.
* mat3_mul_vec_ reserves 12 bytes at +3, unlike the oracle. Staging products and changing output assignments did not recover the x87 sequence.
* backdrop_setup_ differs near +143 and +149 in the final null argument to Lock. Receiver and check variants did not recover the register push.

## Tool finding

tools/permute_plan.py line 130 matches the suffix x = x; in out->x = x; as a self-assignment. Run 32 filtered 16 combinations. Run 32b used distinct accumulator names and had no filtered combinations, still scoring 511. Add a member-assignment regression case and distinguish member access from bare identifiers. No tool or canonical source edits were made.
