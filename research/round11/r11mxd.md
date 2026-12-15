# r11mxd — nine UNRESOLVED functions, no zero scores

I rescored the available source, earlier ready copies and saved search leads with bsearch_try.
All nine ready files also compiled independently as complete TUs with the configured Watcom profiles.
No promotion or gate run. Sizes below are diagnostic bytes. The two score columns before ready show
current rescoring. A dash means no saved best.c was available at intake.

| VA | function | src | best.c | ready | size / original |
|---|---|---:|---:|---:|---:|
| 00409680 | cyl_bsp_coll_node | 9113 | 352 | 308 | 1472 / 1472 |
| 00415d8c | gf_text_bigleft_zoom | 1687 | 110 | 127 | 612 / 612 |
| 0041eb10 | draw_sniper_bullets | 2074 | 37 | 488 | 1152 / 1152 |
| 00401cb8 | event_loop | 936 | 509 | 1120 | 1552 / 1548 |
| 00430cf0 | setup_one_ob | 1267 | 278 | 680 | 712 / 728 |
| 0042e654 | read_config | 187 | — | 187 | 824 / 824 |
| 00475b4c | sky_draw | 262 | — | 262 | 1143 / 1141 |
| 0042aa30 | optperf_draw | 2217 | — | 1060 | 832 / 824 |
| 0040e018 | DRAW_objects_nosort | 512 | 288 | 512 | 556 / 556 |

## 00409680 cyl_bsp_coll_node

The 464 start has the D45 plane distances (first at 4096c1), but narrows a callback result.
4098ab, 409a51, 409a8c and 409b0b all compare EAX to 1. The 4098ab/2 lookup found
verify_copy_levelx and wait_for_key_release using int tests. 409984/2 found intersect_bsp_node
and draw_bsp_node using signed child indices and typed node arithmetic. Kept those types.
4097b6 is FLDZ. The common plane dot output address is taken at 4097e0, after the clamp.
One shared inasm_MAT_dot restores that point. Duplicated dots scored 544 or 504, a local retry
time 2268, recursive tail calls over 1500. Kept shared t2 and the back edge to 40968b.
First real residue is the address-taken startdot at 4096b9 (-4c vs -44). Enddot and PnRd also
have different homes. The full object has the correct 409c35 epilogue despite the batch diff.

## 00415d8c gf_text_bigleft_zoom

415e87/3 had no accepted hit. 415e7e/2 found gf_text_bigleft and gf_text_smallleft.
Their glyph header has signed bearings and an unsigned width. 415e8d sign-extends the bearing
for FILD, 415f2f reads the stride again, and 415f8e–99 keeps the advance on x87 through FADDP.
Kept the row read, a distinct starting V and a float right edge. Full TU has no extra rounding
store before the jump to 415e30. Removed the search's double cast and double temporary.
Caching the stride scored 592, a single step 1196, direct compound advance 966 in the final family.
Pitch/screen homes differ from 415ddb and the glyph and height occupy different registers at 415e87.

## 0041eb10 draw_sniper_bullets

37 is a false lead. 41ebe4 needs bf800000, while the double lvalue produces bff00000 and the
lead clears a temporary in place of orth_mat[2][3]. 41ec42/6 found sliding_init and
init_background_material clearing individual fields. The adjacent camera code also writes basis rows.
Retained r9's timer guard (41ed29), repeated sound paths and alien_data local. The nine matrix
zeros must follow the two origin zeros in ascending field order. A forward chain scored 616 but
stored the matrix backwards. Right-to-left assignment now yields camera offsets 50,54,5c,60,64,
68,6c,74,78,80,84 in hex. The float -1 reaches offset 7c. Kept the integer centers 300 and 180.
Combining int and float zeros scored 1707, named depth 2869, reload-only dt 600 on the final chain.
41ebc5/2 had no hit. The candidate loads the index before comparing to -1, delaying the depth
constant until 41ec36. The frame and timer qword temporaries are eight bytes off at 41ecd4/41ed1e.

## 00401cb8 event_loop

401cc6/1 FNSTCW and 401ced/1 FLDCW have no accepted hits. No D45 helper covers them.
Retail reads the control word again at 401cf3 before OR 0xc00. Kept both reads and both setters
before state initialization. The 509 version moves a setter past state writes. Omitting the reread
with direct dispatch scored 1072. The 1120 version shifts the loop five bytes and changes padding.
401f57/2 found abortconfirm_no and intersect_bsp_node directly testing global bytes. Reading
state.menu_mode directly restores MOV CH, TEST CH, MOV AL,CH and the byte switch. No further
unaligned region between 401d1d and final padding. 40204e calls the confirmed present_indexed_frame
at 46f6b8, now declared as in winvideo.c. 421200 is already mouse_key_read per the matrix.

