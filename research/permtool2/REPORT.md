# Permuter throughput and coverage

## Verified results

On the historical ALIEN_Strafe_ source, 96 trials with seed 4404 took 27.926 s before and 5.977 s after, **3.44 to 16.06 trials/s (4.67x)**. The original used four workers and the final run allocated 24. A single target submits at most eight builds at once. The rate divides proposed builds including duplicates and rejects by search_seconds, which includes the control and preparation and excludes final review and global setup. Intermediate control fast/ used the old edit sequence with the new compiler path and 23 workers. Its 96 ordered source and object keys matched the original sequence exactly at 13.61 trials/s. The expanded generator changes the sequence. These are individual wall-clock observations under variable host load.

The queue used 22 shared workers after a 24.8% startup load sample. Each row received 60 seconds. Times run from that row's search start through first scored STRICT trial. All three top candidates passed fresh gate replay. The sources came from 084193a, parent of queue 4 commit 6a5e475 (ffffad9~3 at lane start). Headers and symbol context were from the working checkout.

| Public | Initial differing bytes | First trial | Seconds | Binding | Evidence |
|---|---:|---:|---:|---|---|
| ALIEN_Strafe_ | 5 | 47 | 4.821 | pending-binding | q43/q000 |
| SndPlay_ | 10 | 12 | 2.069 | closed | q43/q001 |
| create_sample_buffer_ | 17 | 39 | 3.774 | closed | q43/q002 |

All hits involved declaration order. The first also used splitting and the third involved an if-scope edit. See each directory's summary.json, best0.diff, trials.jsonl and review/receipt.json. Only STRICT is counted. No result was promoted.

### Initial applicable edits

Counts compare catalogues on identical working sources. The new totals are distinct edited sources for these six. The short queue used 24 workers and ran 12 proposals per row including composed edits, with zero compiler errors.

| Public | Before | After | Added examples | Best verdict |
|---|---:|---:|---|---|
| draw_color_test_ | 1 | 6 | split, increment, comparison | DIFF |
| _window_proc@16 | 0 | 8 | merge, reorder, expand update, swap | DIFF |
| joy_axis_ | 0 | 5 | merge, reorder, comparison, temporary | STRICT pending-binding |
| mouse_axis_ | 0 | 5 | merge, reorder, comparison, temporary | STRICT pending-binding |
| CHUNK_GetBlit_ | 7 | 10 | narrow scope, swap updates | DIFF |
| password_shift_ | 2 | 4 | expand update, swap updates | DIFF |

Both axes matched on trial 4 by moving the uninitialized x before the initialized y. Both passed fresh replay. Inspect fix/q002 and fix/q003. The directed incidental control searched joy_axis edits while scoring joy_button_row_ as the target. That target stayed DIFF, and peer3/summary.json recorded joy_axis_ on trial 4. peer3/hit4.diff and fix/q002/best0.diff have identical SHA-256. No spontaneous incidental hits appeared in the six-row run.

## Implementation and negative results

* Queue controllers share a bounded compilation pool including controls and replays. The default uses three quarters of logical CPUs capped by estimated idle capacity less two, minimum one. Sampling happens at startup. The row deadline stops new batches. In-flight work drains and replay can extend elapsed time.
* cc.compile_one creates private scratch for each call. The new tools/permute_build.py mirrors the locked base Watcom invocation with per-slot directories for proposals. Controls and gate replay still use project drivers. The per-function preprocessing probe requires the same normalized object key as the control. Only unchanged plain declaration line permutations in a verified prefix reuse it. The final rate run reused 5/96, queue 4 reused 3/48, 6/16 and 22/40 respectively. draw_color_test_ had no eligible plain prefix and compiled normally. A regression test caught a prefix check extending into a macro-bearing return statement. The check now ends at the last plain declaration.
* A first six-row run rejected every CHUNK_GetBlit_ trial for lost CHUNK_Setup_. check.py reproduced different object keys for unchanged chunks.c with a 38-character working directory (d6c2b1be) versus 39 through 44 (c8f56d3c). Worker paths now mirror canonical scratch length. The equal-length run names six and fix allow comparison. The final fix/q004 had no rejections. The compiler's internal cause is unknown.
* Whole-object duplicate results reuse the full verdict. New unclaimed, unheld STRICT peers are recorded after baseline protection. q43/q001 trial 1 lost SoundInit_ and was rejected. Three distinct objects were rejected there. Incidental diffs need independent review unless also the replayed winner.
* The old four-worker assertion was obsolete. The opt-in fixture initially failed with E1019 from a duplicate hotspot_struct definition. The test adapts its scratch source when the current header already defines it. Final fast checks passed 20 with one opt-in skip. All 21 passed with integration enabled, including seeded one- and four-worker runs. git diff --check was clean.

## Reproduction from repository root

Use fresh output names on rerun. before.py writes both pre-fix C files from git show and copies adjacent headers before invoking the saved old.py and original permute_edits.py. wins.csv points to those sources. six.csv selects the six named rows from research/perm5/queue.csv. The live queue and its copy were untouched.

~~~powershell
python -B build/pt2/before.py build/pt2/tr_alops.c ALIEN_Strafe_ --tu src/main/tr_alops.c --seed 4404 --iterations 96 --jobs 4 --out before
python -B tools/permute.py build/pt2/tr_alops.c ALIEN_Strafe_ --tu src/main/tr_alops.c --seed 4404 --iterations 96 --root build/pt2 --out rate3
python -B tools/permute.py --queue build/pt2/wins.csv --seconds 60 --seed 4404 --stop --root build/pt2 --out q43
python -B tools/permute.py --queue build/pt2/six.csv --seconds 30 --iterations 12 --seed 4404 --root build/pt2 --out fix
python -B tools/permute.py src/main/optjoy.c joy_button_row_ --function joy_axis --tu src/main/optjoy.c --iterations 5 --seed 4404 --root build/pt2 --out peer3
python -B build/pt2/count.py
python -B build/pt2/metrics.py
python -B tools/test_permute.py
$env:PERMUTE_INTEGRATION='1'
$env:PERMUTE_TEST_ROOT='build/pt2'
python -B tools/test_permute.py
~~~

coverage.json has per-kind additions. metrics.json includes path, timing, load, trial counts, closures and control evidence. Its final rates entry is rate3. Earlier after and rate runs precede the path correction.

## Interpretation and next steps

Supported hypothesis. The paired sequence suggests compiler setup reuse and concurrency explain much of the gain. Their separate contributions were not isolated. The low reuse count limits what can be inferred about preprocessing alone.

Open questions. The text recognizers cannot prove independence, alias safety, lifetime or arithmetic equivalence. The four short DIFF runs do not establish exhaustion. Review the two axis diffs and bindings independently, then try longer budgets for those four. A broader preprocessing cache would need evidence across macros and line-sensitive code. Higher sustained utilization on other queues remains unmeasured.
