# Shared x87 math in MDK

**Five viewport functions gained STRICT in plain full-placement tries, 320 bytes in all. None of the 16 tested functions containing the five kernels passed STRICT.** The most useful change for review is the [isolated project_point patch](patches/core07-xform3d-isolate.patch) with [mat_inline.h](patches/mat_inline.h). It reproduces the five gains on its own. The patched `project_point` still has a large, incorrect stack frame. Treat all patches as experiments.

**Verified** means a result reproduced by the commands below. **Supported** covers a source or cross-build interpretation consistent with several observations. **Speculation** identifies an undetermined historical choice. All PC VAs are hexadecimal, ends exclusive. Names on PC are working labels from the placement lists, the inventory and the Mac crosswalk. Port spellings are identified separately.

## Changes in function verdicts

**Verified.** I froze the lane sources, local headers, full placements and supplied test bindings in `build/helpers/input`. Some lanes changed during exploration. I refreshed the changed inputs and reran their paired tests. [inputs.csv](inputs.csv) records the snapshots and live checks. [environment.json](environment.json) records the audit-time project inputs. The 12 TUs have 259 distinct placed functions. In plain `tools/try.py` runs the distribution went from 47 STRICT, 146 RELOC_NORMALIZED and 66 DIFF to 52 STRICT, 141 RELOC_NORMALIZED and 66 DIFF. Every prior STRICT verdict survived. DIFF is an unresolved comparison, including cases with matching length. No EQUIVALENT claim, promotion, binding, inventory edit or accepted-state change.

The five gains were identical for the full math patch and the isolated change. The object code of these five peers was unchanged. Each went from RELOC_NORMALIZED to STRICT.

| PC VA | xform3d function | Bytes |
|---|---|---:|
| 0046da10 | project_divide | 56 |
| 0046da48 | project_center | 68 |
| 0046da8c | project_left | 68 |
| 0046dad0 | project_middle | 60 |
| 0046db0c | project_right | 68 |

The near-threshold FCOMP field in `project_point` moved from 0046e273 to the actual HIGHLOW at **0046e27b**. All 23 incoming fields now support the 184-byte CONST contribution at 00497d18. The oracle payload hash agrees with the receipt. The indirect projection call's field moved from 0046e2ca to 0046e2d2, still two bytes before 0046e2d4. This leaves _DATA unproved, so `set_projection` and `xform_pt3D2D` stay RELOC_NORMALIZED. See [viewport.json](viewport.json). Full-patch _TEXT is 2,304 bytes against the proposed 2,300. The isolated variant is 2,292. Neither proves object layout.

[before_after.csv](before_after.csv) covers every placed function in both plain and applicable fixture runs. [trials.csv](trials.csv) adds error details, size, exact windows, homes, control variants and unplaced helpers. [runs.csv](runs.csv) locates the 69 complete receipts. Fixture-only STRICT is ineligible for acceptance. The core07 test fixture currently gives the same 7 → 12 STRICT as plain. The historical 14 fixture successes did not reproduce under the current object checks.

## Census and register contract

**Verified.** The three `pe.py check` runs passed. [census.py](census.py) reads pinned PE images, then searches every possible memory FLD m32 start in AUTO. It compares contiguous decoded instructions with general registers renamed consistently, preserving displacements, widths, register reuse and x87 indices. An independent exact-byte search of the same sections returned identical site sets. Each hit starts and ends on decoded boundaries within one owner and contains no HIGHLOW. Sibling starts come from `research/tumap/functions.csv`. The complete mapped extent had the same relocation and E8 field positions and equal bytes outside those fields for every sibling hit. That is corroboration only. Sibling target identities and boundaries have no STRICT claim.

