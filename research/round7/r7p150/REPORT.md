# r7p150 | STREAM_HandlePower150_ at 00435b18

**STRICT, 308 bytes.** The one-byte round 6 residue is gone. The real-tree proposal adds one claim and keeps all 21 accepted peers (5,794 bytes). The TU now tests at 22 STRICT functions (6,102 bytes) and eight existing DIFFs. This is a per-function proposal only. This lane made no publication or edits to the checkout's source or ledger.

The patch `stream.diff` is against `src/main/stream.c` from `b59848b7784cecd5ad4f32b9d0865504e94cedc7`. `x/stream.c` is the complete proposed TU. `receipts/replay.json` records a separate `git apply` to a single scratch file, byte equality of the resulting source to `x/stream.c`, and a fresh full-TU rebuild of that file. `git apply --check` also passed at the repository root.

## Source choice and evidence

The patch uses the existing `STREAM_LAYER_MATRIX` expression shared by the STRICT LightBlob and Gunter handlers. It leaves the direct `alien->origin.y` reset in place. It then uses a single `unsigned coord_bits` for all three 32-bit transfers from `pos.x/y/z` to `rmat[3/7/11]`. Every assignment feeds a real store. The coordinate order, offsets, floating-point calculations, pickup test and side effects are unchanged. There are no `__LINE__` or assert sites in this TU.

The Mac traceback in `research/evidence1/matrix.csv` row 89 supports the name and `alien_data *alien` argument. The PS1 `STREAM.CPP` record at 800f20e0 lists fixed-point temporaries and `int _v`. The adjacent PS1 handlers also use these types. They give no independent proof of a particular PC translation temporary. The PC oracle does show a clear followed by three full-word loads and stores through EAX, without conversion. See `receipts/instructions.csv`.

**D25a reconstruction.** The local name, type and cast spelling are inferred. Of the exact candidates I chose the consistent unsigned copy for all three components, in natural order. It expresses a bit-preserving transfer with no arithmetic, unlike the more speculative single-coordinate aggregate and widening-cast probes. The project already reads float bits through an integer pointer in `src/main/tr_alcmd.c` line 645. These pointer casts rely on the target Watcom implementation with four-byte floats and unsigned integers. Accessing a float through an unsigned lvalue violates portable ISO C aliasing rules. The binary establishes the result on the pinned compiler. It cannot establish that the original authors wrote these casts.

## Fresh measurements and allocation

I used the prior work in `candidates/r3b`, `research/round4/r3b`, `candidates/r5b/REPORT.md`, `candidates/r6near` (report, diff, results and traces) and `research/round6/r6near`. The round 5 pointer form reset `[edi+4]` after EDI took ECX+1ch. This addresses the right field, with two different encoding bytes at +a8h and +a9h. The next step was to keep the direct clear and introduce a register value that could change the allocator's order without extending origin across the call.

| Full TU | Bytes | Off | Register-blind semdiff | STRICT peers |
|---|---:|---:|---|---:|
| Checkout | 304 | 214 raw | Stack displacements | 21 |
| Direct reset with sibling macro | 304 | 214 raw | Stack displacements | 21 |
| Round 6 body rebased on current TU | 308 | 1 | +0ah, stack allocation 0ch vs 4 | 21 |
| Final | 308 | 0 | None | 21 |

`before_diff_bytes` in `results.csv` is the remeasured round 6 lead. The checkout metric includes shifted code and raw relocation fields on unequal extents. Only the full gate establishes STRICT. Fresh `tools/try.py` and `semdiff.rebuild` / `semdiff.differences` outputs are paired by stem in `receipts/`. No field, global or arithmetic immediate needed a source correction. The immediate in the seed belongs to `sub esp`. The earlier saved EDI displacement explains the checkout's shift from [ebp-18h] to [ebp-14h].

The debugger traces use local temporary IDs and zero-based allocation events. Origin spans IR 300..410 and layer 330..360. Both have savings 3.

