# Round 2, lane A

## Verified outcome

Two new STRICT functions total 448 bytes. Both have closed dependency records. No canonical source, configuration, placement, boundary or verifier was edited. These are candidate patches for supervisor review. No object or image match is claimed.

| Oracle VA | Public | Bytes | STRICT functions in full TU before and after | Patch |
|---|---|---:|---|---|
| 00470348 | convert_palette_rgb32_ | 164 | 9 to 10 | [palette](strict/00470348.diff) |
| 0042d9c0 | texture_set_frame_ | 284 | 1 to 2 | [picture_frame](strict/0042d9c0.diff) |

All 18 targets were DIFF on fresh controls. The other 16 remain UNRESOLVED. Four useful intermediate patches live under unresolved/ and are excluded from the yield. Each patch is relative to the original canonical TU and was replayed independently. In particular, the RGB444 receipt does not assume the RGB32 patch. No EQUIVALENT or RELOC_NORMALIZED result is being counted.

## Evidence and method

I used the per-target history in research/small1, the wcctrace1 leads and the Mac and PS1 matrix keyed by VA. The matrix supplies no independent local declarations for the two hits. Their source spelling is inferred. The receipts prove the emitted extents and bindings. For 00460d24 and 00425f60 the inventory labels differ from the compiled public names. Both labels and the available signatures and PS1 records are in [results.csv](results.csv).

* Rebuilt the full TU for every target with tools/try.py and the single target placement. No test symbols. Used tools/semdiff.py through rebuild and differences on that same set, then repeated on the six patches. See [controls](semdiff.csv) and [replays](semdiff_replay.csv). The three RGB32 field flags compare byte accesses across different pointer increment schedules. The indexed version recovers the complete original bytes. The one immediate flag is the 0x38 versus 0x3c stack reservation at 00460d29. I found no separate incorrect field, literal or global to change.
* Ran tools/wcctrace.py on each of the 17 Watcom controls. [traces.json](traces.json) contains allocator events, scratch decisions and first aligned differences. Keys use the small1 index. Prefix t denotes control, v denotes a retrace of a close variant for 4, 7, 11, 14 and 36 or a control of a binding case, and ct7 denotes the final RGB32 patch. For v7 and v11 the function bodies come from build/mixB/palette/r19.c. MSVC42 uses a different compiler.
* [shapes.json](shapes.json) records eight tools/asmshapes.py collect runs over representative C choices. The RGB444 comparison is a marked instruction window. The other seven compare full encodings. Each sample aN means first search choice N for that function, c37 is the indexed RGB32 hit. An empty oracle group only rules out those samples. Unknown fields can also prevent equality. The original opthelp window had no matching resolved push in the ledger comparison, so I repeated it over the full function. An incorrect diagnostic-lines epilogue marker was likewise replaced by full-function comparison.
* [runs.csv](runs.csv) records 28 bounded searches with 2,851 compiler attempts including controls and invalid variants. I scheduled targets by increasing size in batches, with a pool limit of 24 of 32 logical CPUs and one worker per independent permuter process. Later targeted passes used fewer processes. Elapsed times are wall seconds, not measured CPU. The largest sum of search wall times on a target was 113.62 s. The search was finite and guided, with no attempt to exhaust all C forms. The MSVC42 pass used supported v3 choices only. WinMain was left at the documented Q1 patch per the binding stop rule.
* In scratch I supplied ordinary body alternatives as root choices to v4 --model, bypassing its historical already-listed filter as in small1 and retaining model expansion for descendant proposals. No scoring, expected bytes, acceptance or protection logic changed. First passes used 35 additional iterations, follow-ups one. Limit 260 s per run. Labels a, c, d, e, f and g denote initial guided, indexed/narrowed palette, scratch and mask refinements, binding screens, scope/grouping and final arithmetic or traversal passes. A scratch output-name collision aborted the first follow-up before compiling. It was rerun under c. Invalid declaration combinations caused six compile errors in c7 and four in a26. Trial errors include duplicate rejections. Some changes lost free_arena_, get_free_alien_ or d3d_reset_batch_ and were discarded. No dummy, padding, volatile, hidden statement or code-byte technique was used.
* Each receipt in receipts/ is named by VA. It contains the complete gate rows and build stamp, old STRICT records, counts, target metric and peer placements. Controls for untouched targets were rebuilt too. I ran gate.protect against the fresh control and ledger functions, checked named peer VAs and checked existing data obligations with gate.check_records for versioned entries. Both hits also passed a second tools/try.py replay. All six diffs passed git apply --check and were applied only to scratch copies. The final audit reread source hashes, checked prior STRICT records, full extents, fields and equal resolved SHA-256 digests.
* fresh_off and final_off use tools/permute.py metric. These are diagnostic distances which mask unknown fields and can compare raw objects at unequal lengths. They do not prove binding or equivalence. try_missing is from the initial single-placement try.py. final_missing comes from the full ledger replay and can increase when data proof is required or an unequal extent becomes equal. old_diff is the supplied historical number. A run's trial minimum can be worse than the unchanged control. The selected column identifies the retained trial before comment cleanup.

