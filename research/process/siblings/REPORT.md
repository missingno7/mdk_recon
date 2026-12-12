# Sibling process survey

[Ranked recommendations](LESSONS.md) · [Decision table](priorities.csv) · [Project pins and history rank](projects.csv) · [Maturity assessment](maturity.csv)

## Findings for the supervisor

**Verified from records.** The eight fixture-based MDK lanes account for 23,421 of the 45,086 newly accepted bytes at integration 2. Existing canonical source accounts for the remaining 21,665. The comparison used MDK `8bbed2390dbcbd2e069f113c3e24fb057f8f533d`, whose latest ledger commit is `6219d29`. Each reported accepted TU, public, VA and size agrees with that ledger. These are historical results. I did not rebuild the game or run a verifier.

**Supported inference.** A supervisor can gain more by moving some spending from undiagnosed second passes to shared blockers and publication automation. The strongest evidence is the spread in Cyberstorm’s late receipts, MDK’s large gain from previously submitted source and the publication work that Tales and Hercules measured. The first experiment can run on one wave using existing process data and dry proposals. No proof change is necessary to test scheduling.

**Speculation to test.** A block comparison may improve the odds of finishing MDK’s single 103,868-byte interpreter. The evidence is from smaller Watcom functions. Neither absolute savings, ideal lane width nor a universally better model can be inferred from these histories.

## Scope and evidence quality

I found 32 sibling directories under `D:\Prog`. Two (`dyna_recon`, `wormsrt_recon`) had only an assets directory at the root and no history to inspect. The other 30 contained **7,781 reachable commits summed across repositories**. I read committed metadata, selected historical text and ledger blobs using Git from MDK. No sibling checkout was changed, built or executed. No sibling assets were opened. Pins are per repository and exclude live uncommitted changes. I used the MDK working tree for local round-2 receipts and the concurrent process study's cost estimates. All generated files are under the assigned research folder and `build/process/siblings/`.

[projects.csv](projects.csv) ranks histories by commits reachable from the pinned HEAD, including merges. It records distinct committer dates, root rule history and process-document counts. [documents.csv](documents.csv) indexes 853 filename matches including nested material. This is a discovery index with false positives. I reviewed targeted excerpts and commit details, not every indexed document. [rules.csv](rules.csv) contains 271 commit subjects touching root AGENTS.md or CLAUDE.md. At the pinned heads 28 had a root AGENTS.md and none had a root CLAUDE.md. A subject locates the change. The rule text, diff or incident report supports the lesson.

[maturity.csv](maturity.csv) gives a separate qualitative ranking by demonstrated process maturity relevant to MDK. Band A covers ten projects with sustained matching, integration, audit or search evidence. Band B covers fourteen with a useful milestone, cleanup, port, or narrower process evidence. Band C covers six early or less comparable histories. This classification measures transferability, not historical accuracy or game completeness. Hercules (904), JNG (798), Rayman (719) and Blood2 (639) led by volume. Cyberstorm ranked 13th (218) but was the strongest source for comparable Watcom lane economics. Aladdin (340) pursued semantic reconstruction. Cervii reported completion in two commits, which leaves little evidence on long-run costs.

### What changed after mistakes

- SimAntW `cc8a65b6` introduced draft sweeps after 25,854 searches with only 1,707 round descriptions and stale scores (`docs/orchestration.md:8–19`). Its earlier workflow evolved again on restart (`3ebe2bbd`). Reuse the trigger concept without inheriting historical compiler assumptions.
- JNG `ff05c0ad` added upstream-first triage and `5fac812f` indexed prior searches. Its evidence concerns compiler state and TU order. A global callee-first ordering for MDK lacks comparable evidence.
- Pop2 `75708a5` added submissions and blocker tracking. `dfa45ed` later handled mutually replacing groups that otherwise conflicted with their own old placements. The final overlap check remained necessary.
- Blood2’s `docs/process_efficiency_2026-12-01.md:45–51` records 16+ days of uncommitted promotions despite an existing rule. Track the distance between verified publication and a recoverable supervisor checkpoint. This survey made no commits.
- Cyberstorm `4344c15` corrected two independent problems, proof of embedded keys and triage that withheld work based on report counts. Routing tests and proof tests answer different questions.

## Throughput and cost

[Daily ledger snapshots](daily.csv) use the last first-parent change to the named ledger per committer date. Missing dates have no observation. The first delta is the initial stock against an empty ledger. Net deltas include revisions and date clustering. They do not measure labor hours or validate historical proof under a later verifier.

- **Cyberstorm** recorded 286,725 public bytes on Nov 9, then net changes of +25,481, +14,358, +528, +5,676 and +30,378 through Nov 18. The rebound coincided with new-source, shared-tail and reopened rounds. It rules out extrapolating steady decline from the slowest day. The calculation sums unique VA sizes in `recovery.json` under the project's own function conventions.
- **Rayman** recorded 577, 1,356, 1,518, 1,547 and 1,582 STRICT entries on Oct 20–24, then eventually 1,602. **LameDuke** recorded 558, 595, 619, 639 and 641 on Nov 26–29 and Dec 1. Their `config/units.json` status entries lack per-function sizes. I did not infer sizes from averages or TU length.

