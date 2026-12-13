# Permuter v4 validation

## Reproduction

Run from the repository root with 64-bit Windows Python, the locked base toolchain and fresh output names. The benchmark input is regenerable. The two queue commands below were separate concurrent runs. The guided run is the requested validation. The campaign run tested an earlier, more permissive proposal filter.

```powershell
python -B -c "import pathlib,subprocess; pathlib.Path('build/pm4/tr_alops.c').write_bytes(subprocess.check_output(['git','show','ed969a3^:src/main/tr_alops.c']))"
python -B tools/permute.py build/pm4/tr_alops.c find_jump_set_ --tu src/main/tr_alops.c --at find_jump_set_=460a6c --root build/pm4 --out v3 --jobs 1 --iterations 256
python -B tools/permute.py build/pm4/tr_alops.c find_jump_set_ --tu src/main/tr_alops.c --at find_jump_set_=460a6c --root build/pm4 --out verified --jobs 1 --iterations 256 --model
python -B tools/permute.py --model --queue build/pm4/run.csv --seconds 24 --minutes 45 --iterations 4096 --jobs 1 --root build/pm4 --out guided
python -B tools/permute.py --model --queue build/pm4/run.csv --seconds 22 --minutes 45 --iterations 4096 --jobs 2 --root build/pm4 --out campaign
$env:PERMUTE_TEST_ROOT='D:\Prog\mdk_recon\build\pm4\tests'
$env:PERMUTE_INTEGRATION='1'
python -B tools/test_permute.py
```

The new direct census reader produced the same 100 rows as run.csv, 74 register and 26 stack. The live exclusion file changes what a rerun can test. Evidence hashes in evidence.json describe the final files. Another lane revised the public model during this work. No model or canonical inputs were edited here.

## Verified benchmark

V3 stopped after the baseline and 256 variants with two different bytes and 256 duplicate objects. Its actual compiles-to-match is unknown. V4 took two search compiles, including the control. Counting the trace and plain control adds two object builds through the hit. Confirmation and final fresh gate replay add two more. Preprocessor-only invocations are outside these counts. See v3/summary.json and verified/summary.json.

At +0xf4 the immediate 0x497423f0 went to EBX instead of ESI. The trace forecast for request 1, IR 100, included extending a lifetime. Moving the count read above the constant store gave STRICT on proposal 1, 696 bytes at 00460a6c with all 34 protected peers intact. The receipt source SHA-256 equals the hash of git show ed969a3:src/main/tr_alops.c. See verified/hit1.diff and verified/hit1.receipt.json. This was a known example from the model report. It is a regression test and contributes no new yield.

## Campaign evidence and negative results

The measured guided window ended at 2,700.05 seconds on 2026-12-13 at 22:30:40 CET. The competing lane published results.csv at 21:54:25. Its 92 VAs matched exactly the set of non-baseline rows. The other eight controls were already STRICT. After the queue drained, a foreground monitor checked for newly eligible rows or changes to the eight sources through the deadline. All 37 checks in window.csv returned 92 excluded, eight unchanged STRICT and zero new. This was 45 minutes of coverage with about nine minutes of active guided search. There were no eligible unresolved functions left to compile. No new yield.

The two negative examples are preserved as gf_rect.DIFF.diff and draw_hud.DIFF.diff. They are review material only. Scratch objects, test runs and queue trial logs were removed after aggregation.

The guided queue completed its active work in 541.111 seconds. It compiled 44 baselines (35 register and nine stack), with 1,989 search builds including baselines. There were 18 exhausted rows, eight STRICT controls, 73 stopped or skipped by regmatch1 and one controller error. No new STRICT target or incidental match. Eight rows improved the ordered score. Only two improved rows received fresh review before the exclusion, both DIFF. draw_hud_ moved its first break from 41 to 58 and reduced byte differences from 645 to 587. gf_rect_ stayed at 5 and improved from 112 to 109. The remaining six improvements lack fresh replay. Compare guided.csv and forecasts.json.

The exploratory campaign lasted 664.364 seconds and logged 8,834 search builds on 97 rows, also with zero new matches. Its broader proposals, concurrent execution and earlier start preclude a controlled comparison. Neither campaign used the benchmark fix as a proposal sidecar. Build counts come from per-row baseline and trial records, including failed builds. Score gains do not establish equivalence.

Both queues returned exit code 1. An early first-use branch yielded one Edit instead of a tuple. This affected tfire_gun_ in both runs and hit_vec_bbox_2_ and hit_vec_bbox_2_noz_ in the exploratory run. The tuple fix, subregister handling, more restrictive sidecar filtering, live skip recheck, save-set handling and reservation checks landed during or after the experiments. The benchmark and 40 tests passed on the revised adapter, including a first-use regression, concurrent seeded integration and the 200-trial disk check (three files). The affected rows were on the exclusion list by retry time. No excluded function was deliberately retried. The guided run also rejected a CHUNK_GetBlit_ trace control mismatch and a FALL3D_GenerateLUTs_ trace object key mismatch. The exploratory run logged three object mismatches. Rejected traces supply no evidence of an allocator flip.

## Scope of the inference

The strict gate observes bytes and relocation targets. Original IR is unavailable. The adapter ranks the first observable instruction break, keeping an earlier alignment gap as a ceiling. A later aligned pair can suggest a proposal. Twenty-one guided controls had an alignment gap. The trace checks the candidate compiler only. The identified scratch request, source line and local owners are conditional hypotheses. A matching literal provides stronger evidence than proportional position. The direction of a counterfactual mask, tie or slot change does not prove that the proposed source edit realizes it. See docs/permuter_draft.md for the decision rules.

The strongest next experiment would compare a second trace after each improved build against the predicted request and measure how often mapped owners survive. It remains open how often a changed save set or changed instruction count hides the first relevant assignment. All non-STRICT outcomes remain unresolved for matching purposes.
