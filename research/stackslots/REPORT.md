# WCC386 11.0 stack slots

## Outcome

Four of six requested functions pass STRICT under their lane's **test-only, unproven bindings**, adding 2,524 function bytes in these trials. No accepted state was changed. The other two remain DIFF / UNRESOLVED. There is no EQUIVALENT claim. No source was installed. Original C authorship, data ownership, object identity and executable identity remain open.

| Target | Original fixture result | Fresh scratch result | Patch under patches/ |
|---|---|---|---|
| 00413d14 FAN_CheckFan | 31 displacement bytes | STRICT 652 | core14-fan.diff |
| 00414230 FAN_HandleFans | 8 displacement bytes | STRICT 643 | core14-fan.diff |
| 0040b558 ENDLEV_HandleDamp | 14 displacement bytes | STRICT 657 | prdb-endlev.diff |
| 00439454 STREAMER_Draw2 | 22 displacement bytes | STRICT 572 | core05-streamer.diff |
| 004398f0 airstrike_anim | 1156 vs 1152, lane stack control has 7 displacements plus unresolved fields | DIFF | none |
| 00403750 SOUND_ProcessConicSound | 80 vs 84 frame bytes, 68 displacements | DIFF | none |

[verdicts.json](verdicts.json) records every public, test source digest and control. Full try.py logs and receipts are in build/ss under STEM.before, STEM.final, stack.before, fan.motion and fan.real. Every patch passed git apply --check against the lane file, then was applied only under build/ss/patched and rebuilt from scratch. Whole-TU fixture counts rose from 14 to 16 of 16 for fan, 9 to 10 of 14 for endlev and 7 to 8 of 9 for streamer. All prior fixture STRICT peers passed again. Reviewing these local groupings against independent source evidence is still appropriate.

## Reproduce from the repository root

Use 64-bit Windows Python 3.11 with the project's Capstone. Run serially. The scripts use build/ss for objects, copies and try.json. Keep the patch context line endings (CRLF candidate files).

```powershell
$env:MDK_SCRATCH='build/ss'
python -B research/stackslots/lanes.py
python -B research/stackslots/check.py
python -B research/stackslots/measure.py
python -B research/stackslots/controls.py
```

lanes.py reconstructs core20's alternate stack.c from strikean.c. Its SHA-256 matched build/core20/stack.c (12cdaa981d5aea4a391a676fc58823dbce70553f128112d9e88463ad56e3ccee). It reads prdb placements from functions.csv. check.py reruns the following full comparisons. A nonzero TU exit is expected wherever another public still fails. Judge the individual rows.

```powershell
python -B tools/try.py build/ss/fan/fan.final.c --tu src/main/fan.c --placements candidates/core14/fan.placements.json --test-symbols candidates/core14/bindings.json --stack-summary
python -B tools/try.py build/ss/endlev/endlev.final.c --tu src/main/endlev.c --placements build/ss/endlev.json --test-symbols candidates/prdb/bindings.json --stack-summary
python -B tools/try.py build/ss/streamer/streamer.final.c --tu src/main/streamer.c --placements candidates/core05/streamer.placements.json --test-symbols candidates/core05/bindings.json --stack-summary
python -B tools/try.py build/ss/strikean/stack.c --tu src/main/strikean.c --placements candidates/core20/strikean.placements.json --test-symbols candidates/core20/bindings.json --stack-summary
python -B tools/try.py build/ss/3d_sound/3d_sound.c --tu src/main/3d_sound.c --placements candidates/psnd/placements.json --test-symbols candidates/psnd/bindings.json --stack-summary
```

## How to trace a lane

Choose a fresh short output directory for each invocation. Supply the actual TU name to preserve __FILE__. For example, after lanes.py run

```powershell
python -B research/stackslots/trace.py build/ss/fan/fan.c --as-name main/fan.c --out build/ss/example
python -B research/stackslots/predict.py build/ss/example/trace.json
```

