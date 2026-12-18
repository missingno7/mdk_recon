# st1 storage recovery at 85972d2d

**Partial.** WLINK 11.0 went from 479 unresolved names on clean HEAD to 411 with the patch.
All 68 removals belong to st1. No names were added. HEAD still needs _set_file_pointer_thunk,
which accounts for the difference from image3's 478-name trial. No executable ran.
The complete WLINK list is in the st1 worktree at `build/play/unresolved.txt`.

## Storage and evidence

- `src/main/timer.c` still owns g_timing at 491e14. mdktime.h exposes the same 24-byte FrameTimer
  with Timing at +0 and the remainder at +20. The +4 integer and +12/+16 floats now share it
  at 120 of 134 former alias sites. The existing initializer matches all 24 oracle bytes including zero.
- Camera at 5738ec has a 200-byte CameraView followed by three floats. Damp at 5739c0 is 724 bytes.
  See traverse.c lines 2001 and 2005 and savegame.c lines 351-356. Damp includes the collision low byte,
  cursor pair, music and 16 sound pointers, lock and teleport vectors, counters and health bar state.
  The private cursor in keys.c remains separate. The palette subset starts at menu_palette + 192.
- No new owner is proven. `play/st1.c` supplies 13 unique BSS definitions covering [51a274,573f90).
  Streamers end at the lower boundary and loading starts at the upper one. D39 order and the
  existing fall_3d.c BSS at 501460 do not place the mode readers here. Overlay order is experimental.
- 51a274 stream (0x6630), 5208a4 fall (480), 520a84 enemies (80 x 136), 523504 aliens (400 x 814),
  572ce4 fans (32 x 72), 5735e4 menu_palette (768), 5738e4 light_luts and 5738e8 firstfreestreamer.
  Camera and Damp follow, then 573c94 free_alien, 573c98 bullets (3 x 252) and 573f8c free_fan.
  See stream.c lines 26-31 and traverse.c lines 2178-2188 for shared clears and free lists.
  Watcom checked the 13 sizes and 100 field offsets and widths. The palette split was checked separately.

## Proof and limitations

- HEAD and the unchanged saved ledger both have 1,258 STRICT (509,397 bytes), 1,164 closed
  (1,067 C and 97 assembly), 94 pending, D39 239 bindings across 38 placements (238 closed,
  1 pending), 21 OBJECT_STRICT and 3 SEGMENT_STRICT. Fresh publication failed. No new credit.
- Refreshed D34 headers and both input pins. A worktree-only scratch helper kept compiler cwd at
  D42's 42 bytes. The include root is 42 bytes here versus 29 at the reference checkout (see Q11).
  Clean HEAD verification already failed tr_alcmd data obligations. Both builds emitted 103864/103868
  bytes for tcmd_alien_ and 712/728 for setup_one_ob_. The full ledger must be replayed at integration.
- `build/p4/relpub.py st1` selected 105 TUs. Git Bash failed with Win32 error 5 on CreateFileMapping.
  The same pubmk and promote --publish batch via native Python rejected tcmd_alien_ (extent and switch).
  recovery.json is byte-identical to HEAD. The patch excludes the helper and all scratch files.
- stable.py tested all 105 affected units (6 runs per edited C file, 3 per indirect unit).
  104 had one object hash. tr_alcmd.c had six hashes with identical function bytes. Three more
  compiles isolated the random path in .debug_info and .debug_line. All loadable segments agreed.
- Existing game C BSS sizes, alignments and public offsets were unchanged. Playbuild comparisons
  had the same six exceptions on both sides (three DX alias readers, tcmd_alien_ and two setupob
  functions). Their text agreed across builds after resolving lane addresses. This is diagnostic only.
- Of 4,745 storage operands, 4,101 matched oracle HIGHLOW locations and values. All 230 interpreter
  targets matched by multiplicity only. The other 414 are in three drafts. In calc_camera_ 22 sites moved,
  with the same 153 targets by multiplicity. Applying the patch to HEAD copies reproduced all 50 files.
- Wholesale conversion changed accepted code in FAN_CheckFan_, do_bullet_camera_, animate_alien_,
  ENDLEV_Init_, tfire_gun_, traversal_action_ and others. Removing the zoom declaration moved BSS in
  five units. The patch keeps affected externs, including timer aliases at 14 sites. Seven hypothesis
  witnesses also require their original references under gate.py (damp_fadedout, damp_jumping,
  enable_control, movement_or_cursor, previous_anim and both scope_scale axes). No duplicate storage.

## Resolved names (68)

    _airstrike_available _alarm_ticks _aliens _bullet_view_mode _bullets _camera _camera_shake
    _contact_mask _cursor _damp_activepowerup _damp_collis _damp_gametimer _damp_lastloc _damp_loc
    _damp_shake_lx _damp_shake_ly _damp_sturbo _damp_vars _debris _enable_motion _enemies _enemies_created
    _enemies_killed _fall _fans _firstfreestreamer _foot_offset _free_alien _free_fan _hits _light_luts
    _lock_offset _locked_object _menu_palette _old_arena _old_show _palette_subset _pitch_adjust
    _pivot_distance _pivot_height _plat_z _platform_mask _platform_object _player_bounds _previous_song_a
    _previous_song_b _previous_song_volume _red_flash _scale_clip_left _scale_clip_top _sniper_mode _song_a
    _song_arena _song_b _song_loading _song_name_a _song_name_b _song_volume _stream _strikeTarget
    _target_ticks _teleport_pos _traverse_overlay_sounds _used_codes _verticalSpeed _viewAngle _viewMatrix
    _white_flash

## Remaining in st1 (46 names at 133 sites)

    _corridor_loading _cutscene _damp_anim _damp_arena _damp_arenashow _damp_arenashowon _damp_controlalien
    _damp_enemies _damp_fadedout _damp_firing _damp_jumping _damp_mat_loading _damp_snipergo _damp_sshakex
    _damp_sshakey _damp_varflags _damp_vpn _draw_flags _enable_control _exit_alarm_ticks _fire_ticks
    _g_arena_palette_count _g_current_arena _g_frame_dt _g_frame_dt_ticks _g_frame_ticks _headshots
    _health_bar_object _health_bar_seconds _invulnerable_time _last_red_flash _last_white_flash
    _ledge_state _level_over _movement_or_cursor _on_target_ticks _previous_anim _rounds_fired
    _scale_clip_height _scale_clip_width _scope_scale_x _scope_scale_y _teethInFlight _teleport_angle
    _view_active _zoom
