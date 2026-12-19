# DAMP_ControlSnowBoard_ at 0046ac4c

**Near, UNRESOLVED.** The 4,684-byte function still differs at 90 bytes, all EBP displacements.
`candidates/f1_damp/near/0046ac4c.c` is the current tr_damp.c with only this body replaced.
Round score 158, distance 17. try.py reports DIFF at +1d, 288 resolved fixups, zero missing, 33/33 peers STRICT.
40 stable.py runs gave one object variant, 3a114e9a77ed. No test bindings in the candidate or gate. No promotion.
The second rebased TU `0046ac4c_ps1.c` is a diagnostic starting point (665, 209 EBP misses, same size and fixups).

## Evidence and exact residue

- slots.csv records 47 accessed homes plus three inferred holes. check.py checks the offsets of all 274 local
  accesses against the original and compares both builds. Two epilogue LEAs from EBP-14 restore ESP.
  After excluding relocation fields for this diagnostic, every differing byte is the low displacement byte.
  The independent try.py run checks targets. The first miss is the store of onfloor at +1b, -2c versus -34.
- All changed bases in the best TU, in hex, shown as original -> candidate magnitudes below EBP.
  `18->1c 1c->24 24->28 28->2c 2c->34 34->38 38->44 44->4c 4c->58 58->18`
  `98->d8 a0->e8 b0->90 d8->a0 e8->f0 f0->98`. All seven points and the plane are right. Local frame 140h.
- The -58 interval covers the forward Y product, fine lastd, integer conversion of t and recovery Y.
  Forward X and recovery X share -74. The inferred -84/-88 homes are consistent with dx and dy allocated
  before x87 cleanup. Several short-lived double calculations share a further hidden 8 bytes in the trace.
  The 12 visible doubles are explainable by promotions. Wall is address-only. movedflags lives in EDX/DL.
- alloc2 found the same 274 EBP placements and widths in MDK95 and MDK3DFX. No matching August 1996
  demonstration function turned up in correspondence or the ski sound cross-references.
- ps1.py decodes SCPS_100.52 at 80027aec, with MAIN.SYM offsets and a 408-byte frame. At +40 target_vup
  is initialized to zero. At +25c/+26c and +3a8/+3b8 both steering arms store speed at SP+50.
  The heading difference at +2004 is stored there at +201c, and the final turn rate there at +2438.
  This accounts for PC -60, -5c, -4c and -48 as four live ranges of one float. The earlier C split off rate
  and diff. PS1 provides stronger evidence than treating the difference merely as a compiler hoist.
- The Mac frame agrees with the PS1 order of address-taken locals, including wall, pl, offs/frnt/rear/inter,
  pos and pos2. It also reuses oldx/oldy for the recovery push. pos2.z holds squared speed then the scale.
  The best numerical TU keeps the earlier explicit pitch, uphill_speed, step, last and separate rates.
  The PS1 probe removes those names, uses the observed blocks and reuses speed. Its PC reciprocal uses dx.
- **Unset input in the original.** PC +882 and +989 jump to +aca past the sole newvpn store at +a01.
  The floor branch reads it at +ad4 and TurnToAngle consumes it unconditionally at +b28. Mac +de8/+ec4
  bypass the f29 definition at +f24. PS1 +1d9c skips +1e2c. Both TUs preserve this possible uninitialized
  read. Current src supplies a fallback heading. We cannot claim defined C behavior on those paths.
  The second loop keeps the overshooting sample in pos while backing up t, as in the original.

## Single-global hypothesis after bind1

- Both TUs match today's src outside this body including bind1 data and loops. No new extern in either.
- global_access.csv lists 36 addresses, types, aliases and fixup offsets. global_sites.csv decodes all 182
  PC accesses (draw_flags uses byte +1). global_indirect.csv lists macros and runtime fields behind pointers.
  Tested the pointers at every use. No config read or FIELD to reverse. SKI, SKILAND, SKITURN and CMEAT_1 are literals.
- global_scores.csv has five baselines and 37 single-name tests each. IDs 1..32 split one scalar or pointer
  (12 FIELD names from fields.h, 20 test-only externs). ID 33 splits Point3D pos. IDs 34..37 rename four
  existing scalars as test externs. All new declarations are block-scoped in scratch copies only.
  score is bsearch_try --spec. test_va_score uses bsearch.inplace with proposed VAs for diagnosis only.
  keep_peers tests accepted peers. raw_gate checks the unassisted target. Blanks mean unmeasured.
- No improvement for near (158), ps (665), roll (472) or bank (440). Near has 34 ties with identical code
  after masking. All their alias fixups plus addends match the original sites. 12 ties resolve all 288 normally.
  95/97 keep.py gates passed including every tie on both delivered bodies and all plain-source improvements.
  Only pos.y at 005739c4 failed on near and ps. Each lost 18 peers to RELOC_NORMALIZED via CONST proof.
- On src only, FIELD(movement_or_cursor) at 00573b0c improved 7616 to 7464, still 4628 bytes. The apparent
  gains for pos.x, pos and next_damp_animpri vanish with test VAs. On near, forward ties with 24/24 sites
  correct at that VA, but try.py leaves those 24 unresolved. On ps it worsens to 2448. Kept damp_loc.forward.
