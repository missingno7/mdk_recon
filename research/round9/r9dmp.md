# Lane r9dmp

All seven functions remain UNRESOLVED. Five full translation units are in
`ready/`. The two unchanged search starts already account for the observed
operations. No hit, promotion or publication is claimed.

## Scores and search state

Lower scores are better. Each initial best is the lowest reported `best`
for that VA at intake, rescored in the current TU. The last column gives
the submitted file's SHA-1 prefix, or a dash where no file was submitted.
The sizes are those from `bsearch_try`, in bytes. See below for the
standalone damage extent.

| VA | Function | src | Initial best | After | Best size | After size | Original | New prefix |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 004646a4 | draw_damp_ | 9893 | 2512 | 1680 | 6024 | 6044 | 6032 | 0a76cb |
| 0046ac4c | DAMP_ControlSnowBoard_ | 8415 | 2092 | 2092 | 4684 | 4684 | 4684 | - |
| 00463a94 | damage_area_ | 3052 | 1651 | 2824 | 1804 | 1808 | 1816 | cb56f1 |
| 00466368 | tmove_damp_ | 5466 | 398 | 398 | 3184 | 3184 | 3184 | - |
| 0046bf40 | DAMP_ControlBomber_ | 2073 | 328 | 472 | 1188 | 1192 | 1188 | 3818dd |
| 00468db8 | DAMP_HandleSliding_ | 14240 | 276 | 1448 | 1796 | 1800 | 1796 | ebb8b0 |
| 00467a70 | damp_debug_keys_ | 3366 | 26 | 336 | 1292 | 1292 | 1292 | 40a78a |

| Initial run in `build/bsearch/all/` | Variants | Hits | Material search changes |
|---|---:|---:|---|
| 004646a4-145e32 | 22428 | 0 | Split reset and inlined an increment into two expressions |
| 0046ac4c-0a4c16 | 30272 | 0 | Reused slope for cosine and dy for pitch |
| 00463a94-3dba9d | 56435 | 0 | Split triangle counter and narrowed just one centroid coefficient |
| 00466368-4387b4 | 21017 | 0 | Split declarations and moved mount position copy |
| 0046bf40-463d05 | 96827 | 0 | Narrowed the axis mask and detached its X update |
| 00468db8-2d9099 | 85811 | 0 | Merged sine and length, permuted global tests and stores |
| 00467a70-f81376 | 166327 | 0 | Narrowed both zoom constants and rearranged resets |

At the 2026-12-15 14:23 Prague checkpoint, the shared search had copied
all five submissions to the corresponding `<va>-<prefix>/start.c`. None
had produced a new `best.c` or `report.json`. The after scores above are
local rescoring results. The external search is still pending.

The lower initial scores for damage, bomber, sliding and debug keys hide
specific errors described below. Keep the corrected operations when
reviewing future search results.

[regions.csv](regions.csv) indexes all 926 unaligned regions from the
seven initial bests and five submissions. VAs are D3D addresses. `branch`,
`locals` and `regs` mark groups with the same instruction forms after
abstracting displacements, local offsets or registers. `order` includes
rescheduled groups. Other rows describe the likely cause or the affected
block. A zero instruction count on one side marks an insertion or deletion
in the scorer alignment. The index is diagnostic only. It cannot prove a
relocation, particularly where globals still lack bindings.

## 004646a4 draw_damp_

- Case 801 loads TICKS at 00465d7a, computes one sum at 00465d7f, stores
  that value at 00465d93 and compares against it at 00465d99. The search
  substitution updated frame and then added TICKS again in the test.
  Restored one `ifr` value. Watcom now emits one ADD in place of LEA.
- Case 804 clears frame at 004655a0 (00573a78) before priority at
  004655a6 (00573a80). Restored that order. In 807 the frame increment
  itself feeds both the bound check and the slip lookup. Removing the
  redundant copy fixed the 004659bb region and recovered the scaled
  lookup at 00464fb3. The separate wrap paths at 00465a09 and 00465a61
  are intentional.