| Kernel | Primary seed | Bytes | MDKD3D | MDK95 | MDK3DFX | EAX, EDX, EBX |
|---|---|---:|---:|---:|---:|---|
| cross | 00476885 | 50 | 12 | 10 | 10 | vector A, vector B, vector output |
| dot | 004097eb | 24 | 6 | 6 | 6 | vector A, vector B, scalar output |
| planedist | 0040be94 | 29 | 7 | 7 | 7 | point, plane, scalar output |
| vecmult34 | 0046dcd7 | 91 | 11 | 11 | 11 | 3×4 matrix, point, output XYZ |
| vecmult34_nt | 0046dd3b | 76 | 1 | 1 | 1 | same, omit translation |

[signatures.json](signatures.json) gives the complete instructions, normalized shape and digest. [sites.csv](sites.csv) contains all 107 occurrences with surrounding instructions, owner intervals, primary call counts and masking details. [roles.csv](roles.csv) gives a proposed meaning for each pointer at each site. [counts.csv](counts.csv) summarizes the scan. These counts apply to the specified uninterrupted instruction shapes. Arbitrarily rescheduled or algebraically related code is outside that definition.

**All primary occurrences** span 17 owners in 11 proposed TUs. Addresses in this table are sites inside the named functions.

| Kernel | Function | Sites |
|---|---|---|
| cross | los2mat | 00412415, 004124f8 |
| cross | STREAM_AddLayer | 00434b52, 00434bfa |
| cross | STREAM_GetLookMatInStream | 00436762, 004367a5 |
| cross | STREAM_CreateCamera | 004368b6, 004368fb |
| cross | airstrike_camera | 00439e02, 00439e45 |
| cross | set_test_camera | 00476885, 004768ca |
| dot | cyl_bsp_coll | 004094b3 |
| dot | cyl_bsp_coll_node, lane bsp_sweep_node | 004097eb, 004098d8 |
| dot | tinertia_alien | 0045e9b5, 0045eaa4 |
| dot | tmove_bullet | 00462991 |
| planedist | cyl_bsp_coll_node | 004096c9, 0040973c |
| planedist | BSP_PlaceObjects | 0040be94, 0040beb9, 0040c0b9 |
| planedist | camera_check_walls | 00417fef |
| planedist | tmove_bullet | 00462bd2 |
| vecmult34 | animate_tform | 0043b095 |
| vecmult34 | CalculateObjectTFBBOX | 0043f39c, 0043f408, 0043f474, 0043f4dd, 0043f546, 0043f5af, 0043f618, 0043f681 |
| vecmult34 | transformPoint | 0046dcd7 |
| vecmult34 | project_point | 0046e1ee |
| vecmult34_nt | mat3_mul_vec | 0046dd3b |

**Out-of-line check.** Only the last two matrix forms have an owner consisting of the usual EBP frame, a kernel, frame teardown and return. The affine owner 0046dcd4 has 12 direct call sites, the no-translation owner 0046dd38 has one at 0043ac75. Both have corresponding standalone bodies in both siblings. The affine operation also expands in ten other primary locations. The no-translation operation occurs only inside its standalone owner. No standalone instance of the measured cross, dot or plane sequence was found. The two missing sibling crosses are both in the D3D options camera. [deep.csv](deep.csv) also shows that all 12 decoded FSUBP ST(5) and 24 FADDP ST(5) sites in the primary inventory belong to these kernels.

**Supported interpretation.** The same arithmetic appears behind ordinary PC wrappers and as a fixed register operation in selected callers. The three vector helpers without PC wrappers are particularly consistent with a shared macro or an intrinsic with a register contract. For affine, an external `__inline` definition is plausible. A wrapper around a shared lower-level operation also explains why callers in several TUs can expand the math while the linked image has just one standalone body. The second model fits the call controls below. The presence of a wrapper alone cannot decide this. **Speculation.** The original PC header may have supplied Watcom-specific inline assembly under the `inasm_MAT_` names. There is no recovered PC header or proof of a separate assembly module. No assembly, code-byte substitution or change of compiler flags was used.

## Independent port evidence

### Mac PowerPC

