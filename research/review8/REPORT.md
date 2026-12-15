# Method review (2026-12-15)

Question: what would finish the remaining functions faster than AI lanes plus a slow permuter?

## Where the time went

- Rounds 5 to 7 cost about USD 129 for 8 published functions. Most lane time went into compiling hand-written
  variants one at a time and reading diffs.
- `tools/cc.py` spends about 0.24 s of each 0.33 s compile re-hashing the toolchain and ~475 headers. The compiler
  itself needs about 0.09 s, even for a 100 KB TU.
- The old permuter compiled one variant per process. It covered a few thousand variants per function, sampled from
  about 35 edit kinds.

## What the remaining mismatches are

`build/p4/xbuild.py` compared every function across MDKD3D, MDK95 and MDK3DFX with relocations masked. Of the STRICT
functions, 904 have an identical body in MDK3DFX and 834 in MDK95, although those programs link different code
around them. Register and stack choices are therefore almost always local to the function. A near miss normally
means that our source for that one function is spelled differently from the original, not that context is missing.
The known exceptions are Q11 (`setup_one_ob_`, whose natural source matches both MDK95 and MDK3DFX exactly) and
the -d2 case in tr_alcmd.c.

## What other projects show

Read through the GitHub API only; nothing was downloaded or run. Claims marked (SR) are self-reported.

| Project | Compiler | Useful here |
|---|---|---|
| matteo-pacini/theme-hospital-decomp | Watcom 10.6 | Beam search over source edits (`tools/variants.py`); traced stack-slot rule: names collected newest first, then an unstable shell sort by size. 53 functions ended as assembly stand-ins, which we do not allow |
| ayrtondenner/ReverseApoc | Watcom 10.6 | AI near-miss runs: 36 sessions, 0 exact. A 600-compile rewrite search on 5 rows: 0 exact |
| WildPress/vibesynd | Watcom 9.5b | Per-function flag sweeps and register renaming gave nothing. 20,000 variants left one function at 50/56 bytes |
| Wyrelade/KKND-Decomp | Open Watcom, patched | Compiler replacement costs matches; we already have the real compiler |
| MeowMuhMuhCow/byte-exact-decomp-toolkit | Watcom 10.6 | Hooks `GiveBestReg` in an emulator and forces decisions, to see if any allocator choice reaches 0 diff (SR) |
| malespiaut/matching-decomp | Watcom 11.0 | Independently reports the build-path effect we pinned in D42 (SR) |
| isledecomp/isle, reprobit | MSVC 4.2 | "Entropy" builds and costed interventions. Last 2 functions are disclosed byte exceptions |
| NitrosGits/Lemmings-For-Windows-95 | MSVC 2.2 | Declaration and padding sweeps. Padding is steering under our rules, so not adopted |
| Console projects (SM64, Zelda, Melee) | IDO, MWCC | Allocator debuggers, similarity search over solved functions, short AI attempts with a strict diff |

The searches above were small: 600 to 20,000 variants. None of these projects reports batching many variants into
one compile. The two null results on near misses (ReverseApoc, vibesynd) are at the scale our old permuter had.

Tools checked and not adopted, because they duplicate what we have: objdiff, reccmp, decomp-permuter, rebrew, m2c,
decomp.me. No published method inverts a register allocator, and the LLM decompilation papers do not report
byte-exact results for an optimizing compiler of this age.

The first Open Watcom check-in (open-watcom-v2 commit 6b9cb44) is close to 11.0c and is a readable model for
regalloc.c, regsave.c, temps.c and x86temps.c. Use it to explain traces. It is not proof for 11.0.

## New method: batched source search

`tools/bsearch.py` appends 120 renamed copies of one function, each with one more edit, to the unmodified TU and
compiles them together. Each copy is compared to the original with relocations masked. A beam search keeps the best
distinct objects. Any copy with no differing byte is rebuilt alone in the real TU through `gate.rebuild`, with all
accepted functions in that TU required to stay STRICT. `tools/bsearch_min.py` then removes every edit the match does
not need. Publication is unchanged: a person or agent rewrites the reduced change naturally, and `promote.py` decides.

Measured rate: about 3,000 variants per second on this machine (32 threads), against about 3 per second for one
`cc.compile_one` loop.

## Results after the first day

| Step | Result | Cost |
|---|---|---|
| Search over 43 near misses, about 5 minutes each | 9 byte-exact, 15 more at less than half their score | CPU only |
| 10 rebuild lanes (missing logic, types, branches) | scores down by 2 to 40 times, for example tmove_damp 5290 to 398 after search | USD 3 to 7 each |
| 3 near-miss lanes with the search's stalled states | 2 STRICT (arena_aliens, DRAW_objects), 10 better starts | USD 10.76 |
| r8dot, one systematic question | the inasm_ finding: 22 functions, 19 KB | USD 4.57 |

Rounds 6 and 7 together added 2 functions and about 1,800 B. This round added 11 functions and 8,276 B so far, and the
inline routine finding is worth more than either. Lesson: the search shows quickly which functions do *not* give way,
and what those have in common is the next question to put to a lane.