- global_mac.csv checks 37 samples in both Mac editions (code +38264 update, +38260 CD). The +44 TOC load
  sets r31 to data +10288. +360 reads forward at +14c(r31), +51c reads pos.y at +4(r31). All 22 Damp fields
  share this base. Timing uses r28, control r29, VIEW r30. The four scalars use direct r2 displacements.
  This supports keeping the PC 724-byte record despite separate PS1 names. Mac cannot prove PC declarations.
- Of 32 splits, 30 preserve every rough tuple and allocated home on both bodies. DT (g_frame_dt_ticks,
  00491e20) raises ps register conflicts 161 to 162, class1 from 3 to 4 at indices 102..105. MOV/DEC becomes
  MOV/LEA near +863. The 348 class2 temporaries retain t466 at #22 and t465 at #23. No split adds a stack name.
  newturnhyst adds no conflict. Separating side or controlalien drops 13 temporaries and changes pointer reloads
  after the pathidx write. The function takes &damp_loc.side. probes/global.py isolates the two sorts in C,
  giving 3 vs 4 register conflicts with 6 early and 8 final temporaries and identical homes in both builds.
- Prior members.py gave 7296 for forward plus health on src, no gain on near or ps. survey.py tested all
  timing subsets, input/player groups and combining animation globals with and without roll. None matched.
- PS1 timeofffloor is a local static. PC board_airtime resolves all five uses to 004920d4. Another static
  duplicates data and causes a data-site exclusion. Kept board_airtime.
- Watcom folds 1.0 / 30 in the multiplications to CONST+510 bytes 121111111111a13f. The decimal spelling
  0.03333333333333333 gives the required 111111111111a13f. The former loses data proof for 18 peers even
  with identical instructions. Both file-scope initializers give the latter bytes in probes/conv.c.

## What changes the allocation

- PC +a31 computes a reciprocal once and multiplies twice. Separate /= DT as suggested by Mac gives two
  divisions. Repeated *= 1.f / DT gives the right operations and one additional ordinary name (195 misses).
  Reusing dx gives 209, yet the most informative trace. Other existing floats introduced extra splits or
  disturbed path loads. Changing loop increment placement, comparison order and path variable initialization
  gave no solution. Reordering the sample math or moving the scale into pos2.z changed x87 operations.
- Implicit short and (short)t create a late FISTP temporary, first reusable home -18. (int)t creates
  an ordinary one, allowing earlier intervals to claim a slot first. In the PS1 probe it takes -74.
  The pitched rotation product SECONDS * 90.f is hoisted by Watcom from both arms. Naming it moves its
  creation from optimization to declaration. Both effects are isolated in probes/conv.c.
- The PS1 probe has 348 names before rough sorting. Eight new ranges and one dropped initializer leave
  355, then 125 late names make 480. Omitting the observed target_vup initializer changes the split and
  gives 251 misses. The 158 TU has 483 total, 129 late, and the conversion owns -18 instead of t.
- Expanding just the roll subtraction into v = v - dt * 45.0 moves one double from late to early.
  In the reduced probe 7 early + 9 late becomes 8 + 8. In the function 349 + 7 net splits + 124 late
  places all seven points correctly with 64 EBP misses. Expanding the uphill subtraction too gives 50.
  Both push costa to -84 (12 additional bytes) and change MOV/DEC to MOV/LEA near +863. Explicit addition,
  shared clamp tails, a named roll amount and an actor pointer also failed. No asymmetric edit was delivered.
- model.py exports measured savings and lifetimes. layout.cpp reproduces every home. In swap.cpp only a new
  zero-savings temporary at zero-based rough index 23 replacing any late name at index 0..30 fits all 51
  visible values in the PS1 probe (width 4 or 8, other inputs held fixed). This is a conditional prediction.
  t466 is the fine-loop constant, t465 the pitch product. Expanding roll removes late #28 but adds a name
  earlier in code generation. Repeated reciprocal adds at rough #87 with no late removal. Next isolate
  hoists between t465 and t466 in a reduced pitch and path loop, checking the late conversion count too.

## Reproduce from the repository root

local.py keeps the compiler path in the lane at length 42. lane.py redirects round.py scratch.

```powershell
$env:MDK_SCRATCH='build/f1_damp'
$env:PYTHONDONTWRITEBYTECODE='1'
$d='research/f1_damp'
$f='candidates/f1_damp/near/0046ac4c.c'
python $d/local.py $d/lane.py 0046ac4c --context $f --lane f1_damp --minutes 0 --jobs 4 --lines 2
python $d/local.py tools/try.py $f --tu src/main/tr_damp.c --stack-summary
foreach ($s in 'check','globals_test','global_sites','global_mac','global_gates','global_trace','global_scores','probes/global') { python "$d/$s.py" }
python $d/model.py ps prior roll bank_up
$env:TMPDIR=(Resolve-Path build/f1_damp).Path
C:/msys64/mingw64/bin/g++.exe -O3 research/f1_damp/swap.cpp -o build/f1_damp/swap.exe
build/f1_damp/swap.exe build/f1_damp/ps.in
```
