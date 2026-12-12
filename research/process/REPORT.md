# Process review handoff

STATUS: done

Read [REVIEW.md](REVIEW.md) for the ranked findings. Proposed text is in [quickstart](proposals/quickstart.md), [brief template](proposals/brief-template.md) and [infra 5](proposals/infra5.md). These are recommendations only. This review wrote under research/process/ and build/process/ only, made no commit and did not publish or run a gate. Accepted counts come from historical integrations.

## Findings

* At 6219d29, $131.94 for the six pilots, eight wave-1 lanes and two integrations divided by 52,277 accepted public bytes gives $2.58/KiB. This cohort excludes common research, infra and supervisor labor. The worker-only wave-1 rate is $2.80 per accepted KiB vs $1.97 per fixture KiB. See [budget](budget.csv) and [cohorts](cohorts.csv).
* All project rollouts to the fixed cost cutoff total $338.28 estimated, including work in progress. Among five sampled lanes $3.00 went on reports and $1.30 on flagged friction outside initial onboarding. Direct first reads are a smaller target at $0.50 including prompt overhead. See [phases](phases.csv).
* The first six round-3 publications reproduce the requested 356-function checkpoint. 98 closed and 258 pending give 59,960 B. The two main experiments expose up to 3,909 B in keys and 4,216 B in muse5. None is newly credited. [Closure](closure.csv) · [Ceilings](ceilings.csv)
* The first 20 round-3 receipts and their times were available. build/integ3/REPORT.md was absent at the review cut. The median receipt interval was 76.63 s vs 35.95 s in round 2. That measures throughput including gaps, not isolated verifier runtime. [Flow](flow.csv)

## Reproduction from the repository root

Use Python 3.11 with the original local build receipts, Git history and Codex session files. The scripts use the standard library only. Run in this order.

```powershell
python -I research/process/costs.py
python -I research/process/debt.py
python -I research/process/metrics.py
python -I research/process/flow.py
python -I research/process/scenarios.py
```

1. **costs.py** found 68 distinct sessions, 417 sampled steps. It filters the Dec 12 local session directory by workspace and first assignment, then uses cumulative token_count deltas before 2026-12-12 22:26:29 UTC. [sessions.csv](sessions.csv) includes session IDs, task counts, start/end UTC, completion status and effort. A session's minutes include pauses on resume. Fifteen open rows have no end. Prices follow research/efficiency/tokens.py, namely (input − 0.95 × cached + 5 × output) × uncached model price / 1,000,000. The script does not use account credits or fabricate a supervisor price. [ticks.csv](ticks.csv) gives per-event token counters and original JSONL line numbers. Command prefixes for checking classification stay in build/process/calls.txt.
2. **debt.py** checked build/integ3/initial_recovery.json against bc9de12:recovery.json and selected all 323 claims from build/integ2/audit/*.json's unplaced results by exact name, VA, size and STRICT status. It then uses the first six published entries from build/integ3/commands.txt through tr_pick, carrying symbol changes forward and removing matched targets from direct hypothesis sets. [checkpoint.csv](checkpoint.csv) is historical analysis, never an acceptance input. [edges.csv](edges.csv) deduplicates direct pending dependencies. [targets.csv](targets.csv) separates all affected bytes from sole-blocker bytes. [screen.csv](screen.csv) joins 1,170 inventory functions with TU and name leads. Pointer-run adjacency is only a risk flag.
3. **metrics.py** joined 34 first-pass cost/yield rows to exact sessions, produced [lane economics](lanes.csv), [lags](lags.csv) and [event classification](coded.csv). Blank accepted fields mean outside the 356 comparison, not zero. Wave-1 inventory bytes use build/integ2/functions.csv. Gross proxy columns preserve the original evidence class in the note. Net deducts the documented 733 old bytes in core17, with no attempt to convert fixture results to proof. The pilot and wave data are anchored at bc9de12. Lags use task completion to integrator start and then to Git committer time, excluding movie01 from round 3 per its brief.
4. **flow.py** checked 45 + 20 publication receipts and their published log lines, subtracting earlier VAs including those in main and gifread. [wave2_prefix.csv](wave2_prefix.csv) covers the initial nine Astra lane increments and platform01. Receipt times are original local file modification times, which a regenerated or copied build may change. The UTF-16 preaudit log gives [13 diagnostic site clusters](sites.csv) across 50 distinct TU/public pairs. Multiple rows can flag the same public.
5. **scenarios.py** reproduces D13b's inputs at bc5dc6b, checks the sample sums and checkpoint, then generates [scenarios.csv](scenarios.csv), [ceilings.csv](ceilings.csv) and [closure.csv](closure.csv). A scenario uses (baseline spend − avoided spend + new spend) × 1,024 / (baseline bytes + incremental bytes). Break-even caps use the measured $2.5844 rate. They are sensitivity calculations, with zero guaranteed recovery.

Additional bounded checks included `git log --stat --stat-count=1 -55`, `git show 6219d29:recovery.json` through the unchanged bc9de12 baseline, docs/briefs/*.md assignments and footer, candidates/*/REPORT.md status and residue excerpts, build/infra/REPORT*.md and build/integ{1,2}/REPORT.md. For the supervisor history, only matching excerpts were selected with `Select-String` against the supplied 244cafb7-c024-40ad-a6ba-1edd6534210e.jsonl, patterns `commit -a|commit -am` and `2\.34|2\.26|waiting for|wait for the`. Lines 2041–2061 and 2269 support the incident and cost comparison. The subsequent c45948c and 05ace64 outcomes in REVIEW.md are separate observations outside the cost freeze.

## Limits and negative results

* A step is one advancing usage event. A step may batch shell calls, include a retry or book input from the preceding tool. Phases are hand-coded ranges in metrics.py. Steps 1–3 include onboarding and five error signals. Later signal steps take precedence over other categories. Search, draft, iterate, proof and report describe dominant purposes. Proof includes successful checks. An error signature is neither an exact command failure count nor fully wasted spend. No causal or population estimate follows from five selected lanes.
* Using the old USD sheet directly failed the unique-session check. Infra had four tasks in one session and core24 had two. Raw lanes.csv also has unquoted commas within notes, and some assignment files failed UTF-8 decoding. The scripts join surplus note fields and fall back to Windows-1252 for legacy briefs. This review also reproduced the unavailable rg command and used Select-String.
* build/integ3/pub/tr_pick.log shows a 608-byte difference in accepted coverage vs the lane dry run. The reason for the code change and whether it is recoverable remain open. No independent proof of a best model or lane size, notification-only delay, or verifier-only wall time was found. All five scripts depend on local evidence or their preceding outputs. The saved CSVs remain usable if scratch receipts are later regenerated.

## Suggested next run

Start with the keys negative controls and muse5 producer-site report in parallel work queues, with one integration writer. Run the proposed brief on a controlled cohort. Instrument time spent in prepare, compile, verify, review and publication separately. Recompute new accepted bytes, unchanged prior claims, direct closures, zero-yield costs and lag after one integration cycle before expanding the policy.