## 00430cf0 setup_one_ob

430e3e/2 found anim_apply_matrix_track advancing a typed point base by nverts. 430e73/2
found MemDump loading a fresh field. Here 430e73 reads a new count, 430e78 multiplies it by
36, 430e7f skips one int, and 430e85 stores the triangle base. The 278 lead copies nverts
to ntris and skips twice. Used the stored verts base and a separate triangle count and cursor.
430eee and 430efb both use 4d1a50, the confirmed diagnostic_buffer. Preserved allocation line 48.
Typed cursor alone scored 1114, advancing from both stored bases 1015. The remaining 430e3e
IMUL by 12 replaces load, LEA times four, SUB, SHL. research/q11/REPORT.md traced this exact
choice to Watcom's multiply optimizer reading a pointer byte. No path sweep here. The different
IR also carries the cursor across MakeBBox and shortens the function.

## 0042e654 read_config

42e760/3 found save_heading, help_item and MemBaseName scanning with a byte cursor.
The first mismatch is CL vs DL for [eax+1], then CH vs CL on the reload at 42e768.
42e775 really compares a byte with '-' after the '=' scan. The old 155 word comparison is wrong.
Unsigned ctype inputs tie at 11 byte differences. A captured loop byte scored 952, sharing it
with the value scan 1234, moving the postincrement to the delimiter test 632. The full TU ends
with the expected RET at 42e989 and padding. No evidence of missing scanner logic.

## 00475b4c sky_draw

475e97/2 had no match. The single scaled word load occurs in draw_palette_span and draw_blit_m.
traverse.c extends each color into all four bytes of an int. Both masked accesses are required.
475cfa correctly doubles the bottom index explicitly. At 475e7f the top index should load into
EDX and feed [edx*2+581c28] at 475e97. The candidate uses EAX then LEA EDX,[EAX+EAX].
Unsigned int, long, unsigned long, mutable size and long remaining all tied. Local surface and
effects pointers scored 1345 and 656. Kept explicit low-byte masks. The full TU spans 1141
bytes and rejoins at the Blt call at 475ead. The extra two diagnostic bytes obscure that fact.

## 0042aa30 optperf_draw

42ab74/2 found set_stereo_eye and FALL3D_CreateMissile converting an integer before a float
multiply. Retained r8mis's repeated X expression and shared Y product. X stores at 42ab8f
before FILD Y. The 42ab62/2 hits ALIEN_FindPartN and start_level use ordinary zero-based loops.
Here MOV EBX,ECX and MOV EDI,ECX copy 1.0 bits before XOR EDI,EBX initializes Y. Our code
reuses the other UV constant register. The frame is a8 vs ac, and UVs and vertices change homes.
Point3D sine/cosine outputs scored 1213, paired products 1303, separate per-vertex setup 1296
and scoped dy 2046. No evidence for extra fields. Ready ties r8mis. Frame cause remains open.

## 0040e018 DRAW_objects_nosort

40e0fd/2 found intersect_trilist and 40e122/2 found DRAW_CreatePolyList. The latter and
DRAW_objects both index typed projected vertices. 40e102/10b/11f require three multiplies by
24. 40e210–16 releases [obj+1c] with count [obj+c]. The 288 lead drops the third stride and
passes count twice. A shared typed base preserves all three strides and ties src.
CreatePolyList's outer pointers scored 975, separate face counter 1252, indexed triangles 2163,
signed mask 512. The first spill at 40e08c is -20 vs -18. The second product stays in EDX
instead of freeing EAX through the 40e116 LEA. No further semantic discrepancy established.

## Shared causes and checks

- Inspect field displacements in the full object. A plausible constant or a run of zero stores can
  conceal a lost write, a wrong target or reversed assignments when relocation fields are masked.
- A changed early branch can reflect a much later size change. Compare both sides of the altered
  block and check for shared epilogues and alignment before diagnosing the next loop.
- The nine full copies passed scope and diagnostic line checks. Scratch receipts are in
  build/r11mxd/final_*.txt and units/0 through units/8 in table order. Two early try.py checks
  used the driver's automatic temporary directory under build/infra/cc, which the driver cleaned.
