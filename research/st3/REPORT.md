# st3 | MDKD3D initialized storage, rebased on 82e94a2

WLINK 11.0 without UNDEFSOK went from **314 to 168**. The patch resolves 146 names (1,001 sites) and adds none.
st4 already supplies the other 18 movie names (121 sites). All 164 image3 names have one definition each.
The link exits 1 and warns about LIBC.lib and OLDNAMES.lib. No game executable ran. See [remaining E2028 names](../../build/wt/st3/build/play/unresolved.txt).

## Placement and sharing

Hex VAs, exclusive ends. D34 order, fixups and exact _DATA spans support 102 names (827 sites) in 16 rebuilt units.
- 490050 main pause and CPU flags. 490530 control masks precede ctl_init. PS1 mutually_exclusive_controls[16] agrees.
- 490598..490c68 is one explicitly zeroed 1,744-byte ENDLEV, shared via endlev.h. ENDLEV_Init/finit own the pool.
- 490dc0..490e20 traverse. PS1 globals retain tempdraw and the six timers, view state, viewport pairs and load totals.
- 491194..4911d0 optdispl then options. 491350..491394 optload (including six preview pointers), optmenu and optperf.
- 4919d4..491b34 savegame. Demo, quietSave, 32 Packet slots, Triangle and Plane3D sentinels, then FILE pointer.
  The CAME packet uses sizeof(CameraView) (200). The loader handles the full 212-byte Camera.
- 491ccc stream. Ten four-byte RampStop records include the sentinel. Frame, up vector, BLIT and surface precede the old data.
- 491e48 alternate_target follows tr_alien sound names. 491f0c tr_bull owns the three camera origins.
- 491f30..49202c tr_damp. PS1 soundcycle, hang_zvals, hang_fvals and 29 distinct base_k globals support the order.
- 49229c winvideo (reset and previous-position stores), 49233c gfxtback (backdrop_setup clears the count).
- All twelve HIGHLOWs and the initializer bytes of all 164 names were checked against the pinned image and OMF objects.
  490dc8..490de0 point to one tempdraw at 490dc4. 491d20 selects blit_skull_row_ at 45d800.
  Overlay 4920d8 points to DROP at 49758c. 4923e4/8 point to Jun 30 1997 and 10:45:57 at 4994bc/c8.
  st4 already owns the movie table. 499ef0 and 499efc resolve to _movie_setup_noop (485d20) and _movie_write_palette (48de71).

## Names resolved (C spelling)

- main.c | game_paused, ignore_cpu
- control.c | exclusive_buttons
- endlev.c | endlev
- traverse.c | draw_arena_current, draw_time, clip_time, bg_time, copy_time, sync_time, alien_time, eventState, eventPosition,
  sky_viewport, scope_size, scope_origin, option_a, view_reset, scope_target_anim, bomb_target, song_bytes_left, material_bytes_left
- optdispl.c | display_lut, shaded_lut
- options.c | front_row, playing_intro, archive_open, first_intro, second_intro, movie_buffer, option_image, option_pixels, song,
  slide_index, slide_palette, slide_image, slide_time
- optload.c | save_row, save_top, save_count, save_names, save_status, save_luts, bad_save, previews, repeat_key
- optmenu.c | saved_palette
- optperf.c | show_raw, angle
- savegame.c | demo, quietSave, packetTable, floorFace, floorPlane, saveFile
- stream.c | colour_ramp, stream_frame, stream_camera_up, stream_planet_blit, stream_background_surface
- tr_alien.c | alternate_target
- tr_bull.c | bullet_camera_left, bullet_camera_centre, bullet_camera_right
- tr_damp.c | traversal_timer, climb_height, climb_offset, anim_bang, anim_bflip, anim_bslide, anim_chute, anim_chutec, anim_crashl,
  anim_fall, anim_floatc, anim_fslide, anim_hang, anim_idle, anim_jump, anim_land, anim_lookd, anim_looku, anim_muzzf, anim_rjmp,
  anim_run, anim_runfir, anim_shot, anim_side, anim_slide, anim_slip, anim_spwep, anim_still, anim_surf, anim_surfj, anim_takeof,
  anim_trn45, muzzle_frame
- winvideo.c | video_left, video_top, previous_video_left, previous_video_top
- gfxtback.c | backdrop_surface_count
- play/st3.c (44 names, 174 sites) | remap_bias, stereo_eye, collide_aliens, game_version, cheat_mask, code_pending, level_order,
  reverse_bsp_order, raster_bias, named_parts, haze_blend, fall_intro_view, fall_world_up, radar_ring, null_uv, detail_toggle,
  camera_arena, climb, fall_pitch, camera_radius, bsp_message, camera_keys, english_keys, french_keys, german_keys, save_name,
  mortar_frames, strikeCylinder, current_mortar, bullet_overlay_left, bullet_overlay_centre, bullet_overlay_right, mortar_extents,
  jump_speeds, jump_speeds_2, air_radius, ground_radius, slide_sample, brake_sample, board_airtime, bomb_sound_name,
  extended_scan_codes, window_class, window_title

## Rebase and proof

- Kept main's Damp fields, camera, timer views, pools and tr_damp BSS. Used animation.h in tr_bull and traverse.
  A local Animation typedef changed draw_arena_ from 2,572 to 2,588 bytes. The shared type restored the match.
  Moving the viewport declarations after muse5's globals restored their BSS offsets. All 123 pre-existing modules
  retain their BSS layouts. Line endings and __LINE__ sites match HEAD. No edit to mdk.h, mdktime.h or movie.
- Overlay only where the owner, full contribution or required external witness remains unresolved.
  PC jump arrays have 17 and 16 floats. Two collision vectors retain separate hypothesis witnesses.
  The two ScreenPos views share four signed dwords. DROP has a literal distinct from tr_alien's copy.
- All 18 edited units passed stable.py, 120 runs each with three workers. Watcom used 42-byte scratch paths.
  MDKD3D from build/rt/orig passed the hash and PE lock through a temporary input alias. Primary checks preserved
  the 323 accepted functions (154,203 bytes) and data obligations in these units. No overlapping contributions.
  arena_aliens_ measured 968 bytes on clean HEAD here and the accepted 960 bytes after the change.
  draw_damp_ now binds traversal_timer locally and retains the D39 BSS dependency. No new closure claimed.
  D34 digests refreshed. Linking the playbuild objects with idata.link_objects reproduced the reviewed order,
  all 3,584 .idata bytes and 109 transfer targets. These diagnostics give no new ledger credit.
- Publication blocked. relpub selected 18 units. Git Bash failed CreateFileMapping, so the same pubmk and
  promote --publish ran via Python. The shared assets directory was empty. Gate context requires MDK3DFX.EXE
  and MDK95.EXE too. Full D34 replay requires the new ledger. The unedited tr_alcmd.c also reproduced
  the nested include path issue on HEAD (103,864 vs 103,868). A matching length alone failed switch checks.
- HEAD and the unchanged saved ledger have 1,258 STRICT (509,397 bytes), 1,164 closed, 94 pending,
  D39 250 discharges across 39 placements, 21 OBJECT_STRICT and 3 SEGMENT_STRICT. No fresh publication.
- build/st3/apply2.patch contains play/st3.c and both new headers via git add -N in a private index.
  Applying to a clean 82e94a2 index reproduced all 25 files byte for byte. Reverse check also passed.
