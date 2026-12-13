# Per-TU compiler flag probes

## Scope and method

Ran the C TUs with at least 2 KiB remaining according to the `build/coverage.py` calculation, using the TU ranges in `research/tumap/tus.csv` and eligible extents in `config/functions.json`. This selected 15 C TUs; `mve_decode` was excluded because it is assembly. For each TU, compiled base (`-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`) and 21 one-axis variants with `tools/cc.py`'s compiler interface, then compared object reports with `tools/compare.py`'s `find=True` path (same alignment logic used by `tools/try.py --find`). Scratch object directories were temporary under `build/flags1` and removed automatically. `probe.py` was removed after the run.

## Findings

- Verified: 15 TUs × 22 profiles = 330 compile attempts; zero compile errors.
- Verified: 2,024 unclaimed-function/profile result rows were emitted. 1,169 have a comparable function extent/distance; 855 have blank distances because `--find` could not uniquely place the object public in the oracle.
- Verified: no variant improved every unclaimed function of any TU while preserving its base STRICT functions.
- Verified: no unclaimed function reached an exact match in the base or any tested variant.
- Supported per-function leads (not whole-TU improvements): lower distances appeared in `chunks/3r`, `cyl_coll/4r` and `fp5`, `drawbsp/4r`, `fall_3d/of` and `4r`, `traverse/3r`, `4r`, and `fp5`, `stream/ox`, `3r`, `4r`, and `zc`, `tr_alien/d1`, `4r`, `fp5`, and `zc`, `tr_alops/fp5`, `tr_damp/ox`, `of`, `3r`, `4r`, `fp5`, and `mve_player/ox` and `3r`. At least one other unclaimed function failed to improve or had no comparable distance for each of those TU/variant pairs.
- Verified: the row-level `strict_lost` flag is true if any function that was STRICT in that TU's base build is non-STRICT under the variant. Variants with such breaks are recorded in `results.csv`; `-d1`, `-ol`, `-ol+`, `-oi`, `-or`, `-on`, `-fp3`, `-fpi87`, `-zp1`, `-zp4`, `-s` off, and `-ei` preserve base STRICT functions in every selected TU. Some other variants also preserve them for particular TUs; inspect `results.csv` for details.

## Reproduction and artifacts

- Sweep command: `python build/flags1/probe.py` (temporary runner removed after completion).
- Build outcomes: `build/flags1/compile_summary.csv`.
- Function distances: `research/flags1/results.csv`, columns `tu,variant,fn,diff_bytes,base_diff_bytes,strict_lost`.

## Limit and next step

`--find` does not place every unclaimed object public uniquely, so blank `diff_bytes` values are unmeasured, not zero. The only supported whole-TU conclusion is that none of the fully comparable variants improved all listed functions while keeping STRICT controls; no claimed per-function lead is STRICT. To complete all 2,024 distances, review the unresolved `--find` rows and add independent placements from verified TU/function address evidence before comparing again. No canonical inputs were changed.
