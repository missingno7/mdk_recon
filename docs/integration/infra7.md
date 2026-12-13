# Infra round 7 — replacing initialized contributions

## Verified findings

The old promotion guard compared complete dictionaries before the final symbol replay. That rejected even a change confined to the coordinates of independently DIFF peers. I reproduced `lost or changed data obligation CONST` on all four archived trials. All four keep the original CONST address, size and SHA-256. The actual growth control below exercises a different case where all three fields change.

The fix is in `tools/promote.py`, `tools/object_data.py`, `tools/gate.py` and `tools/test_gate.py`. No source, inventory, accepted ledger, symbol database, profile or asset was changed. All candidate runs were dry. The gate suite uses its own temporary ledger and symbol database for its transaction tests.

### Suggested decision text

During promotion only, allow a TU to supersede its own pinned CONST, CONST2 or _DATA record with the same segment name after fresh proof under D15–D20 and D24. Every old STRICT claim must replay with unchanged identity, extent, scope and boundary or owned-data obligations. Require the candidate record from those and any new STRICT claims to replay exactly with final bindings and no provisional code placements. The replacement must cover the entire old DGROUP interval, retain every proven incoming HIGHLOW at its original VA and match both the locked image digest of the new interval and the prior digest on the old subrange. The image dword fixes the target even when local offsets change. Recompute any permitted DIFF exclusions from scratch. Require fresh whole-state replay, including global non-overlap, before acceptance. Keep _BSS pins exact. Ordinary verification still requires exact record equality, including excluded coordinates. No data bytes earn function credit.

This interprets supersession conservatively. A smaller or disjoint replacement, disappearance of a formerly proven site (even in an unclaimed peer), or replacement by another segment name still needs separate review. Promotion JSON includes the old record in `superseded_data` and the proposed one in `entry.data` on success. A staged change alone does not establish global verification. Check the exit status and the final entry.

### Dry runs with the original claims and reviewed maps

| Input | Exit | Prior → proposed STRICT | Proposed code bytes | CONST proven sites | Excluded coordinates |
|---|---:|---:|---:|---:|---:|
| core27d, `build/core27d/control.c` | 0 | 45 → 46 | 11,010 | 67 → 70 | 158 → 155 |
| core27d, `candidates/core27d/traverse.c` | 0 | 45 → 46 | 11,010 | 67 → 70 | 158 → 154 |
| core29c, `build/core29c/pair.c` | 0 | 19 → 19 | 5,366 | 54 → 54 | 99 → 99 |
| core25c, `build/core25c/finish.c` | 0 | 36 → 36 | 11,517 | 75 → 75 | 66 → 67 |
| vm01a, `candidates/vm01a/tr_alcmd.c` | 1 | 27 → refused | — | — | — |

Both traverse proposals retain every prior function and add only `fix_connect_` at 0041c22c, 804 bytes STRICT, pending-binding. Its CONST fields resolve as 0041c314 → 004945a4, 0041c3f7 → 00494578 and 0041c49d → 00494548. Its pool remains 1,788 bytes at 00494068. The two proposals are alternatives for the same TU.

Power150 remains UNRESOLVED. Excluded sites 00435b86 and 00435bf0 move to 00435b87 and 00435bf3. In the combined core25c trial, draw_blit_alien, tpath_alien and CalculateObjectTFBBOX also remain UNRESOLVED. Separate local `promote.prepare` checks isolated the two edits against the lane's bbox-only C. Clipping moves six exclusions and path math replaces nine with ten. Each preserves all 36 claims. The combined archive received the full global replay.

The archived vm01a source predates the accepted interpreter. The requested implication path refuses the old name sub_416260 in favor of blit_transparent_pixels. Without implication the gate refuses loss of gosub_error_, with unresolved fields 00440331 and 00440360. The retained field at 0045d74c implies 00496fbc against 00496c14. The archived source cannot replace the current TU. This is a negative control, not a reconstruction of its historical ledger.

## Controls and reproduction

Run from the repository root with `$env:MDK_SCRATCH='build/infra7'` and `$env:PYTHONDONTWRITEBYTECODE='1'`. Keep the short scratch path for whole-state checks.

- `python -B tools/test_gate.py` passed 42 tests including both mandatory fixtures. The new transition test builds adjacent trig readers in isolation. Adding the earlier reader grows CONST from 8 bytes at 00496c04 to 16 at 00496bfc. The later reader remains STRICT with a changed local offset. The test rejects a lost old function, a wrong literal with and without implication, conflicting sites, a dropped record, a lost witness, shrinkage, a wrong prior digest, _BSS changes and stale ordinary replay. See `test_gate.txt`.
- `python -B tools/verify.py` before and after the change verified 98 TUs, 842 STRICT functions, 304,959 bytes and 24 RELOC_NORMALIZED. Of the STRICT functions, 229 are closed and 613 pending-binding. See `baseline.txt` and `verify.txt`.
- `python -B build/infra7/check.py short` runs the five CLI proposals in order. Each uses `python -B tools/promote.py <source> --tu src/main/<unit>.c --placements candidates/<lane>/<unit>.claim.json --reviewed-placements candidates/<lane>/<unit>.placements.json --imply --json`. The driver records individual exit codes even on refusal. See `short-*.json` and `short-*-summary.json` for full commands, records and deltas. The pre-edit run used `check.py before`. Rerunning that label with changed tools would overwrite the archived baseline.
- `python -B tools/promote.py candidates/vm01a/tr_alcmd.c --tu src/main/tr_alcmd.c --placements candidates/vm01a/tr_alcmd.claim.json --reviewed-placements candidates/vm01a/tr_alcmd.placements.json --scratch build/infra7/vm --json` produced the second refusal saved in `vm-no-imply.json`.
- `python -B build/infra7/audit.py` compares the CLI receipts to the accepted ledger and pre-edit row verdicts and writes `results.json`. `python -B build/infra7/isolate25.py` writes `isolate25.json` for the local peer checks.
- `python -B build/infra7/controls.py` records the fixture diagnostics in `controls.json`. Changing idle_ gave extent 12 versus 7. A wrong literal failed at CONST 00496bfc +0. Reordered reads conflicted at 004402bd. A separate two-TU trial gave the preceding eight bytes to another TU and correctly refused overlap at [00496bfc,00496c04).
- `git -c core.whitespace=cr-at-eol diff --check` passed. Plain `git diff --check` flagged carriage returns in the two files already tracked as CRLF. Original line endings are preserved.

## Negative environment result and open question

Initial runs with per-case scratch subdirectories (`check.py after`, receipts `after-*.json`) exposed a separate reproducibility issue. The isolated, power and finish runs failed global replay in the unchanged tr_alcmd TU. The full run passed. `python -B build/infra7/paths.py` reproduced this on the canonical TU alone. Two builds at the short root and one under `/full` emitted 103,868 bytes for tcmd_alien_ and verified 27 functions. Builds under `/isolated`, `/power` and `/finish` emitted 103,864 bytes and verified only 26 locally. The source and preprocessing stamps agreed throughout. See `paths.json`.

**Supported hypothesis.** The base-d2 output depends on scratch path characteristics. These runs do not establish the compiler mechanism or a universal length threshold. No workaround was added to the gate. A compiler-internals explanation would be speculation.

**Next steps.** Review the supersession rule and the isolated fix_connect proposal together. Recheck the intended integration scratch path with the canonical verifier before a supervised batch. Investigate path-sensitive base-d2 emission separately. The ledger remains at 842.
