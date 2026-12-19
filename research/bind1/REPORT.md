# bind1 | 25 of 34 data hypotheses closed in a combined dry run

Six rebuilt candidates under `candidates/bind1/`, including the existing `mve_internal.h` beside the MSVC copy. No publication.
The live ledger had 1,260 STRICT entries including assembly. All survived. Requesting the existing `check_connect_` body too gave **1,261 STRICT, 75 pending, 277 D39 discharges** (previously 272).
The 25 count concerns symbols. A reader can still have other dependencies. No changes to the snowboard function.
Run at the repo root in PowerShell with the current ledger and the 34-hypothesis catalog.

~~~powershell
$env:MDK_SCRATCH = "build/bind1"
python -B research/bind1/replay.py tr_bull tr_damp traverse muse5 main mve_setup --check-connect
~~~

`proposal.json` is a guarded **review proposal**. The script runs promote.prepare on each copy with the original catalog, then symbols.amend in memory and promote.verify_proposal on the whole ledger.
A local definition removes the old external witness. Standalone promotion therefore stops at e.g. `hypothesis without accepted reference camera_radius`. Foreign EXTDEFs still require catalog action even with an exact owner.
`evidence.json` records symbols.py show, oracle bytes or BSS, and HIGHLOW sites. xref.py takes function entries only, so evidence.py looks up and checks every witness's containing reader.
`crosspub.json` records fresh public offsets and owner obligations. Static locals and the member have no exported definition. Hex addresses and offsets below, decimal source lines in the final copies. Existing definitions are marked unchanged.

| Symbol | VA | Object and owner | Result and lines |
|---|---|---|---|
| healthIdle | 574b14 | H150_I animation pointer, traverse | Closed, 10 and 2249, BSS +6d4 |
| healthRun | 574b20 | H150_R animation pointer, traverse | Closed, 7 and 2250, BSS +6e0 |
| movie_current_mode | 499ef8 | mode index, mve_setup | Closed, 145, .data +28 |
| movie_drop_frame | 499ed8 | drop flag, mve_setup | Closed, 139, .data +8 |
| movie_previous_frame_dropped | 499edc | prior drop flag, mve_setup | Closed, 139, .data +c |
| fp_control | 4d3a3c | x87 scratch dword, owner unknown | Blocked. Only event_loop reads it. Outside main BSS, beside inasm_fistp_temp between abortcon and bni. |
| fp_mode | 4d1b54 | unsigned short mask, main | Closed, 42, D39 +f44 |
| fall_intro_view | 490d34 | zero Point3D, fall_3d | Blocked at 525. Intervening haze_blend rejected as “numeric array blob”, “initialized byte array”. |
| fall_world_up | 490d40 | Z-up Point3D, fall_3d | Blocked at 526 by the same 24 haze bytes at 490d1c. |
| camera_radius | 490e20 | wall test vector, traverse | Closed, 71–72 and 114, _DATA +70 |
| fans | 572ce4 | Fan[32], shared pool, owner unknown | Blocked. All four sites in traversal_load. Inside 51a274–573f90 gap, outside both traverse and fan contributions. |
| secondary_bottom | 599204 | second sky colour, gfxtback | Closed, unchanged 14, BSS +24 |
| secondary_top | 5991f4 | second sky colour, gfxtback | Closed, unchanged 22, BSS +14 |
| thudnames | 490f00 | BitmapName[21], hud | Closed, unchanged 23, _DATA +0, 12 sites |
| traversal_timer | 491f30 | sound cycle counter, tr_damp | Closed, unchanged 15, _DATA +0 |
| mortar_frames | 491e4c | 15 thumper thresholds, tr_alien | Blocked at 1802. Gate rejects the int initializer as “numeric array blob”. |
| bullet_camera_anim | 574adc | SNIPERGA animation pointer, traverse | Closed, existing 90, BSS +69c |
| bullet_overlay_centre | 491efc | 140 × 70 size pair, tr_bull | Closed, 13, _DATA +c |
| bullet_overlay_left | 491ef4 | 140 × 70 size pair, tr_bull | Closed, 12, _DATA +4 |
| bullet_overlay_right | 491f04 | 140 × 70 size pair, tr_bull | Closed, 14, _DATA +14 |
| mortar_extents | 491f24 | half-unit collision vector, tr_bull | Closed, 67, _DATA +34 |
| air_radius | 4920b4 | airborne cylinder, tr_damp | Closed, 45, _DATA +184 |
| collide_aliens | 49001c | flag initially 1, owner unknown | Blocked. Single push_damp site 465fce. Unclaimed startup block between sprite_draw and main, level_order and version storage unresolved. |
| ground_radius | 4920c0 | ground cylinder, tr_damp | Closed, 45, _DATA +190 |
| force_edge_color | 490c68 | edge override, drawbsp | Closed, unchanged 9, _DATA +0, 15 sites |
| brake_sample | 4920d0 | BUTBRAKE sample pointer, tr_damp | Closed, 46, _DATA +1a0 |
| slide_heading | 57ff94 | static angle, tr_damp | Closed, 1560, D39 +24 |
| slide_sample | 4920cc | BUTSLIDE sample pointer, tr_damp | Closed, 46, _DATA +19c |
| slide_slope_x | 57ff8c | static slope, tr_damp | Closed, 1560, D39 +1c |
| slide_slope_y | 57ff90 | static slope, tr_damp | Closed, 1560, D39 +20 |
| movie_display_height | 59a278 | unsigned dimension, mve_setup reader | Blocked, 4 and 72. Tentative definition gives “COFF: unsupported common or weak external”. |
| movie_display_width | 59a69c | unsigned dimension, mve_setup reader | Blocked, 4 and 71. Same COMMON failure, D39 only covers OMF _BSS. |
| movie_gradient_palette | 59a280 | RGB[256], mve_player reader | Blocked, 752. Same COMMON failure. Sole address passed to palette callback. |
| damp_fadedout | 573c38 | confirmed damp_loc +278 | Closed via member, muse5 96/98 and traverse 3000. Offset in final1/damp/names.csv and play/views.c:65. |