trace.py uses tools/cc.py and the base profile of C:\tools\watcom-11.0, binnt\wcc386.exe with `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`. It observes only the compiler child using WOW64 hardware execution stops. It sets debug registers and resumes the stopped thread. No code bytes or allocator records are modified. A second ordinary invocation in the very same directory must emit a byte-identical complete OMF. Separate temporary directories initially failed this control because the OMF contains the source path and file metadata. The final check masks nothing. The 90 second bound applies to the observed child. No game executable is run.

Trace fields are function-local. Match passes by source order and cross-check OMF public order, prologue and characteristic homes. public_hint is tentative. Identical counts alone do not prove correspondence, especially with inline, omitted, folded or reordered bodies. The tested TUs have matching counts. Compare rough inputs (conflict savings), before (full final-sort input), sorted, references (saturated 0/1/2 in sorted order), single (the observed retain predicate for relevant single references), intervals and after. sym alone cannot identify a user local. The location key is ID@field-offset/raw-size. Negative locations are relative to the local area. For these functions subtract the bytes of saved registers following mov ebp,esp. For a true alias add its field offset to its master's base. A split field with its own location already has the displacement. The 28 bytes before FAN_CheckFan's public belong to its leading switch table.

## Verified allocator model

The Rayman 10.6 cgtrace.py and explain.py, docs/watcom_playbook_cyberstorm.md and docs/codegen_rules.md suggested the mechanism. The DLL layout, offsets and checks here are for 11.0. The debug transport was adapted from the sibling design. The Rayman ESP association and its code addresses were unsuitable for this framed PE compiler. This tool covers stack allocation and rough sorting, without a register-colour or scheduling simulator.

The following RVAs refer to WCCD386.DLL SHA-256 81460d4c6b5eaf87540eb29225d113dc360977f580b4b3991fb8e1bed441b275. The loader SHA-256 is 506dc43c0fb7034e71a309729121ab2d89cebbdce22631a60e2e2f94b1a03e89. Evidence comes from local Capstone disassembly, traced inputs and independent replay in predict.py.

1. At 730d6/730db the rough comparator 72fdc places flag 100h clear before set, then records with conflicts before those without. Compare unsigned conflict savings descending, otherwise descending ID when neither has a conflict. Equal savings get no source-order tie breaker. Several rough passes can occur. The home input can include new names and omit old ones.
2. At 6dd82/6dd87 the home comparator 65df0 sorts the temporary-name list **before** filtering. It compares ascending signed size. For equal size and equal ID, larger field offset comes first. Different IDs of equal size are tied. A 200h priority bit and procedure flag can override size in disassembly. Neither was active in the samples. They remain uncalibrated. Type code, declaration index, loop count, block and first use are absent from this comparator.
3. Both normal sorts use 824b4 / 82348 / 82420. Begin with g equal to list length. Replace g by floor(g/2) plus alternating 0,1,0,1,..., ending at gap 1. For each gap sweep left to right, exchange if the later name should precede the earlier one and repeat until no swap. Equal keys can cross on other exchanges. For a singleton the replay skips the ineffective zero-gap sweep. The low-memory fallback at 82376 was outside testing.
4. 6ddb6..6ddea walks sorted names. Usage 80h requests a home, 40h indicates assignment and flag 2 denotes an alias. Skip already assigned and true aliases. The reference pass at 6e1b8 counts surviving references with saturation at two. A master may have none while its same-ID fields have their own homes. The address-exposed path (usage 8) gets dedicated space. Usage 2 or block ffff also bypasses interval sharing. The latter path can drop an unreferenced request or a removable single instruction (6e0f5..6e13b).
5. For remaining block-local requests, 6e648 finds the interval, recorded at 6e2a3. A zero-length interval is dropped. Search newest reusable slot first (6df04, 6e48c). Raw capacity must suffice and closed ranges must be disjoint from every prior occupant. Reuse retains the location. A new slot increases the frame by (size+3)&~3, including for a one-byte local. 65d9c records minus cumulative size minus procedure bias. The initial counter and bias were zero here. Saved registers, arguments and outgoing call space are separate. No final eight-byte rounding was observed.

