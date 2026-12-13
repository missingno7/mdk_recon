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

The driver reads the baseline once. Keep adjacent and nested headers stable
throughout the run. The control uses `cc.compile_one` with the `base` profile
and TU-relative filename. The movie TU `src/movie/mve_player.c` uses
`msvc42`. Use `--profile` only for an explicitly reviewed override.
Watcom workers reuse the verified installation. Each target tries preprocessing
once. Reuse requires an identical control object key and an unchanged declaration
prefix in the expanded text. Only permutations of plain declaration lines
within that prefix use this cache. Check `preprocessing` and
`counts.preprocessed`. Other trials compile from source.

* `--iterations` budgets proposed TU builds after the control, including
  compiler failures. The default is 128 if neither budget is supplied.
  `--seconds` bounds admission of batches. With both, the first limit wins.
  The current batch drains. `counts.compiles` includes the control and any
  minimisation trials. Preparation, confirmation and final replay use extra
  invocations. `confirmed` identifies the first successful trial, zero for
  an already STRICT baseline.
* `--jobs` defaults to 75% of logical CPUs. A startup load sample limits the
  pool to estimated idle CPUs less two, with a minimum of one. Results enter
  the search in submission order. Use a fixed iteration budget and `--seed`
  for replay. Wall time, temporary paths and raw object hashes can vary.

## Search order

1. Read `residue` in the summary. The diagnostic compares mnemonic sequences
   and operand shapes. An `effective match` requires consistent, one-to-one
   register renaming including subregister aliases and implicit uses. It is
   **diagnostic only**. `stack-home` reports the displacement map, whether
   it permutes the same slots, and whether register changes accompany it.
   `stack/register` flags a first storage change with reordered mnemonics.
   `reorder` with `pure=true` preserves the instruction multiset. Other
   labels include `register`, `insert/delete`, `operand` and `relocation`.
   Always check the independent verifier status, especially for unknown fixups.
2. After any requested trace proposals, enumerate declaration orders. Contiguous
   simple declaration lines form a group. Commas within calls stay in the
   initializer. Each pointer or array retains its declarator. Initialization
   order and name dependencies constrain the permutations. The tool enumerates
   all legal orders in each recognized group of up to five names, with sliding
   five-name windows in larger groups. Comments, blank lines, nested scopes and
   unsupported syntax separate groups. `orders` excludes the baseline.
   `implicated` ranks hypotheses using the first differing operands, widths,
   address exposure and first source use. It does not prove a variable mapping.
   Scope moves follow. Source and object hashes suppress repeated work.
3. Try scoped choices, then individual catalogue edits. Finish with weighted
   random walks. Register changes favor temporaries, copies and types,
   stack changes favor declarations and scope, and reorders favor swaps.
   The beam defaults to ten objects. Neutral and regressing peer-safe sources
   remain available as parents. The plausibility filter rejects newly introduced
   self-assignment, XOR with zero, comma-zero expressions and constant-true
   if wrappers. Review source semantics independently.
4. Stop admitting batches after the first freshly confirmed target STRICT.
   `--stop` is retained for compatibility. Failed confirmations are excluded.
   Minimise by dropping replayable edit factors while respecting constraints
   and protection. A declaration order is one factor. `minimal` identifies
   the final choice. This greedy step gives no global minimum guarantee.
   The winner is rebuilt again from plain source through the gate.

## Run a queue

Use a CSV with columns `TU,name` for the canonical path and public. Optional
`va` gives a hexadecimal placement hint and enables masked search for peers.
`src`, `function`, `choices` and `seconds` override the source path, C spelling,
choice file and per-function budget. Paths are relative to the repository root.

~~~powershell
python -B tools/permute.py --queue research/perm5/queue.csv --seconds 120 --minutes 60 --seed 5505 --out batch1
~~~

Active functions share one compiler pool. Each admits at most eight builds
per batch. The timer includes control, preparation and worker waits. Batch
draining and review can extend elapsed time. Each row has its own directory,
starting at `q000`. The top-level `summary.json` lists directories, residue,
startup load, pool size and errors. Other rows continue on failure and the
command exits nonzero if any failed. Use `--root` for a different scratch
parent under `build/`. Trace guidance and test fixtures are single-target options.

