#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include "menu.h"
#include "video.h"
#include "mdkmem.h"
int front_row = 0, playing_intro = 0, archive_open = 0;
#include "game.h"
static float intro_time;
#include "mdkfile.h"
#include "savegame.h"
#include "player.h"
#include "world.h"
unsigned char *first_intro = NULL, *second_intro = NULL, *movie_buffer = NULL;
unsigned char *option_image = NULL, *option_pixels = NULL;
#include "flic.h"
#include "archive.h"
/* Include boundaries fix the data order. */


static struct Movie movie;
static int can_skip, resume_available;
#include "3d_snd2.h"
#include "keys.h"
#include "mouse.h"
#include "state.h"
ssam *song = NULL;
int slide_index = 0;
unsigned char *slide_palette = NULL, *slide_image = NULL;
float slide_time = 0;
#include "fields.h"




void options_openflic(char *path);











void free_gif_pict(void);
void intro_playmate(void);
void options_runintro2(void);
void options_runintro1(void);



/* 00426050 */
void options_start_sound(void)
{
    unsigned char *data;
    if (!song) {
        binfile_get_raw("MAINSONG", &data);
        song = SOUND_Load("MAINSONG", (Wave *)data, 32767, 3); /* Full volume and retail playback flags. */
        SOUND_SpotEffectOne(song, 0);
    }
}

/* 004260a4 */
void options_stop_sound(void)
{
    if (song) {
        SOUND_StopOne(song);
        SOUND_Process(0);
        SOUND_UnLoad(song);
        song = NULL;
    }
}

/* 004260e4 */
void options_setup_display(void)
{
    options_openflic("MISC\\FLIC\\MDK12.FLC");
    if (!movie_buffer && !option_image) {
        binfile_get_raw("MDKOPT", &option_image);
        option_pixels = option_image + PICTURE_PIXEL_OFFSET;
    }
    if (!movie_buffer && option_image)
        setPalette(option_image);
}

/* 0042614c */
void options_init_binfile(void)
{
    if (!archive_open) {
        archive_open = 1;
        open_archive("MISC\\OPTIONS.BNI");
        binfile_get_raw("INTRO1A", &first_intro); /* Intro startup repeats this archive lookup. */
    }
}

static int requested_level;

/* 0042618c */
void options_init(int intro)
{
    char path[256];
    GAME_STATE.game_state = ModeOptions;
    requested_level = 0;
    can_skip = 0;
    resume_available = 0;
    SavePath("LASTGAME", path); /* The same LASTGAME path is used by the resume checks and loader. */
    strcat(path, ".SAV");
    if (probeSave(path)) {
        front_row = FRONT_RESUME;
        resume_available = 1;
    } else {
        front_row = FRONT_START;
    }
    if (slide_index > 0) slide_index = 0; /* A missing slide leaves -1 for the session. */
    options_init_binfile();
    options_start_sound();
    if (intro) {
        playing_intro = 1;
        binfile_get_raw("INTRO1A", &first_intro);
        if (binfile_check("INTRO2"))
            binfile_get_raw("INTRO2", &second_intro);
        else
            second_intro = NULL;
        GAME_STATE.intro_active = 1;
    } else {
        options_setup_display();
    }
}

/* 004262a8 */
void options_openflic(char *path)
{
    if (FLIC_Open(path, &movie, 0, 2) >= 0) {
        binfile_get_raw("MDKOPT", &movie_buffer);
        memset(movie_buffer, 0, VIEW_WIDTH_PIXELS*VIEW_HEIGHT_PIXELS); /* Also clears the archive header. */
        movie.pixels = movie_buffer;
        movie.pitch = VIEW_WIDTH_PIXELS;
    } else {
        movie_buffer = NULL;
    }
}

