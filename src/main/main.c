/* Inferred path: main/main.c. */
#include "mdk.h"
#include "menu.h"
#include "mdkfile.h"
#include "mdkmem.h"
#include "player.h"
#include "3d_snd2.h"
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <float.h>
#include <math.h>
#include <time.h>
#include "mdkstate.h"
#include "archive.h"
#include "loading.h"
#include "window.h"

/* WinMain and init_window take the same four stack arguments. */
typedef char *LPSTR;

/* Keep the packed endlev declaration in sync with endlev.c. */
#include "traverse.h"
#pragma pack(1)
typedef struct endpolyrec {
    struct endpolyrec *next;
    Triangle *mytri;
    arena_struct *arena;
    float z;
} EndPolyRec;

typedef struct bsp_object {
    struct bsp_object *next;
    void (*func)(struct bsp_object *);
    float avgz;
    int flags;
} BspObject;

typedef struct endpoly {
    BspObject BspObj;
    struct endpoly *next;
    Triangle me;
    Point3D vertices[4];
    arena_struct *arena;
    int (*fn)(struct endpoly *);
    float angvel, vel[3];
    float *tumble;
} EndPoly;

typedef struct endlev {
    unsigned char *ReservedMem;
    EndPolyRec *FreePolyRec;
    EndPoly *FreePoly;
    EndPolyRec SortedPolyRecs;
    EndPoly EndPolys;
    int finished, ntri, maxendpolys, nFreePolys;
    Point3D cpos;
    float maxarea, maxmovedht, angvel_accel, z_accel;
    unsigned char startlut[768], lut[768];
    int fadetowhite;
} ENDLEV;
#pragma pack()
extern ENDLEV endlev;

extern int cheat_mask, code_pending, ignore_cpu, force_hel;

enum modetype {
    ModeOptions, ModeIntro, ModeFreefall, ModeTraversal, ModeSVGA,
    ModeStream, ModeStats, ModeLastSave, ModeFinish
};

enum submodetype {
    SubModeNone, SubModeLoad, SubModeSound, SubModeJoy, SubModeMouse,
    SubModeKey, SubModePerf, SubModeDisplay, SubModeSave, SubModeAbort,
    SubModeHelp, SubModeOptions, SubModeHMI, SubModeD3D = 14
};

/* StateStruct on PC has byte-sized modes. The last five members
 * extend the PS1 definition. */
#pragma pack(1)
typedef struct {
    int quit_game;
    enum modetype game_state;
    enum submodetype menu_mode;
    int help, level_index, alert_level;
    float town_ticks, town_duration, last_time_left;
    int timer_mode, enable_sound, camera_noroll, tri_is_floor, unknown_2e;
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
    int check_speed, unknown_b6, unknown_ba, initial_health, unknown_c2;
} StateStruct;
#pragma pack()
/* The mode bytes follow the first int of the packed state. */
#define state (*(StateStruct *)&quit_game)
#include "mouse.h"
#include "keys.h"
#include "joystick.h"
extern int sniper_mode, restore_frames;
extern void *saved_screen;
extern unsigned short fp_mode;
extern unsigned fp_control;

void nextDemo(void);
void pause_message_clear(void);
void pause_message(void);
void setup_stub(void);
void abortconfirm_init(void);
void frame_hook(void);
void save_progress(int);
void cycle_brightness(void);
void copy_saved_frame(void *);
void load_menu(void);
void optmenu_action(void);
void front_menu(void);
void optsave_action(void);
void abortconfirm_action(void);
void optsound_action(void);
void optdispl_action(void);
void optkey_action(void);
void joy_menu(void);
void optmouse_action(void);
void optperf_action(void);
void opthelp_action(void);
void d3d_menu(void);
void traversal_action(void);
int FALL3D_Action(void);
void FALL3D_Init(void);
void STREAM_init(void);
int STREAM_action(void);
void intro_frame(void);
int stats_action(void);
void finish_action(void);

