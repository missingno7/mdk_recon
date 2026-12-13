# Source search for MDK

## Decision

Prioritize declaration order, then spend the saved compiles on small combinations chosen from a concrete mismatch. **No defensible positive STRICT-per-CPU-hour leaderboard emerged.** The one explicit CPU denominator found for a comparable live sweep is LameDuke msearch, 0 new STRICT in 54 CPU-hours. Positive runs report compiles or elapsed time. Worker count times elapsed is capacity, not measured CPU. Targets, toolchains and proof scopes also differ.

**Evidence labels.** Verified below means checked in local source, logs or diffs. Reported denotes a sibling's documented measurement, without rerunning its compiler. Supported interpretations extrapolate from those observations. Proposed settings and expected returns are hypotheses. No sibling code was run. See [tools.csv](tools.csv) for 12 siblings plus MDK. NR means no attributable win count found in the surveyed material, never zero. Paths below are relative to the named repository. Only full function extents with resolved targets count as STRICT. RELOC_NORMALIZED, EQUIVALENT and UNRESOLVED stay separate. Historical replays, diagnostic interventions, body-only matches and predictions do not enter live yield.

## Ranked changes beyond docs/briefs/perm_tool2.md

Rank is expected additional useful wins per engineering effort, without a measured forecast. Keep the pool, whole-TU scoring and planned operators. The working tree already has shuffled singles, stochastic one/two-edit descendants, a 48-entry neutral reserve, source deduplication, OMF caching after compilation, peer protection, optional stopping and optional trace sampling. These proposals change how those facilities are used.

1. **Enumerate selected declaration positions first** (small effort). Flatten eligible comma lists into typed declarators, preserving pointer/array binding, comments, scope, dependencies and initialization order. Try a uniquely implicated tie first, then all legal orders through four names (24 including baseline), then up to five (120) when evidence warrants. Keep unselected slots fixed. Deduplicate orders across split/merge spellings. All three Q4 wins have this witness. LameDuke's e023 fell from 173 proposals to one with trace-selected tie order. A factorial sweep over every local has no such support.
2. **Stop and reassign budget on verified success or stagnation** (small). Make existing --stop the discovery default after fresh confirmation, keep a separate minimization/replay path and continue if confirmation fails. If other TU targets remain, retarget them explicitly. After singles, try a short pilot and switch families or targets after e.g. 64 builds with no new protected output or aligned improvement. Log the reason and allow a reserved combination pass. Q4's three first hits consumed 20.441 logged seconds versus 798.291 elapsed across those runs. Q5_021 produced two object keys in 366 compiles. Rayman's successful repeats took at most 338 compiles. These suggest a pilot, not a universal cutoff.
3. **Support agent-authored, scoped combinations** (moderate). Accept a sidecar keyed by baseline hash with named source spans, zero-choice baseline, alternatives, constraints and protected public IDs. Compile small products directly, including pairs whose singles regress, and minimize a hit by removing factors. Allow reviewed edits to a helper and caller together. Protect all existing STRICT peers on every compiled candidate. No need to admit a losing intermediate. Evidence includes LameDuke wall, live checkhitswitch, Rayman ufo and JNG ScrollTileSet below.
4. **Route by aligned residue and extend trace replay** (moderate to high). For equal instruction shapes rank wrong operand occurrences and distinct register/home mappings separately. Suggest candidate names from the first differing definition, uses and tied competitors. For pure displacement permutations, feed unambiguous groups into existing permute_trace.Replay, enumerate small groups deterministically and compile the best predictions. Surface uncertain IDs and invalidate predictions when the name set changes. For structural errors, rank matched blocks and references before positional bytes. Keep a small Pareto set alongside the scalar beam. LameDuke h001, SimAntW alloc_search and MDK stackslots support different pieces of this design. No evidence that MSC weights transfer.
5. **Learn soft site and family priorities from measured edits** (moderate). Log parent, source span, mutation family, residue class, new object, target and peer effects, CPU and minimal successful factors. Start with per-target single-edit effects, then use held-out TU history as a weak prior. Sample quiet families occasionally and keep neutral parents for interactions. Favor local sites for isolated register choices, widen to declaration groups, helpers and lifetimes for frame changes. LameDuke's historical prior gave mixed results. MDK's singleton counts below measure novelty, not causality.

## Verified MDK evidence

Q4 seed 4404 had 34 queued, 31 attempted, 28 summaries and three return-code-1 rows without summaries (pick_waypoint8_, jump_to_dest_, model_draw_triangle_). The 28 summaries sum to 68,172 compiles including baselines and 4,584 per-run unique object keys (6.72%). This ratio includes failures and counts an object again in a different run. It is not a cache hit rate. The 31 CSV times sum to 14,301.2 s. Three distinct STRICT extents give **0.755 functions or 273 bytes per summed elapsed hour**, 0.044 functions per 1,000 reported compiles. These are historical search receipts. All three promotion rehearsals failed unrelated tr_alcmd.c CONST/_BSS obligations. No Q4 publication credit.