/* 00426310. Preload the FLIC in the overlay and draw progress while reading it. */
void options_openflic_nodisplay(char *path)
{
    FILE *f;
    unsigned char *data, *p;
    int remaining, n, progress;
    movie_buffer = NULL;
    f = mdk_fopen_cd(path, "rb");
    if (!f) return;
    memset(&movie, 0, sizeof movie);
    fseek(f, 0, SEEK_END);
    movie.length = ftell(f);
    fseek(f, 0, SEEK_SET);
    data = memblock_overlay(movie.length);
    p = data;
    remaining = movie.length;
    while (remaining > 0) {
        n = remaining;
        if (n > FLIC_READ_BYTES) n = FLIC_READ_BYTES;
        fread(p, n, 1, f); /* The PC proceeds after a short read and trusts the full buffer. */
        p += n;
        remaining -= n;
        progress = (movie.length-remaining)*400.0f/movie.length + 100;
        gf_fillrect(3, 100, 340, progress, 350);
        gf_rect(4, 100, 340, 500, 350);
        end_frame();
        pumpEvents();
        mouse_key_read();
        GAME_STATE.blink_counter += g_timing.ticks; /* Each chunk adds the last timed frame's ticks. */
        ++GAME_STATE.frame_count;
        if (keys.skip_key && can_skip) { /* Level reset reclaims the overlay after a skip. */
            fclose(f);
            return;
        }
        if (!keys.skip_key) can_skip = 1;
    }
    fclose(f);
    clearVideo();
    if (FLIC_OpenMem(data, &movie, 0) >= 0) {
        binfile_get_raw("MDKOPT", &movie_buffer);
        memset(movie_buffer, 0, VIEW_WIDTH_PIXELS*VIEW_HEIGHT_PIXELS);
        movie.pixels = movie_buffer;
        movie.pitch = VIEW_WIDTH_PIXELS;
    } else {
        movie_buffer = NULL;
    }
}


void options_finit(void)
{
    options_stop_sound();
    if (archive_open) {
        binfile_finit();
        option_image = NULL;
        first_intro = NULL;
        second_intro = NULL;
        archive_open = 0;
    }
    free_gif_pict();
    if (movie_buffer) {
        FLIC_Close(&movie);
        FLIC_FreeTempMemory();
        movie_buffer = NULL;
    }
    memblock_reset_level();
}


void start_level(int level)
{
    int i;
    for (i = 0; i < 8; ++i) /* The original scans up to eight slots in a six-entry order table. */
        if (level_order[i] == level) break;
    MDK_SetupGame();
    resetPalette();
    MDK_SetupLevel(i);
    options_finit();
    traversal_init(0);
}

/* Scalar views of KeyInfo.right1, debug_key1, skey1 and dkey1. */
extern int check_speed, right_pressed_once;
extern int debug_f_pressed, debug_s_pressed, debug_d_pressed, level_select;




float measure_speed(void);


void options_runintro(void);
void next_slide(void);
void options_setquickkey(void);











void FALL3D_Init(void);
void STREAM_init(void);
void report_error(char *);
int SAVE_LoadSavedGame(char *name);

void gfx_fadeout(int steps);
int gf_text_bigwidth(char *s);
void options_text_bigcenx(int active, int x, int y, char *text);

#define RESET_SLIDE() do { slide_time = 0; if (slide_index == 1) slide_time = 999; } while (0)

