#ifndef MDK_MENU_H
#define MDK_MENU_H

#include "mdk.h"
#include "control.h"

/* First row drawn by the intro fire effect. */
#define FIRE_TOP_ROW 300

/* Display menu rows and palette ramps. */
#define DISPLAY_BRIGHTNESS 0
#define DISPLAY_DETAIL 1
#define DISPLAY_DONE 2
#define DISPLAY_ROWS 3
#define BRIGHTNESS_LEVELS 8
#define RAMP_FIRST 64
#define RAMP_STEPS 48

/* Front menu rows and text positions. */
#define FRONT_RESUME 0
#define FRONT_START 1
#define FRONT_LOAD 2
#define FRONT_OPTIONS 3
#define FRONT_QUIT 4
#define FRONT_ROWS 5
#define FRONT_HIT_TOP 5
#define FRONT_ROW_HEIGHT 36
#define FRONT_TEXT_TOP 31

/* Front menu picture format, slide timing and minimum CPU rating. */
#define PICTURE_PIXEL_OFFSET 772
#define MENU_STILL_SECONDS 5.0
#define FIRST_SLIDE_SECONDS 4.0
#define LATER_SLIDE_SECONDS 2.0
#define MIN_486_SPEED 30.0

/* Intro data offsets, FLIC transfer size and fade timing. */
#define INTRO_PALETTE_B 768
#define INTRO_RLE_OFFSET 1536
#define FLIC_READ_BYTES 0x40000
#define INTRO_FADE_SECONDS 1.0
#define INTRO_HOLD_SECONDS 3.0
#define INTRO_CROSSFADE_RATE 0.5

/* Intro states for the one-picture version. */
#define INTRO_STILL_BLACK 1
#define INTRO_STILL_FADE_IN 2
#define INTRO_STILL_HOLD_A 3
#define INTRO_STILL_CROSSFADE 4
#define INTRO_STILL_HOLD_B 5
#define INTRO_STILL_FADE_OUT 6

/* Intro states for the two-picture version. */
#define INTRO_TWO_BLACK 1
#define INTRO_TWO_FADE_IN 2
#define INTRO_TWO_HOLD_A 3
#define INTRO_TWO_CROSSFADE 4
#define INTRO_TWO_SWAP_IMAGE 5
#define INTRO_TWO_HOLD_B 6
#define INTRO_TWO_CROSSFADE_B 7
#define INTRO_TWO_HOLD_C 8
#define INTRO_TWO_FADE_OUT 9

/* Intro states for the Playmate version. */
#define INTRO_MOVIE_OPEN_SHINY 1
#define INTRO_MOVIE_PLAY_SHINY 2
#define INTRO_MOVIE_OPEN_PIE 3
#define INTRO_MOVIE_PLAY_PIE 4

/* Save list layout and key repeat. */
#define SAVE_LIST_ROWS 13
#define SAVE_LIST_TOP 103
#define SAVE_LIST_ROW_HEIGHT 16
#define PAGE_UP_REPEAT 1
#define PAGE_DOWN_REPEAT 2
#define PAGE_REPEAT_TICKS 7
#define PAGE_REPEAT_GUARD 100

/* Saved-game preview resources. */
#define SAVE_PREVIEW_LEVELS 6
#define SAVE_PALETTE_BYTES 768

/* Options menu rows, in display order. */
#define OPTIONS_ROW_HELP 0
#define OPTIONS_ROW_SOUND 1
#define OPTIONS_ROW_JOYSTICK 2
#define OPTIONS_ROW_MOUSE 3
#define OPTIONS_ROW_KEYBOARD 4
#define OPTIONS_ROW_PERF 5
#define OPTIONS_ROW_SKILL 6
#define OPTIONS_ROW_DISPLAY 7
#define OPTIONS_ROW_D3D 8
#define OPTIONS_ROW_RETURN 9
#define OPTIONS_ROW_COUNT 10
#define SKILL_LEVELS 3

/* Performance test grid and reference ratings. */
#define PERF_GRID_COLUMNS 12
#define PERF_GRID_ROWS 8
#define PERF_GRID_WIDTH 580.0f
#define PERF_GRID_HEIGHT 146.0f
#define PERF_RATING_SCALE 125.0
#define PERF_REFERENCE_P90 2.83f
#define PERF_REFERENCE_P166 1.93f
#define PERF_REFERENCE_P200 1.25f

/* Performance test timing and diagnostics. */
#define PERF_MIN_AVERAGE 0.1
#define PERF_AVERAGE_WINDOW 3600
#define SECONDS_PER_MINUTE 60
#define PERF_DIAGNOSTICS_PAGE 1

/* Startup speed rating. */
#define SPEED_INDEX_SCALE 125.0
#define SPEED_MIN_AVERAGE 0.1

extern byte menu_palette[];
void start_frame(void);
void end_frame(void);
void finish_frame(void);
void draw_pointer(int, int);
void options_text_bigcen(int active, int y, char *text);
void options_text_bigleft(int active, int x, int y, char *text);
void gf_text_smallleft(int highlight, int left, int y, char *s);
void gf_text_smallcen(int highlight, int y, char *text);
void gf_text_bigcen(int highlight, int y, char *text);
int gf_text_smallwidth(char *s);
void gf_rect(int color, int left, int top, int right, int bottom);
void gf_fillrect(int color, int left, int top, int right, int bottom);
void timer_frame(void);
void setPalette(byte *);
void resetPalette(void);
void showMessage(const char *);

void options_start_sound(void);
void options_stop_sound(void);
void options_init(int intro);
void options_finit(void);
void traversal_resume(void);
void abortconfirm_init(void);
void optsound_init(void);
void optdispl_init(void);
void opthelp_init(void);
void optsave_init(int simple);
void open_d3d(void);
void open_joystick(void);
void open_keyboard(void);
void open_load(void);
void open_mouse(void);
void optmenu_init(void);
void optperf_init(void);

#endif
