# bind2 | Shared storage, renderer alignment and 74 pending consumers

Whole-ledger dry run with the single candidate and two guarded D40 identity changes in [proposal.json](proposal.json).
[Replay](replay.txt) retained 1,265 STRICT, all 278 D39 records, 21 OBJECT_STRICT and 3 SEGMENT_STRICT. Pending 74 -> 72.
The gains are event_loop_ and traversal_load_ (4,020 already STRICT bytes). No new D39 credit or original PC object claim.
Only candidates/bind2/d3d_device.c is staged. All six functions pass keep.py gate. stable.py --runs 40 gave one variant, 9c99e8796490.
From the root with MDK_SCRATCH=build/bind2, run python -B research/bind2/replay.py and then python -B research/bind2/withheld.py.
The before/after JSON files retain D39 records, failed placements and qualifying PUBLIC starts. No canonical input changed.

## Hypotheses and initialized data

[Evidence](evidence.txt) from renderer.py uses locked images. Addresses and offsets are hex. Sizes and counts are decimal.
The proposal concerns identity alone under D40. Keep storage ownership open for both. The single-site cases remain on hold.

| Symbol | VA | Result and evidence |
|---|---|---|
| fans | 572ce4 | Propose Fan[32]. 41b625 clears 900h, links 31 entries stride 48h, then writes the base to confirmed free_fan. 413a4f pops +0. PS1 MAIN.SYM unit 2 and the shared block below agree. |
| fp_control | 4d3a3c | Propose unsigned x87 workspace. Seven fields 401cc8..401d05 include FNSTCW/FLDCW and dword load, store and OR c00h. D49a. Separate fp_mode at 4d1b54. MDK95 overlaps the pair with a qword (round7/r7align). |
| collide_aliens | 49001c | int 1, sole push_damp guard 465fce. Unplaced startup block. Main probe rejected level_order and the initialized version string. No evidence that the extra zero at 490024 belongs to the string. |
| level_order | 490030 | int[8] 7,6,3,4,8,5,2,1. start_level scans eight IDs. Ends at game_paused. Same table at 4999e8 in 95 and 4909c8 in 3DFX. Numeric array blob. |
| haze_blend | 490d1c | byte[24] begins at end of fall_3d oba_names. Eight zeros then 3,6,12,18,24,48,72,96,120,144,168,192,215,230,245,255. LUT sites 410990 and 4109fd (+20 decimal). Same at 49a6dc and 49168c. Numeric array blob and initialized byte array. |
| fall_intro_view | 490d34 | Point3D (0,0,0), 4110e0 passes position to FALL3D_CreateCamera. Blocked by preceding haze table. |
| fall_world_up | 490d40 | Point3D (0,0,1), 4123f8 null fallback copied as three dwords in los2mat. Ends at radar_ring. Same rejection. |
| mortar_frames | 491e4c | int[15] 28,54,64,71,77,82,87,92,97,102,107,112,117,122,127. trun_thumper compares iframeno at 43e6d0. Between tr_alien _DATA end and strikeCylinder. Same at 49b884 and 4927d4. Numeric array blob. Mortar label provisional. |
| movie_display_height | 59a278 | unsigned, single store 485c8f mirrors screen height. mve_setup tentative definition emits unsupported COFF COMMON. |
| movie_display_width | 59a69c | unsigned, 485c85 mirrors screen width. Same COMMON failure. |
| movie_gradient_palette | 59a280 | byte[256][3] fits to movie_alloc. Only callback at 487374. Builder writes movie_palette_data. mve_player COMMON rejected. |

The standalone x87.py control included both pinned headers in either order. Both emitted 8 bytes at alignment 4 with fp_control first, reversing the observed pair.

## Shared storage experiment

[gamevars.c](gamevars.c) compiles alone with the default Watcom profile. [pools.py](pools.py) compares PUBDEFs to data1/gamevars.csv and counts image HIGHLOW targets.
All 20 starts and sizes fit one 470,943-byte, 4-aligned contribution. [pools.json](pools.json) has 525 primary references to starts and sibling checks.
95 and 3DFX repeat every relative start after allowing 670-byte config instead of 682. [check_layout.py](check_layout.py) reproduced the layout 40/40 times.
Declaration groups were selected to fit observed order. The first attempt put stream first and swapped several groups. Removing the early tun declaration again puts stream first.
This supports a shared unit as in PS1 GAMEVARS.CPP. The PC unit boundary and original include order remain uncertain. The frozen order lacks this unit.
Do not link this experiment with streamer, loading or play/st1 and st2 definitions. It overlaps existing D39 reservations.

