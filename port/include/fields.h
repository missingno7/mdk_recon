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

/* A shared unit writes FIELD(name) where the original compiler needs the field's own symbol
 * (src/include/fields.h). Here every such name is the member of its record. */
#undef FIELD
#define FIELD(name) MDK_FIELD_##name
#define MDK_FIELD_accept_key (keys.enter1)
#define MDK_FIELD_blink_counter (GAME_STATE.blink_counter)
#define MDK_FIELD_brightness (config.brightness)
#define MDK_FIELD_camera_noroll (GAME_STATE.camera_noroll)
#define MDK_FIELD_cheat_mode (GAME_STATE.cheat_mode)
#define MDK_FIELD_corridor_loading (damp_loc.corr_loading)
#define MDK_FIELD_cutscene (damp_loc.muse_action)
#define MDK_FIELD_damp_anim (damp_loc.anim)
#define MDK_FIELD_damp_arena (damp_loc.arena)
#define MDK_FIELD_damp_arenashow (damp_loc.arenashow)
#define MDK_FIELD_damp_arenashowon (damp_loc.arenashowon)
#define MDK_FIELD_damp_controlalien (damp_loc.controlalien)
#define MDK_FIELD_damp_enemies (damp_loc.enemies)
#define MDK_FIELD_damp_fadedout (damp_loc.fadedout)
#define MDK_FIELD_damp_firing (damp_loc.firing)
#define MDK_FIELD_damp_mat_loading (damp_loc.mat_loading)
#define MDK_FIELD_damp_snipergo (damp_loc.snipergo)
#define MDK_FIELD_damp_sshakex (damp_loc.sshakex)
#define MDK_FIELD_damp_sshakey (damp_loc.sshakey)
#define MDK_FIELD_damp_varflags (damp_loc.varflags)
#define MDK_FIELD_damp_vpn (damp_loc.vpn)
#define MDK_FIELD_debug_enabled (GAME_STATE.debug_enabled)
#define MDK_FIELD_double_buffered (GAME_STATE.double_buffer)
#define MDK_FIELD_down_key (keys.down)
#define MDK_FIELD_draw_flags (damp_loc.draw_flags)
#define MDK_FIELD_drawscreen (GAME_STATE.drawscreen)
#define MDK_FIELD_effects_detail (GAME_STATE.effects_detail)
#define MDK_FIELD_escape_key (keys.escape_key)
#define MDK_FIELD_exit_alarm_ticks (damp_loc.exit_alarm_ticks)
#define MDK_FIELD_fire_ticks (damp_loc.stats.num_cg_shots)
#define MDK_FIELD_forcepcorrect (config.forcepcorrect)
#define MDK_FIELD_frame_count (GAME_STATE.frame_count)
#define MDK_FIELD_function_keys (keyinput.values + 18)
#define MDK_FIELD_g_arena_palette_count (damp_loc.palette_count)
#define MDK_FIELD_g_base_palette (LEVEL_DATA.g_base_palette)
#define MDK_FIELD_g_current_arena (damp_loc.current_arena)
#define MDK_FIELD_g_dti ((int *)LEVEL_DATA.g_dti)
#define MDK_FIELD_g_frame_dt (g_timing.g_frame_dt)
#define MDK_FIELD_g_frame_dt_ticks (g_timing.g_frame_dt_ticks)
#define MDK_FIELD_g_frame_ticks (g_timing.g_frame_ticks)
#define MDK_FIELD_game_state (GAME_STATE.game_state)
#define MDK_FIELD_headshots (damp_loc.stats.numheadkills)
#define MDK_FIELD_health_bar_object (damp_loc.alienhealth)
#define MDK_FIELD_health_bar_seconds (damp_loc.alienhealth_timer)
#define MDK_FIELD_hotkeys_enabled (GAME_STATE.pause_enabled)
#define MDK_FIELD_illegal_demo (GAME_STATE.illegal_demo)
#define MDK_FIELD_input_active (live_joystick.buttons)
#define MDK_FIELD_invulnerable_time (damp_loc.indestructible)
#define MDK_FIELD_key_tab (keys.tab)
#define MDK_FIELD_last_red_flash (damp_loc.hurtlutlast)
#define MDK_FIELD_last_time_left (GAME_STATE.last_time_left)
#define MDK_FIELD_last_white_flash (damp_loc.flashlutlast)
#define MDK_FIELD_ledge_state (damp_loc.platlocked)
#define MDK_FIELD_left_key (keys.left)
#define MDK_FIELD_level_index (GAME_STATE.level_index)
#define MDK_FIELD_level_over (damp_loc.level_ending)
#define MDK_FIELD_menu_mode (GAME_STATE.menu_mode)
#define MDK_FIELD_on_target_ticks (damp_loc.stats.num_cg_hits)
#define MDK_FIELD_right_key (keys.right)
#define MDK_FIELD_rounds_fired (damp_loc.stats.num_sg_shots)
#define MDK_FIELD_scale_clip_height (camera.state.size[1])
#define MDK_FIELD_scale_clip_width (camera.state.size[0])
#define MDK_FIELD_scope_main (LEVEL_DATA.scope_main)
#define MDK_FIELD_scope_view (GAME_STATE.scope_view)
#define MDK_FIELD_script_trigger (keys.f4)
#define MDK_FIELD_skill (config.skill)
#define MDK_FIELD_sky_mode (GAME_STATE.backdraw)
#define MDK_FIELD_stereo (GAME_STATE.stereo)
#define MDK_FIELD_stereo_enabled (GAME_STATE.stereo_enabled)
#define MDK_FIELD_super_chain_ticks (player.bullets[0])
#define MDK_FIELD_teethInFlight (damp_loc.teeth_in_flight)
#define MDK_FIELD_teleport_angle (damp_loc.teleport.vpn)
#define MDK_FIELD_timer_mode (GAME_STATE.timer_mode)
#define MDK_FIELD_town_duration (GAME_STATE.town_duration)
#define MDK_FIELD_town_flags (player.savedflags)
#define MDK_FIELD_town_ticks (GAME_STATE.town_ticks)
#define MDK_FIELD_travname (GAME_STATE.travname)
#define MDK_FIELD_tri_is_floor (GAME_STATE.tri_is_floor)
#define MDK_FIELD_up_key (keys.up)
#define MDK_FIELD_view_active (damp_loc.view_active)
#define MDK_FIELD_zoom (camera.state.width)

#if defined(MDK_UNIT_optperf)
/* The matching build declares the mouse record under the name of its first member, pointer_x (mouse.h).
 * Take the record address before pointer_x takes on its field meaning. */
static MouseStruct *const mouse_position = &mouse;
#define pointer_x (mouse_position->pointer_x)
#define pointer_y (mouse_position->pointer_y)
#endif

#endif /* MDK_SHARED_UNIT */
#endif
