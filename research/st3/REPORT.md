# st3 | MDKD3D initialized storage

HEAD 85972d2. All 164 image3 initialized-ownership E2028 names resolved (1,122 original fixups).
WLINK 11.0, no UNDEFSOK. Fresh playbuild on HEAD had 479 names, final 315. Exact set difference is this lane, no additions.
HEAD includes _set_file_pointer_thunk (image3 trial binds _movie_decoder_end), hence one above the 478 trial baseline.
No game executable ran. See [remaining E2028 names](../../build/wt/st3/build/play/unresolved.txt).

## Placement and sharing

Hex VAs, exclusive ends. D34 order, fixups and exact _DATA spans support 102 names (827 sites) in 16 rebuilt units.
- 490050 main pause and CPU flags. 490530 control masks precede ctl_init. PS1 mutually_exclusive_controls[16] agrees.
- 490598..490c68 is one explicitly zeroed 1,744-byte ENDLEV, shared via endlev.h. ENDLEV_Init/finit own the pool.
- 490dc0..490e20 traverse. PS1 globals retain tempdraw and the six timers, view state, viewport pairs and load totals.
- 491194..4911d0 optdispl then options. 491350..491394 optload (including six preview pointers), optmenu and optperf.
- 4919d4..491b34 savegame. Demo, quietSave, 32 Packet slots, Triangle and Plane3D sentinels, then FILE pointer.
  The CAME record retains the 200-byte prefix. The loader separately handles the 212-byte Camera.
- 491ccc stream. Ten four-byte RampStop records include the sentinel. Frame, up vector, BLIT and surface precede the old data.
- 491e48 alternate_target follows tr_alien sound names. 491f0c tr_bull owns the three camera origins.
- 491f30..49202c tr_damp. PS1 soundcycle, hang_zvals, hang_fvals and 29 distinct base_k globals support the order.
- 49229c winvideo (reset and previous-position stores), 49233c gfxtback (backdrop_setup clears the count).
- All twelve HIGHLOWs and the initializer bytes of all 164 names were checked against the pinned image and OMF objects.
  490dc8..490de0 point to one tempdraw at 490dc4. 491d20 selects blit_skull_row_ at 45d800.
  Overlay 4920d8 points to DROP at 49758c. 4923e4/8 point to Jun 30 1997 and 10:45:57 at 4994bc/c8.
  499ef0 and 499efc resolve to _movie_setup_noop (485d20) and _movie_write_palette (48de71).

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
- play/st3.c (62 names, 295 sites) | remap_bias, stereo_eye, collide_aliens, game_version, cheat_mask, code_pending, level_order,
  reverse_bsp_order, raster_bias, named_parts, haze_blend, fall_intro_view, fall_world_up, radar_ring, null_uv, detail_toggle,
  camera_arena, climb, fall_pitch, camera_radius, bsp_message, camera_keys, english_keys, french_keys, german_keys, save_name,
  mortar_frames, strikeCylinder, current_mortar, bullet_overlay_left, bullet_overlay_centre, bullet_overlay_right, mortar_extents,
  jump_speeds, jump_speeds_2, air_radius, ground_radius, slide_sample, brake_sample, board_airtime, bomb_sound_name,
  extended_scan_codes, window_class, window_title, movie_video_flags, movie_display_mode, movie_dpcm_delta, movie_direct_draw,
  movie_timer_started, movie_drop_frame, movie_previous_frame_dropped, movie_direct_sound, movie_sound_buffer, movie_surface,
  movie_previous_surface, movie_show_callback, movie_mode_initialized, movie_current_mode, movie_palette_callback, movie_held,
  movie_prepared, movie_decoder_unprotected

## Limits, rejected probes and proof

- Direct byte-array and numeric-table probes failed source policy. The 62 overlay definitions have no ownership credit.
- Moving the leading draft camera fields into traverse broke D15. The COFF player data trial changed movie_configure_timer.
- PS1 defaultcollcyl[2] corresponds to two consecutive PC Point3Ds. Combining them removed two required hypothesis witnesses.
  Keep separate external identities in the original order, one copy each. The same witness rule holds for provisional sounds and sizes.
- Replacing all video coordinates with ScreenPos changed present_indexed_frame and lockFrame. Pure scalar access changed
  move_video_view. Retained the original two pair views over the four consecutive signed dwords. No second storage.
- The two PC jump addresses are 492030 and 492074. The second has only 16 floats before the air radius despite PS1's 17.
  The PC running jump compares through frame 12. 49202c and eight unreferenced bytes at 4900f0 remain unassigned.
- The board_airtime type follows signed cmp/jl, fild and fistp. DROP belongs to a separate literal from tr_alien's copy.
- Worktree-only build/ helper kept the 42-character Watcom cwd. Temporary aliases read the original and SDK inputs.
  Nested paths shortened tcmd_alien by four bytes and setup_one_ob by 16. The same headers through build/incl and
  build/infra/cc/share/setupob/src/include restored the complete claims on HEAD and this patch. Compiler flags and gate rules stayed fixed.
  The sandbox denied the worktree Git index lock. A worktree-local index copy with git add -N includes both new files.
- Git Bash could not create its shared mapping. Ran relpub's pubmk.py and promote.py --publish directly for all 18 TUs.
- Each passed 120 stable.py builds (three jobs). BSS extents, alignments and symbol offsets all match the rebuilt HEAD.
- HEAD to published ledger, 1,258 STRICT (509,397 bytes) unchanged. Closed 1,164 to 1,165, pending 94 to 93.
  Only draw_damp_ (4646a4, 6,032 bytes) closed after moving traversal_timer into its proven _DATA. No new pending.
  D39 unchanged at 239 discharges over 38 placements. OBJECT_STRICT 21 and SEGMENT_STRICT 3 unchanged.
- verify.py passed all 120 units and D34 (.idata, 3,584 bytes). The D34c note on mve_player.h predates this patch.
- apply.patch includes recovery.json and both new files. git apply --check passed against HEAD and in reverse here.