/* 004265c0 */
void options_action(void)
{
    char path[256];
    int resume_width, start_width;
    char *load;
    char *resume, *options, *quit, *start;
    int load_width, options_width, quit_width, width, row, change;
    unsigned char *palette;
    if (GAME_STATE.check_speed) {
        options_stop_sound();
        if (measure_speed() < MIN_486_SPEED) {
            report_error(gf_text_find("FAIL486"));
            GAME_STATE.quit_game = 1;
            return;
        }
        GAME_STATE.check_speed = 0;
        options_start_sound();
    }
    SOUND_Process(0);
    if (playing_intro) {
        options_runintro();
        return;
    }
    if (GAME_STATE.sound_only) { /* This retail path has no setter in this build. */
        clearVideo();
        optmenu_init();
        write_palette(0, 256, menu_palette);
        if (option_image) setPalette(option_image);
        return;
    }
    if (options_up()) {
        RESET_SLIDE();
        if (--front_row < 0 || (!front_row && !resume_available)) front_row = FRONT_QUIT;
    }
    if (options_down()) {
        RESET_SLIDE();
        if (++front_row >= FRONT_ROWS) {
            if (!resume_available) front_row = FRONT_START;
            else front_row = FRONT_RESUME;
        }
    }
    if (mouse.mouse_dx || mouse.mouse_dy || mouse.buttons) {
        if (mouse.pointer_x > 590) mouse.pointer_x = 590;
        if (mouse.pointer_y > 350) mouse.pointer_y = 350;
        row = (mouse.pointer_y - FRONT_HIT_TOP) / FRONT_ROW_HEIGHT;
        if (resume_available) {
            if (row >= 0 && row < FRONT_ROWS && row != front_row) {
                RESET_SLIDE();
                front_row = row;
            }
        } else {
            ++row;
            if (row > 0 && row < FRONT_ROWS && row != front_row) {
                RESET_SLIDE();
                front_row = row;
            }
        }
    }
    if (options_click()) {
        RESET_SLIDE();
        if (!front_row && resume_available) {
            start_frame();
            options_finit();
            SavePath("LASTGAME", path);
            strcat(path, ".SAV");
            if (!SAVE_LoadSavedGame(path)) options_init(0);
        } else if (front_row == FRONT_START) {
            options_finit();
            MDK_StartGame(0);
        } else if (front_row == FRONT_LOAD) {
            options_finit();
            open_load();
        } else if (front_row == FRONT_OPTIONS) {
            optmenu_init();
        } else {
            GAME_STATE.quit_game = 1;
            options_finit();
        }
        return;
    }
    if (GAME_STATE.level_select) {
        if (!requested_level) options_setquickkey();
        if (requested_level >= 3 && requested_level <= 8) {
            start_level(requested_level);
            requested_level = 0;
            return;
        }
        if (keys.fkey1) {
            MDK_SetupGame();
            MDK_SetupLevel(4); /* F starts level index four. S and D start index zero. */
            player.health = 100;
            options_finit();
            FALL3D_Init();
            return;
        }
        if (keys.skey1) {
            start_frame();
            MDK_SetupGame();
            MDK_SetupLevel(0);
            options_finit();
            STREAM_init();
            return;
        }
        if (keys.dkey1) {
            start_frame();
            MDK_SetupGame();
            MDK_SetupLevel(0);
            do {
                FIELD(fire_ticks) = rand();
            } while (FIELD(fire_ticks) < 1000);
            damp_loc.stats.num_cg_hits = rndint(FIELD(fire_ticks));
            FIELD(rounds_fired) = rndint(128);
            damp_loc.stats.num_sg_hits = rndint(FIELD(rounds_fired));
            FIELD(headshots) = rndint(32);
            damp_loc.stats.naliens = rndint(256);
            damp_loc.stats.nkills = rndint(damp_loc.stats.naliens);
            options_finit();
            stats_init(0);
            return;
        }
    }
    slide_time += g_timing.g_frame_dt;
    change = keys.right1 && slide_index >= 0;
    if (!slide_index && slide_time >= MENU_STILL_SECONDS) change = 1;
    if (slide_index == 1 && slide_time >= FIRST_SLIDE_SECONDS) change = 1;
    if (slide_index > 1 && slide_time >= LATER_SLIDE_SECONDS) change = 1;
    if (movie_buffer && !FLIC_IsDone(&movie)) {
        slide_time = 0;
        change = 0;
    }
    palette = NULL;
    if (change) {
        slide_time = 0;
        next_slide();
        if (slide_index >= 0) {
            gfx_fadeout(4);
            start_frame();
            end_frame();
            if (slide_palette) palette = slide_palette;
            else if (movie_buffer) palette = movie.palette;
            else if (option_image) palette = option_image;
            else palette = menu_palette;
            write_palette(0, 256, palette);
        }
    }
    if (slide_image) showBitmap(slide_image);
    else if (movie_buffer) {
        FLIC_NextFrame(&movie);
        showBitmap(movie_buffer);
    } else if (!option_pixels) start_frame();
    else showBitmap(option_pixels);

    if (slide_index == 1) goto pointer;
    {
        resume = gf_text_find("OPT0");
        resume_width = gf_text_bigwidth(resume);
        start = gf_text_find("OPT1");
        start_width = gf_text_bigwidth(start);
        load = gf_text_find("OPT2");
        load_width = gf_text_bigwidth(load);
        options = gf_text_find("OPT3");
        options_width = gf_text_bigwidth(options);
        quit = gf_text_find("OPT4");
        quit_width = gf_text_bigwidth(quit);
        width = start_width;
        if (options_width > width) width = options_width;
        if (quit_width > width) width = quit_width;
        if (width < load_width) width = load_width;
        if (resume_width > width) width = resume_width;
        row = width / 2;
        if (resume_available) {
            options_text_bigcenx(front_row == FRONT_RESUME, row, FRONT_TEXT_TOP, resume);
            options_text_bigcenx(front_row == FRONT_START, row, 67, start);
            options_text_bigcenx(front_row == FRONT_LOAD, row, 103, load);
            options_text_bigcenx(front_row == FRONT_OPTIONS, row, 139, options);
            options_text_bigcenx(front_row == FRONT_QUIT, row, 175, quit);
        } else {
            options_text_bigcenx(front_row == FRONT_START, row, FRONT_TEXT_TOP, start);
            options_text_bigcenx(front_row == FRONT_LOAD, row, 67, load);
            options_text_bigcenx(front_row == FRONT_OPTIONS, row, 103, options);
            options_text_bigcenx(front_row == FRONT_QUIT, row, 139, quit);
        }
    }
pointer:
    draw_pointer(mouse.pointer_x, mouse.pointer_y);
    end_frame();
    if (palette) write_palette(0, 256, palette);
    timer_frame();
}

