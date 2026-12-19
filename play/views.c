/* Experimental playbuild overlay, outside the ledger. Some readers need the
 * field's own extern name to retain their code generation. Watcom supplies
 * the base and addend for each address below. The last column is the byte
 * offset from the cited readers (research/image3/inventory.csv). playbuild
 * checks the two and exports the names on the owners. This table never links.
 */
#include "world.h"
#include "player.h"
#include "tr_sounds.h"
#include "loading.h"
#include "glass.h"
#include "control_data.h"
#include "joystick.h"
#include "keys.h"
#include "mouse.h"

extern RGBQUAD palette_effect;

struct FieldView {
    void *address;
    unsigned offset;
};
#define VIEW(name, field, delta) struct FieldView view_##name = { &(field), delta }

/* st1.c, camera at 5738ec. muse5.c and blit_scale.c read CameraView. */
VIEW(zoom,              camera.state.width,   0x30);
VIEW(scale_clip_width,  camera.state.size[0], 0x40);
VIEW(scale_clip_height, camera.state.size[1], 0x44);

/* st1.c, damp_loc at 5739c0. traverse.c clears the whole DAMP packet.
 * tr_damp.c, tr_alien.c, endlev.c, control.c and traverse.c use these
 * movement, animation, arena and loading fields. */
VIEW(damp_vpn,          damp_loc.vpn,               0x030);
VIEW(damp_arena,        damp_loc.arena,      0x04c);
VIEW(damp_enemies,      damp_loc.enemies,           0x06c);
VIEW(enable_control,    damp_loc.enable_control,    0x074);
VIEW(damp_firing,       damp_loc.firing,            0x078);
VIEW(damp_jumping,      damp_loc.chuting,           0x084);
VIEW(damp_snipergo,     damp_loc.snipergo,          0x0a4);
VIEW(damp_arenashow,    damp_loc.arenashow,         0x0a8);
VIEW(damp_arenashowon,  damp_loc.arenashowon,       0x0ac);
VIEW(damp_anim,         damp_loc.anim,              0x0b0);
VIEW(damp_sshakex,      damp_loc.sshakex,           0x0fc);
VIEW(damp_sshakey,      damp_loc.sshakey,           0x100);
VIEW(view_active,       damp_loc.view_active,       0x10c);
VIEW(exit_alarm_ticks,  damp_loc.exit_alarm_ticks,  0x130);
VIEW(g_current_arena,   damp_loc.current_arena,   0x134);
VIEW(previous_anim,     damp_loc.active,            0x138);
VIEW(damp_mat_loading,  damp_loc.mat_loading,       0x140);
VIEW(corridor_loading,  damp_loc.corr_loading,      0x144);
VIEW(movement_or_cursor, damp_loc.forward,          0x14c);
VIEW(damp_varflags,     damp_loc.varflags,          0x19c);
VIEW(level_over,        damp_loc.level_ending,      0x1a0);

/* Same DAMP packet. Flash and HUD in traverse.c and muse5.c, ledge in
 * password.c, immunity in fall_3d.c and scoring in options.c. */
VIEW(last_white_flash,      damp_loc.flashlutlast,   0x1ac);
VIEW(last_red_flash,        damp_loc.hurtlutlast,     0x1b4);
VIEW(ledge_state,           damp_loc.platlocked,        0x1cc);
VIEW(g_arena_palette_count, damp_loc.palette_count,      0x1d0);
VIEW(invulnerable_time,     damp_loc.indestructible,           0x214);
VIEW(teethInFlight,         damp_loc.teeth_in_flight,    0x25c);
VIEW(damp_controlalien,     damp_loc.controlalien,              0x270);
VIEW(draw_flags,            damp_loc.draw_flags,         0x274);
VIEW(damp_fadedout,         damp_loc.fadedout,           0x278);
VIEW(fire_ticks,            damp_loc.stats.num_cg_shots,         0x27c);
VIEW(on_target_ticks,       damp_loc.stats.num_cg_hits,    0x280);
VIEW(rounds_fired,          damp_loc.stats.num_sg_shots,       0x284);
VIEW(headshots,             damp_loc.stats.numheadkills,          0x28c);
VIEW(scope_scale_x,         damp_loc.scope_scale_x,      0x298);
VIEW(scope_scale_y,         damp_loc.scope_scale_y,      0x29c);
VIEW(cutscene,              damp_loc.muse_action,           0x2a0);
VIEW(health_bar_seconds,    damp_loc.alienhealth_timer, 0x2b4);
VIEW(health_bar_object,     damp_loc.alienhealth,  0x2b8);
VIEW(teleport_angle,        damp_loc.teleport.vpn,     0x2d0);