**Verified.** The update PEF code hash agrees with `research/mac/pef.json`. The tracebacks in `research/mac/functions.csv` supply the following names and parameter types. Scanning aligned relative BL words gives the same owner names and multiplicities as the primary sites for all three named kernels after removing the D3D-specific camera. This independently identifies the short dot sequence and distinguishes it from plane distance.

| Mac offset | Function and parameters | BL sites |
|---|---|---:|
| 000701ac | inasm_MAT_dot(Point3D *, Point3D *, float *) | 6 |
| 00070210 | inasm_MAT_cross(Point3D *, Point3D *, Point3D *) | 10 |
| 000702a8 | inasm_MAT_planedist(Point3D *, Plane3D *, float *) | 7 |
| 0006f66c | unnamed affine body | 22 |
| 0006f6dc | unnamed no-translation body | 1 |

[mac.csv](mac.csv) contains disassembly. [mac_bl.csv](mac_bl.csv) maps each branch. The first unnamed routine reads a matrix through r3, a point through r4 and writes three singles through r5. The second uses the same stride without the translations. Both are in the unnamed gap before `matmult3x3`. The eight bounding-box branches, two from `airstrike_anim` and one from `animate_tform` reach 0006f66c. The unnamed caller at 0007002c branches there at 00070060 before testing the transformed coordinates. The only BL to 0006f6dc comes from `animate_alien_model`. These are **supported** role assignments. The PPC fused operations, sequential cross stores and plane summation differ from PC, so PPC does not establish PC rounding, alias behavior or spelling.

### PS1 MAIN.SYM

**Verified symbol facts.** [ps1_functions.csv](ps1_functions.csv) lists the typed functions, file and line, and parameters. `DUMMY.CPP` line 251 has a real 392-byte `void inasm_MAT_cross(Point3D *A, Point3D *B, Point3D *res)` at 800702b0. The other four are address symbols, without typed function records or established source filenames in this extraction. In both MAIN.SYM and TEST.MAP the two vector-matrix names have exact aliases.

| MAIN.SYM | Name or alias | Proposed SCPS_100.52 | Resident / overlay 7 JAL words |
|---|---|---|---:|
| 800702b0 | inasm_MAT_cross__FP7Point3DN20 | 80070308 | 0 / 8 |
| 800881f4 | inasm_MAT_dot | 80088270 | 11 / 0 |
| 800882b0 | inasm_MAT_planedist | 8008832c | 15 / 0 |
| 80087efc | inasm_MAT_vecmult34 = matvecmult3x4 | 80087f78 | 8 / 7 |
| 80088084 | inasm_MAT_vecmult34_nt = matvecmult3x4nt | 80088100 | 1 / 0 |

**Supported disc interpretation.** The disc and symbols are different builds. I used the local shifts in the [PS1 study](../ps1/REPORT.md), +88 for cross and +124 for the untyped cluster, and checked function ends, argument loads, math, result stores and aligned JAL targets on the extracted images. The eight cross calls fall two each in overlay-relative `los2mat` and the three STREAM owners in the table. The other helpers likewise have callable fixed-point bodies using a0/a1/a2. [ps1_symbols.csv](ps1_symbols.csv) includes the separate MAP addresses and decoded operations. [ps1_jal.csv](ps1_jal.csv) gives raw word offsets. Counts are direct JAL evidence, without assuming every aligned word is reachable or excluding additional inlining.

`XFORM3D.CPP` lines 330 and 394 have 36-byte `xform_pnt(flixed *mat, Point3D *pnt, Point3D2D *trpnt)` and `xform_pt3D2D(Point3D2D *pt)` records. At the separately supported +180 shift both are diagnostic wrappers passing strings to 800a49d0, including the first string `xform_pnt`. See [ps1_xform.csv](ps1_xform.csv). `DRAWBSP.CPP` line 348 and `STRIKEAN.CPP` lines 33 and 211 have only eight-byte bodies. The port provides names and roles, with little evidence for the retail expressions in those wrappers.

