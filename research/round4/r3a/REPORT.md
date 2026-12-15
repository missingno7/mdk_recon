# Round 4, lane r3a

## Integration

One new STRICT function, 476 bytes. `find_jump_turngo_` at `00460d24` passed `tools/try.py` for the complete TU. All 35 earlier claims in `src/main/tr_alops.c` survived. The claim-preserving batch dry run went from 1,111 STRICT / 387,885 B to 1,112 / 388,361 B. Nothing was published.

Apply only `tr_alops.diff`. The associated files are `tr_alops.try.json`, `publish_manifest.json` and `promote.json`. The manifest pins the post-patch source tree, including 196 source hashes, and the current ledger beginning `a6c44ab4`. If the base changes, regenerate the manifest after applying the patch. The experiment used the following commands in an isolated copy with canonical tools, current source, ledger and config. The absolute scratch path ended in `build/r3a/w`.

```
python -B tools/pubmk.py publish_manifest.json src/main/tr_alops.c=find_jump_turngo_@00460d24
python -B tools/promote.py --batch publish_manifest.json --scratch build/r3a/w --json
```

`evidence/validation.json` records the hashes, totals and patch checks. The batch gate returned `published=false`. There was no symbol proposal, ledger migration or verifier change for this match.

## Why the jump matched

The initial 10 differences were a frame size, stack references and a reordered x87 multiply. The PC computes the X numerator before loading 1 for the reciprocal at `00460ea0`. Computing `dx = vxy * dx` first and assigning the reciprocal to a separate `inv_dist` gave the desired order. The first successful expression trial still had six different bytes. Trial 5 in the declaration search had three. Trial 105 placed dx first, aligned all stack references and matched. The candidate kept the Y expression together and used the inverse distance for both stores. Replacing the intermediate name with `inv_dist` and formatting the final patch preserved the result.

The X staging and declaration order are D25a reconstruction choices. The cross-platform locals do not prove the PC spelling. The inverse distance is consumed by both velocity calculations. Reusing the distance slot or computing both products early did not give the same result in these trials. WCC trace replay on the final source matched 21 of 21 register decisions, both scratch requests and 134 of 134 scheduler decisions. Compare `evidence/trace/00460d24.txt` and `evidence/trace/00460d24-replay.txt`. `evidence/instructions.json` includes the PC and candidate instruction sequences.

## Scope and method

All 35 original addresses were checked against the new ledger. The two palette packers at `004705b8` and `004703ec` and the arena activation at `00419d00` are accepted peers now. `results.csv` covers the remaining 32 functions. The result is one STRICT and 31 UNRESOLVED. No additional candidate passed RELOC_NORMALIZED. None can currently close by binding alone.

I read the current TUs, reviewed the Round 3 report and results, replayed the improved candidates on the new base and indexed the VA history. The search used a case-insensitive Python scan because rg was unavailable. The history index covers the project text formats under research, candidates and docs up to 50 MB per file, excluding this output. Prior evidence included the evidence1 matrix, Round 2a, core, render, stackslots, regalloc1 and helpers reports. PC instruction and relocation evidence took precedence.

I used `try.py` with the TU and open placements, the `semdiff` API, real WCC traces, and permuter v4 with `--model`. A scratch driver supplied guided expression and declaration alternatives to the model phase and allowed retests of the earlier regmatch list. The stock model proposals were also run in the early searches. The repository tools stayed unchanged. The searches used one worker each, at most three processes concurrently. `evidence/search.csv` summarizes 37 runs over 31 targets with 8,642 logged variants and 7,673 scored. Failures include peer rejections, compile errors and time limits. Q1 was checked directly. `evidence/trace/` includes all 31 initial traces plus three selected replays. The draw_view replay trace predates the catalog renames in the near patch. The branch and register result was reproduced in that final TU.

`evidence/asmshapes.json` covers 20 targets and two retries. The first body-only tests for `0041eb10` and `0041d4d8` imported the later names without their declarations. The retries use the original names. Both full builds with the new declarations and the corrected diagnostic probes ran. Shape tests are exploratory. Some contain unresolved fields and use only a target placement. Only the full comparison and promotion replay establish STRICT.

## Reading the files

- The CSV compares current source to the retained replay. The Round 3 seed column distinguishes previous gains. Distances use `permute.metric` and `parked.masked`, counting unequal positions plus the length gap. The raw fallback can include an unmatched table or shifted relocations. Smaller counts with different extents are exploratory only. A matching masked field cannot establish a target. See `evidence/semdiff.json` for the current (b), Round 3 seed (s), exploratory (n) and promotion (f) measurements.
- `receipts/baseline/` has all 11 TUs. `receipts/seed/` has six rebuilds from the earlier round's `near/` patches and braced bodies. `receipts/near/` contains eight separate full-TU measurements. All 135 earlier claims across the lane were checked by name, address, size and STRICT status. See `evidence/peers.json`.
- The seven diffs inside `near/` are for further research only. They apply against the same current source as the promotion diff. The separate `near/0045ef80.c.txt` replaces just the braced body of `hit_vec_bbox_2` in current `tr_alops.c` for its own near receipt. It is intentionally excluded from the promotion patch. All eight patches passed `git apply --check`. Applying the patches or body in scratch reproduced the 20 baseline, near and promotion source hashes.