By default, stop after a pass or `--patience 64` trials without score
improvement in the singles and random phases, checked at batch boundaries.
This preserves the deterministic combinations within the time and iteration
budgets. The next waiting row takes the free controller. With `--minutes`,
the queue revisits stalled or timed-out rows at the back, preserving the beam,
random state and deduplication caches. `--seconds` then limits each active
slice. A completed, matched or exhausted row retires. The global wall deadline
ends admission, followed by final replays. The run can finish early if every
row retires.

## Scoped choices for reasoning lanes

Start from the exact baseline bytes. Use its lower-case SHA-256 as a top-level
JSON key. The summary records `source_hash`. Give each site a unique name,
an exact, nonempty `text` occurring once, and a list of replacement strings.
Write line breaks as JSON `\n` even for CRLF files. Spans cannot overlap.
They may cover a helper and its caller in the same TU. Option zero keeps the
original. Positive options are one-based indices. Each object in `forbid`
excludes products satisfying all its entries. For example, `{"a":1,"b":0}`
requires a change at b when choosing a's first alternative. `protected`
requires the specified public names to be STRICT at baseline. The entire
baseline STRICT set remains protected on every build.

The tool enumerates singles, then pairs and larger products in JSON order,
up to `--choice-cap` (default 128 allowed nonbaseline products). A losing
or rejected single never prunes a pair. The constraints govern the choice
products. Use `--choices-only` to skip automatic edits entirely, including the
declaration pass. Otherwise automatic edits still run if the choices miss. Keep each idea
small, ideally one to three alternatives. Use `--choices FILE` for a single
lane or set the CSV column. A stale digest, ambiguous text or missing protected
peer fails that row.

### Worked historical example

The parent of `f69dde1` has 44 differing bytes in `delayPoly_`. Save this
as `build/dp/choices.json` after creating the short scratch directory.

~~~json
{
  "c73c0f4faa9208ba6d0e7b34a9587ca4b448e7fabe29e859af083cf703dfca8d": {
    "spans": {
      "threshold": {
        "text": "if (p->angvel < 0) {",
        "alternatives": [
          "if (p->angvel < 0.0) {",
          "if (0 > p->angvel) {"
        ]
      },
      "countdown": {
        "text": "p->angvel -= g_timing.g_frame_dt_ticks;",
        "alternatives": [
          "p->angvel = p->angvel - g_timing.g_frame_dt_ticks;"
        ]
      }
    },
    "protected": [
      "ENDLEV_Run_"
    ],
    "forbid": [
      {
        "threshold": 2,
        "countdown": 1
      }
    ]
  }
}
~~~

~~~powershell
python -B -c "import subprocess,pathlib; pathlib.Path('build/dp/endlev.c').write_bytes(subprocess.check_output(['git','show','f69dde1^:src/main/endlev.c']))"
python -B tools/permute.py build/dp/endlev.c delayPoly_ --tu src/main/endlev.c --choices build/dp/choices.json --iterations 8 --out delay
~~~

The first threshold alternative alone recovered a 72-byte STRICT result
with pending binding. Reversing the comparison or expanding the assignment
alone produced the control object. The first threshold alternative paired
with the assignment also matched. Keep the smaller change.

## Review and storage

~~~powershell
$r = 'build/perm/nodes1'
$s = Get-Content -Raw "$r/summary.json" | ConvertFrom-Json
$s.baseline
$s.best
$s.exact
Get-Content "$r/best0.diff"
~~~

The unchanged baseline can win with an empty diff. Require a successful exit
and `fresh_review=true`. `--keep` defaults to three ranked diffs. Every
confirmed target or incidental trial has a `hit<ID>.diff` and
`hit<ID>.receipt.json`. Inspect the patch against the original input and
rebuild it independently before acceptance. The summary contains `protected`
and maps each new, unclaimed, unheld STRICT peer to its first trial under
`incidental`. A peer alone does not stop target search.

`applicable` and `edits` count initial catalogue edits. Some fail to compile
and composed edits can reach more sources. `trials.jsonl` combines the trial
and effect logs. Each line records the trial and parent IDs, phase, edit
families, names, character offsets in the current LF-normalized input, source
and object hashes when available, score change, target cost, peer penalty,
opportunities and errors. Negative delta improves the score. Multiple edits
share a joint effect. Join to the summary for the baseline residue. An edit
marked `removed` describes a minimisation attempt.