| Trace | Origin / event / register | Layer / event / register | Translation temporary |
|---|---|---|---|
| orig | t23 / 6 / EDX | t47 / 9 / EBX | none |
| direct | t23 / 7 / EDX | t48 / 8 / EBX | none |
| seed | t24 / 11 / EDI | t48 / 6 / EDX | t3/8, savings 4, no register |
| 0doutxTrue | t24 / 10 / EDI | t49 / 6 / EDX | t3/4, savings 2, no register |
| bits and final | t24 / 11 / EDI | t49 / 6 / EDX | t3/4, savings 6, EAX |

In `direct`, the 15 sort inputs have layer at index 3 and origin at 7. Origin sorts first and its EDX copy affinity of 4 wins. In the round 6 seed the extra double at index 9 reverses the order but costs an eight-byte home. The round 6 stack trace places it at -12 beside the shared four-byte slot at -4.

**Prediction.** A real 32-bit copy after the reset should add a sortable value at index 9, retain the favorable layer order and stay in a general register. Replaying `research/regalloc1/model.py` on the direct list with a hypothetical insertion there puts layer before origin for savings 2, 4 and 6. This is a conditional sort calculation only. Allocation and scheduling require the compiler trace. `receipts/order.json` separates the simulation from observed decisions.

**Observed.** The reused word is input 9, live at IR 450..500 and assigned EAX at event 2. Position remains in ESI through the distance call, and alien stays in ECX. Layer wins EDX before origin gets EDI. EDI is saved at +07h and `sub esp,4` begins at +08h. After `transformPoint` at +a2h, the compiler clears `[ecx+20h]` at +a7h and starts the EAX transfers at +aeh. The final model validates 17/17 register choices and 75/75 scheduler decisions. See `receipts/final.wcctrace.txt` and `receipts/traces.zip` for full traces and controls.

## Directed search and negative results

The v4 CLI with `--model --jobs 2 --seed 7150 --iterations 150 --seconds 60` skipped this historical `regmatch1` target. I used v4 `permute.Lane.build` with two workers, `permute.object_key` deduplication within each series, `permute_model.score`, full `GateComparison` and `gate.protect` for directed trials. The 11 series took about 379 seconds combined wall time. They logged 1,536 rows including 11 direct controls, 384 distinct object keys across series and 18 exact spellings for this one target. The following are hypotheses tested and their outcomes.

| Series | Predicted effect | Observation |
|---|---|---|
| A | Carry a coordinate over the clear without the double home, or add a live pickup value. | `0doutxTrue` and `0bitsxTrue` restored the four-byte frame but loaded x before the clear, eight bytes off. `0bitsyFalse` reordered x and y, four off. Range, radius, sound and condition variants missed. Fourteen comparisons with changed constant typing broke the shared CONST proof. |
| B | Move some reads or explicit float promotions past the reset to correct scheduling. Give the move result or pickup addresses their own register. | `rYxyz_xy` left ten differences around the x87 copy. Branch, address and result forms folded or changed the test. |
| C | Vary the mask, narrowing and scale of an intermediate row or offset to retain a conflict. | Copies disappeared or introduced extension instructions. No exact case. |
| D | Change formal argument order through small transform, translation or pickup helpers to vary lifetimes. | Calls or altered schedules remained. `power_in_rangep` left an unplaced incoming public for CONST. |
| E | Stage signed and unsigned row, column and byte scaling through typed pointers and sizeof. | Only four object keys across 163 rows, all misses. |
| F | Overlap a saved coordinate with an independent y assignment to let scheduling restore x then y. Also test aliases for Kurt, the point and the matrix. | `x0_1` with a word for x was the first exact match. `x0_0` with float x had 22 differences. Stopped the series at the first successful batch. |
| G | Preserve the word using a local union, memcpy, integer field or pointer access, or more float load orders. | Nine exact integer forms. `union0` retained 22 differences and the memcpy forms grew to 384 bytes. |
| H | Keep x, y, z in source order and reuse one scalar, so one live word survives allocation. | Six exact integer forms including `xyzunsignedTrue0` and its signed counterpart. Three separate unsigned or float locals fell back to 304 bytes. A reused float gave 316. The submitted version renames the word and documents the transfers. |
| I | Reuse a row, point, layer or matrix pointer or a local aggregate to keep the same sort input without integer casts. | Aliases folded or required address and spill work. No match. |
| J | Try union conversion helpers, staged masking and aggregate-backed scalar transfers. | Only `castfloatxstructdouble` and `castfloatxarraydouble` matched. Each singles out x with a one-field struct or one-element array and an extra cast to double. Rejected as weak reconstructions. |
| K | Give the aggregate a natural shape with Point3D or float[3], or use ordinary local scopes. | No exact form. `point0XxYyZzxyz` gave 312 bytes. Stopped after the results repeated. |