### 1996 DOS demo

**Verified.** The hash-checked, relocated LE code image had zero exact or register-renamed hits. [demo.csv](demo.csv) separately searches x87 operation order inside the 571 recovered frame spans, allowing intervening integer instructions. These are leads, including other uses of dot arithmetic. The six component-wise cross patterns contain no call. Examples at 00035a38 and 00035a8f and again at 000416fc and 00041753 each store one difference before evaluating the next component. At 00016431 the centre/plane calculation adds the D term last. Recursive frames 000189e8 and 00029500 each evaluate two signed distances directly, with the same 0x2c node stride. The squared length at 000131e9 is also local. No separate call is needed at those arithmetic sites. There is no secure one-to-one demo mapping for the option or airstrike cameras.

The routine at 0003b2a4 is a three-pointer affine body with seven direct calls, and 0003b90c has 16. The latter computes the three rows again locally before clipping. It does not call 0003b2a4. Both spill the three register arguments and calculate one row at a time. [demo_calls.csv](demo_calls.csv) records the callers. This supports a distinction between the public point operation and its use in projection. No demo counterpart of the no-translation body was established.

## Proposed C and controlled compilation

**Proposal.** Keep the five operations together in a private shared `src/include/mat_inline.h`, a working filename. The [complete compiled source](patches/mat_inline.h) is supplied here for scratch copies. It uses the point and plane fields from the caller's existing geometry and BSP headers. Keep the public functions in `share/xform3d.c` and their declarations in `xform3d.h`. Only substitute at the identified sites. There are also ordinary expressions for these operations in the same TUs. The proposed macros take stable pointers, with the destination last, and may evaluate arguments repeatedly. Keep them as standalone statements. They have no general side-effect or aliasing guarantee. The STREAM experiment retains the lane's wall cast. Reassociation, signed zero, intermediate rounding and spill differences remain reasons to withhold an EQUIVALENT claim.

**Verified method.** I used the pinned base profile, WCC386 11.0 `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`. [probes.py](probes.py) builds 60 TUs with `cc.compile_one` and reads OMF with `compare.object_module`. Fifteen source families, some sharing individual expressions, each exercise all five kernels through both pointer parameters and known global addresses. [probes.csv](probes.csv) has 825 emitted bodies. The `exact` column tests literal containment of an oracle kernel. The FP prefix counts only consecutive agreeing x87 operations after filtering integer code. Neither is a function verdict.

| Form | Helper definitions emitted | Pointer calls remaining out of 75 | Global calls remaining out of 75 |
|---|---:|---:|---:|
| macro | 0 | 0 | 0 |
| static __inline | 75 | 0 | 0 |
| __inline | 75 | 0 | 0 |
| ordinary definition | 75 | 75 | 75 |

This reproduces [the codegen rules](../../docs/codegen_rules.md). Across the probe set 30 bodies contain the literal dot kernel, 24 contain plane distance and six contain the no-translation transform. None contain the cross or affine kernel. No global-address caller contains any literal kernel. A pointer wrapper starts with the desired registers already populated, which matters even for the short recoveries. [tails.csv](tails.csv) adds 44 cross and affine tests varying final operations, store order and precision. No exact kernel in those tests.

### Cross

**Supported form.** `MAT_cross(a,b,out)` takes two Point3D inputs. In float temporaries form the six products in operand order yz, zx, xy, zy, xz, yx. For example, `yz = a->y * b->z`. Store `yz - zy`, `zx - xz` and `xy - yx` to x, y and z. This computes all inputs before the first write. Direction depends on the caller. The two camera sites in optd3d form up × forward, then forward × right. The look matrix in STREAM uses forward × up, then right × forward.

**Limit.** The `products` pointer wrapper preserves all 12 product instructions (32 bytes). It reserves 24 bytes, then uses `FXCH ST(5)` and `FSUBRP ST(2)` and stores early. Retail uses `FXCH ST(2)`, three `FSUBP` operations at depths 5, 3 and 1, then `FXCH ST(2)` and all three stores. Reversing the differences and negating the results reached 13 instructions but used reverse subtract and additional sign changes. The signed-zero risk also argues against that spelling.