/* st2.c, cddata at 573fb4. tr_pick.c, palette.c and tr_damp.c. */
VIEW(skill,         config.skill,         650);
VIEW(brightness,    config.brightness,    654);
VIEW(forcepcorrect, config.forcepcorrect, 658);

/* st2.c, quit_game at 57425e. main.c clears StateStruct. optperf.c
 * uses the two mode bytes. savegame.c, traverse.c, drawbsp.c, ddraw.c,
 * tr_alcmd.c and tr_damp.c access the packed words that follow. */
VIEW(game_state,      GAME_STATE.game_state,       4);
VIEW(menu_mode,       GAME_STATE.menu_mode,        5);
VIEW(level_index,     GAME_STATE.level_index,     10);
VIEW(town_ticks,      GAME_STATE.town_ticks,      18);
VIEW(town_duration,   GAME_STATE.town_duration,   22);
VIEW(last_time_left,  GAME_STATE.last_time_left,  26);
VIEW(timer_mode,      GAME_STATE.timer_mode,      30);
VIEW(camera_noroll,   GAME_STATE.camera_noroll,   38);
VIEW(tri_is_floor,    GAME_STATE.tri_is_floor,    42);
VIEW(scope_view,      GAME_STATE.scope_view,      46);
VIEW(illegal_demo,    GAME_STATE.illegal_demo,    66);
VIEW(drawscreen,      GAME_STATE.drawscreen,      70);
VIEW(frame_count,     GAME_STATE.frame_count,     74);
VIEW(cheat_mode,      GAME_STATE.cheat_mode,      90);
VIEW(double_buffered, GAME_STATE.double_buffer,  122);
VIEW(effects_detail,  GAME_STATE.effects_detail, 126);
VIEW(blink_counter,   GAME_STATE.blink_counter,  138);
VIEW(hotkeys_enabled, GAME_STATE.pause_enabled,  142);
VIEW(travname,        GAME_STATE.travname,       150);
VIEW(debug_enabled,   GAME_STATE.debug_enabled,  154);
VIEW(sky_mode,        GAME_STATE.backdraw,       166);
VIEW(stereo_enabled,  GAME_STATE.stereo_enabled, 182);
VIEW(stereo,          GAME_STATE.stereo,         186);

/* st2.c, player at 574324. traverse.c consumes tr_pick.c's chaingun
 * ammo. endlev.c writes the saved flags read by stats.c. */
VIEW(super_chain_ticks, player.bullets[0], 203);
VIEW(town_flags,        player.savedflags, 235);

extern byte *scope_main_bitmap, *map_palette, *level_dti;
/* traverse.c defines the level tables under the names their storage order requires (research/bind1);
 * the readers in main.c, strikean.c and password.c still use the catalog names. Delta 0: two names, one object. */
VIEW(scope_main,     scope_main_bitmap, 0);
VIEW(g_base_palette, map_palette,       0);
VIEW(g_dti,          level_dti,         0);

/* timer.c at 491e14. tr_bull.c, tr_alien.c and fan.c read the Timing
 * prefix of the initialized FrameTimer, before its remainder. */
VIEW(g_frame_ticks,    g_timing.ticks,             4);
VIEW(g_frame_dt_ticks, g_timing.dt_ticks,          12);
VIEW(g_frame_dt,       g_timing.g_frame_dt,       16);

/* palette.c at 4922c4. muse5.c and traverse.c clear the intensity. */
VIEW(palette_changed, palette_effect.rgbReserved, 3);

/* loading.c at 573f90. MDK_SetupLevel in mdkinit.c sets the text and
 * clears the picture pointer used by loading_draw. */
VIEW(loading_label, loading.text, 20);
VIEW(loading_extra, loading.pict, 32);

/* traverse.c at 574440. tr_alien.c uses trav_init_sounds' EXPLODE. */
VIEW(nukeBlast, traverse_sounds.explosion_sound, 76);

/* input.c, live_joystick at 57ea10 and keys at 57ea30. traverse.c
 * resets the buttons. optutil.c, options.c, control.c and tr_alcmd.c
 * read slots written by update_keys in keys.c. */
VIEW(input_active,   live_joystick.buttons,   4);
VIEW(left_key,       keys.left,              16);
VIEW(right_key,      keys.right,             20);
VIEW(up_key,         keys.up,                24);
VIEW(down_key,       keys.down,              28);
VIEW(escape_key,     keys.escape_key,        32);
VIEW(accept_key,     keys.enter1,            36);
VIEW(skip_key,       keys.skip_key,          44);
VIEW(key_tab,        keys.tab,              124);
VIEW(script_trigger, keys.f4,               144);

/* input.c, pointer_x at 57eb14 and keyinput at 57eb30. optperf.c draws
 * the mouse. options.c indexes six item keys starting at item3. */
VIEW(pointer_y,     mouse.pointer_y, 4);
VIEW(function_keys, keyinput.item3, 72);