[measurements.json](measurements.json) gives the per-pass evidence, including synthetic assembly, costs and independent prologue readings. Raw before/after records, plain.obj and observed.obj are in build/ss/m_LABEL. All 10 observed builds equalled their ordinary OMF. predict.py consumes traced name sets, reference metadata, single-use decisions and live intervals. It computes the order, reuse, locations and frame without the final locations, frame or oracle bytes as prediction inputs. Accuracy is replay accuracy, conditional on those compiler inputs. A general C-to-IR predictor remains open.

| Sample | Rough sorts correct | Home orders correct | Frames correct vs counter and OMF | Allocated records correct |
|---|---:|---:|---:|---:|
| Synthetic | 97/97 | 48/48 | 48/48 | 82/82 |
| Lane TUs including controls and repeated peers | 240/240 | 113/113 | 113/113 | 277/277 |
| Total | 337/337 | 161/161 | 161/161 | 359/359 |

The 161 sorts cover 3,775 temporary names. These are repeated measurements on related inputs, not independent generalization rates. As a negative control I changed one observed location in a scratch JSON copy from -4 to -8. predict.py reported 4@0/4 as [-4,-8] and exited 1. The original trace exited 0. No OMF or oracle was altered.

## Controlled observations

All offsets here are decimal unless prefixed with 0x. See probes.c and the matching rows in measurements.json.

- **Declarations and use.** abc puts addressed a,b,c at -12,-8,-4. cba reverses their identities. use_cba reverses calls only and retains abc's identities. hot_b repeats b, with no change. blocks retains three dedicated slots despite disjoint lexical scopes. scoped creates b inside a block after a,c and gives it -4. The dead probe adds an unused double and aggregate with no frame change. optimized keeps the result in a register, escaped needs four bytes.
- **Type and alignment.** mixed and reverse both put char, short, float, int, five-byte struct and double at -4,-8,-12,-16,-24,-32. This is no universal float-before-int preference. three_double allocates i,b,a,c in that order. Reversing declarations produces i,a,b,c. The first double begins at -12. with_pair uses one contiguous pair and two addresses four bytes apart. split_pair instead allocates two four-byte fields of ID 6 at offsets 4 then 0.
- **Counts and loops.** cost0, cost_twice and cost_thrice give the anonymous call-result conflict (ID 4) scores 3,4,5. cost1 through cost6 give b (ID 3) 22,402,8002,160002,3200002,3200002. cost_loop_twice gives 42. This supports a contribution of 20^min(depth,5) per tested use plus two here. It does not specify every instruction's cost. pressure and pressure_hot both use eight bytes but spill different IDs. pressure_loop uses 36. Weights influence survival and earlier order, never a direct home comparison.
- **Conversions.** from_int moves a register to a four-byte FILD operand. from_uint zero-extends to an eight-byte operand. from_mem needs no slot. to_int uses FISTP into a dword and reloads EAX. to_mem goes straight to the global. to_pair reuses one dword for intervals [40,60] and [80,100]. repeated also shares one. An x87 conversion does not imply a distinct slot per occurrence.
- **Comparisons.** compare_int and compare_real both need zero local bytes even though FCOMP and FCOMPP differ. With a subsequent sqrt, root_real retains the float and an eight-byte comparison temporary (12 bytes), while root_int uses only four. Late optimizations can leave allocated space with no apparent final instruction, as in the sound trace. Counting printed EBP operands alone underestimates that frame.

## Why the patches work

**Verified.** The two fan changes were isolated. The motion-only and real-literal-only builds each passed 15/16, failing only the other target. Grouping dist and speed in a two-float motion record produces split fields with the same ID. The +4 field is placed at local -4 and the +0 field at -8. With eight saved bytes these are EBP-12 for speed and EBP-16 for dist. In FAN_HandleFans the single overshoot comparison change from 0 to 0.0 adds one final name (102 to 103). The two rand conversions still reuse -4. The four local qword intervals share -24 instead of -40. The long-lived U comparison moves from -24 to -40. With 20 saved bytes this exchanges EBP-44 and EBP-60.

