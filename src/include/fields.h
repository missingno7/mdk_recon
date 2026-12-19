#ifndef MDK_FIELDS_H
#define MDK_FIELDS_H

/* PC symbols for fields addressed separately by some translation units. */
struct arena_struct;
struct alien_data;
struct ssam;

/* camera */
extern float zoom;
extern int scale_clip_width;
extern int scale_clip_height;

/* damp_loc */
extern float damp_vpn;
extern struct arena_struct *damp_arena;
extern int damp_enemies;
extern int enable_control;
extern int damp_firing;
extern int damp_jumping;
extern int damp_snipergo;
extern struct arena_struct *damp_arenashow;
extern int damp_arenashowon;
extern int damp_anim;
extern float damp_sshakex;
extern float damp_sshakey;
extern int view_active;
extern int exit_alarm_ticks;
extern struct arena_struct *g_current_arena;
extern int previous_anim;
extern int damp_mat_loading;
extern int corridor_loading;
extern float movement_or_cursor;
extern unsigned long damp_varflags;
extern int level_over;
extern int last_white_flash;
extern int last_red_flash;
extern int ledge_state;
extern int g_arena_palette_count;
extern float invulnerable_time;
extern int teethInFlight;
extern struct alien_data *damp_controlalien;
extern int draw_flags;
extern int damp_fadedout;
extern int fire_ticks;
extern int on_target_ticks;
extern int rounds_fired;
extern int headshots;
extern float scope_scale_x;
extern float scope_scale_y;
extern int cutscene;
extern float health_bar_seconds;
extern struct alien_data *health_bar_object;
extern float teleport_angle;

/* config */
extern int skill;
extern int brightness;
extern int forcepcorrect;

/* GAME_STATE */
extern signed char game_state;
extern signed char menu_mode;
extern int level_index;
extern float town_ticks;
extern float town_duration;
extern float last_time_left;
extern int timer_mode;
extern int camera_noroll;
extern int tri_is_floor;
extern int scope_view;
extern int illegal_demo;
extern int drawscreen;
extern int frame_count;
extern int cheat_mode;
extern int double_buffered;
extern int effects_detail;
extern unsigned blink_counter;
extern int hotkeys_enabled;
extern char *travname;
extern int debug_enabled;
extern int sky_mode;
extern int stereo_enabled;
extern int stereo;

/* player */
extern int super_chain_ticks;
extern int town_flags;

/* arena_list */
extern unsigned char *scope_main;
extern unsigned char *g_base_palette;
extern int *g_dti;
extern int command_size;

/* g_timing */
extern int g_frame_ticks;
extern float g_frame_dt_ticks;
extern float g_frame_dt;

/* palette_effect */
extern unsigned char palette_changed;

/* loading */
extern char *loading_label;
extern int loading_extra;

/* traverse_sounds */
extern struct ssam *nukeBlast;

/* live_joystick */
extern int input_active;

/* keys */
extern int left_key;
extern int right_key;
extern int up_key;
extern int down_key;
extern int escape_key;
extern int accept_key;
extern int skip_key;
extern int key_tab;
extern int script_trigger;

/* mouse */
extern int pointer_y;

/* keyinput */
extern int function_keys[];

#endif
