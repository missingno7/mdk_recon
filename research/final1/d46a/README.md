# D46a (proposal, not applied): the two remaining MVE entries with a public counterpart

**Asks the owner:** extend D46's boundary review from ten to twelve held third-party entries.

| VA | Bytes | Ours (src/movie/mve_setup.c) | Public counterpart | Agreement |
|---|---:|---|---|---|
| 00485be0 | 24 | `movie_io_buffer` | `MVE_memIO` | hands (pointer, size) to the buffer setter for the input buffer |
| 00485d40 | 37 | `movie_set_default_vga_timing` | `ForceVres350` | the same eight constants 167, 420, 350, 370, 0, 0, 0, 0 |

D46 (approved 2026-12-15) said of these two: they "do [have a counterpart] but are not written yet". They are written
now, as part of mve_setup.c, and compile.

**Evidence (replay.py, in memory, nothing written):** with the two entries passed through
`funcmap.apply_held_reviews` (the unchanged D46 check: still held, uncalled, third-party, recorded `ret` end) the gate
compares both STRICT and closed, and every other function of the unit keeps its class (replay.json).

**What applying it needs** (owner's decision, then the supervisor):
1. Add the two entries of `entries.json` (without the `ours` key) to `config/held_reviews.json`.
2. `test_d46_held_reviews` pins the ten addresses and asserts that 00485be0 and 00485d40 have no `held_evidence`:
   move the two to the accepted set, keep 00485ba0 in the refused set.
3. Regenerate the inventory (`tools/funcmap.py`, `--check`), install it, `tools/promote.py --repin-inventory --publish`,
   then publish the two claims with `tools/pubmk.py` and `tools/promote.py --batch ... --publish`.
Result: +2 STRICT game functions, +61 bytes (third-party MVE 63 of 64, 7,756 of 7,781 B). Starts, ends and the
denominator do not change.

**Why it is not applied here:** the test pins D46 to exactly ten entries and excludes these by address, and the
function inventory is a canonical input. Widening an approved boundary rule is the owner's decision even when the
criterion is the same.

**00485ba0 (25 B) stays held.** `movie_timer_elapsed` (if the timer runs: `timeGetTime()` plus the clock deadline,
otherwise 0) is written in the same unit, but no public reconstruction has a separate function for it, so there is no
independent evidence for its boundary; nothing in MDK calls it. With mve_setup.c otherwise complete, the code between
`movie_memory` (ends 00485b94) and `movie_io` (starts 00485bd0) is exactly this function plus the one-byte
`movie_timer_noop` at 00485bc0 (a lone `c3` that the inventory lists as an unknown span, not as a function) and MSVC's 16-byte alignment fill, which is unit-level evidence that an object
certificate of mve_setup.c would give; the function-level rule has no path for it.