| VA | Bytes | Definition |
|---|---:|---|
| 501474 | 48 | MEMBLOCK memblock |
| 5014a4 | 208 | ControlData control |
| 501574 | 101632 | STREAMER streamers[64] |
| 51a274 | 26160 | tun stream |
| 5208a4 | 480 | FALL3D fall |
| 520a84 | 10880 | badguy enemies[80] |
| 523504 | 325600 | alien_data aliens[400] |
| 572ce4 | 2304 | Fan fans[32] |
| 5735e4 | 768 | byte menu_palette[768] |
| 5738e4 | 4 | byte *light_luts |
| 5738e8 | 4 | STREAMER *firstfreestreamer |
| 5738ec | 212 | Camera camera |
| 5739c0 | 724 | Damp damp_loc |
| 573c94 | 4 | alien_data *free_alien |
| 573c98 | 756 | Bullet bullets[3] |
| 573f8c | 4 | Fan *free_fan |
| 573f90 | 36 | LoadingStruct loading |
| 573fb4 | 682 | ConfigStruct cddata |
| 57425e | 198 | StateStruct quit_game |
| 574324 | 239 | Player player |

## D39 diagnostics
[withheld.csv](withheld.csv) lists every failed reader. Only six of 66 retain two qualifying starts including zero. All six hit the same +4 veto.
[probes.py](probes.py) records rejected controls in [probes.txt](probes.txt). The unreferenced tail probes are falsifiers only.

| Unit | Pending BSS | Cause after staging |
|---|---:|---|
| 3d_sound | 1 | SOUND_Init cannot use its own full clear. Only one start. |
| abortcon | 3 | selection only. +12 to bni includes four unreferenced bytes and the x87 pair at 4d3a38/3c. |
| bni | 5 | Same gap. All five use one archive pointer. No evidence placing x87 storage in either TU or allocenm. |
| chunks | 1 | Only CHUNK_InitBlits supplies zero at 404ec2. |
| col_lut | 5 | free_list.child[0] at +8 only. Splitting the node would invent a start. |
| demo | 1 | nextDemo alone uses both starts. |
| endlev | 3 | One tumbleMatrices array. |
| draw_tri | 1 | Only 40e7b0 targets draw_tri_materials. |
| fall_3d | 2 | campos and last_fall_time are block statics without PUBDEFs. Each function uses only its own object. |
| findhit | 2 | verts only. +470972 to gfx_rle spans the shared block and fonts. |
| gfx_rle | 6 | screen only. Block ends 574413. Align to 574420 for fonts and 574430 for screen with D47. Gap remains in frozen order. |
| gf_text | 0 | Declaring fontbig and font8 before gf_text.h and fontsml later gives 574420/24/28 in small,big,8 order. Single-group trial put small last. Correct order prepared but seven new dependencies across the gap. Held. |
| gifwrite | 1 | Only gif_flush_block supplies zero at 42010b. |
| hud | 1 | Only HUD_ReadBitmaps supplies zero at 4210e2/42110a. |
| intro | 3 | One fire pointer. |
| keys | 1 | key_history local static output has no PUBLIC. |
| loading | 3 | D39 order inversion. Reserved inside shared block. |
| mem | 8 | One qualifying start. Left to memerr2. |
| optutil | 1 | Only options_get_zoom uses the five starts. |
| perfchec | 1 | Only measure_speed uses the five starts. |
| stats | 1 | Only stats_runstats supplies zero at 4328cd. |
| state_scale | 2 | Both copies address the same saved_camera. |
| streamer | 1 | D39 order inversion. Reserved inside shared block. |
| tr_alien | 1 | Single site for local bp[256]. |
| tr_alcmd | 1 | Only tcmd_alien supplies zero. +4 and +10h survive. |
| winkeys | 2 | key_bits initializer points to keyboard_state. No direct STRICT code field. |
| winsound | 1 | SoundInit loses the clear when withheld. Only one start. |
| d3d_execute | 1 | D47 in device fixes +8. Only d3d_reset_batch accesses the two counters. |
| d3d_device | 2 | win_types.h changes alignment 4 to 16. 80-byte MaterialDesc and DWORD handle still end 581e94. create_device retains 472cf0/47102e. init_background_material loses zero. |
| d3d_init | 5 | devices starts 581e98. +4 veto. All five retain zero and main_batch at +ba0. D47 here would require 16 alignment, incompatible with 581e98. |

No HIGHLOW or literal code pointer targets 581e94..97. char, short and DWORD tails all prepare and round to the same next start. Extent unsupported, so no filler proposed.
