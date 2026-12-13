# Permuter v3 validation

## Verified live results

**YIELD: 0 functions, 0 bytes.** Only new, peer-safe STRICT extents with fresh receipts count. The two published axes were already STRICT at trial zero and are excluded. Historical controls, diagnostic labels, side experiments and fixtures are also excluded. Nothing was promoted, committed or published.

The default mixed campaign read all 58 rows from `research/perm5/queue.csv`, seed 5505. Startup measured 39.0% load and selected 17 compiler workers on 32 logical CPUs. The 60-minute deadline governed new work. The queue clock stopped at 3623.062 s including drain and final replay. There were 63,658 proposals (63,716 control and candidate builds), 9,816 object keys summed by row and 35 lower best scores. 58 rows passed fresh review. Final stop reasons were 47 deadline, 9 exhausted, 2 baseline. The iteration totals exclude preprocessing probes, confirmation and final replay. No CPU-hour rate is inferred.

The campaign retained **276 files, 27,084,848 bytes**, including the top-level summary. The largest row retained 5 files. Counts are regular files and logical lengths below `hour/` after exit. No per-trial source, header or object files remain. See [validation.json](validation.json) for totals, [rows.csv](rows.csv) for every row, and [hour/summary.json](hour/summary.json) for residue details. No new target or incidental match was confirmed.

The scheduler handed a controller to another row 735 times on stagnation and 31 times at a slice deadline. The search issued 13,331 declaration orders, 13 scope moves, 1,885 other singles and 48,429 random proposals. It counted 53,865 duplicate objects, 718 rejected objects and 35 failed compilations. All compile failures came from singles (2) or random proposals (33). For example, q057 trial 428 left flags and count undeclared. No declaration enumeration or deterministic scope proposal failed compilation. Every row had distinct trial source hashes. A lower score did not convert to a new STRICT result.

## Historical controls

Both versions used seed 4404 and identical source and adjacent header hashes per target. The pre-fix inputs were extracted with `git show 084193a:src/main/tr_alops.c`, the corresponding `src/share/winsound.c`, and `git show 456092a:src/main/optjoy.c` and `optmouse.c`. The latter revision immediately precedes the published axis fixes. See [historical.json](historical.json) and `hist/q000` through `q004`. All five first hits were single declaration-order factors, freshly confirmed and replayed. Each minimisation therefore had one indispensable factor.

| Public | v2 first | v3 first | v2 total | v3 total | Binding |
|---|---:|---:|---:|---:|---|
| ALIEN_Strafe_ | 47 | 8 | 49 | 9 | pending |
| SndPlay_ | 12 | 5 | 17 | 6 | closed |
| create_sample_buffer_ | 39 | 14 | 41 | 17 | closed |
| joy_axis_ | 4 | 1 | 13 | 2 | pending |
| mouse_axis_ | 4 | 1 | 13 | 2 | pending |

"First" is the 1-based candidate compile ordinal, including earlier duplicates and rejects. Across five historical controls the sum fell from 106 to 29. "Total" is `counts.compiles`, including control and drained batches. For example, the sample-buffer match was proposal 14 in a batch ending at 16. The v2 axis controls used 12 trials without early stopping. The first-hit comparison avoids credit for that difference. The old runs are `build/pt2/q43` and `build/pt2/fix`. The initial v3 pilot spent 13 compiles on SndPlay_ despite hitting on trial five. Serializing the first eight declaration orders reduced this to six including the baseline.

## Classification checks

* All three historical queue 4 rows have a bijective stack permutation. ALIEN_Strafe_ exchanges EBP-0x24 and EBP-0x2c. SndPlay_ also changes registers. Both historical axes first switch between EBX and EBP-0x10 at offset 30 with reordered mnemonics. The live inventory classified 48 as insert/delete, six as reorder, one as stack-home, one as operand and two as baseline STRICT.
* The three largest structural controls, DAMP_ControlSnowBoard_, draw_damp_ and STREAM_DrawClippedTri_, had respectively -52, +20 and +40 byte length deltas and 1,050, 1,298 and 1,265 aligned mnemonics. See `check/q055` through `q057`. A reordered instruction multiset and a consistent register mapping are separately covered by unit tests. No live row was an effective match.
* [relocs.json](relocs.json) records five Watcom controls. A private copy of the binding context omitted four external symbols while rebuilding the pre-fix winsound.c. All five affected rows diagnosed relocation and stayed RELOC_NORMALIZED. This was an artificial negative control. No canonical input changed. The unmodified-context dsb_volume_ relocation DIFF is in [control.json](control.json).
* The first pass lacked CSV placement hints and failed on CHUNK_RunStreamer_ and convert_palette_rgb565_. It was interrupted and excluded. After adding explicit row VAs and the movie TU's reviewed MSVC 4.2 profile, the one-trial preflight completed all 58 rows. Existing source aliases in mac_names.h resolved four public names. Local define/undef directives are allowed, while conditional compilation and volatile bodies remain outside the automatic recognizer.