## Checks and integration notes

- stable.py --runs 40 gave one variant each. main f94648e23562, muse5 e80ce17aa31d, mve_setup ba9f151fd4c0, tr_bull c67ed6cdede2, tr_damp 4172593cc51d, traverse 1fee3ab0edd4.
- keep.py gate passes muse5, tr_bull and tr_damp. It flags “new open dependency ['object-bss:segment:_BSS']” for event_loop_, check_hot_, current_scope_bitmap_ and draw_sniper_overlay_. D39 discharges those in the combined replay.
- [Full replay](replay.txt) rechecked all 25 original witness sites and targets. Withholding each foreign BSS consumer and excluding all newly confirmed foreign references still gives independent pairs 41ace5/4108e7 for traverse and 474699/4746a6 for gfxtback.
- Main BSS 4d0c10–4d1b56 has witnesses 42954f and 41da80. Sliding locals follow draw_damp statics in 57ff70–57ff98. D39 uses 4663a0 and 466386 after excluding DAMP_HandleSliding.
- Traversal BSS 574440–574b30 now reaches gifwrite exactly. Without the 80-byte tail, completing traversal lost “lost D39 consumer 00419158 (withdrawal requires a decision)”. The complete tail and 217 incoming sites pass.
- Traverse declarations 2–15, 49–57 replace externs at 1917, 2029, 2035–39. Include positions separate Watcom groups. Reversing the first two pointers swapped command_table and g_sky_pixels. LEVEL_DATA_AS_RECORD broke check_connect and traverse_free_all_aliens.
- Kept arena_list a pointer. The following four words use inferred names scope_main_bitmap, map_palette, level_dti and cmi_bytes at +4/+8/+c/+10. These names sort correctly. References at 2060–2238, 2644, 2676, 2944 and 3005 use those objects.
- Scalar DTI and CMI alone gave traversal_load 2464 vs 2472. damp_loc.palette_count at 2111 restores it. Using fadedout alone gave traversal_action 3156 vs 3152. Existing FIELD(corridor_loading) at 3015/3102 restores it.
- tr_bull 11–17 and 67 extend _DATA to 491ef0–491f30. tr_damp 35–48, 264–65, 293–94 extend _DATA through 4920dc and CONST back to DROP at 49758c. PS1-sized jump tables start one float before the old labels. The original loop reads before testing its bound, so frame 16 can index 17.
- Movie ownership is inferred. Setup installs audio, palette and display callbacks. Its 132–147 cover 499ed0–499f0c including both callback fixups. In mve_player the section shift #19 to #20 fails “lost or changed data obligation .data#19 at 00499f0c”.
- Plain keep on setup reports four RELOC_NORMALIZED readers due to “.data unplaced incoming public at .text+2”. The default CLI profile instead loses _movie_memory. Use the ledger profile msvc42 and reviewed data-site map movie.json. D36 timer query 485ba0 reads 499ed4 at 485ba2 before timeGetTime and the deadline add. No claim for that held body.
- Early individual dry runs hit “src/main/main.c: build inputs changed” or “src/main/chunks.c: build inputs changed”. An intermediate replay stopped at ?review changed D34 order inputs?. After the working ledger and D34 pin refresh the combined replay used the installed checks. No policy exception used. Only the six root .c files are proposed.
- Integration must reconcile play/st2–4 duplicate storage and the native port's arena_list macro and storage definitions. Separate FIELD aliases such as password.c's g_dti still need their views. No port or playable link claim.
