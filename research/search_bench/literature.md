# What published work already settles (read 2026-12-16)

Numbers are from the papers' own tables; "here" is our planted benchmark (21 functions, 2 seeds, 4,000 versions, `shape_2026-12-16.jsonl`).

| Question | Literature | Here | Decision |
|---|---|---|---|
| Shape of the grid | Dorronsoro, Alba, Giacobini, Tomassini 2004 (400 cells): hit rate square / 10x40-type / 4x100 = 57 / 58 / 61 % (MMDP), 85 / 88 / 94 % (ECC), 100 % each (P-PEAKS); narrow needs 4 to 40 % more generations | 96 cells: 37 / 36 / 35 / 34 of 42 from 12x8 to 96x1; narrow needs 26 to 46 % more versions | a few points at most; do not tune it |
| One large or many small populations | Cantu-Paz and Goldberg 2003 (theory, separable functions, no mutation): one large run is better on difficult problems; small runs win on short ones or at saturation | one cell (climbing) 36 of 42 with 0.30 of the versions of 12x8; 24x16 only 10 of 42 | depends on difficulty, so do not fix a size |
| Choosing a size | Guijt et al. 2022 and other GOMEA work: interleaved runs with growing sizes, no significant loss against a tuned size | `Growing` in tools/forms.py, under test | start at one cell, restart four times larger when stuck |
| Update order | same 2004 paper: asynchronous updates need fewer generations but solve fewer hard cases (MMDP 23 to 36 % against 57 to 61 %) | ours is asynchronous | keep; larger restarts compensate |
| Equal scores | Schulte et al. (BED): neutral changes are known to help the search | accepted since the first version | keep |
| Selection | BED: lexicase beats tournament on best fitness and diversity, on the same problem as ours | bsearch.py uses it, the template search does not | test |
| Where to mutate | BED: 3/4 of mutations aim at statements whose bytes differ | not done | test |
| Parameters of BED | population 1,024, 2^17 evaluations, crossover 1/4 | crossover .6 | test .25 |
| Linkage learning for orders | Guijt et al. 2022: clear on artificial problems, much less on real ones; random keys keep relative order only | order.py computes the order | do not build it |

Not proved by these papers: anything about this compiler, or about templates. BED worked on small teaching programs; most runs ended below 100 % similarity after 131,072 evaluations.

## Conclusions for the search (2026-12-16)
1. Population: 4x4, four neighbours, one child per turn. With 16 workers in flight it solved 25 of 27 against 22 for 12x8 (`lag_2026-12-16.jsonl`). One cell alone is as fast when results return at once. 256x16 needed 74,737 and
   97,198 versions where one cell needed 13,894 and 1,112, and failed once at 100,000 (`big_2026-12-16.jsonl`, stopped early). Growing restarts gave nothing.
2. When the answer is in the template, the search finds it in about 1,000 to 4,000 versions. An open function that does not close after 50,000 is missing an alternative. More search does not help it.
3. False summits: versions that score well and are wrong programs. Two in the first twelve functions of the sweep: parse_command_line_ 10 -> 5 wrote through an unset pointer (the check took `*p = x` for a write to p),
   profile_display_ 71 -> 19 used one variable for two. The check is fixed; one home of ours that stands for two of the original costs extra now.
4. Parameters on 4x4, 16 workers in flight, 27 cases (`ops_2026-12-16.jsonl`): base 25 solved; no crossover 19 (2 better, 15 worse, p = 0.002); crossover .25 24, .9 24; half the mutations 25, double 23; keys crossed one by one 24;
   fitness of bsearch.py 24 (0 better, 6 worse, p = 0.031), old slot count 24 (0 better, 7 worse, p = 0.016). So crossover and the new fitness earn their place, the rates hardly matter.
5. Drafts get lost. best_bodies.py looked in fixed folders, and renamed globals make old files fail to compile. `--deep` scans all; tpath_alien_ 18 -> 6, profile_display_ 71 -> 25, DAMP_ControlSnowBoard_ 1,219 -> 235, calc_camera_
   109 -> 90, STREAM_DrawClippedTri_ 64,939 -> 6,104. STREAM_init_ 752 -> 22 needed five renames by hand.

6. Held-back functions, never used for tuning, 6,000 versions, 22 cases with 2 seeds (`held_2026-12-16.jsonl`, `held_nolag_2026-12-16.jsonl`). One batch at a time: new engine 40 of 44 solved, engine of 48fb2c4 35 of 44, the new one with
   0.21 of the versions. 16 batches in flight, as the old tool really worked with its 8 processes of 240 versions: 38 against 3; 12x8 cells 25. Two runs of the old engine (FALL3D_RenderLandscape_) never compiled a version and count as unsolved.
   This says how fast the engine finds an answer that the template contains. It says nothing about open functions, whose template may not contain it.

## Files
planted.py makes the cases (compiled output of a known choice is the target), split.py the tuning and held-back sets, evolve.py runs and compares settings, guidance.py measures how often a fitness sees one undone wrong step,
undo.py measures whether the edits of bsearch.py can take back their own steps. forms_before.py is the template search of commit 48fb2c4 as a baseline. Tests: tools/test_forms.py (`--sabotage` plants 19 bugs and checks that a test
fails for each) and tools/test_bsearch.py.