Two A probes omitted a declaration for `moved` and failed compilation. Series B corrected the generator. Twelve further A word or memcpy probes lost their initializer when the first store was replaced. These are invalid probes and excluded from conclusions. All 15 peer rejections affected `STREAM_GetAlien_` through CONST. `receipts/discarded.csv` identifies each row. Some narrow types and tests against 1 also make unproven range assumptions. Only the final patch is proposed.

`receipts/search.csv` summarizes the runs. `receipts/search.zip` contains the scratch generators, per-trial source fragments in JSONL, matching CSV results, replay and audit scripts, and original pubmk output. The logs record what ran, including the early stop in F. The scripts use the repo root and the original scratch layout. `receipts/traces.zip` contains the original, direct, seed, float and word probes plus six full trace JSON files. The final source is `x/stream.c`.

## Verification and integration

The default base profile was wc110 WCC386 with `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`. All checks used `build/r7p150` and D42's fixed compiler directory. No scratch-path sweep or repository mirror was used. The result was reproduced by the full-TU build, debugger trace, real-tree proposal and patch replay.

```powershell
git apply --check candidates/r7p150/stream.diff
python -B tools/try.py candidates/r7p150/x/stream.c --tu src/main/stream.c --at STREAM_HandlePower150_=00435b18 --scratch build/r7p150 --find --segments --json
python -B tools/wcctrace.py candidates/r7p150/x/stream.c STREAM_HandlePower150_ --tu src/main/stream.c --scratch build/r7p150 --full --out build/r7p150/final.json
python -B tools/promote.py candidates/r7p150/x/stream.c --tu src/main/stream.c --placements candidates/r7p150/receipts/at.json --reviewed-placements candidates/r7p150/receipts/reviewed.json --imply --scratch build/r7p150 --json
```

`receipts/promote.json` has `published=false` and a single symbol change. The 308-byte oracle and candidate both hash to `748cbc29c84fe28434d2ed443fe103340ccb1fb4e19366742d45afdf97ec314b`. All 20 fixups (80 field bytes) resolve across 12 dependencies with closed placement and no provisional entries. The 856-byte CONST hash is unchanged, with two new witness sites at 00435b87 and 00435bf3. `receipts/peers.csv` checks each accepted peer's VA, size and digest against the oracle through all four builds and the proposal.

`python -B tools/pubmk.py build/r7p150/pub.json src/main/stream.c=STREAM_HandlePower150_@00435b18` supplied the manifest. `publish_manifest.json` retains all 21 prior claims, adds the target, keeps 30 reviewed placements and enables `imply`. Its only change from pubmk is the source pin for `main/stream.c`, set to the verified post-patch SHA-256 `94aafbcf058352c430b717948cc3a41a43bb6b3fb5c85526c7e2be42443f3e96`.

**Base refresh.** While HEAD remained b59848b, another integration changed `src/main/tr_damp.c`, `config/symbols.json` and `recovery.json`. The original proposal and base are archived in `receipts/initial.zip` (ledger prefix `689f16fffc44`). I repeated all four try and semdiff builds, pubmk, the real-root proposal, scratch patch replay and peer audit. The proposed TU entries from both runs are identical. The top-level manifest and current receipts use the updated base (ledger prefix `e005fe5fa4e4`). I checked its pins against a fresh `tools/promote.py --base` with only the post-patch stream source hash substituted.

The supervisor can apply `stream.diff` to that base and then run `python -B tools/promote.py --batch candidates/r7p150/publish_manifest.json --scratch build/r7p150 --json`. I used the single-TU dry run above on the unmodified real tree. If the integration base changes, regenerate the manifest after applying the patch.