- ALIEN_Strafe_ 476 B, 43 exact variants, first STRICT id 38 at 9.306 s. See research/perm4/0045ec18_38.diff for float d1 before d.
- SndPlay_ 316 B, 233 variants, id 13 at 3.035 s. 0046f19c_13.diff moves the buffer/copy declaration above duplicate.
- create_sample_buffer_ 292 B, 94 variants, id 39 at 8.100 s also adds braces. 0046f078_101.diff shows a declaration-only solution changing buffer, locked_bytes and samples placement. Mutation chains overstate necessary edits.
- Across those three summaries, 1,179 + 870 + 1,352 compiles produced 69 + 8 + 36 unique object keys. The first-hit comparison above excludes batch drain and recheck costs and is not a measured speedup.
- For Q4 singles with object and status, credit the first occurrence of each object per run in log order, seeded with baseline and ignoring multi-edit rows. Statement order produced 29 new keys in 33, declaration order 49/147, declarators 23/85, operand order 27/133, if scope 0/69, pointer 0/66 and pointer member 0/62. Only one single was STRICT (declaration order). Ordering biases attribution.
- Q5 was active. Freeze the reviewed summary subset 001,002,003,005,006,009,010,012,014,017,018,019,021. All have fresh_review true. 24,307 compiles, 3,969 summed unique objects, 5,904.744 elapsed seconds, zero exact. Four used only one or two compiles. No extrapolation to unfinished runs.

## Reported comparative evidence

**Watcom 9.5, LameDuke.** docs/FINDINGS.md 1435, 1465-83, 1498-1505, 1659-66, 1699-1705, 1806-29 and docs/SEARCH_RETROSPECTIVE.md distinguish development positives from live work.

- At 48 distinct extents on 64 positives, beam/Pareto/MAP-Elites solved 7/13/9. At 500 they solved 22/21/15, union 25. Pareto preserved a block gain despite worse bytes on checkhitwall and solved at 94. Beam evicted it. Only one further solve in the extended 5,000/50,000 experiments. The 140,000-proposal live pass produced 63,833 distinct extents and zero new STRICT in 54 CPU-hours.
- A reasoning agent writes JSON choices, and msearch enumerates or walks them. On selected pre-fix cases automatic search solved 2/5, scoped plans 5/5 (7,442 DOS STRICT bytes, prior layout available for rotation). Wall solved at 7/10. Each of two factors alone took seven differing bytes to 462 or 468 and displaced 22 peers, together exact with 149 references. The sentinel fix needed literal signedness missing from all 160 msearch singles. A shared-context hit losing playback was correctly rejected.
- Live hy-secpre delivered checkhitswitch 1,740 B with 124 sites and 13 STRICT peers preserved across 48 spaces and 5,836 NT builds (0.171 wins/1,000 NT builds, excluding DOS proof cost). Local scopes plus coordinated inline contexts mattered. GAME's 198 spaces, 71,500 builds and 5 h 27 min delivered zero. Replays of 11 recent fixes support role binding, value scheduling and selected slots. Extent-compensating pairs gave 0/175 dev builds.
- On 238 replays, median line distances for register/home/frame/control changes were 1/40/48/52. Class and context predicted scope at 70.9% versus 52.3% majority. Frozen test prioritization yielded 17/28 versus uniform 16/28, 1.15 versus 0.89 solves/1,000 compiles, but dev 6/15 versus 8/15. This supports a weak prior. tools/permute/guidance.py maps trace decisions to names. Blupi supports explicit line restrictions. No general reliable automatic instruction-to-unique-source-line inverse was established.

**Watcom 10.6, Rayman.** docs/COMPILER.md 495-513 and tools/permute.md. Aggressive search solved 1/26 versus conservative 0/26. The one hit repeated 4/4 in 138-338 compiles within 90 s each. A separate 62-target sweep found one STRICT and 11 reductions in 14,117 compiles over 2.7 reported hours (0.37 per reported hour, 0.071/1,000 compiles). An agent independently found the same hit. Two of six reduced cores needed individually harmful changes, including declaration swap plus negation temporary (2 to 363 to 0). Guided editing reached local equivalence 4/8 versus 2/8, zero STRICT either way (docs/CAUSES.md 242-44). Appending batched copies changed 86/484 via cross-function merging. Preserve full TU builds and round-trip parsed control flow after rewriting. Only commutation and reverse-condition passes explicitly credit decomp-permuter in permute_source.py.