Builds and replay use temporary directories. The tool retains no per-trial
sources or objects. To prune legacy scratch in an **inactive** run, use
`python -B tools/permute.py --clean build/perm/oldrun`. This recognizes
permuter summaries, removes known work slots and redundant logs, and preserves
summaries, diffs, receipts and the trial log. Select a directory below
`build/`. Never clean a live run.



`compare.Comparison.reports` is the verdict authority. It uses the project
inventory and symbol context, resolves fixups and checks complete extents.
The tool rejects public set changes or losses of any baseline STRICT record
via `gate.protect`. A cache key omits OMF THEADR and Watcom dependency records
containing temporary paths and timestamps. It retains all code, data and
fixups. Ranked records include the raw SHA-256.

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

## V4 decision-guided search

Use `--model` for the base WCC386 11.0 profile on Win64 Python. Without
it the v3 search remains the default. Run a direct target with the usual
placement or pass the blocker census itself. Use a fresh output directory.

```powershell
python -B tools/permute.py build/pm4/tr_alops.c find_jump_set_ --tu src/main/tr_alops.c --at find_jump_set_=460a6c --model --jobs 1 --iterations 256 --out jump4
python -B tools/permute.py --model --queue research/blockers1/blockers.csv --seconds 24 --minutes 45 --iterations 4096 --jobs 1 --out guided4
```

The first example expects the pre-fix TU. To extract it without changing
line endings, create the scratch directory and run
`python -B -c "import pathlib,subprocess; pathlib.Path('build/pm4/tr_alops.c').write_bytes(subprocess.check_output(['git','show','ed969a3^:src/main/tr_alops.c']))"`.
The second command filters to register allocation and stack-slot home order,
resolves historical aliases by VA and writes `queue.json`. The usual queue
format also works. Include `va` and `alias` for renamed functions. The queue
checks `candidates/regmatch1/results.csv` before starting or resuming a row
and during search. It skips the MSVC movie TU. A running compiler invocation
can finish after a skip file update or deadline.

Read `baseline.decision`, `best[].decision` and `predictions` in the row
summary. The rank prioritizes STRICT, then the latest first observable
divergence in oracle byte order, then fewest differing bytes. Peer cost,
edit count and trial ID break ties. The old scalar `score` and trial
`delta` are v3 diagnostics. A masked equality still requires the regular
gate and all protected peers. Only a fresh STRICT receipt counts.

The oracle lacks IR. A small exact instruction permutation suggests
scheduling. Aligned operand differences suggest register allocation or
an EBP-relative home. An immediate move with a changed destination is
a scratch hypothesis. A gap caps the rank at the first break even if
an aligned pair later supplies a lead. Unknown rows can exhaust immediately.

Each expanded parent with a lead gets a separate observed and ordinary
compiler run. Their objects must agree byte for byte and the ordinary
object must pass the search cache key check. Trace errors suppress proposals
for that parent. These runs and fresh gate replays are outside
`counts.compiles`, which includes the baseline. Budget for tracing each
parent even if the resulting edit list is empty.

The adapter calls the public functions in `research/regalloc1/model.py`.
It tests changes to exclusions, scratch rotation, same-width home order
and scheduler tie order. Equal-savings register pairs are possible ties.
It maps the lead to source using a literal, scheduler line or relative
position and nearby locals. The proposed C changes are hypotheses about
that mapping. Optimized names, aliasing and changed live ranges can
invalidate them. Review diffs for semantics, including volatile accesses.

V4 uses bounded declaration permutations, adjacent read moves, first-use
ordering and temporary edits. A v3 `--choices` file can supply additional
baseline alternatives. Each selected span must touch the lead and change
identifier order or count in a predicted direction. `--choices-only` and
the manual `--trace` mode are separate v3 workflows. V4 has no unguided
fallback. It keeps the first 64 parent forecasts per row, the normal
bounded best diffs, compact trials and replayed hits.

The known pre-fix example reproduced the historical source hash on trial
one by moving the loop count read before the constant store. V3 had no
match through 256 proposals with seed 1. This is a regression case, not
an independent measure of generalization.

## Checks

`python -B tools/test_permute.py` runs the fast controls. To also compare two
real seeded runs with different concurrency requests, set
`$env:PERMUTE_INTEGRATION = '1'` for that command on a checkout containing
the core14 candidate and its fixture. This also runs a temporary 200-trial
disk check with a 50-file ceiling. The seeded comparison leaves two short test directories
under `build/perm` with receipts for inspection. Set `PERMUTE_TEST_ROOT`
to select another short scratch directory under `build/`.