### Dot and plane distance

**Supported forms.** Use three explicitly sequenced float products. The scalar output is addressed through EBX, including when its value is consumed immediately. These are the pointer wrapper bodies in abbreviated C.

```c
/* MAT_dot(a, b, out) */
float x = a->x * b->x;
float y = a->y * b->y;
float z = a->z * b->z;
*out = (y + x) + z;
```

```c
/* MAT_planedist(point, plane, out) */
float x = point->x * plane->A;
float y = point->y * plane->B;
float z = point->z * plane->C;
*out = (z + x) + (y + plane->D);
```

**Verified.** These produce the entire 24- and 29-byte windows in the `staged` and `columns` pointer controls. Both still reserve 12 bytes. The plane kernel exchanges ST(1), adds D to the y product, exchanges ST(1) again, then reduces at depths 2 and 1. Reversing `z + x` in the source changed the second exchange to depth 2. Reversing `y + x` in dot also changed the exchange. A conventional left-to-right expression did not reproduce either window. `MAT_normal_dot` and `MAT_plane_dot` are typed adapters to preserve which pointer comes first without casting a plane to a point. At 004097eb EAX holds a direction and EDX the plane. At 00462991 EAX holds the plane and EDX points at velocity.

### Matrix times point, with and without translation

**Supported form.** `MAT_vecmult34(m,p,out)` and `MAT_vecmult34_nt(m,p,out)` take a row-major array of 12 floats, a Point3D, and an output with leading x, y and z fields. The header unrolls the following phases with separate double temporaries for each row `i` from 0 to 2. All rows finish each phase before the next phase begins.

1. Compute `x_i = p->x * m[4*i]` across rows, then `y_i = p->y * m[4*i+1]`.
2. Form `xy_i = y_i + x_i` across rows. Compute `z_i = p->z * m[4*i+2]` across rows.
3. Form `xyz_i = z_i + xy_i`. For NT store x, y, z. For affine add `m[4*i+3]` to each result, then store x, z, y.

**Verified.** `cascade64` assigns products of float inputs to double temporaries. The NT result in the lane copy contains all 76 retail bytes at offset +6, three bytes later than retail. The extra `SUB ESP,78h` reserves 15 double homes and final alignment differs. The affine wrapper gets the first 26 x87 instructions (66 bytes), including both deep reductions. At translation it loads [EAX+0xc] and adds with `FADDP ST(3)`. Retail uses `FXCH ST(2)` and a memory add. The all-float `cascade` gets 28 instructions, then spills to the stack. Neither establishes the original C types. Double temporaries were selected because the NT window is complete and the affine version avoids the three single-precision result spills.

### Distinguishing arithmetic from caller setup

The [ordinary external call control](call_gaps.csv) uses the same pointer signatures without definitions. [gaps.py](gaps.py) verifies the compiled text against the receipt and compares intact intervals around each call with the intervals around each retail kernel. Only corresponding four-byte OMF fields at matching HIGHLOW or direct rel32 positions are ignored. It records unequal lengths and field sets separately. There is no code substitution, linking or target proof in this test.

- `project_point` gets the six-byte prefix including `push ecx` and `mov ecx,ebx`. All 149 bytes of the common suffix through RET agree outside two fields (eight bytes). Retail has two more alignment bytes, `mov eax,eax`. The suffix therefore fails whole-interval equality.
- `CalculateObjectTFBBOX` gets the first eight intervals exactly, 44 bytes followed by two of 17 and five of 14. The last 292-byte interval has 30 differing bytes outside the field. `animate_tform` still has substantial differences before the operation.
- Ordinary calls produce 548 bytes for `set_test_camera`, 579 for `airstrike_camera` and 1,928 for `BSP_PlaceObjects`. The latter has a traced frame of 144. The static inline variant gives 644, 665 and 2,152 bytes respectively, with additional helper definitions. The inline xform3d variant emits two additional bodies of 104 and 88 bytes. In drawbsp the inline trial loses a RELOC_NORMALIZED peer.