## Findings and negative results

### Closed matches

**00470348.** The pointer loop moves dest into ESI and produces 160 bytes. The archived indexed form reaches 164 but differs in eight bytes. The trace shows equal savings of 182 for level and the loop index. The starting indexed version assigns EBX to level and ESI to the counter. I expected a separate bright-loop induction variable to change that tie. Trial c7/37 uses dest[i] and dest[j] with a branch-local j. The final trace shows j assigned EBX at decision 4 and level assigned ESI at decision 6. asmshapes reproduces all 72 instructions. The _brightness field resolves to 00574242. [Full receipt](receipts/00470348.json).

**0042d9c0.** The control emits 268 bytes and 106 instructions. The archived build/mixB/picture_frame/r10.c table lookup gives 111 instructions but the conversion homes are reversed. Frame and current are forced out of registers at savings 163 and 143. I tested naming the pixel count and the second table index to change temporary lifetimes while keeping the table access explicit. Trial a14/26 reaches all 111 instructions with the cast comparison, loop-local calculation of index, data_index, pixels and the early changed initializer. This does not isolate a unique necessary declaration order. Both __CHP sites and the calls to apply_texture_delta_, release_texture_ and create_texture_ resolve. The 136-byte local apply_texture_delta_ remains STRICT. [Full receipt](receipts/0042d9c0.json).

### Remaining leads and hypotheses

* **0042b468** went from 96 to 99 bytes and 23 to two differences. Separating the copy from reading c and delaying line writeback recovers the required load, two increments and store. The reload and test use BL in place of DH. On v4 the scratch request at IR 450 starts at 3 and picks BL after the EBX request at IR 320. Splitting row and gap, changing stop tests and copying through the end pointer did not recover DH. Next check which earlier byte test the optimizer folds away while still consuming a scratch choice.
* **004705b8** went from 14 to six differences. Narrowing through byte then unsigned short recovers the green mask order. The 20-instruction mask window matches. Count at decision 7 and t33 at decision 17 have savings 165 and 161 and both lose the remaining EDI option. Count and a spill use opposite EBP-12 and EBP-16 homes. Separate channel locals, first-mask casts, OR trees, destination indexing, traversal and counters did not swap them. Compare the final home-sort inputs against the sibling 555 and 565 conversions.
* **00404690** went from 20 to 14 differences when x was added to frame before the row term. The LEA now uses EBX but still writes EDX instead of EAX. Six clip references and HIGHLOW placement remain open. The Mac grade C BLIT_s signature is weak evidence.
* **004398f0** went from 1,156 to 1,152 bytes using a named resume-key expression, consistent with the earlier stackslots control. Seven stack displacements exchange opt and old_textures. Both are excluded from registers at savings 8066 and 8860. Different eye, model-reference and material scopes failed. The signature supports opt only. There are 33 missing fields on this replay. Establish the camera peer and data proof before pursuing another home change.

