# r10dmp

All five full TUs in `ready/` are UNRESOLVED. No STRICT match, publication or verifier changes.
I used the two TU capsules, Mac names and PS1 types/locals in the evidence matrix, adjacent
accepted source, earlier lanes and the search snapshots. Addresses below are D3D unless marked.
Scores are `bsearch_try.py` scores. The before column rescored the available starting file.
Object sizes come from compiling each full TU separately and measuring to the next public,
including alignment. The search results are leads only.

| VA | Function | Given | Before | Ready | Object / original B | Search directory suffix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 004646a4 | draw_damp_ | 1016 | 1016 | 944 | 6036 / 6032 | 834482 |
| 0046ac4c | DAMP_ControlSnowBoard_ | 2092 | 1312 | 2078 | 4712 / 4684 | dee4fc |
| 0046bf40 | DAMP_ControlBomber_ | unscored | 424 | 1849 | 1184 / 1188 | 0a8f12 |
| 00463a94 | damage_area_ | 1423 | 1444 | 2416 | 1820 / 1816 | 536bb9 |
| 00462708 | tmove_bullet_ | 643 | 631 | 327 | 1964 / 1964 | b7cfc7 |

Before files in table order were `0a76cb`, `0a4c16`, `3818dd`, `cb56f1` and `fc6fe6`
under `build/bsearch/all/<va>-<suffix>/`. I used `best.c` except for Bomber, whose saved
`start.c` remained. Its old log reached 256. Two later saved variants scored 376.
All five r10dmp starts were picked up. I ran only targeted scoring and object checks.

## 004646a4 draw_damp_

- Kept the PS1 frame index and previous frame, the climb locals, stereo test at 4646b1
  and separate jump tables. The low-scoring search cast the priority lvalue to double in
  case 900, adding a zero store across the next field. After strike_fade_in, 465af2/465af8
  clear just two dwords at 573c38 and 573a80. 465afe stores 8.0, 465b10 advances the frame
  and 465b16 jumps to 464a2d/33 to store 4.5 and -101.
- Splitting those clears around the increment and keeping both height/active assignments
  in each arm recovered the two clears and shared machine tail. Removing the cast alone
  scored 1592. Factoring out the full or partial suffix scored 2344 or 2568.
- 464d48 loads the fall animation base once through the frame reset and offset lookup.
  Ready reloads it at the equivalent of 464d60. Using the previous frame made no gain.
  An explicit cached pointer scored 2280. Smaller differences include an extra zero at
  46479c, the frame-12 transition to 700 at 4658b6 and the surf jump frame sum at 465d7f.
- Search snapshots scored 560 then 536. The latter used a float temporary for the integer
  crash-left frame limit and changed the indexed load near 464fb3. I kept the integer source.
  A 392 snapshot moves the pivot assignment ahead of its use in case 803. This changes
  the C expression to use 4 instead of the previous height. The oracle multiplies by
  [573b7c] at 464b7e before storing 4 there at 464b9c. The scorer masks the FMUL address,
  so this change can look aligned. The 392 object's FMUL fixup points to segment 2+20h.
  In ready, FMUL and the subsequent store both target external 1+1bch as required.

## 0046ac4c DAMP_ControlSnowBoard_

- The source TU scored 7560. Kept the two path passes from r8dmp2, with separate dx and dy
  squared at 46b4fd, 46b543 and 46b5a7, steps 1 and .2 and one backstep after each pass.
  The four angle intervals share the positive expression at 46b73b. The two subtraction
  arms actually repeat the qword multipliers and FSUBP at 46bdf9 and 46be31.
- 46b4ce and 46b5d5 can skip the only heading store at 46b64d and reach 46b716.
  Ground steering reads it at 46b720 and TurnToAngle takes it at 46b774 even in the air.
  Kept the current heading as a defined fallback, as in src. This assumption adds a load
  and store before path sampling. The batch size is 4711. Initializing at entry scored
  2102, at sincosd 2080 and on both exits 2072. The single pre-path assignment is simpler.