**Other compilers.** JNG uses GCC 4.6.3 and a separate VS2012 build. docs/supervisor_log.md E35-36, lines 1215 and 1702-03 record 15 compiles for Animate via one-case switch, six for ScrollTileSet via direction inversion and 237 for Update (5,650 B). Template reduction removed two unnecessary edits from ScrollTileSet. A byte/size scorer drove block content from 1.0 to .557, prompting aligned instruction scoring. StartCracking gained nothing in 1,407 compiles. Blupi VC5 recovered known store orders in 22 and two compiles, but AI-directed plans produced zero STRICT in 407 target compiles over 827.983 s (docs/research/PERMUTER.md 49-71, 204-220). These are agent-authored or reviewed searches. No controlled evidence isolates an autonomous LLM loop's contribution.

SimAntW MSC 7 docs/msc7-codegen.md 204-221, 464-67 report 3,348 distinct functions from 102,237 variants on 57 allocation targets. Statement order, identity and lifetime changes were productive. Declaration movement was often inert there. A branch-local temporary closed GetSmellT as steered body exact. A 164/164 winner failed unit recomposition (docs/grinder-lessons.md 288). alloc_search.py scores aligned register/BP pairs and proposes use-count changes. pool_search.py supplies selector context. SimAnt autosearch uses evidence rules and protects module claims. The other search.py checkers and Tales primarily measure supplied hypotheses. Z6 catches deliberately wrong mutants. See CSV for scope and negatives. No project status total was attributed wholesale to a tool.

## Watcom interpretation and limits

- **Reported 10.6** (Rayman docs/COMPILER.md 358-368, 458-478). Global conflicts sort by unsigned savings with unstable ties. Move affinity, containment and eligible register list order explain 3,575/3,575 observed choices. A separate rotating scratch selector can give AH for a direct predicate versus AL for a named snapshot. Changing index operand order, ownership of a repeated expression, lifetime or declaration order can alter contenders. Do not copy register lists across releases.
- **Verified local report** (research/stackslots/REPORT.md 59-83). MDK Q5 uses WCC386 11.0 NT -5r -oaxt -of+ -fpi. The observed home pass sorts all temporary names by raw signed size before filtering. Distinct equal-size IDs tie and can cross during gap sorting. Same-ID fields favor larger offsets. Address exposure and interval overlap constrain reuse. New slots round to four bytes. Grouping fields, changing temporary ownership or real versus integer conversion can change even unrelated ties. Model replay covered 161/161 home sorts and 359/359 allocations on related inputs. Four of six scratch targets (2,524 B) used unproven test bindings and remain UNRESOLVED for canonical credit. Replay accuracy does not establish a source-to-backend predictor.
- **Scheduling** in Rayman 10.6 is post-allocation and block-local. Alias edges and even shared register reads constrain order. Stall cost, DAG height and backend IDs influence selection. Of 306 NEAR cases only seven differed solely in order, two illegal on the candidate DAG. Inspect dependency or value ownership before shuffling statements. Applying these details to 11.0 is a hypothesis.

## Reproduction and open test

Read-only commands from the MDK root. The survey searched root Markdown, status files and docs recursively, then read tool sources and relevant passages. Example PowerShell checks follow.

~~~powershell
Get-ChildItem ../lameduke_recon/docs -Recurse -Filter *.md | Select-String 'CPU hours|hypothesis spaces|per 1,000 compiles'
Get-Content ../rayman_recon/docs/COMPILER.md | Select-Object -Skip 499 -First 14
Select-String -Path tools/permute*.py -Pattern 'def assess|def sample|def propose|def accept|--stop|--trace'
Import-Csv research/perm4/results.csv | Group-Object returncode
~~~

Equivalent aggregation with Python standard library only, from MDK via python -B - on stdin.

~~~python
from pathlib import Path
import csv, json
q4 = [Path(r['summary']) for r in csv.DictReader(open('research/perm4/results.csv'))]
q5 = [Path(f'build/perm5/p5_{i:03}/summary.json') for i in (1,2,3,5,6,9,10,12,14,17,18,19,21)]
for paths in (q4, q5):
    rows = [json.loads(p.read_bytes()) for p in paths if p.exists()]
    print(len(rows), sum(r['counts']['compiles'] for r in rows),
          sum(r['unique_objects'] for r in rows), sum(r['elapsed'] for r in rows),
          sum(len(r['exact']) for r in rows))
    for p in paths:
        if p.exists():
            hits = [x for x in map(json.loads, p.with_name('trials.jsonl').read_bytes().splitlines())
                    if x.get('status') == 'STRICT']
            if hits:
                print(p, hits[0]['id'], hits[0]['elapsed'], len(hits))
~~~

**Next experiment.** Freeze pre-fix Q4 as controls and hold out open TUs by residue class. Compare the concurrent worker's updated baseline to each addition separately at fixed seeds and equal CPU budgets. Record process-tree user plus kernel seconds including compiler children and confirmation, wall time, first STRICT, protected peer identities, unique objects, failures and newly proven bytes. Report controls separately. Does guided ordering increase live yield, and does early stopping sacrifice incidental TU wins? Neither is settled by this survey.