**Inference.** The common register contract is a better lead than a blanket change from macros to `__inline`. Materializing three addresses at each site and treating the math as opaque explains much of the surrounding code. The exact source mechanism is open.

## Whole-TU results and allocator evidence

**Verified.** These are the 20 selected rows of [before_after.csv](before_after.csv) in the plain comparison. All 20 also stay DIFF where lane fixtures apply. The retail, before and after columns are code bytes. Frames are decimal bytes from the compiler tracer. A control row tests a suspected consumer with no occurrence. `tinertia_alien` at 0045e810 in tr_alops is census-only. There was no corresponding lane source to test.

| Lane | Function | VA | Retail | Before | After | Frame before → after | Verdict before → after |
|---|---|---|---:|---:|---:|---|---|
| render03 | set_test_camera | 00476804 | 672 | 640 | 652 | 32 → 80 | DIFF → DIFF |
| render03 | render_d3d_test (control) | 00476afc | 1260 | 1260 | 1260 | 12396 → 12396 | DIFF → DIFF |
| core20 | airstrike_anim (control) | 004398f0 | 1152 | 1156 | 1156 | 268 → 268 | DIFF → DIFF |
| core20 | airstrike_camera | 00439d70 | 710 | 653 | 665 | 36 → 84 | DIFF → DIFF |
| core20 | cyl_bsp_coll | 004093e0 | 660 | 632 | 644 | 4 → 16 | DIFF → DIFF |
| core20 | bsp_sweep_node | 00409680 | 1472 | 1560 | 1624 | 92 → 140 | DIFF → DIFF |
| render07 | BSP_PlaceObjects | 0040bddc | 2008 | 2012 | 2060 | 140 → 176 | DIFF → DIFF |
| core07 | transformPoint | 0046dcd4 | 100 | 96 | 104 | 12 → 144 | DIFF → DIFF |
| core07 | mat3_mul_vec | 0046dd38 | 84 | 84 | 88 | 12 → 120 | DIFF → DIFF |
| core07 | project_point | 0046e1e8 | 248 | 236 | 244 | 12 → 144 | DIFF → DIFF |
| core29 | STREAM_AddLayer | 00434838 | 1836 | 1872 | 1924 | 196 → 240 | DIFF → DIFF |
| core29 | STREAM_GetLookMatInStream | 004366f4 | 308 | 288 | 300 | 60 → 108 | DIFF → DIFF |
| core29 | STREAM_CreateCamera | 00436828 | 728 | 700 | 712 | 36 → 84 | DIFF → DIFF |
| core26 | los2mat | 004123e8 | 384 | 372 | 384 | 64 → 112 | DIFF → DIFF |
| core24 | tmove_bullet | 00462708 | 1964 | 1964 | 1996 | 96 → 116 | DIFF → DIFF |
| core27 | camera_check_walls | 00417ee8 | 1288 | 1284 | 1312 | 164 → 176 | DIFF → DIFF |
| core25 | animate_tform | 0043af28 | 476 | 300 | 400 | 64 → 196 | DIFF → DIFF |
| core25 | CalculateObjectTFBBOX | 0043f370 | 1168 | 480 | 1528 | 132 → 1284 | DIFF → DIFF |
| core21 | muse5_plane (control) | 004779e0 | 228 | 228 | 228 | 0 → 0 | DIFF → DIFF |
| render09 | draw_tri (control) | 0040e770 | 3880 | 3880 | 3880 | 784 → 784 | DIFF → DIFF |

