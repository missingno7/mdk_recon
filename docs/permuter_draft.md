# Permuter guide for MDK lanes

Use this for a small residual difference after checking the TU, calling convention,
function boundary, bindings and control flow. It searches C spellings and writes
review material under `build/perm/RUN`. It never promotes a result. Run from
the repository root with the usual 64-bit Windows Python 3.11 and Capstone.

## Hand off a lane

Pick a fresh short run name. Supply the entire candidate C file, the target C
name or OMF public, the canonical TU name and the same placement arguments as
`tools/try.py`. For a decorated public such as `_WinMain@16`, pass the public
as the target. Use `--function WinMain` to override the inferred C spelling.

```powershell
python -B tools/permute.py candidates/core02/col_lut.c reset_colour_nodes --tu src/main/col_lut.c --placements candidates/core02/col_lut.placements.json --out nodes1 --seed 27 --iterations 256
python -B tools/permute.py candidates/render09/draw_tri.c draw_tri --tu src/main/draw_tri.c --placements candidates/render09/draw_tri.placements.json --test-symbols candidates/render09/bindings.json --out tri1 --seed 27 --seconds 1200
```

Repeated `--at PUBLIC=HEXVA` and `--find` work as in try.py. With no placements,
unique masked search is enabled. A DIFF function usually needs a placement or
an existing binding. A fixture is a test-only unproven symbol database for the
current oracle. It can supply bindings alongside placements. **Every result
using a fixture is conditional and ineligible for acceptance.**

The program copies the input and adjacent headers into scratch. Use the same
header tree throughout a run. The control uses `cc.compile_one` with the
`base` profile, including the TU-relative compiler filename when supplied.
Search workers reuse the verified compiler installation and private work
directories. Each target tries preprocessing once. Reuse requires an identical
control object key and an unchanged declaration prefix in the expanded text.
Only permutations of plain declaration lines within that prefix use this cache.
Other trials compile from source. Check `preprocessing` and `counts.preprocessed`.
The preparation probes and fresh gate replay are outside the trial count.
Paths for nested includes can still refer to the original lane. Keep them
short and available. There is no flag search.

* `--iterations` budgets proposed TU builds after the control, including
  compiler failures. The default is 128 if neither budget is supplied.
  `--seconds` bounds admission of batches after loading the lane context.
  If both are given, the first limit wins. The current batch of up to eight
  builds drains. The winner also gets a fresh gate preprocessing and build.
  These two invocations are outside the search count. Check `counts.compiles`
  for actual search attempts including the baseline, and `elapsed` for
  seconds including the final replay.
* `--jobs` defaults to 75% of logical CPUs. A startup load sample limits the
  pool to estimated idle CPUs less two, with a minimum of one.
  A worker only builds an isolated source/object pair. Results enter the
  search in submission order. Use a fixed iteration budget and `--seed` for
  replay. Wall time, temporary paths and raw OMF hashes can vary.
* `--beam` defaults to ten distinct objects. The search first tries individual
  proposals, including grouped edits. Then it restarts from the baseline,
  samples the beam and retains a separate pool of peer-safe sources including
  neutral and worse parents. Two edits can be composed before either is
  scored. A failed sampling batch can end a run early. This says nothing
  about exhaustive coverage. `--stop` drains the first batch with a target
  STRICT result, including conditional fixture hits.

## Run a queue

Use a CSV with columns `TU,name` for the canonical path and public. Optional
`src`, `function` and `seconds` override the source path, C spelling and
per-function budget. Paths are relative to the repository root.

```powershell
python -B tools/permute.py --queue research/perm5/queue.csv --seconds 120 --seed 27 --stop --out batch1
```

Active functions share one compiler pool. Each admits at most eight builds
per batch. The timer starts when that function begins search, including
control, preparation and worker waits. Batch draining and final review can
extend elapsed time. Each row has its own directory, starting at `q000`.
`queue.json` lists directories, startup load, pool size and row errors. Other
rows continue on failure and the command exits nonzero if any failed.
Use `--root` for a different scratch parent under `build/`. Trace guidance
and test fixtures are single-target options.

## Review a result

```powershell
$r = 'build/perm/nodes1'
$s = Get-Content -Raw "$r/summary.json" | ConvertFrom-Json
$s.baseline
$s.best
$s.exact
Get-Content "$r/best0.diff"
python -B tools/try.py "$r/review/col_lut.c" --scratch "$r/check" --tu src/main/col_lut.c --placements candidates/core02/col_lut.placements.json --diff --hide-unresolved
```

