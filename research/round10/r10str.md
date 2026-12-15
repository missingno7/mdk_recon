# r10str stream and chunk investigation

All five targets remain **UNRESOLVED**. Four independent full copies of `src/main/stream.c`
are in `ready/`. Each passed the checks for all 26 previously STRICT functions in that TU.
The first score is the incoming search best. The last score is for natural C with
`bsearch_try.py --diff 40`. Sizes use the full extent from the promotion dry run.

| Target | Incoming | Ready | Compiled / original bytes |
|---|---:|---:|---:|
| 0043731c STREAM_DrawClippedTri_ | 28507 | 15021 | 5992 / 5972 |
| 00433b50 STREAM_init_ | 328 | 256 | 3176 / 3168 |
| 004352ac STREAM_action_ | 397 | 1464 | 1652 / 1664 |
| 00438bfc STREAM_DrawBG_ | 243 | 665 | 852 / 852 |
| 004075e4 CHUNK_SpawnStreamer_ | 405 | no submission, source 461 | 364 / 400 |

## 0043731c STREAM_DrawClippedTri_

- The 3DFX copy at 0042e69c agrees across the 5972 bytes outside relocation fields.
  At 004373b0–bc the flags are ORed as dwords from vertex offset 14h. The final
  `test ebx,ebx` at 004389f6 also uses all 32 bits. Narrowing flags loses evidence.
- The near plane expands three edges. Each later plane has a loop edge and a closing
  edge. For the X planes the new Y flags 1 and 2 have separate store, OR and advance
  paths at +959/+981 and +d84/+dac. A common tail collapsed them. As in draw_tri.c,
  accumulate the assignment in each branch and finish RGBA before projection.
  This gave 23152. A single float interpolation factor shared by all eleven crossings
  restored the 2d0h frame and gave 15021. First-vertex seeding gave 15416.
- The two triangle submissions use 00471c20 and the fan uses 004721b0. All eleven
  projection sites and 44 channel conversions remain. At +86b the original adds Y
  from memory, while the candidate uses FLD/FADDP. The index calculations near
  +1a still allocate differently. Direct subscripts gave 31531.
- **Reject the 9381 search snapshot** in `build/r10str/search0.c` from 4a58fa.
  It overwrote the C index with A before both fetches. The original subtracts B, C
  and A independently at +25/+2e/+3d, then loads A, B and C at +3f/+4c/+59.
  The scorer trims a terminal byte here and displays 5991. The TU extent is 5992.

## 00433b50 STREAM_init_

- PS1's 9-byte lut and 1024-byte templut agree with the PC channel interpolation
  and palette layout. The six transparency pages use light_luts at 005738e4 and
  bones_palette_tree at 00490100, as in fall_3d.c. Restored the stereo-distance,
  clear-frame and material setup names from their call targets.
- Kurt, Gunter and Power150 share a post-transform initialization block. Keeping
  Gunter's local pointer and assigning animation with the other animation fields
  restores the 00520874 read at 0043457c. The earlier Gunter block read it late.
  The shared block macro matches the style in stream_render.h. A do-while wrapper
  also scored 256 but changed STRICT STREAM_Draw_ from 1040 to 1076 bytes.
- At 00434406/444c the 1.0f value survives for 00434499/44db and two more scales.
  At 00434579 and 00434750 the candidate uses immediates, adding four bytes each.
  Sharing a local identity value did not fix this. The weighted products at 0043420f
  commute, and the 8-bit LUT page shifts near 0043431b use the same operands.
  Branch, call and x87 mnemonic sequences agree. The 3DFX late block corroborates
  the actor setup. The MDK95 initialization differs.

## 004352ac STREAM_action_

- The 397 search lead passed the matrix address through an int, missed the Kurt
  reload and fetched animation back from +114h. The ready copy uses typed matrices,
  reloads Kurt at 0043535d after the 30h-byte copy and shares save_anim at 004353a5–b9.
  The same post-copy load is present in MDK95 and 3DFX. The PC uses three MOVSDs
  for position, dwords at +4c/+13c and FLD/FSTP at +54, +dc and +e0.
- The candidate retains these float transfers, both camera vectors, a byte palette
  and the stereo save, set-eye and restore targets 00433940, 004339a0 and 00433970.
  The integer conversion before narrowing intensity covers a product of 256.
- The higher score buys the missing reload and correct animation data flow.
  One bones pointer reload before tilt is still missing at +da. Other pointer scopes
  lost the Kurt load or one or both animation float transfers. At 004354ae–b4 the
  candidate loads frame delta first and uses FSUBR for the same fade subtraction.
  The camera vectors occupy exchanged slots. The frame counter at 00491cf4 needs a binding.

## 00438bfc STREAM_DrawBG_

- The scroll calculation is also present in MDK95 and 3DFX. The D3D blits use
  600 by 360 rectangles, with the last wrap at 00438f08–40 covering source Y to 360.
  The 243 lead used a double temporary for this integer rectangle and unresolved names.
- The ready TU uses long video offsets, stereo_offset and render_target. The dry run
  resolves all six target loads at 00492320, eight video offset references at
  0049229c/a0 and the stereo offset at 00491cc8. The two scroll words and previous
  matrix at 00491d2c/30/34 remain unbound.
- All six blit sites and the floating operations agree. A zero argument comes from a
  register in the X-zero path around 00438e55. The final pushes and rectangle stores
  differ in order. Expressing the last height via the source rectangle also gave 665.
  Removing the repeated X subtraction changed the extent to 848.

## 004075e4 CHUNK_SpawnStreamer_

- The source agrees through the box stores and InitRaw.
  At 0040773e EDI retains the new chunk across
  AddSection. At 00407746 the code dereferences +8c, adds 34h for vertices, sets
  ECX to 600h, then copies EDI to ESI. This is the 32 by 4 Point3D array.
  MDK95 004061c4 and 3DFX 00407544 agree outside relocation fields.
- Mac update 0004dd44–54 independently passes identical source and destination and
  600h to the same helper as the three earlier copies. It then copies length,
  writeindex and readindex back to themselves at +10/+1c/+20. See `spawn.ppc`.
  PS1 lists only the local me. A copy from him would change the observed source.
- The 405 lead adds a redundant nverts assignment and still lacks the copy.
  Both memmove and bcopy emit calls and score 1184 at 416 bytes. An overlapping
  memcpy has undefined behavior. No defined inline spelling was established.

## Reproduction and limits

The lane used the PC capsules, evidence matrix, sibling disassemblies, accepted peers
and prior search states. No new inasm.h site or unapproved inline block was needed.
Search scores alone miss wrong palette indices and unbound relocations. Check both
the data flow and all matched neighbors before integrating.

`build/r10str/` holds observations, attempts.jsonl, *.score, *.diff and VA.check files.
`probe.py` and `gate_lane.py` route temporary files into the lane. The latter uses
eight random directory characters under cc to preserve Q11's 42-byte compiler path.
The dry runs used pubmk placements and promote without publication. No search was launched.
