# Blind restarts on the nine hardest open functions (2026-12-18)

Method (tools/blind.py): a Codex worker (gpt-6.3-astra, high) gets the unit with the body removed (and macros only that body used),
the original instructions (packet.code) and the PS1 locals, and has 30 scored compiles. Two arms, never merged, one worker each:
**fresh** writes the whole body from scratch; **simp** gets the present draft and rewrites it as the simplest natural C, checking
calls, fields and constants first. Then tools/round.py searched from each arm's first try and best text (about 5,000 to 140,000
variants each). All 17 worker sessions passed the rollout audit (no read of src/ bodies, build/best, research drafts).
Scores are tools/bsearch_try.py scores (0 = exact); "stored" is the best body in build/best/index.json.

| Function | stored | fresh 1st → worker → search | simp 1st → worker → search | outcome |
|---|---:|---|---|---|
| parse_command_line_ | 207-class | 207 → **0** (try 9) | — | **STRICT, published (27c1b97)** |
| write_palette_ | 12 | 412 → 412 → 18 | 766 → 412 → 77 | stored stays |
| STREAM_init_ | 22 | 1,048 → 136 → 84 | 2,536 → 504 → 408 | stored stays |
| calc_camera_ | 90 | 4,702 → 163 → 143 | 6,307 → 4,159 → 2,008 | stored stays |
| traversal_load_ | 97 | 3,447 → 1,243 → 1,236 | 9,789 → 165 → (search did not start) | stored stays |
| set_palette_range_ | 206 | 697 → 374 → 275 | 434 → 374 → 246 | stored stays |
| DAMP_ControlSnowBoard_ | 235 | 4,296 → 2,232 → 1,600 | 11,437 → 3,560 → 2,408 | stored stays |
| check_connect_ | 342 | 28,470 → 5,888 → 5,799 | 7,781 → 862 → 862 | stored stays |
| set_test_camera_ | — | 3,399 → 1,659 | 2,968 → 2,055 | no stored body to compare |

Correction: an earlier note called 275 a new best for set_palette_range_; the round compared against its own lane state (312), not
the stored best (206). On one scale the stored body is still best.

## Reading
- One closure in nine, on the smallest function (a 50-byte loop). On the others a fresh draft lands 1.5 to 20 times further away
  than the stored body even after search, and the search moves it little: the gap is structure, not spelling.
- Neither arm dominates. Fresh got closer on write_palette, STREAM_init, calc_camera and the snowboard; simplify on traversal_load and
  check_connect, the two long traversal functions, where rewriting the present draft keeps its structure.
- No useful part to transplant was found by inspection: where a fresh draft differs from the stored body in the regions the stored
  body gets wrong, it is also wrong there (write_palette's frame 0x418 vs 0x41c, set_palette_range's loop shape). Not tested by
  template search; matchkit (lane mk1) now searches from both the stored and the blind bodies.
- Why ai_decomp saw fresh drafts beat old bodies and we do not: (1) selection: their benchmark took past fixes, functions that were
  solvable; ours are the nine that survived many rounds, selected for being hard; (2) our stored bodies are the product of hundreds
  of searched variants, not a first draft; (3) these functions carry real structure questions (frame size, a static buffer,
  inline helpers) that a blind writer cannot see in the instructions alone. Nine functions is too few to generalise either way.
- Cost: 17 workers, 30 compiles each (510 scored compiles), about 2 to 25 minutes per worker; searches about 10 minutes per start.