## Findings for the next round

**Traversal.** Both PC branches at `0041e1a8` and `0041e1b1` jump to `0041e1bf`, skipping both scope drawing and airstrike drawing. The current source skips only the former. Guarding both reduced `draw_view` from five differences to three. The second timer pointer is still ECX where the PC uses ESI. The trace shows an equal-affinity choice at IR 380. The earlier corner and timer variants did not remove the preference. Line positions of all three `__LINE__` uses are preserved in the retained patch. Early experiments that moved `free_arena`'s log line were rejected and retried with the original line count.

In `HandleAirstrikeTargetGFX`, the PC stores `00573c58` at field `0041f254`, then `00573c5c` at `0041f25a`. The input chain associated the names in reverse order here, conflicting with the other references. Reversing the chain removed that conflict. The PC also resets these two locations at `0041d5b4` and `0041d5ae` in the traversal action. Three D8 C8 versus DC C8 self-multiplies remain at `0041f071`, `0041f096` and `0041f28f`. Widths, local squares, arithmetic order and power forms failed. No hand-coded instructions were used.

**Other gains.** Moving the center vector into function scope and changing declaration order reduced `hit_vec_bbox_2` from 77 to 58 stack displacement differences at 1,544 bytes. The two-byte parser and delimiter reloads and the 11-byte RGB555 scheduling difference persisted. The earlier exact pickup experiment needed a redundant copy and was excluded. An explicit integer switch in `event_loop` reduced 557 to 322 differences but emitted 1,556 bytes against 1,548. The two apparent call mismatches in the local semdiff pairing are nearby shifted calls. The x87 control-word setup remains a separate structural issue. The best current `traversal_load` score only ties the baseline.

**Shared math.** The PC sequences starting at `0045e9b5` and `0045eaa4` materialize a velocity address for the dot products. The candidate uses direct member offsets. Similarly, `00417fef` multiplies three point/plane pairs and stores through a third address. These agree with the shared patterns in `research/helpers/REPORT.md`. The register-blind field pairings alone do not justify rewriting structures or declaring an assembly module. For `finished_material_load`, both 0x18 and 0x1c appear in argument setup, with different scheduling of the world pointer. For larger traversal routines, unresolved call, global and member alignments remain documented in the semdiff data.

## Binding review

- `evidence/operand-corrections.json` records the two swapped scale fields and the four PC **stores** at `0042e91c`, `0042e938`, `0042e954` and `0042e970`. Each addresses `max_texture_size` at `00492330`. The near readcfg patch resolves all four. It retains 11 differing register bytes.
- `evidence/resolved-aliases.json` lists 23 additional fields resolved with existing identities in traversal. The byte test at field `0041e1ce` uses `renderer_options + 2`. Writing the test as `renderer_options & 0x20000` emits that address and resolves through the established integer. The remaining draw_view fields dropped from 23 to nine and the reticle fields from 27 to 18.
- `evidence/binding-sites.csv` records all 84 remaining unbound fields, their PC instruction sites, addends, catalog names where available, and independent PC owners and references where found. `evidence/identities.json` groups the 41 aligned names. The pre-alias versions document the earlier proposal. Independent site lists are disassembly leads for review. A missing corroborating reference is not proof of uniqueness.
- Two apparent fields fail the instruction check. The blitter's `00404812` is displaced from the PC HIGHLOW at `00404816`. Q1's `00402945` is a MOV immediate in the supplied executable. The candidate CALL field `00402946` cannot justify a callee. No attempt was made to simulate that patch.
- For `draw_view`, the BG timer pointer at `00490dd0` is independently written at `0041d8ee`. The byte at `004922c7` is catalogued as `palette_changed` and sits inside the proposed packed flash color at `004922c4`. Review storage overlap before binding it. The blit clip positions and sizes have independent stores at `00410663`, `0041065d`, `00410657` and `00410674`. The execution state base at `0049230c` is written at `00472fcf`. Noncatalog names without another observed reference still need storage or ABI evidence.
- `evidence/object-sites.csv` separately lists six CONST references and two plane_parts references in `airstrike_anim`. Those need independent constant sites and whole-segment proof. Its other 24 unbound references are included in the site table. There is no proposed config edit.