/* UNRESOLVED: Direct x87 control-word accesses and menu dispatch differ. */
static void event_loop(void)
{
    char path[256];
    enum submodetype menu;

    /* Retail sets the x87 control word directly. */
    fp_control = _control87(0, 0);
    fp_mode = _PC_64 | _RC_CHOP;
    fp_control = (fp_control & ~(_MCW_PC | _MCW_RC)) | fp_mode;
    _control87(fp_control, _MCW_PC | _MCW_RC);
    fp_control |= _RC_CHOP;
    _control87(fp_control, _MCW_RC);
    state.interobject_polysort = 1;
    state.bsp_split_aliens = 1;
    state.quit_game = 0;
    do {
        pumpEvents();
        mouse_key_read();
        while (state.illegal_demo) {
            nextDemo();
            mouse_key_read();
        }
        state.blink_counter += g_timing.g_frame_ticks;
        state.frame_count++;
        if (game_paused) {
            if (state.pause_enabled &&
                (keys.pause_button || (keys.pause_key | keys.escape_key)) &&
                state.menu_mode != SubModePerf) {
                keys.escape_key = 0;
                game_paused = 0;
                pause_message_clear();
                SOUND_Resume();
            }
        } else if (state.pause_enabled && (keys.pause_button || keys.pause_key) &&
                   state.game_state && state.game_state != ModeFinish && !state.menu_mode) {
            game_paused = 1;
            SOUND_Pause();
        }
        if (state.game_state && state.pause_enabled && state.extra_codes && keys.debug_key1)
            setup_stub();
        if (game_paused) {
            pause_message();
            continue;
        }

        if ((keys.skip_key | live_joystick.buttons | mouse.mouse_dx | mouse.mouse_dy | mouse.rz) ||
            live_joystick.axis[0] || live_joystick.axis[1])
            state.idle_ticks = 0;
        else
            state.idle_ticks += g_timing.g_frame_ticks;

        if (keys.escape_key && !state.menu_mode && state.game_state != ModeStats && !state.intro_active)
            abortconfirm_init();
        if (state.cheat_mode && keys.f8)
            code_pending = !code_pending;
        frame_hook();
        if (!state.menu_mode && state.game_state) {
            if (keys.help_key)
                opthelp_init();
            else if (keys.save_key)
                save_progress(0);
            else if (keys.load_key)
                open_load();
            else if (keys.abort_key)
                abortconfirm_init();
            else if (keys.brightness_key) {
                cycle_brightness();
                if (state.game_state == ModeTraversal && sniper_mode && restore_frames > 1)
                    copy_saved_frame(saved_screen);
            } else if (keys.options_key)
                optmenu_init();
        }

        menu = state.menu_mode;
        if (menu) {
            switch (menu) {
            case SubModeLoad: load_menu(); SOUND_Process(NULL); break;
            case SubModeOptions: optmenu_action(); SOUND_Process(NULL); break;
            case SubModeSave: optsave_action(); SOUND_Process(NULL); break;
            case SubModeAbort: abortconfirm_action(); SOUND_Process(NULL); break;
            case SubModeSound: optsound_action(); SOUND_Process(NULL); break;
            case SubModeJoy: joy_menu(); SOUND_Process(NULL); break;
            case SubModeMouse: optmouse_action(); SOUND_Process(NULL); break;
            case SubModeKey: optkey_action(); SOUND_Process(NULL); break;
            case SubModePerf: optperf_action(); SOUND_Process(NULL); break;
            case SubModeDisplay: optdispl_action(); SOUND_Process(NULL); break;
            case SubModeHelp: opthelp_action(); SOUND_Process(NULL); break;
            case SubModeD3D: d3d_menu(); break;
            }
        } else if (state.game_state == ModeFreefall) {
            if (FALL3D_Action()) {
                FALL3D_UnInit();
                if (player.health > 0) {
                    state.town_ticks = state.town_duration = state.last_time_left = 1000.0f;
                    traversal_init(0);
                } else
                    options_init(1);
            }
        } else if (state.game_state == ModeTraversal) {
            if (!endlev.finished)
                traversal_action();
            else {
                endlev.finished = 0;
                traversal_finit();
                state.town_ticks = state.town_duration = state.last_time_left = 1000.0f;
                STREAM_init();
            }
        } else if (state.game_state == ModeStats) {
            if (stats_action()) {
                clearVideo();
                stats_finit();
                resetPalette();
                state.town_ticks = state.town_duration = state.last_time_left = 1000.0f;
                MDK_SetupLevel(state.level_index);
                if (state.level_index < 5)
                    FALL3D_Init();
                else
                    traversal_init(0);
            }
        } else if (state.game_state == ModeFinish)
            finish_action();
        else if (state.game_state == ModeStream) {
            if (STREAM_action()) {
                clearVideo();
                STREAM_finit();
                if (player.health > 0) {
                    if (state.level_index < 4)
                        stats_init(0);
                    else {
                        state.level_index = 5;
                        save_progress(1);
                        state.game_state = ModeLastSave;
                    }
                } else
                    options_init(1);
            }
        } else if (state.game_state == ModeLastSave) {
            clearVideo();
            resetPalette();
            MDK_SetupLevel(state.level_index);
            traversal_init(0);
            clearVideo();
        } else if (state.game_state == ModeIntro)
            intro_frame();
        else
            front_menu();
    } while (!state.quit_game);

    SavePath("LASTGAME", path);
    strcat(path, ".SAV");
    remove(path);
}

