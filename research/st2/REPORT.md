# st2 | Startup and game state on 7aa0f63

Rebased the original patch over st4, st1 and st3. WLINK 11.0 without UNDEFSOK went from **168 to 93**
unresolved names. All 75 removals are in this lane, with no additions. No game executable was run.
[Patch](../../build/st2/apply2.patch) | [Resolved](../../build/st2/resolved2.txt) | [All 93 remaining](../../build/st2/unresolved2.txt) | [Held readers](../../build/st2/held2.csv)

## Storage and conflicts

- Retained main's Damp, camera, timing, level pool and movie storage. Dropped gameInitialized and ignore_cpu
  from the overlay because main.c defines them. Dropped cheat_mask because play/st3.c defines it.
- play/st2.c has 24 definitions with open ownership. The packed sizes are MEMBLOCK 48, ControlData 208,
  ConfigStruct 682, StateStruct 198 and Player 239. GAME_STATE uses the quit_game base at 57425e.
  Config keys start at +526. LevelData shares arena_list, including the CMI size at +16 used by SAVE.
- traverse.c contributes 1696 bytes at [574440,574ae0). TraverseSounds, GlassColours, num_arenas and
  bullet_camera_anim start at offsets 0, 152, 1688 and 1692. STREAM, traversal and freefall share the colours.
  Primary BSS checks found no overlap. All 277 direct fields from 52 readers agree. Each of the 22 consumers
  kept two distinct public offsets after excluding itself. Three also depend on hypotheses.
- Preserved BSS order, line endings and __LINE__ sites. Left mdk.h, mdktime.h, processor.c and movie untouched.
  The patch includes both new headers and the overlay via git add -N in a private index. A clean HEAD index
  reproduced all 77 files byte for byte. Reverse check passed.

## Local verification

- The saved ledger equals main at 1258 STRICT (509397 bytes), 1164 closed, 94 pending, D39 250 discharges
  in 39 placements, 21 OBJECT_STRICT and 3 SEGMENT_STRICT. No fresh publication or additional credit.
- stable.py passed for all 71 affected units (55 edited, 16 via headers). 69 ran eight times. stream.c and
  tr_alcmd.c ran 120 times each. An earlier STREAM_Draw varied between 1040 and 1048 bytes. The four-byte
  colour size assertion stabilized it. Used 42-byte compiler directories, fixed for tr_alcmd debug paths.
- Across 107 Watcom C units, main and rebased code, initialized data and fixups agree after mapping lane
  names and member addends to their catalog addresses. All 2413 main lane references are accounted for.
- Read build/rt/orig/MDKD3D.EXE directly after verifying size, SHA-256 and PE lock. Primary checks matched
  831/832 affected accepted functions (319272/423140 bytes). In this nested checkout tcmd_alien_ measures
  103864 vs 103868 and fails embedded switch checks on clean main too. Its code and targets agree with main.
  Outside the affected set, both trees also fail setup_one_ob_ (712 vs 728) and its setup_all_ob_ CONST peer.
- D34 header and inputs digests refreshed. Linking the playbuild objects reproduced the reviewed order,
  3584 .idata bytes, 109 transfer targets and 654 thunk bytes. WLINK warned about LIBC.lib and OLDNAMES.lib.
- No links created. No local assets tree. The integrator must replay relpub/promote with the complete oracle
  set at the canonical path for tcmd_alien_, D34, D39, closure and object certification.

## Held field aliases (32 names, 152 fixups)

Kept externs where merging changed code, import order or required witnesses. g_dti changed teleport_to_marker
at +0x79 after the rebase. command_size and nukeBlast retain direct hypothesis witnesses. No duplicate storage.

    blink_counter brightness camera_noroll cheat_mode command_size double_buffered drawscreen effects_detail
    forcepcorrect frame_count g_base_palette g_dti game_state hotkeys_enabled illegal_demo last_time_left
    level_index menu_mode nukeBlast scope_main scope_view skill sky_mode stereo stereo_enabled super_chain_ticks
    timer_mode town_duration town_flags town_ticks travname tri_is_floor

## Resolved names (75, linker underscores omitted)

    air_strike alert_level arena_list bone_sound bones_colours bullet_camera_anim cddata clip_timer
    command_table config_changed control cow_sound cpu_type debug_enabled demo_list_fp demo_mode_on detail_codes
    extra_codes fall_control font8 fontbig fontsml g_sky_pixels glass_rgba_or_stream_alpha hddata hduse
    healthIdle healthRun health_sound hole_bitmap hole_height hole_pixels hole_width holoAnim
    holodamp_inflate_anim intro_active joyon joytype joywaxesmap joywbuttmapa keyleft level_select lock_controls
    memblock mouseon mousewaxesmap mousewbuttmapa mousewxscale mouseyreversed no_die nukeAnim num_arenas
    option_b option_c overlay_colour pickup_codes pickup_sound player quit_game scope_overlay select_next
    select_prev select_slot sound_only soundfx soundmusic stream_x_accel stream_y_accel strikeAnim
    suppress_abort thumperAnim traverse_sounds view_codes wmibAnim wmib_sound
