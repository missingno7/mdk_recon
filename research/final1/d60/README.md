# D60 (proposal, needs the owner's decision): a held movie entry whose bytes match inside a matching unit

**Entry:** 00485ba0..00485bb9 (25 bytes), `movie_timer_elapsed` in src/movie/mve_setup.c: if the movie clock runs,
`timeGetTime()` plus the clock deadline, else 0 (`cmp [movie_timer_started],0 / je / call [timeGetTime] / add eax,
[movie_clock_deadline] / ret / xor eax,eax / ret`). Nothing in MDK calls it, so the inventory holds it (not eligible),
and no public reconstruction of the library has a separate function for it, so D46 cannot review it.

**Evidence that it is one function with exactly this extent** (try_msvc42.json, the ledger's msvc42 profile):
- Compiled from mve_setup.c, its bytes and both references (movie_timer_started, movie_clock_deadline; the IAT slot
  of timeGetTime) equal the image at 00485ba0; the gate's only remark is "boundary needs review".
- Every other function of mve_setup.c is STRICT at consecutive addresses in the same compiled segment: movie_memory
  before it (00485b80), movie_io after it (00485bd0), through movie_program_vga; with D46a, movie_io_buffer and
  movie_set_default_vga_timing too. MSVC 4.2 /Gy pads each function to 16 bytes; the gap 00485bb9..00485bc0 is that
  padding, and the lone `ret` at 00485bc0 is `movie_timer_noop`, also compiled at that offset.
- So the object places this function where the image has it, between two proven neighbours, with the compiler's own
  alignment: the extent is fixed by the unit, not by the function's own bytes.

**What it would change:** like D51 (named, re-checked, unit-bound review of uncalled game functions), a named entry
for this one third-party address, granted only to `_movie_timer_elapsed` in src/movie/mve_setup.c, re-checked on
every run (held, uncalled, third-party, `ret` end, both neighbours STRICT in the same unit). Starts, ends and the
denominator unchanged. Result: +1 STRICT (25 B); third-party MVE 64 of 64.

**Not proposed:** an entry for 00485bc0 (one byte, listed as an unknown span, not an inventory function).