### Other unresolved cases

* **00486c60** retained EDX instead of ECX for the period load and add after timeGetTime. Named period, deadline and lateness forms did not help. A compiler-specific MSVC trace would be needed to establish causality.
* **004026d0** retains CL instead of BH. The first scratch request takes BH, then IR 190 starts at 5 and picks CL. Splitting delimiter lifetime, capturing ctype operands, changing inner scan form and moving restoration did not change the required scratch reuse.
* **00425f60** has a tie for t41 with zero affinity for EAX and EDX, while t42 favors EDX by four. The first LEA uses EAX and the second is hoisted before sprintf. Format and buffer aliases, key size, row increments and loop scopes failed. Three CONST fields are also open on ledger replay.
* **00460d24** has strong signature and PS1 local evidence. dx, vxy and dy each save six and are forced to memory. Splitting height temporaries and changing the reciprocal and product grouping did not recover both the second branch home and multiply before FLD1. One sample recovers the frame reservation but changes earlier stores.
* **0046d1e8** retains the EAX common-store path instead of a direct store of one at 0046d43b. pickupnumbers and name both save 28. The former gets ESI and the latter spills. Direct branch stores disturbed earlier code even with slot, lookup and pointer alternatives. The PS1 locals support the existing names.
* **00471ea4** retains eight home changes. material saves 88 and the backdrop cursor t217 saves 142, both excluded. Separate pass counters and shorter aliases were intended to change home order. Many variants broke d3d_reset_batch_ and none survived with fewer differences.
* **0045f588** retains 19 changes across inter, t and a Y-min nt. Decisions 8, 9 and 11 show forced memory with savings 12, 11 and 8. PS1-order locals, vector and center staging and separate face scopes failed to improve the control.
* **0041e128, 0041ef90, 0042e654 and 00471290** have 25, 27, four and 20 missing references. Respectively, the remaining code leads are the timer pointer ECX vs ESI, three x87 self-multiply encodings, parser DL vs CL and final alpha state ECX vs EDX. Timer staging, commuting the squared operands, parser break forms and a branch-local batch pointer did not improve the protected controls. In the last case state_header excludes EDX and the two candidate temporaries both save five. Resolve the data and call targets first.
* **0040272c** has the documented Q1 replacement of check_cd at 00402945 and ten unbound references. The one masked difference understates this blocker. No attempt was made to simulate the patched bytes in C.

## Replay

From the repository root, the following commands reproduce the two scratch-only try.py checks after creating fresh copies. Compare the individual rows even if a different public in the same TU remains DIFF. The canonical source digests and complete profiles are in results.csv and the receipts.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
New-Item -ItemType Directory -Force build/r2a/check/src/d3d,build/r2a/check/src/main
Copy-Item src/d3d/palette.c build/r2a/check/src/d3d/
Copy-Item src/main/picture_frame.c build/r2a/check/src/main/
git apply --check candidates/round2a/strict/00470348.diff candidates/round2a/strict/0042d9c0.diff
git apply --directory=build/r2a/check candidates/round2a/strict/00470348.diff candidates/round2a/strict/0042d9c0.diff
python -B tools/try.py build/r2a/check/src/d3d/palette.c --tu src/d3d/palette.c --at convert_palette_rgb32_=00470348 --profile base --diff --scratch build/r2a/p
python -B tools/try.py build/r2a/check/src/main/picture_frame.c --tu src/main/picture_frame.c --at texture_set_frame_=0042d9c0 --profile base --diff --scratch build/r2a/f
python -B tools/wcctrace.py build/r2a/check/src/d3d/palette.c convert_palette_rgb32_ --tu src/d3d/palette.c --scratch build/r2a/t
~~~

Suggested integration order is to review the two strict/ diffs separately, preserve the current ledger peers and then investigate the diagnostic-lines scratch rotation. No changes were installed.