[Reported byte snapshots](reported.csv) keep the last status update per date separately. Initial deltas are blank. LameDuke’s recorded status increases fell from 60,501 bytes to 11,166, 9,225 and 3,281. Its Nov 27 status (`9838946`) says 604 STRICT and the final ledger-changing commit (`e1d5de9`) records 595. Rayman’s Oct 24 status (`4137939`) says 1,581 while the end-of-date registry records 1,582. Coverage of assembly, data and public labels can vary. These figures are snapshots with different clocks and conventions. JNG’s first-party Linux totals fell from 432,606 to 388,463 and 383,873 before recovering to 408,152. Its `accepted_losses.json` records deliberate changes for cross-build source evidence. Do not copy its trade policy or interpret a net decline as zero productive work.

[Cyberstorm rounds](rounds.csv) difference each cited commit against its first parent by VA. The numerator sums only newly present extents. The separate retained-size delta catches the 40-byte ownership correction in `153977f`. That commit’s subject says +7, the ledger adds eight starts and `docs/lanes.md:116` says +8. It mixes a gate change with matching. Exclude it from clean comparisons. Round prices come from subjects and `docs/lanes.md:116–122`. These selected rates omit unknown common overhead. The two-function follow-up produced 300.5 bytes per reported dollar, so some focused near misses are worthwhile. There is no causal sixfold forecast for MDK.

[MDK wave reconciliation](mdk_wave.csv) joins fixture rows in `research/efficiency/lanes.csv`, accepted additions in `build/integ2/functions.csv` and worker estimates in `research/process/sessions.csv`. The latter uses `research/process/costs.py:25–27`. Worker totals are estimates, not invoices. `integ1` denotes source inherited from that round. Its original effort and integration costs are excluded from the wave-only rate. [Dependency counts](wave_dependencies.csv) come from 31 final checks, deduplicating direct dependencies by source class, name and VA within each function. All 149 wave-1 identities by VA, size and closure reconcile to the report. 96 pending functions are a subset of the 149 accepted. The full pinned symbol DB has 152 data and 110 function hypotheses. A symbol count cannot be added to a caller count. The adjacent `research/process/targets.csv` uses a different 356-row checkpoint. Do not join its totals to this 323-function baseline.

## Reproduction and checks

Run these read-only Git queries from the MDK root. Each output file in this directory links claims to the full pinned revision or to a unique short commit in that repository.

```powershell
$pin = (Import-Csv research/process/siblings/projects.csv | Where-Object project -eq cyberstorm).head
git --no-optional-locks -C D:\Prog\cyberstorm_recon rev-list --count $pin
git --no-optional-locks -C D:\Prog\cyberstorm_recon log --format="%h %cs %s" $pin -- AGENTS.md CLAUDE.md
git --no-optional-locks -C D:\Prog\cyberstorm_recon show --stat 6ee196d
git --no-optional-locks -C D:\Prog\cyberstorm_recon show "${pin}:docs/lanes.md" | Select-Object -Skip 113 -First 9
git --no-optional-locks -C D:\Prog\tales_recon log -S "12 hours" --format="%h %s" 53b92b1 -- AGENTS.md
git grep -n skipUnless 8bbed23 -- tools/test_gate.py
git ls-tree -r --name-only 8bbed23 -- candidates | Measure-Object
```

The first query yields 218. The Tales rule traces to `10ffd63`. The last two queries show two optional pilot dependencies and zero tracked candidates. The third skip concerns inventory regeneration.

```powershell
python -B research/process/siblings/survey.py
python -B research/process/siblings/measure.py
```

The first script reuses the saved pins if present and regenerates the discovery CSVs plus scratch subject logs. The second regenerates historical series, selected round comparisons and MDK summaries. Its MDK portion requires retained integration scratch and the adjacent cost CSV. The observed SHA-256 values were `4596aa858f3ad1966cdc1797ad815f7939cad3a78472e177cc92689b8beda09b` for `build/integ2/functions.csv` and `a54217c6ba4e2fbfec85aba339925eb5e3125747d19a9845e7117dee7e65e7c6` for `research/process/sessions.csv`. Those files can change independently. Maturity and recommendation rankings are manual judgments.

## Open questions and next experiment

1. Which previously blocked VAs still reproduce under the next reviewed MDK baseline? Refresh those receipts before spending on second passes. Record dependency, projected unique bytes, owner and falsifier in the handoff.
2. How much review time actually scales with repeated verification? Record cold duration, full rebuild count, source-review minutes and recovery after a rejected group. Compare a staged group with serial publication on the same inputs before changing tools.
3. Does effort routing survive cost attribution? Compare matched cohorts over two cycles with all failed work included. Report accepted bytes per dollar, supervisor minutes per accepted KiB, pending bytes retired and proof regressions separately. A failed control or loss of an accepted identity disqualifies a workflow regardless of speed.