/* 00426e04 */
void unrle_pic(unsigned char *src)
{
    int pitch, left = VIEW_WIDTH_PIXELS;
    unsigned short *dest;
    signed char run;
    int color;
#ifdef MDK_NATIVE /* Native playback decodes the resource directly instead of locking the PC frame. */
    if (native2d_intro(src)) return;
#endif
    lockFrame(&dest, &pitch);
    pitch >>= 1; /* Convert the locked byte pitch to a count of 16-bit pixels before stepping rows. */
    for (;;) {
        run = *src++;
        if (run < 0) {
            while (run++) {
                *dest = palette_remap[*src];
                ++src;
                ++dest;
                if (!--left) {
                    dest += pitch - VIEW_WIDTH_PIXELS;
                    left = VIEW_WIDTH_PIXELS;
                }
            }
        } else if (run > 0) {
            color = *src;
            color = palette_remap[color];
            ++src;
            while (run--) {
                *dest++ = color;
                if (!--left) {
                    dest += pitch - VIEW_WIDTH_PIXELS;
                    left = VIEW_WIDTH_PIXELS;
                }
            }
        } else break;
    }
    unlockFrame();
}

void gfx_setfade(float, byte *, byte, byte, byte);
void gfx_makefade(float, unsigned char *, unsigned char, unsigned char, unsigned char, unsigned char *);
void gfx_makecrossfade(float, unsigned char *, unsigned char *, unsigned char *);
void wait_palette(void);