static void init_palette(void)
{
    byte *pal = (byte *)gf_text_find("SYS_PAL");
    pal[0] = pal[1] = pal[2] = 0;
    memcpy(menu_palette, pal, 64 * 3);
    resetPalette();
}

/* Compare only the encoded prefix. Some options take a trailing value. */
static int match_option(char *option, char *key)
{
    char encoded[32];
    int length = strlen(option);
    int n = strlen(key);
    if (length < n)
        return 0;
    password_shift(n, option, encoded);
    return match_name(encoded, key, n);
}

static void parse_option(char *option)
{
    char *p;
    if (*option++ != '-')
        return;
    if (!_stricmp(option, "HEL")) {
        force_hel = 1;
        debug_error("Forcing HEL usage");
    } else if (match_option(option, "301apzpwh"))
        ignore_cpu = 1;
    else if (strmatchul(option, "mapok"))
        state.lock_controls = !state.lock_controls;
    else if (match_option(option, "gaxmlxg"))
        state.enable_sound = 0;
    else if (match_option(option, "ztqpxf"))
        state.timer_mode = 0;
    else if (match_option(option, "cimahbzlefov")) {
        p = option + strlen("cimahbzlefov");
        while (*p) {
            if (toupper(*p) == 'V')
                state.view_codes = 1;
            else if (toupper(*p) == 'M')
                state.detail_codes = 1;
            else if (toupper(*p) == 'D') {
                state.cheat_mode = 1;
                cheat_mask = -1;
            } else if (toupper(*p) == 'T')
                state.level_select = 1;
            else if (toupper(*p) == 'G')
                state.pickup_codes = 1;
            else if (toupper(*p) == 'L')
                state.extra_codes = 1;
            p++;
        }
    } else if (match_option(option, "uouxtmuxr"))
        state.effects_detail = 0;
    else if (match_option(option, "beatbpov"))
        state.effects_detail = 1;
    else if (match_option(option, "mg"))
        state.check_disc = 1;
    else if (match_option(option, "whmtbnprdh"))
        state.check_disc = 0;
    else if (match_option(option, "msjokpfbvwr"))
        state.autorecord = 1;
    else if (match_option(option, "jrxj"))
        state.language = toupper(option[strlen("jrxj")]);
    else if (match_option(option, "sopyjkoha"))
        state.travname = "TRAVSMAL";
    else if (match_option(option, "uoy"))
        state.debug_enabled = 1;
    else if (match_option(option, "dop"))
        memblock.memsizek = atoi(option + strlen("dop"));
    else if (match_option(option, "ufk189"))
        state.cpu_type = 4;
}

/* UNRESOLVED: The inner loop chooses CL instead of BH for the next byte. */
static void parse_command_line(char *cmd)
{
    char ch;
    char *end;

    for (;;) {
        while (isspace(*cmd))
            cmd++;
        ch = *cmd;
        if (!ch)
            break;
        end = cmd;
        while (*end && !isspace(*end))
            end++;
        ch = *end;
        *end = 0;
        parse_option(cmd);
        *end = ch;
        cmd = end;
    }
}

extern int hardware_missing;

