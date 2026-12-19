#ifndef MDK_FIELDS_H
#define MDK_FIELDS_H

/* Include the records before their short names can affect any member declarations.
 * The native sources already use those records directly. */
#ifdef MDK_SHARED_UNIT
#include "state.h"
#include "world.h"
#include "player.h"
#include "config.h"
#include "keys.h"
#include "control_data.h"
#include "joystick.h"
#include "mouse.h"
#include "loading.h"
#if defined(MDK_UNIT_muse5) || defined(MDK_UNIT_traverse)
#include "glass.h"
#define palette_changed (palette_effect.rgbReserved)
#endif
#include "tr_sounds.h"
#include "native2d.h"

/* FIELD is used only when both spellings occur in one source. */
#undef FIELD
#define FIELD(name) MDK_FIELD_##name
#define MDK_FIELD_exit_alarm_ticks (damp_loc.exit_alarm_ticks)
#define MDK_FIELD_g_current_arena (damp_loc.g_current_arena)
#define MDK_FIELD_draw_flags (damp_loc.draw_flags)
#define MDK_FIELD_scope_scale_x (damp_loc.scope_scale_x)
#define MDK_FIELD_scope_scale_y (damp_loc.scope_scale_y)
#define MDK_FIELD_cutscene (damp_loc.cutscene)
#define MDK_FIELD_health_bar_seconds (damp_loc.health_bar_seconds)
#define MDK_FIELD_health_bar_object (damp_loc.health_bar_object)
#define MDK_FIELD_skill (config.skill)
#define MDK_FIELD_game_state (GAME_STATE.game_state)
#define MDK_FIELD_menu_mode (GAME_STATE.menu_mode)
#define MDK_FIELD_timer_mode (GAME_STATE.timer_mode)
#define MDK_FIELD_scope_view (GAME_STATE.scope_view)
#define MDK_FIELD_drawscreen (GAME_STATE.drawscreen)
#define MDK_FIELD_stereo (GAME_STATE.stereo)
#define MDK_FIELD_g_frame_ticks (g_timing.g_frame_ticks)
#define MDK_FIELD_g_frame_dt_ticks (g_timing.g_frame_dt_ticks)
#define MDK_FIELD_g_frame_dt (g_timing.g_frame_dt)

#if defined(MDK_UNIT_3d_sound) || defined(MDK_UNIT_chunks) || defined(MDK_UNIT_muse5)
#define zoom (camera.state.width)
#endif

#define scale_clip_width (camera.state.size[0])
#define scale_clip_height (camera.state.size[1])
#define damp_vpn (damp_loc.vpn)
#define damp_arena (damp_loc.player_arena)
#define damp_enemies (damp_loc.enemies)
#define enable_control (damp_loc.enable_control)
#define damp_firing (damp_loc.firing)
#define damp_jumping (damp_loc.jumping)
#define damp_snipergo (damp_loc.snipergo)
#define damp_arenashow (damp_loc.arenashow)
#define damp_arenashowon (damp_loc.arenashowon)
#define damp_anim (damp_loc.anim)
#define damp_sshakex (damp_loc.sshakex)
#define damp_sshakey (damp_loc.sshakey)
#define previous_anim (damp_loc.active)
#define damp_mat_loading (damp_loc.mat_loading)
#define corridor_loading (damp_loc.corr_loading)
#define movement_or_cursor (damp_loc.forward)
#define damp_varflags (damp_loc.varflags)
#define level_over (damp_loc.level_ending)
#define g_arena_palette_count (damp_loc.palette_count)
#define invulnerable_time (damp_loc.immunity)
#define teethInFlight (damp_loc.teeth_in_flight)
#define damp_controlalien (damp_loc.mount)
#define damp_fadedout (damp_loc.fadedout)
#define double_buffered (GAME_STATE.double_buffer)
#define hotkeys_enabled (GAME_STATE.pause_enabled)
#define sky_mode (GAME_STATE.backdraw)
#define super_chain_ticks (player.bullets[0])
#define town_flags (player.savedflags)
#define g_base_palette (arena_list.g_base_palette)
#define command_size (arena_list.command_size)
#define loading_label (loading.text)
#define loading_extra (loading.pict)
#define nukeBlast (traverse_sounds.explosion_sound)
#define input_active (live_joystick.buttons)
#define left_key (keys.left)
#define right_key (keys.right)
#define up_key (keys.up)
#define down_key (keys.down)
#define accept_key (keys.enter1)
#define key_tab (keys.tab)
#define script_trigger (keys.f4)
#define function_keys (keyinput.values + 18)

#if defined(MDK_UNIT_tr_damp)
#define view_active (damp_loc.view_active)
#define forcepcorrect (config.forcepcorrect)
#endif