**Verified.** ENDLEV_HandleDamp uses a two-int target coordinate and reordered scalar declarations. The emitted target fields land at EBP-0x34 and -0x30. There are 68 instead of 67 final names. The dedicated allocation count falls by one at equal frame size 48. STREAMER_Draw2 uses distinct row and part counters for drawing, with function-scope locals. Both versions have 99 final names, yet the initial rough count changes from 66 to 68. The baseline has ties at 1220 and 81. Its relevant four-byte names keep relative order through the final sort. **Supported interpretation.** Earlier savings ties and reassignment of loop temporaries explain the changed order. Unique reconstruction of the source declarations cannot be inferred.

## Open cases and limits

**Verified, sound.** At 00403750 the fixture resolves all fields. The byte differences are the immediate at +9 and 68 stack displacements. The trace contains four dwords, five qwords and two 12-byte points. All 11 occupy distinct storage, totaling 80 bytes even without sharing. Thus permuting those exact requests cannot reach 84. ID 75 is dropped by the single-reference path. IDs 126 and 111 occupy local -16 and -56 even though their bases do not appear in the final stack accesses. With the 16 saved bytes those would be EBP-0x20 and -0x48. The frequency and volume FISTP stores target the sound record directly. No extra conversion dword is justified by those stores.

The volume control splits radial reduction and final volume. It restores the 84-byte frame, leaving 27 displacement changes. The split diagnostic additionally separates radius squared from radial, leaving 18, all displacements. Neither is proposed as a patch. The oracle uses the same EBP-0x18 across the gain and final volume stages. Both controls separate them. **Supported hypothesis.** A different intermediate lifetime or type must change the surviving storage requests or the reserved area. Comparisons before sqrt and named projection intermediates are promising discriminators. **Open.** Which invisible home or source expression caused the extra space cannot be proved from final references. Compare the full reference graph before x87 cleanup with the regular SOUND_ProcessSound trace from the same TU.

**Verified, airstrike.** The lane candidate has the intended two homes but 1,156 bytes. Its final input has 90 names. The named resume-key control has 89 names and the correct 1,152 bytes. The sorted allocated IDs start 113,8,140,70,1,11. The desired order exchanges 1 (opt) and 11 (old_textures). They have different rough conflict histories. In the control the home sort leaves both in their input positions. [controls.json](controls.json) enumerates a sensitivity test on the trace alone. Inserting a non-allocating four-byte record at any index 0 through 24, or removing one at 33 enumerated positions, reproduces the desired ID order holding everything else fixed. These different inputs are indistinguishable by the target order. No fake C local was added. Changing the outer multiplier from 5.0 to 5 corrects homes but emits D8 rather than DC at +0x389 and changes the constant width. Rejected.

There is also a separate proof dependency. With both publics placed, current try.py reports that airstrike_camera_ has no HIGHLOW at 00439e92, and the _DATA segment proof fails in the 1,152-byte control. Eight four-byte fields remain unresolved. The seven displacements are measured outside those fields. Even a register and slot fix needs the incoming camera references and data proof repaired for STRICT. Keep both placements. Next isolate the camera's cross-product evaluation and check the whole CONST contribution, then revisit the pause expression's late temporary generation. No change to a binding or verifier was made.

**Search limits.** [search.json](search.json) summarizes the recorded screens. The exploratory generators and bulky CSVs remain in build/ss. They appended renamed functions to copied TUs for speed, checked the independent oracle outside baseline fixup fields, and sometimes tolerated tail alignment. These scores cannot certify a match or establish impossibility. Some experimental casts, narrowing, scope changes and operand rewrites change semantics or compilation, and were excluded from fixes. A failed early screen also needed correction for the leading switch table. The sound screens covered 22,998 rows and airstrike 19,502, with possible repetitions across families. None screened at zero. The only patch verdicts come from clean, single-TU try.py builds. The evidence rules out fixed-request reordering for sound and isolates a current proof blocker for airstrike. It does not rule out other natural C formulations.