[homes.py](homes.py) runs [the stackslots tracer](../stackslots/REPORT.md) on the compiler, with ordinary OMF agreement required, and checks `predict.evaluate`. [homes.json](homes.json) and [extra_homes.json](extra_homes.json) cover 584 passes and 1,256 rough sorts. All replayed with matching order and frame. The tracer measures allocation of stack locations. Scheduling and physical register selection below come from the emitted instructions and controlled edits.

- **Cameras.** Each pair of crosses adds 12 homes to the two target cameras, 48 bytes. Retail reserves 68 bytes in `set_test_camera` and 72 in `airstrike_camera`. The after versions overshoot both by 12. The first rejected _DATA field in optd3d moves from 00476a4b to 00476a57. In strikean the rejected CONST field moves from 00439e92 to 00439e9e. Neither reaches a valid HIGHLOW. In optd3d the cited four peers still total 1,916 RELOC_NORMALIZED bytes. Including `close_d3d` gives 1,956.
- **Plane.** `BSP_PlaceObjects` has 468 allocator names in both trials. The number of homes increases from 26 to 35, exactly three more floats per expansion. The retail extent is 2,008. The cited 2,012 is the starting candidate. The after variant puts a _BSS field beyond the inventory extent and still misses _DATA and CONST sites. All eight plain RELOC_NORMALIZED peers remain so, totaling 4,958 bytes. The earlier 4,412 counts a subset. Likewise the four operations in `bsp_sweep_node` add 12 homes. Literal pointer-wrapper success does not survive in either caller.
- **Matrix.** `project_point` and `transformPoint` both go from three homes to 18. The eight expansions in `CalculateObjectTFBBOX` add 144 homes and 1,152 frame bytes. The two public matrix kernels in retail have no local stack allocation. The five successful viewport comparisons demonstrate a valid CONST proof for those peers, while the much larger frame and broken data call still rule out an object match.
- **Other changes.** `STREAM_Draw`, `draw_sniper_bullets` and `tri_group_set_state` have different raw code in the paired trials. Their verdicts remain DIFF, DIFF and STRICT respectively. See the field-aware verdicts when comparing shifts in local addresses.

### Four independent residues

[controls.csv](controls.csv) gives direct calls and x87 instruction counts for the suspected consumers and additional controls. None of the four consumers contains a kernel. The primary paired runs give byte-identical raw object code for each consumer. This does not exclude indirect effects on data proof.

1. **airstrike_anim.** The PC calls 0046dcd4 at 00439c3c and 00439c4d, then 00439d70 at 00439c58. A [separate pause-key trial](patches/core20-strikean-pause.patch) adds an integer `resume_keys` accumulator to the camera patch. It recovers 1,152 bytes but still has seven differing displacements. The five uses of one slot and two of the other exchange EBP−0x28 and EBP−0x2c, consistent with the `opt` and `old_textures` finding in stackslots. Name count falls from 90 to 89, with ten homes and the same frame. Data proof also remains open.
2. **render_d3d_test.** Calls `set_test_camera` at 00476b95 and `project_point` at 00476c10. There are 21 homes and seven non-field byte differences between 00476b90 and 00476c16 involving ESI and EDI. The [42-case screen](optd3d_controls.csv) of counter declarations, cursor, angle induction and scopes, including baseline, did not improve the starting result.
3. **muse5_plane.** Calls `airstrike_anim` at 004779ef. There are no stack homes. Chaining the animation assignments leaves the first difference at +0x1d. The [54-case screen](muse5_controls.csv) includes a better ordering, player then stage, view, tracking and chained animation. Its field-position symmetric difference falls from 44 to 12 in duplicate functions. A separate single-body try still gives 228 bytes DIFF. These screens rank variants only. A separate current `muse5_updatecamera` diff at +0x1ae resolves `flash_palette_` to 00477594 while the retail call reaches 00470a88. I left the binding unchanged.
4. **draw_tri.** Calls `xform_pt3D2D` 11 times. A named `input_bank` leaves the same 818 names and 41 homes. Even with the supplied fixture there are 36 differing bytes in [0040f16f, 0040f193), in the register selection region. No evidence ties that choice to the inlined math.