- Case 900 is the main remaining control-flow issue. Both arms materialize
  8, 4.5 and -101. The first sets height at 00464a27. The fade path sets
  height at 00465afe, updates frame and jumps from 00465b16 to 00464a2d.
  The original shares the last two stores to 00573b7c and 00573af8.
  Writing those two assignments only once lost the repeated immediate
  loads. Repeating the three assignments recovers the constants, but
  Watcom still emits a pivot-height store on each path and shares just
  the final active-state store.
- The fall lookup reloads 00491fcc near 00464d61 where the original
  keeps the pointer from 00464d48. Differences near 0046479c,
  004657e2, 004658b6, 00465cd0 and 00465dd9 are zeroing, scheduling of
  the 7/700 transitions and return to surf. Most other regions are jump
  displacements (133 of 166 in ready). Some sprite globals remain unbound.
- Repeating the stores alone scored 2896. Fusing the tick update with the
  comparison left an extra load (2496). Sharing only the active assignment
  scored 2392. An explicit fall base (2368) and a repeated still lookup
  (2752) did not improve the selected form.

## 0046ac4c DAMP_ControlSnowBoard_

- No new start. 178 of 192 regions involve local offsets. The frame is
  0x144 bytes against 0x140. The two renamed/reused locals in the search
  best have disjoint live ranges. Calls, branch conditions, constants
  and floating operand widths agree in the reviewed blocks.
- At 0046aca8-0046acd4 the initialization of animation 201 and priority 2
  moves relative to the mount load. At 0046ad1f the original compares a
  local with zero after `sincosd` and the candidate tests a cached value.
  Starting X/Y and the delta reset move at 0046ae34. The two products
  and sum at 0046af97-0046afaf have the same form. The double spill at
  0046b9b1 moves relative to the surrounding operations.
- The heading read at 0046b720 and 0046b774 can follow a branch skipping
  the write at 0046b64d (see 0046b4ce, 0046b5d5 and 0046b716). The
  earlier source already flags that risk. Adding an initializer would
  introduce a store absent from the original. After `tpath_get_point`,
  the slot formerly holding origin.z is reused for squared speed and the
  scale at 0046b69f and 0046b6e2. This suggests local lifetime reuse,
  with no evidence of another vector operation.
- Scoping the path and movement temporaries scored 3574-5200. A separate
  speed temporary scored 8008 and using scale scored 3200. Neither
  recovered a missing operation. The conversion at 0046b600 calls
  004797c0. It is distinct from the direct 004d3a38 FISTP pattern.

## 00463a94 damage_area_

- The original loads the double 0.3333333 once from 00497574 at 00463fd8
  and uses it for X, Y and Z at 00463fe0, 00463ff4 and 00464008. The
  search's Y-only `f` suffix introduced a dword memory multiply and
  changed the constant segment. Restored the shared double and retained
  a dedicated triangle index. The triangle advances by 0x24 at 00463f70
  before the increment at 00463f7c. The signed exit at 00463f85 and
  back edge at 00463f8b are present again.
- The remaining mask test at 00463fa1 is a memory TEST after SAR by 24,
  DEC and SHL. The candidate preloads the mask and tests two registers.
  The first flags, BSP vertex inputs and both registration calls have
  scheduling and local differences. The scorer also splits off a return
  near 0046419f. The standalone object has the full epilogue including
  `ret 0x14` and measures 1820 bytes. Adding another return would be
  unjustified.
- Reversing the loop comparison folded the back edge (2773). Reusing
  a part index gave the right scorer extent but 3105. A named double
  coefficient gave the same 2824. Changing mask operand order, shift
  signedness and counter scope did not recover the memory TEST.

## 00466368 tmove_damp_

