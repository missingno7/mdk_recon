#ifndef MDK_STATE_H
#define MDK_STATE_H

#include <stdio.h>

enum modetype {
    ModeOptions, ModeIntro, ModeFreefall, ModeTraversal, ModeSVGA,
    ModeStream, ModeStats, ModeLastSave, ModeFinish
};

enum submodetype {
    SubModeNone, SubModeLoad, SubModeSound, SubModeJoy, SubModeMouse,
    SubModeKey, SubModePerf, SubModeDisplay, SubModeSave, SubModeAbort,
    SubModeHelp, SubModeOptions, SubModeHMI, SubModeD3D = 14
};

/* The game state. The PS1 symbols give the global (state), the type and the field order. On PC the modes are bytes and the last
 * members extend the PS1 definition. WinMain clears all 198 bytes. */
#pragma pack(1)
typedef struct {
    int quit_game;
    unsigned char game_state;  /* enum modetype in the one-byte PC slot. */
    signed char menu_mode;  /* opthelp_init sign-extends the saved submode. */
    int help, level_index, alert_level;
    float town_ticks, town_duration, last_time_left;
    int timer_mode, enable_sound, camera_noroll, tri_is_floor, scope_view;
    int demo_mode_on;
    FILE *demo_list_fp;
    int joystick, test_toggle, illegal_demo, drawscreen, frame_count;
    int pickup_codes, view_codes, detail_codes, cheat_mode, level_select, extra_codes;
    int lock_controls, autorecord, idle_ticks;
    int interobject_polysort, bsp_split_aliens, double_buffer, effects_detail;
    int no_die, suppress_abort;
    unsigned long blink_counter;
    int pause_enabled, cpu_type;
    char *travname;
    int debug_enabled, intro_active, language, backdraw, sound_only, check_disc;
    int check_speed, stereo_enabled, stereo, initial_health, unknown_c2; /* Cleared with the record. No individual reader found. */
} StateStruct;
#pragma pack()
/* Keep the PC linkage name for the base of the state. */
extern StateStruct quit_game;
#define GAME_STATE quit_game

#endif