Early trial setup errors included a declaration after statements under the C89 compiler and an external prototype before the Plane3D declaration in tr_bull. I corrected the declaration placement and include order and reran those builds. Only completed receipts enter the tables.

## Replay and review

The [patch directory](patches/) has one unified diff per tested TU and two alternatives. Paths identify the original files. Use copies in scratch with `mat_inline.h` alongside each changed C file that includes it. The `-isolate` and `-pause` patches each start from their own frozen baseline. Do not stack them on the full patches. [results.py](results.py) applies every hunk in memory and checks the corresponding scratch source and header. The muse5 and draw_tri patches are negative controls. The individual compiled objects and full logs are under `build/helpers/`.

For a short check against the retained scratch inputs, run from the repository root in PowerShell. The try command is expected to return a nonzero result because other functions are still DIFF. Look for the five STRICT peers and the remaining project_point extent mismatch.

```powershell
$env:MDK_SCRATCH = 'build/helpers'
python -B tools/try.py build/helpers/isolate/xform3d/xform3d.c --tu src/share/xform3d.c --profile base --placements build/helpers/input/core07/xform3d.placements.json --segments --diff --hide-unresolved
python -B research/helpers/results.py
python -B research/helpers/audit.py
```

For a complete rebuild, use matching input hashes from [inputs.csv](inputs.csv) and [environment.json](environment.json), the existing extracted PS1 and demo files, and the Mac study inputs. `snapshot` refreshes the scratch input from the live candidate directories. Skip that command when reusing the preserved snapshot. The scripts use one scratch receipt path, so run serially.

```powershell
$env:MDK_SCRATCH = 'build/helpers'
$r = 'research/helpers'
foreach ($n in 'mdkd3d','mdk95','mdk3dfx') { python -B tools/pe.py check $n }
python -B "$r/lanes.py" snapshot
foreach ($s in 'census','ports','roles','probes','tails') { python -B "$r/$s.py" }
python -B "$r/lanes.py" base
python -B "$r/apply_lanes.py" after
python -B "$r/lanes.py" after
$subset = @('xform3d','drawbsp','optd3d','strikean','cyl_coll')
foreach ($phase in 'inline','direct') {
    python -B "$r/apply_lanes.py" $phase @subset
    python -B "$r/lanes.py" $phase @subset
}
$callset = $subset + @('stream','tr_alien','fall_3d','traverse','tr_bull')
python -B "$r/apply_lanes.py" call @callset
python -B "$r/lanes.py" call @callset
foreach ($s in 'controls','homes','extra','gaps','results','audit') { python -B "$r/$s.py" }
```

[lanes.py](lanes.py) supplies full original TU paths and placement lists, including `core21/placements.json`. It repeats the plain try with `--test-symbols` for the copied bindings in core07, core20, core24 and render09. The two core20 files share a fixture. The source copy for tr_bull is staged at the scratch root to preserve its relative includes. Each saved receipt has its source hash checked. [audit.py](audit.py) checks the paired addresses, all five gains, the isolated control, the CONST payload and incoming field count, NT arithmetic, negative controls and Mac caller multiplicities.

## Open questions and next steps

1. Review the isolated project_point result first. Test a source form with fewer live intermediates against the same 23 CONST fields and the remaining indirect call field at 0046e2d4. Discard forms that gain a window by breaking a previously STRICT peer.
2. Can Watcom keep the three inputs in its argument registers without stack homes in a real caller? Use the ordinary-call intervals, especially project_point and the eight bounding-box sites, as diagnostics. Seek independent PC header or object evidence for `inasm_MAT_` before concluding how the operation was implemented.
3. Investigate the two-slot airstrike permutation and the ESI/EDI render loop separately. The camera helper can change their shared data proof without changing either emitted body. Keep muse5 and draw_tri outside the math-helper work unless further evidence links their scheduling to a specific expansion.