- The 1312 seed has an unwritten heading. A later 1207 result (`66edfb`) also aliases
  ground probe and hit. The oracle uses distinct points at EBP-12c and EBP-108
  (46b0bb, 46b0dd, 46b0f8 and 46b12d). Kept both. Other differences include steering
  tests and the placement of a qword spill near 46b9b1. No missing call identified.

## 0046bf40 DAMP_ControlBomber_

- The PS1 int movedflags is live from entry. 46bf6a clears EDX before the negative-height
  branch at 46bf8b. 46bfc2 and 46bfdd OR 4 and 8 into DL, 46bfe5 tests all of EDX.
  46c30a reuses its initial zero for eventPosition.z. Initializing inside the control arm
  emitted MOV 4 and a second clear. Entry initialization restores both ORs and zero reuse
  despite the higher score. The nearby inertia calls now schedule differently.
- The two acceleration tests use 7fffffff. An explicit double zero comparison scored
  424 but substituted an x87 comparison. fabs also changed the test. Caching acceleration,
  bomb count or damage introduced other loads. Kept float truth tests.
- Preserved separate start, direction and target. BULLET_TraceTarget writes its endpoint
  on a miss, so the 2.5 fallback uses initialized coordinates. Residuals include placement
  of the decrement/store at 46c16a/74, a changed refill load at 46c29f and a second
  hit-point load on the hurt branch instead of retaining the 46c2e8 value.

## 00463a94 damage_area_

- Restored the Point3D pointer for distance, BSP and hit calls. The search reused an int
  holding triangle flags for the pointer and narrowed ntris to short. 463f5a and 463f7d
  read dwords at arena+10, with signed JLE/JGE and a 24h triangle stride. Used the PS1
  int mask and scopes for per-alien maximum damage and per-triangle work. The clean
  r9dmp start also scored 2416. This fixes types relative to the search result.
- 463f67 tests byte bit 20h before the dword load, SAR 24, DEC and SHL at 463f8d..9f.
  Kept unsigned bit shifts and the double 0.3333333 for all three centroid components
  (463fd8, 463fe0, 463ff4, 464008). The remaining mask test loads the mask separately
  where 463fa1 tests memory directly. Some vertex/BSP loads and loop updates move.
- Caching the flags lost the byte test. Copying the origin pointer added a spill.
  Explicit shift-count masking added ANDs. The batch scorer reported 1808 bytes for ready.
  The standalone object has the full RET 14h and padding at the end of 1820 bytes.

## 00462708 tmove_bullet_

- The earlier search split PS1 lastpos into two points and used an unwritten one for
  collision. 4627ab saves the position before movement. All tests now use that same copy.
  46290f/12 recomputes the current position from the object plus 20h for BSP_RegisterHit.
- PS1 arena and hitwa are distinct. 462b77 and 462b99 save the selected arena on both
  paths before intersection. Assigning wall_arena and arena together restores both
  copies. Reversing the chain or copying later scored 1800 or 1811.
- Kept D45 inasm_MAT_dot at 462991 and inasm_MAT_planedist at 462bd2. The integer zero
  in the side comparison gives FLDZ and FCOMP dword at 462bef. A double zero added
  a load and FCOMPP. Residuals at 462743, 462782, 4627ce and 462924 look like
  allocation and scheduling. Search reached 118 after 49,025 variants with no hits.

## Cross-checks

MDK95 / MDK3DFX have matching mnemonic and instruction-length sequences for snowboard
(467ed0 / 469c2c), bomber (4691c4 / 46af20), area (460d44 / 462a84) and movement
(45f9b8 / 4616f8). Inferred draw starts 461954 / 463694 from adjacent functions.
Those builds lack the D3D sprite-depth transfers at 464734/62 and use a different
indexing form at 464fb3. These checks do not prove relocations.

For other lanes, check search casts on assignment targets, whether each address passed
as input is initialized on all paths, and distinct input/output pointers at calls.
A batch extent can omit part of a return sequence. Inspect the single-TU object before
changing control flow to account for a short extent.