/* 00426edc */
void options_runintro1(void)
{
    unsigned char palette[768];
    switch (playing_intro) {
    case INTRO_STILL_BLACK:
        timer_frame();
        clearVideo();
        gfx_setfade(0, first_intro, 0, 0, 0);
        unrle_pic(first_intro + INTRO_RLE_OFFSET);
        end_frame();
        intro_time = 0;
        ++playing_intro;
        break;
    case INTRO_STILL_FADE_IN:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > INTRO_FADE_SECONDS) {
            intro_time = 1;
            ++playing_intro;
        }
        gfx_makefade(intro_time, first_intro, 0, 0, 0, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + INTRO_RLE_OFFSET);
        end_frame();
        break;
    case INTRO_STILL_HOLD_A:
    case INTRO_STILL_HOLD_B:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > INTRO_HOLD_SECONDS) {
            intro_time = 0;
            ++playing_intro;
        }
        timer_frame();
        break;
    case INTRO_STILL_CROSSFADE:
        intro_time += g_timing.g_frame_dt * INTRO_CROSSFADE_RATE;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        gfx_makecrossfade(intro_time, first_intro, first_intro + INTRO_PALETTE_B, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + INTRO_RLE_OFFSET);
        end_frame();
        break;
    case INTRO_STILL_FADE_OUT:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 1.0) {
            intro_time = 1;
            playing_intro = 0;
        }
        gfx_makefade(1.0 - intro_time, first_intro + INTRO_PALETTE_B, 0, 0, 0, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + INTRO_RLE_OFFSET);
        end_frame();
        break;
    }
    if (!playing_intro || (can_skip && keys.skip_key)) { /* Each intro variant has its own cleanup. */
        if (can_skip && keys.skip_key) options_setquickkey();
        gfx_makefade(0, first_intro + INTRO_PALETTE_B, 0, 0, 0, palette);
        timer_frame();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + INTRO_RLE_OFFSET);
        end_frame();
        playing_intro = 0;
        clearVideo();
        options_setup_display();
        GAME_STATE.intro_active = 0;
    }
    if (!keys.skip_key) can_skip = 1;
}

/* 00427210 */
void options_runintro2(void)
{
    unsigned char palette[768];
    switch (playing_intro) {
    case INTRO_TWO_BLACK:
        timer_frame();
        clearVideo();
        gfx_setfade(0, first_intro, 0, 0, 0);
        unrle_pic(first_intro + INTRO_RLE_OFFSET);
        end_frame();
        intro_time = 0;
        ++playing_intro;
        break;
    case INTRO_TWO_SWAP_IMAGE: /* Keep the original dispatch order, with case 5 before case 2. */
        unrle_pic(second_intro + INTRO_RLE_OFFSET);
        gfx_makecrossfade(1, second_intro, second_intro + INTRO_PALETTE_B, palette);
        timer_frame();
        wait_palette();
        end_frame(); /* Draw and flip both pages so the new picture is ready on each page. */
        write_palette(0, 256, palette);
        unrle_pic(second_intro + INTRO_RLE_OFFSET);
        end_frame();
        intro_time = 1; /* The next hold starts with one second already elapsed. */
        ++playing_intro;
        break;
    case INTRO_TWO_FADE_IN:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        gfx_makefade(intro_time, first_intro, 0, 0, 0, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + INTRO_RLE_OFFSET);
        end_frame();
        break;
    case INTRO_TWO_HOLD_A:
    case INTRO_TWO_HOLD_B:
    case INTRO_TWO_HOLD_C:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 3.0) {
            intro_time = 0;
            ++playing_intro;
        }
        timer_frame();
        break;
    case INTRO_TWO_CROSSFADE:
        intro_time += g_timing.g_frame_dt * 0.5;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        gfx_makecrossfade(intro_time, first_intro, first_intro + INTRO_PALETTE_B, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + INTRO_RLE_OFFSET);
        end_frame();
        break;
    case INTRO_TWO_CROSSFADE_B:
        intro_time += g_timing.g_frame_dt * 0.5;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        gfx_makecrossfade(intro_time, second_intro + INTRO_PALETTE_B, second_intro, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(second_intro + INTRO_RLE_OFFSET);
        end_frame();
        break;
    case INTRO_TWO_FADE_OUT:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 1.0) {
            intro_time = 1;
            playing_intro = 0;
        }
        gfx_makefade(1.0 - intro_time, second_intro, 0, 0, 0, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(second_intro + INTRO_RLE_OFFSET);
        end_frame();
        break;
    }
    if (!playing_intro || (can_skip && keys.skip_key)) {
        if (can_skip && keys.skip_key) options_setquickkey();
        gfx_makefade(0, second_intro + INTRO_PALETTE_B, 0, 0, 0, palette);
        timer_frame();
        write_palette(0, 256, palette);
        unrle_pic(second_intro + INTRO_RLE_OFFSET);
        end_frame();
        playing_intro = 0;
        clearVideo();
        write_palette(0, 256, menu_palette);
        options_setup_display();
        GAME_STATE.intro_active = 0;
    }
    if (!keys.skip_key) can_skip = 1;
}