#if defined(MDK_UNIT_traverse)
#define last_white_flash (damp_loc.last_white_flash)
#define last_red_flash (damp_loc.last_red_flash)
#define on_target_ticks (damp_loc.on_target_ticks)
#define teleport_angle (damp_loc.teleport_angle)
#define level_index (GAME_STATE.level_index)
#define town_ticks (GAME_STATE.town_ticks)
#define town_duration (GAME_STATE.town_duration)
#define last_time_left (GAME_STATE.last_time_left)
#define travname (GAME_STATE.travname)
#define scope_main (arena_list.scope_main)
#endif

#if defined(MDK_UNIT_password)
#define ledge_state (damp_loc.ledge_state)
#define g_dti ((int *)arena_list.g_dti)
#endif

#if defined(MDK_UNIT_options) || defined(MDK_UNIT_traverse)
#define fire_ticks (damp_loc.fire_ticks)
#endif

#if defined(MDK_UNIT_options)
#define rounds_fired (damp_loc.rounds_fired)
#define headshots (damp_loc.headshots)
#define skip_key (keys.skip_key)
#endif

#if defined(MDK_UNIT_fall_3d) || defined(MDK_UNIT_tr_pick) || defined(MDK_UNIT_traverse)
#define skill MDK_FIELD_skill
#endif

#if !defined(MDK_UNIT_readcfg) && !defined(MDK_UNIT_optdispl)
#define brightness (config.brightness)
#endif

#if !defined(MDK_UNIT_main) && !defined(MDK_UNIT_options) && !defined(MDK_UNIT_optload) && \
    !defined(MDK_UNIT_optsave) && !defined(MDK_UNIT_optutil) && !defined(MDK_UNIT_strikean)
#define blink_counter (GAME_STATE.blink_counter)
#endif

#if defined(MDK_UNIT_fall_3d) || defined(MDK_UNIT_intro) || defined(MDK_UNIT_optperf) || \
    defined(MDK_UNIT_stream) || defined(MDK_UNIT_tr_pick) || defined(MDK_UNIT_traverse)
#define game_state MDK_FIELD_game_state
#endif

#if defined(MDK_UNIT_optperf)
#define menu_mode MDK_FIELD_menu_mode
#define timer_mode MDK_FIELD_timer_mode
/* Take the record address before pointer_x takes on its field meaning. */
static MouseStruct *const mouse_position = &mouse;
#define pointer_x (mouse_position->pointer_x)
#define pointer_y (mouse_position->pointer_y)
#endif

#if defined(MDK_UNIT_drawbsp) || defined(MDK_UNIT_traverse)
#define camera_noroll (GAME_STATE.camera_noroll)
#endif

#if defined(MDK_UNIT_muse5)
#define scope_view MDK_FIELD_scope_view
#endif

#if defined(MDK_UNIT_keys)
#define illegal_demo (GAME_STATE.illegal_demo)
#endif

#if defined(MDK_UNIT_drawbsp)
#define drawscreen MDK_FIELD_drawscreen
#endif

#if !defined(MDK_UNIT_tr_alien) && !defined(MDK_UNIT_hud) && !defined(MDK_UNIT_main) && \
    !defined(MDK_UNIT_options) && !defined(MDK_UNIT_strikean)
#define frame_count (GAME_STATE.frame_count)
#endif

#if defined(MDK_UNIT_tr_alcmd) || defined(MDK_UNIT_traverse)
#define cheat_mode (GAME_STATE.cheat_mode)
#endif

#if defined(MDK_UNIT_tr_alcmd) || defined(MDK_UNIT_tr_alien) || defined(MDK_UNIT_traverse)
#define effects_detail (GAME_STATE.effects_detail)
#endif

#if defined(MDK_UNIT_tr_alcmd)
#define debug_enabled (GAME_STATE.debug_enabled)
#endif

#if defined(MDK_UNIT_fall_3d) || defined(MDK_UNIT_stream)
#define stereo_enabled (GAME_STATE.stereo_enabled)
#endif

#if defined(MDK_UNIT_fall_3d) || defined(MDK_UNIT_tr_bull) || defined(MDK_UNIT_tr_damp)
#define stereo MDK_FIELD_stereo
#endif

#if defined(MDK_UNIT_error) || defined(MDK_UNIT_optdispl) || defined(MDK_UNIT_optjoy) || \
    defined(MDK_UNIT_optkey) || defined(MDK_UNIT_optmenu) || defined(MDK_UNIT_optmouse) || \
    defined(MDK_UNIT_optperf) || defined(MDK_UNIT_optsound) || defined(MDK_UNIT_stats)
#define escape_key (keys.escape_key)
#endif

#endif /* MDK_SHARED_UNIT */
#endif

/* drawobj.c includes this header again after DRAW_objects_nosort. */
#if defined(MDK_UNIT_drawobj) || defined(MDK_UNIT_chunks) || defined(MDK_UNIT_drawbsp) || \
    defined(MDK_UNIT_endlev) || defined(MDK_UNIT_optperf)
#define tri_is_floor (GAME_STATE.tri_is_floor)
#endif
