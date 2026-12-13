# Permuter queue 5

Queue 5 used the canonical post-queue-4 source state and fixed seed `5505`. The local runner copy and all generated run data are under `build/perm5/`; canonical sources and tools were not changed. The queue is recorded in `queue.csv`, with per-target outcomes in `results.csv`.

## Results

- Strict function matches: **0 functions, 0 bytes**. No candidate passed byte-exact extent comparison, so no promotion dry runs or diffs were produced.
- All 58 queue rows were processed in order. Thirty five targets completed a search, four other targets were found outside the 65–300 byte window on their current baseline and halted/excluded, and 19 could not enter a search because a mutation guard rejected the body or the target was missing/unplaced.
- No exact matches were found. Closest searches: `alien_target_fire_` at `00461024` ended 6 bytes off; `gf_text_bigleft_` at `00415a20` and `draw_text_` at `00415bd8` ended 24 bytes off. These are near misses, not matches.
- The three queue-4 carryovers were addressed first: `STREAMER_Update_` was rejected by the mutation guard; `draw_color_test_` and `_window_proc@16` completed with no exact match.
- The measured search time in summaries totals about 10,159 seconds (2 h 49 min). Individual searches remained within the 15 minute cap. The three functions over 4 KB were left to the end; two were unplaced, while `STREAM_DrawClippedTri_` completed a 3 minute search without a match.
- The stale blocker estimates were not used as proof of eligibility: `results.csv` records the measured baseline differences and notes rows whose current extent fell outside the requested window.