/* 00427644 */
void intro_playmate(void)
{
    unsigned char *image;
    switch (playing_intro) {
    case INTRO_MOVIE_OPEN_SHINY:
        clearVideo();
        binfile_get_raw("MDKOPT", &image);
        setPalette(image);
        image += PICTURE_PIXEL_OFFSET;
        showBitmap(image);
        end_frame();
        showBitmap(image);
        end_frame();
        options_openflic_nodisplay("MISC\\FLIC\\SHINY.FLC");
        timer_frame();
        intro_time = 0;
        ++playing_intro;
        if (!movie_buffer) playing_intro = INTRO_MOVIE_OPEN_PIE;
        break;
    case INTRO_MOVIE_PLAY_SHINY:
        FLIC_NextFrame(&movie);
        showBitmap(movie_buffer);
        end_frame();
        timer_frame();
        if (!movie_buffer || FLIC_IsDone(&movie)) /* The open states already handle failure. */
            ++playing_intro;
        break;
    case INTRO_MOVIE_OPEN_PIE:
        if (movie_buffer) {
            showBitmap(movie_buffer);
            end_frame();
            FLIC_Close(&movie);
            FLIC_FreeTempMemory();
            movie_buffer = NULL;
        }
        options_openflic_nodisplay("MISC\\FLIC\\PIE.FLC");
        timer_frame();
        intro_time = 0;
        ++playing_intro;
        if (!movie_buffer) playing_intro = 0;
        break;
    case INTRO_MOVIE_PLAY_PIE:
        FLIC_NextFrame(&movie);
        showBitmap(movie_buffer);
        end_frame();
        timer_frame();
        if (!movie_buffer || FLIC_IsDone(&movie)) {
            playing_intro = 0;
            clearVideo();
        }
        break;
    }
    if (!playing_intro || (can_skip && keys.skip_key)) {
        if (can_skip && keys.skip_key) options_setquickkey();
        playing_intro = 0;
        if (movie_buffer) {
            FLIC_Close(&movie);
            FLIC_FreeTempMemory();
            movie_buffer = NULL;
        }
        clearVideo();
        options_setup_display();
        GAME_STATE.intro_active = 0;
    }
    if (!keys.skip_key) can_skip = 1;
}

/* 00427898 */
void options_runintro(void)
{
    if (binfile_check("PLAYMATE")) /* Select the intro format from the archive and loaded assets. */
        intro_playmate();
    else if (!second_intro)
        options_runintro1();
    else
        options_runintro2();
}

/* 004278d0 */
void options_setquickkey(void)
{
    if (FIELD(function_keys)[0]) requested_level = 3;
    if (FIELD(function_keys)[1]) requested_level = 4;
    if (FIELD(function_keys)[2]) requested_level = 5;
    if (FIELD(function_keys)[3]) requested_level = 6;
    if (FIELD(function_keys)[4]) requested_level = 7;
    if (FIELD(function_keys)[5]) requested_level = 8;
}

/* Keep the two slide-buffer release diagnostics at lines 1224 and 1229. */
































































































































































































































































































































































































































































/* 0042793c */
void free_gif_pict(void)
{
    if (slide_palette) {
        mem_free(slide_palette, SOURCE, __LINE__);
        slide_palette = NULL;
    }
    if (slide_image) {

        mem_free(slide_image, SOURCE, __LINE__);
        slide_image = NULL;
    }
}

/* 004279a0 */
void next_slide(void)
{
    char path[32]; /* Slide names have a zero-padded numeric suffix. */
    int height, x, y, width, result;
    FILE *file;
    free_gif_pict();
    sprintf(path, "MISC\\MDKS_%3.3d.GIF", ++slide_index);
    file = mdk_fopen_cd(path, "rb");
    result = -1;
    if (file) {
        result = gif_read(file, &x, &y, &width, &height, &slide_palette, &slide_image);
        fclose(file);
    }
    if (result || width != VIEW_WIDTH_PIXELS || height != VIEW_HEIGHT_PIXELS) {
        free_gif_pict();
        if (slide_index <= 1) slide_index = -1;
        else slide_index = 0;
    }
}
