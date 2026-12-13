# Integration 12

## Verified movie and inventory evidence

Commands ran from the repo root, with MDK_SCRATCH set to the absolute path of build/integ12 and Python bytecode writes disabled. assets and refs were read only. No commit.

* Installed candidates/movie03/mve_player.c. The new batch.json pins the post-integ11 baseline after installation. python tools/promote.py --batch build/integ12/batch.json --publish rebuilt the TU and replayed all peers before publication (A.json). 1,073 / 373,769 B became 1,076 / 374,449 B across 112 TUs. Timer 004867e0 adds 79 B, presentation 004871e0 adds 319 B and gradient 00487390 adds 282 B. No new data placements.
* python tools/funcmap.py and python tools/review_inventory.py produced the comparison against the pre-change snapshot (old.json). The review helper needed removal handling. Regenerated the summary using the same Git HEAD inventory hash after correcting the count of surviving end changes. inventory_changes.json records every changed extent and span. deltas.json gives before and after counts and sizes. Only three surviving function records differ. No surviving eligibility changed. See D36.md for each boundary and denominator.
* python tools/funcmap.py --check passed. First python tools/promote.py --repin-inventory --publish rejected the frozen D32 membership list. Applied the same three additions and two removals to objcert.membership without editing research/tumap. The surrounding mve_setup and mve_player ranges are a supported grouping for completeness checks. Historical TU boundaries remain unproven.
* Repin then passed on all 112 TUs and retained 1,076 STRICT / 374,449 B (B.json). D36 moved the C denominator from 1,170 / 494,814 B to 1,171 / 495,011 B. Including assembly the change is 1,267 / 524,043 B to 1,268 / 524,240 B. The remaining 52 C holds and 39 library holds stayed held. Three new holds bring C to 55. The 197 B increase comes solely from the three small bodies and newly assigned dispatch data.
* python build/integ12/summary.py compares against Git HEAD. All 1,073 prior function records and every prior certificate survived unchanged. Installed movie source SHA-256 equals the candidate. See summary.json for exact claims, hashes, scopes and diagnostic addresses.

## Verified runtime results and certificates

* python build/integ12/probe.py made a disposable proposal using a test closure input for matherr_. python build/integ12/publish.py rederived the collection from the pinned archives and primary with real gate closure, compared the entire record under the writer lock and checked readback. C.log records 22 objects and one segment at this stage. No scratch evidence or diagnostic link is read by runtime.derive.
* 306 STRICT entries cover 37,983 B from 153 members, including 1,541 fixups and 871 HIGHLOW fields. Three entries covering 262 B remain RELOC_NORMALIZED. See D37.md and summary.json. The 309 reviewed intervals are a subset of 501 runtime entries. No gain in the game metrics. Status and README use verify.replay, including a common input snapshot across D34, the game gate, D32 and D37.
* python build/integ12/segments.py proposed only BEGTEXT and _NULL through objcert.reviewed_heads, then required full object and segment replay and objcert.protect against the proposed state before writing and checking readback. Counts became 22 objects and three segments. The new intervals are seven and four bytes respectively. Both have sole owner segdefns. See D37.md for the separate D32 rationale. No XI, YI, DATA32, whole-library object or section claims were added.

## D34 diagnostic drift and recovery

All three first dashboard attempts stopped on the frozen order comparison. See verify/r90wcvcck/results.json. The 3,584 bytes, 109 IAT targets and 654 thunk bytes were equal. The only order.json difference was trace_transfer, 0048bd78 to 0048bd88 in the incomplete diagnostic trace. The clean scored transfer stayed at 0048e13c. Replacing just the movie object with a fresh compile of the original D34 source reproduced the frozen file byte for byte (verify/r90wcvcck/d34/order.json). The diagnostic trace still has 780 unresolved references outside the scored import link.

To retain the frozen check alongside the live source replay I added a paired control in tools/idata.py and used it from verify.py. This was an additional integration decision. Only the exact movie03 hash and 16-byte trace delta qualify. Every other order field must agree. Both links must pass the original byte and binding checks, and the control must reproduce the complete frozen order. No research files, oracle expectations or scored placement rules changed. The control requires Git blob f554e26b816f5f422a00c158407ee26d40e74d71, checked against research/idata1/inputs.json before compiling. Shallow checkouts missing that blob will fail closed. A later source change moving the diagnostic trace requires review. The added negative tests reject wrong trace changes, a shifted clean address, a different unresolved count and changed resolution order.

## Evidence limits and next steps

**Supported hypotheses.** The five tie selections and data runs are constrained by the witnesses in D37.md. Repeated sites can share a TU. The unique slot test holds all other placements fixed. This supports replay under the reviewed wc110 profile. Historical library selection, extraction order, and global uniqueness across all libraries remain unproven. No complete D27a BSS certificate follows. An unassigned zero at 004814a5 is checked for value only.

**Speculation excluded from credit.** Caller spellings for 004793e0 and 004793f3 and identifying the destination of 0047c380 as _WinMain@16 would go beyond the evidence. Seek independent callers with symbol records and a verified game entry binding. Keep the two corrected MVE readers open pending full relocation and eligibility proof. No claims rely on the shorter or operand-reversed dispatch experiments.

**Review items.** Carry D36.md and D37.md into the supervisor's decision record, including the paired D34 diagnostic control described above. The workspace instructions reserve docs for the supervisor. Leave unrelated permuter changes untouched. The initial raw git diff --check flagged Windows CRLF as whitespace. With core.whitespace=cr-at-eol the scoped diff passes. The installed movie file retains the supplied bytes.

## Scratch path experiment and checks

The second dashboard attempt used separate scratch subdirectories under build/integ12 and failed the tr_alcmd data proof (see *2.err). Running python build/integ12/one.py reproduced the difference in isolation. At the short root _TEXT measured 120,055 bytes and the proof passed. With an extra /verify component _TEXT measured 120,059 bytes, .debug_info grew by seven bytes and tcmd_alien_ reported an independent difference (path.log). This demonstrates path sensitivity in this setup. The compiler mechanism remains unknown. Final checks used the short root with per-run temporary directories. No data proof was waived.

* python tools/test_gate.py passed 65 tests (gate3.log).
* python build/integ12/run.py tools/test_idata.py passed eight tests (idata2.log). The run.py wrapper directs idata.BUILD_DIR into the assigned scratch area and runs the named script.
* python tools/test_runtime.py passed seven tests including the nine original negative controls (runtime2.log).
* python tools/symbols.py check passed with 2,342 bindings and 1,076 matched (symbols.log). python tools/funcmap.py --check passed with 1,878 entries (map.log).

* python build/integ12/run.py tools/verify.py --objcert, tools/status.py and tools/readme.py each exited 0 through the same wrapper. See verify.log, certificates.json, status.json, readme.log and the generated README. PowerShell labels the normal Working in message on stderr as NativeCommandError. All three native exit codes were zero.
* Confirmed status and README show 979 / 1,171 C functions (345,220 / 495,011 B), including 47 / 64 MVE (3,962 / 7,781 B). Including assembly, coverage is 71.4%. Runtime stays separate at 306 STRICT and three RELOC_NORMALIZED. Final counts are 22 objects, three segments, one section (3,584 B) and 109 separate import thunks (654 B). Scoped git -c core.whitespace=cr-at-eol diff --check exited 0.