The baseline can win. Its diff is empty. Up to five ranked diffs are relative
to the unchanged input. `review/` contains the first source and its fresh
`gate.rebuild` receipt. Require a successful exit and `fresh_review=true`.
`peers.json` holds the baseline metrics and protected public records.
`trials.jsonl` gives every proposed build's ordinal, source digest, edits,
outcome and elapsed time. `diffs.jsonl` has the corresponding unified diffs.
The full peer-safe STRICT list includes distinct sources with identical
objects. Each has a `hit<ID>.diff`. Only the top result gets automatic fresh
replay. Rebuild any other choice independently with the original lane options.

`applicable` and `edits` report the initial catalogue size and counts by
kind before sampling. They do not predict the number of compilable variants.
Each peer-safe trial reports new unclaimed, unheld STRICT peers under
`opportunities`. The summary's `incidental` maps each such peer to its first
trial ID and extent. Inspect its `hit<ID>.diff` and replay it separately.
An incidental hit alone does not trigger `--stop`.

`compare.Comparison.reports` is the verdict authority. It uses the project
inventory and symbol context, resolves fixups and checks complete extents.
The tool rejects public set changes or losses of any baseline STRICT record
via `gate.protect`. A cache key omits OMF THEADR and Watcom dependency records
containing temporary paths and timestamps. It retains all code, data and
fixups. The raw SHA-256 is logged separately.

The smaller diagnostic score wins within a verdict tier. It adds differing
bytes, four times a weighted instruction edit cost and twice the absolute
extent difference. Capstone instructions are aligned after skipping an
owned prefix. Register-only substitutions cost one, other same-mnemonic
changes three and other changes six. Worsening peers add their positive
cost changes and a normalized-to-DIFF regression adds 100. The byte count
includes unmatched tails. The project diagnostic mask hides unknown fields,
including raw fields for wrong-length objects. A zero score can still be
DIFF or RELOC_NORMALIZED. Only a verifier STRICT result can qualify, subject
to binding, fixture, source review and normal project acceptance rules.

Inspect the actual diff for aliasing, arithmetic conversions, floating-point
rounding, loop termination, call effects, macros and line-sensitive diagnostics.
The edits use a limited text recognizer. They include adjacent declaration and
statement permutations, local captures, scope and loop changes, struct grouping
and copies, helper substitution, casts, numeric spellings and indexed or pointer
access. Also check declaration splits and merges, moves across block boundaries,
compound assignments, prefix and postfix updates, reversed comparisons,
inverted branches, repeated integer expressions and parameter copies.
These are hypotheses. Some will fail to compile or change semantics.
The helper and macro edits can affect other functions. Reject any questionable
change, minimize a successful one and rerun the lane's usual proof. No behavioral
equivalence or object-wide acceptance follows from a search score.

## Optional home-order proposals

Feed a baseline `research/stackslots/trace.py` trace, plus a small JSON object
mapping real declarator names to surviving **baseline** master IDs. For example,
`{"buf":12,"screen_palette":13}` describes two names. Confirm the public/pass
correspondence and count bytes saved below EBP before the locals from the
prologue. The GIF benchmark uses eight. The tracer has its own pinned compiler
checks and should run separately. Use the same TU and header context.

```powershell
python -B research/stackslots/trace.py build/core17/ga0.c --as-name share/gifread.c --out build/perm/gt
python -B tools/permute.py build/core17/ga0.c gif_read --tu src/share/gifread.c --placements candidates/core17/gifread.placements.json --trace build/perm/gt/trace.json --home-ids build/perm/ids.json --saved-bytes 8 --samples 12000 --seed 2 --iterations 16 --stop --out giftry
```

The example needs the historical `ga0.c` and ID file from the benchmark.
To recreate the latter, extract only `name` and `old_id` from the declarations
in `candidates/core17/gif-slots.json`. No winning IDs are needed. With no
trace the default path has no tracer dependency.

The optional model checks source and profile, replays the baseline with
`predict.py`, and requires identifiable master records and compatible rough
pass suffixes. It varies the declaration order, carries aliases through the
sorts and favors changed orders that explain the comparator's stack
displacements. It uses the original savings, surviving names and slot sequence
as assumptions. Changed lifetimes, reuse or register allocation can invalidate
these predictions. `--samples` limits simulations separately from real builds.
With a time budget at most half is allocated to starting simulations.
`summary.json` records the predicted losses for the proposed orders.
The prediction is a heuristic even for a zero-loss proposal.

## Checks

`python -B tools/test_permute.py` runs the fast controls. To also compare two
real seeded runs with different concurrency requests, set
`$env:PERMUTE_INTEGRATION = '1'` for that command on a checkout containing
the core14 candidate and its fixture. This leaves two short test directories
under `build/perm` with receipts for inspection. Set `PERMUTE_TEST_ROOT`
to select another short scratch directory under `build/`.