No new start. The 13 regions reduce to a register change around 00466a81,
ledge clearing at 00466aa5 and scheduling in mount setup at
00466b2f-00466ba5. The original writes 300 to 00573b0c, 180 to
00573b10, zero to 00573b18 and 00573b14, 1.0 to 00573c68 and 10 to
00573c64. All six values and destinations are present. The 180 store
moves later. There was no evidence for a new field, condition or call.
The byte differences and unresolved dependencies on the other control
functions still preclude a match.

## 0046bf40 DAMP_ControlBomber_

The best split the X update into a dead uninitialized `value |= 4` and
narrowed `axes` to short. The original ORs 4 into DL at 0046bfc2, ORs 8
for Y, then tests all of EDX at 0046bfe5. Restored one initialized int
mask, consistent with the PS1 `movedflags` type. Both inertia calls and
the floating-point calculations are retained. The candidate simplifies
the first OR to assignment of 4 and initializes two zeros separately.
The original shares a zero with the event-position write at 0046c30a.
Initializing the mask at entry recovered the OR form but disrupted
surrounding loads and branches (1849). Other initialization forms gave
no further gain.

## 00468db8 DAMP_HandleSliding_

- The stationary path checks slope X, slope Y, velocity X and velocity Y
  in that order. See 004692a9, 004692c1, 004692d1 and 004692e1 for
  0057ff8c, 0057ff90, 00573bf0 and 00573bf4. The search tested velocity
  Y first. Restored the order and the three writes at 0046930c, 00469312
  and 0046931a (next 901, priority 9, last 901). Kept the two sample
  handle tests and stop calls around 00468dcc.
- Scoped the normal calculation separately from the sine used to drive
  movement. The speed change rounds via a float store and reload at
  00468f42 and 00468f48. The result originally goes to a different
  local. The submitted version preserves the floating operations but
  reuses the proposed-speed slot. A separate change temporary and
  compound addition let Watcom collapse the spill (one variant scored
  1528). Remaining differences include a 0x60 vs 0x5c frame, local
  allocation, scheduling of the 700/7 reset and branches.

## 00467a70 damp_debug_keys_

The two-byte scorer miss used 32-bit multiplies at both zoom sites.
The original requires `fmul qword` at 00467c3e (0049784c, 1.05) and
00467e54 (00497844, 0.95238095238095233). Explicit multiplication by
the two double literals recovers both memory operands and keeps accepted
constant placements. Retained the PC game-state declarations and the
animation reset that emits the expected writes at 00467b3f-00467b74.

Compound multiplication added x87 stack operations. Changing both sides
of the camera adjustments together, introducing comparison temporaries
and moving the reset back did not improve the double version. Computing
the reciprocal as `1.0 / 1.05` scored the same but disturbed accepted
constant placement, so discard the earlier `00467a70-63334a` snapshot.
The final file still differs in boolean result registers at 00467b92,
00467d6e and 00467dae, false-path sharing at 00467f40-00467f47, and
padding. The first standalone mismatch is +0xa8. HIGHLOW sites differ
and `_debug_display` is unbound at candidate sites 00467da7 and 00467db9.

## Verification and reuse

Each file was checked against the current source outside the target and
the debug state declarations. I used `pubmk.py` and serialized
`promote.py --batch` dry runs with `--scratch build/r9dmp`. Batch mode
reads canonical source paths, so I also ran each actual ready TU through
single-file `promote.py` with the same placements, reviewed placements
and implications. All 28 accepted damp functions stayed STRICT in each
of four TUs. All 21 accepted bull functions stayed STRICT in the fifth.
Every new target failed the gate. The logs are in `build/r9dmp/` under
the low four VA digits followed by `batch.log` or `dry.json`.

Check operand widths and constant placement even on very low scores.
Narrowing one coefficient can affect other functions in the same TU.
Also check post-update uses after inlining temporaries, and ensure both
axes still feed the same mask. The PS1 names and Mac mappings are
corroborating evidence only. No applicable open inline x87 routine from
`research/inasm/REPORT.md` was identified or rewritten.