void MemInit(int);
void MemTerm(void);
unsigned processor_type(void);
void clear_error_log(void);
void read_config(void);
void MemBlockInit(void);
void memblock_finit(void);
byte *memblock_game(int size);
void SOUND_Init(int do_enable);
void SOUND_UnInit(void);
void input_init(void);
void gfx_init(void);
void gfx_finit(void);
void COL_Init(void);
void free_colour_tree(void);
void options_init_fx(void);
void load_archive(void);
void timer_init(void);
void timer_start(void);
void gf_font_init(void);
void ReadNPickups(void);
void report_error(char *);
void report_debug_errors(void);
void ClearScratch(void);
int check_cd(void);

/* UNRESOLVED: Oracle patch at 00402945 replaces the check_cd call (Q1). */
int WINAPI WinMain(HINSTANCE instance, HINSTANCE previous, LPSTR command, int show)
{
    char path[100];
    FILE *file;

    MemInit(-1);
    memset(&state, 0, sizeof(state));
    memset(&keys, 0, sizeof(keys));
    memset(&mouse, 0, sizeof(mouse));
    memset(&live_joystick, 0, sizeof(live_joystick));
    memset(&loading, 0, sizeof(loading));
    memset(&memblock, 0, sizeof(memblock));

    state.timer_mode = 1;
    state.enable_sound = 1;
    state.initial_health = 100;
    state.cpu_type = processor_type();
    cheat_mask = 0;
    clear_error_log();
    state.effects_detail = 1;
    state.check_disc = 1;
    state.no_die = 0;
    state.suppress_abort = 0;
    state.pause_enabled = 1;
    state.menu_mode = SubModeNone;
    memblock.memsizek = 10230;
    state.language = 0;
    state.travname = "TRAVERSE";
    if (getenv("mdk_nodie"))
        state.no_die = 1;
    if (getenv("mdk_development"))
        state.debug_enabled = 1;
    if (getenv("mdk_language"))
        state.language = *getenv("mdk_language");

    parse_command_line(command);
    if ((state.cpu_type & 255) <= 4 && (state.cpu_type & 255) && !ignore_cpu)
        state.check_speed = 1;

    if (!init_window(instance, previous, command, show))
        return 1;
    init_direct_input(instance, game_window);
    read_config();
    MemBlockInit();
    if (!state.language)
        read_bin_file_hd_mem("MISC\\MDKFONT.FTI", &gameInitialized, (Allocate)memblock_game);
    else {
        sprintf(path, "MISC\\FONT%c.FTI", state.language);
        read_bin_file_hd_mem(path, &gameInitialized, (Allocate)memblock_game);
    }
    state.sound_only = 0;
    SOUND_Init(state.enable_sound);
    input_init();
    gfx_init();
    COL_Init();
    init_palette();
    srand(time(NULL));
    options_init_fx();
    load_archive();
    timer_init();
    gf_font_init();

    if (state.check_disc && !check_cd())
        goto done;
    if (!state.debug_enabled) {
        file = mdk_fopen_cd("MISC\\FONTG.FTI", "rb");
        if (file)
            fclose(file);
        if (file) {
            report_error(gf_text_find("BADEXE"));
            goto done;
        }
    }
    if (hardware_missing)
        report_error("No hardware acceleration found");
    else {
        options_init(1);
        ReadNPickups();
        event_loop();
    }

done:
    timer_start();
    free_colour_tree();
    gfx_finit();
    SOUND_UnInit();
    close_keys();
    if (state.game_state == ModeIntro) intro_finit();
    if (state.game_state == ModeFreefall) FALL3D_UnInit();
    if (state.game_state == ModeStream) STREAM_finit();
    if (state.game_state == ModeStats) stats_finit();
    if (state.game_state == ModeTraversal) traversal_finit();
    memblock_finit();
    if (state.debug_enabled)
        MemTerm();
    shutdown_direct_input();
    close_window();
    report_debug_errors();
    ClearScratch();
    return 0;
}

void QuitGame(int status)
{
    gfx_finit();
    SOUND_UnInit();
    close_keys();
    close_window();
    report_debug_errors();
    ClearScratch();
    exit(status);
}

int matherr(struct _exception *ex)
{
    char msg[100];
    if (!state.cheat_mode)
        return 1;
    sprintf(msg, "matherr: %d %s(%g,%g)->%g", ex->type, ex->name,
            ex->arg1, ex->arg2, ex->retval);
    debug_error(msg);
    return 1;
}

int rndint(int limit)
{
    return (rand() * limit) >> 15;
}