## Scoped choices and open questions

The [worked sidecar](delay.json) uses the pre-fix `delayPoly_` from `f69dde1^`. The first draft required splitPoly_, which was not a baseline STRICT peer. The tool rejected that plan. The final example requires ENDLEV_Run_ and protects every other baseline STRICT peer. Changing the comparison literal from 0 to 0.0 took a 44-byte DIFF to a 72-byte STRICT result pending binding. A paired assignment spelling also matched. The first, smaller choice was replayed. See `example/hit1.diff` and the [guide](../../docs/permuter_draft.md).

During the mixed campaign, declaration order lowered alien_target_fire_ from 80 to six differing bytes. A separate fresh gate inspection confirmed a two-home exchange between EBP-0x1c and EBP-0x20, with zero peer penalty. See [near.json](near.json). Twelve additional choice-only trials outside the campaign tried four ideas with three products each. Moving the loop temporary, moving declarations across five-name windows and introducing initializers tied score 78. Struct grouping scored 156. None was STRICT. See the `scope`, `across`, `inits` and `pair` summaries and corresponding JSON plans.

**Supported interpretation.** Small declaration orders consistently helped the five selected historical cases. Their selection makes them poor evidence for live yield. The 48 structural rows also differ substantially from those controls. Source priority uses operand width, address exposure, register hints and first use as heuristics. The first mismatch does not uniquely identify a source name. Exhaustion in the random stage means a sampling batch found no new admissible text. The deterministic stage enumerates recognized contiguous groups, with sliding windows in longer groups. Timing, patience and explicit caps can end search earlier.

**Next steps.** Investigate the two-home near-miss with stack-slot tracing and a reviewed mapping of temporary IDs. For structural rows, test scoped helper/caller hypotheses against protected peers. Current evidence does not establish that extending random walks will close them. No claim of semantic equivalence follows from an edit or a lower score.

## Reproduction and cleanup

Run from the repository root with fresh output names on repeat. Extract the baseline sources above as raw bytes. The five historical rows use [wins.csv](wins.csv). The 60-minute run used the default pipeline without sidecars. [pipeline.csv](pipeline.csv) records the loaded file hashes. Subsequent changes extended variable-width minimisation and added optional `--choices-only` for separate reasoning-lane experiments. Neither changes the default proposal sequence. The new minimiser is covered by offset, dependency and already-confirmed subset tests.

~~~powershell
python -B tools/permute.py --queue build/pt3/wins.csv --seconds 60 --seed 4404 --root build/pt3 --out hist
python -B tools/permute.py --queue research/perm5/queue.csv --iterations 1 --seconds 60 --root build/pt3 --out check
python -B tools/permute.py --queue research/perm5/queue.csv --minutes 60 --seconds 120 --seed 5505 --root build/pt3 --out hour
python -B tools/permute.py build/pt3/endlev.c delayPoly_ --tu src/main/endlev.c --choices build/pt3/delay.json --root build/pt3 --out example --iterations 8
python -B tools/permute.py src/main/tr_alops.c alien_target_fire_ --tu src/main/tr_alops.c --at alien_target_fire_=00461024 --find --choices build/pt3/scope.json --choices-only --root build/pt3 --out scope --jobs 2
$env:PERMUTE_TEST_ROOT='build/pt3'
python -B tools/test_permute.py
$env:PERMUTE_INTEGRATION='1'
python -B tools/test_permute.py
python -B tools/permute.py --clean build/pt2
python -B tools/permute.py --clean build/pt3
~~~

Fast tests passed 29 with two opt-in skips. Integration passed all 31 including one- and four-worker deterministic replay. The 200-trial check left three files totaling 83,306 bytes in the last run. The separate 200-trial disk test checked at most 50 files, at most three ranked diffs and no source or object remnants. Temporary directories release compiler files before scoring and also on exception unwinding. Forced termination can require `--clean`. Use it on stale runs only. Both scratch trees were pruned, preserving summaries, compact trial logs, ranked diffs, hit evidence and report data. Legacy hit receipts were matched by exact source SHA-256 or freshly rebuilt before deleting old scratch. Historical scratch source paths in summaries need re-extraction for reruns. The active build/perm5 tree was never accessed.
