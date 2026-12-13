#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include "menu.h"
#include "mdkmem.h"
extern int archive_open, front_row, playing_intro, intro_active;
extern int requested_level, can_skip, resume_available, slide_index;
#include "mdkfile.h"
#include "savegame.h"
#include "player.h"
extern unsigned char *first_intro, *second_intro, *movie_buffer;
extern unsigned char *option_image, *option_pixels, *slide_palette, *slide_image;
#include "flic.h"
#include "archive.h"
#include "mac_names.h"








extern struct Movie movie;
#include "3d_snd2.h"
extern ssam *song;
extern int function_keys[], skip_key;










void options_openflic(char *);














void free_gif_pict(void);
void intro_playmate(void);
void options_runintro2(void);
void options_runintro1(void);



/* 00426050 */
void options_start_sound(void)
{
    unsigned char *data;
    if (!song) {
        get_resource("MAINSONG", &data);
        song = snd_load("MAINSONG", (Wave *)data, 32767, 3);
        sound_play_2d_ex(song, 0);
    }
}

/* 004260a4 */
void stop_song(void)
{
    if (song) {
        sound_stop(song);
        SOUND_Process(0);
        SOUND_Free(song);
        song = NULL;
    }
}

/* 004260e4 */
void options_setup_display(void)
{
    options_openflic("MISC\\FLIC\\MDK12.FLC");
    if (!movie_buffer && !option_image) {
        get_resource("MDKOPT", &option_image);
        option_pixels = option_image + 772;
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
        get_resource("INTRO1A", &first_intro);
    }
}

/* 0042618c */
void options_init(int intro)
{
    char path[256];
    game_state = 0;
    requested_level = 0;
    can_skip = 0;
    resume_available = 0;
    SavePath("LASTGAME", path);
    strcat(path, ".SAV");
    if (probeSave(path)) {
        front_row = 0;
        resume_available = 1;
    } else {
        front_row = 1;
    }
    if (slide_index > 0) slide_index = 0;
    options_init_binfile();
    options_start_sound();
    if (intro) {
        playing_intro = 1;
        get_resource("INTRO1A", &first_intro);
        if (resource_exists("INTRO2"))
            get_resource("INTRO2", &second_intro);
        else
            second_intro = NULL;
        intro_active = 1;
    } else {
        options_setup_display();
    }
}

/* 004262a8 */
void options_openflic(char *path)
{
    if (FLIC_Open(path, &movie, 0, 2) >= 0) {
        get_resource("MDKOPT", &movie_buffer);
        memset(movie_buffer, 0, 600*360);
        movie.pixels = movie_buffer;
        movie.pitch = 600;
    } else {
        movie_buffer = NULL;
    }
}

/* 00426310 */
void options_openflic_nodisplay(char *path)
{
    FILE *f;
    unsigned char *data, *p;
    int remaining, n, progress;
    movie_buffer = NULL;
    f = OpenData(path, "rb");
    if (!f) return;
    memset(&movie, 0, sizeof movie);
    fseek(f, 0, SEEK_END);
    movie.length = ftell(f);
    fseek(f, 0, SEEK_SET);
    data = AllocMto(movie.length);
    p = data;
    remaining = movie.length;
    while (remaining > 0) {
        n = remaining;
        if (n > 0x40000) n = 0x40000;
        fread(p, n, 1, f);
        p += n;
        remaining -= n;
        progress = (movie.length-remaining)*400.0f/movie.length + 100;
        fill_box(3, 100, 340, progress, 350);
        outline_box(4, 100, 340, 500, 350);
        end_frame();
        pumpEvents();
        update_clock();
        blink_counter += g_timing.g_frame_ticks;
        ++frame_count;
        if (skip_key && can_skip) {
            fclose(f);
            return;
        }
        if (!skip_key) can_skip = 1;
    }
    fclose(f);
    clearVideo();
    if (open_memory_movie(data, &movie, 0) >= 0) {
        get_resource("MDKOPT", &movie_buffer);
        memset(movie_buffer, 0, 600*360);
        movie.pixels = movie_buffer;
        movie.pitch = 600;
    } else {
        movie_buffer = NULL;
    }
}


void end_options(void)
{
    stop_song();
    if (archive_open) {
        close_archive();
        option_image = NULL;
        first_intro = NULL;
        second_intro = NULL;
        archive_open = 0;
    }
    free_gif_pict();
    if (movie_buffer) {
        close_movie(&movie);
        reset_movie();
        movie_buffer = NULL;
    }
    ResetLevel();
}


void start_level(int level)
{
    int i;
    for (i = 0; i < 8; ++i)
        if (level_order[i] == level) break;
    MDK_SetupGame();
    resetPalette();
    MDK_SetupLevel(i);
    end_options();
    traversal_init(0);
}

/* Scalar views of KeyInfo.right1, debug_key1, skey1 and dkey1. */
extern int check_speed, right_pressed_once;
extern int debug_f_pressed, debug_s_pressed, debug_d_pressed, level_select;
extern int fire_ticks, on_target_ticks, rounds_fired, hits, headshots;
extern int enemies_created, enemies_killed;

extern float slide_time, intro_time;
float measure_speed(void);


void options_runintro(void);
void next_slide(void);
void check_level_keys(void);











void FALL3D_Init(void);
void STREAM_init(void);
void report_error(char *);
int SAVE_LoadSavedGame(char *);

void fade_out(int);
int large_width(char *);
void front_label(int, int, int, char *);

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
    if (check_speed) {
        stop_song();
        if (measure_speed() < 30.0) {
            report_error(resource_find("FAIL486"));
            quit_game = 1;
            return;
        }
        check_speed = 0;
        options_start_sound();
    }
    SOUND_Process(0);
    if (playing_intro) {
        options_runintro();
        return;
    }
    if (sound_only) {
        clearVideo();
        open_options();
        write_palette(0, 256, menu_palette);
        if (option_image) setPalette(option_image);
        return;
    }
    if (up_pressed()) {
        RESET_SLIDE();
        if (--front_row < 0 || (!front_row && !resume_available)) front_row = 4;
    }
    if (down_pressed()) {
        RESET_SLIDE();
        if (++front_row >= 5) {
            if (!resume_available) front_row = 1;
            else front_row = 0;
        }
    }
    if (mouse_dx || mouse_dy || mouse_button) {
        if (pointer_x > 590) pointer_x = 590;
        if (pointer_y > 350) pointer_y = 350;
        row = (pointer_y - 5) / 36;
        if (resume_available) {
            if (row >= 0 && row < 5 && row != front_row) {
                RESET_SLIDE();
                front_row = row;
            }
        } else {
            ++row;
            if (row > 0 && row < 5 && row != front_row) {
                RESET_SLIDE();
                front_row = row;
            }
        }
    }
    if (accept_pressed()) {
        RESET_SLIDE();
        if (!front_row && resume_available) {
            start_frame();
            end_options();
            SavePath("LASTGAME", path);
            strcat(path, ".SAV");
            if (!SAVE_LoadSavedGame(path)) options_init(0);
        } else if (front_row == 1) {
            end_options();
            MDK_StartGame(0);
        } else if (front_row == 2) {
            end_options();
            open_load();
        } else if (front_row == 3) {
            open_options();
        } else {
            quit_game = 1;
            end_options();
        }
        return;
    }
    if (level_select) {
        if (!requested_level) check_level_keys();
        if (requested_level >= 3 && requested_level <= 8) {
            start_level(requested_level);
            requested_level = 0;
            return;
        }
        if (debug_f_pressed) {
            MDK_SetupGame();
            MDK_SetupLevel(4);
            player.health = 100;
            end_options();
            FALL3D_Init();
            return;
        }
        if (debug_s_pressed) {
            start_frame();
            MDK_SetupGame();
            MDK_SetupLevel(0);
            end_options();
            STREAM_init();
            return;
        }
        if (debug_d_pressed) {
            start_frame();
            MDK_SetupGame();
            MDK_SetupLevel(0);
            do {
                fire_ticks = rand();
            } while (fire_ticks < 1000);
            on_target_ticks = rndint(fire_ticks);
            rounds_fired = rndint(128);
            hits = rndint(rounds_fired);
            headshots = rndint(32);
            enemies_created = rndint(256);
            enemies_killed = rndint(enemies_created);
            end_options();
            stats_init(0);
            return;
        }
    }
    slide_time += g_timing.g_frame_dt;
    change = right_pressed_once && slide_index >= 0;
    if (!slide_index && slide_time >= 5.0) change = 1;
    if (slide_index == 1 && slide_time >= 4.0) change = 1;
    if (slide_index > 1 && slide_time >= 2.0) change = 1;
    if (movie_buffer && !movie_done(&movie)) {
        slide_time = 0;
        change = 0;
    }
    palette = NULL;
    if (change) {
        slide_time = 0;
        next_slide();
        if (slide_index >= 0) {
            fade_out(4);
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
        advance_movie(&movie);
        showBitmap(movie_buffer);
    } else if (!option_pixels) start_frame();
    else showBitmap(option_pixels);

    if (slide_index == 1) goto pointer;
    {
        resume = resource_find("OPT0");
        resume_width = large_width(resume);
        start = resource_find("OPT1");
        start_width = large_width(start);
        load = resource_find("OPT2");
        load_width = large_width(load);
        options = resource_find("OPT3");
        options_width = large_width(options);
        quit = resource_find("OPT4");
        quit_width = large_width(quit);
        width = start_width;
        if (options_width > width) width = options_width;
        if (quit_width > width) width = quit_width;
        if (width < load_width) width = load_width;
        if (resume_width > width) width = resume_width;
        row = width / 2;
        if (resume_available) {
            front_label(front_row == 0, row, 31, resume);
            front_label(front_row == 1, row, 67, start);
            front_label(front_row == 2, row, 103, load);
            front_label(front_row == 3, row, 139, options);
            front_label(front_row == 4, row, 175, quit);
        } else {
            front_label(front_row == 1, row, 31, start);
            front_label(front_row == 2, row, 67, load);
            front_label(front_row == 3, row, 103, options);
            front_label(front_row == 4, row, 139, quit);
        }
    }
pointer:
    draw_pointer(pointer_x, pointer_y);
    end_frame();
    if (palette) write_palette(0, 256, palette);
    timer_frame();
}

/* 00426e04 */
void unrle_pic(unsigned char *src)
{
    int pitch, left = 600;
    unsigned short *dest;
    signed char run;
    int color;
    lockFrame(&dest, &pitch);
    pitch >>= 1;
    for (;;) {
        run = *src++;
        if (run < 0) {
            while (run++) {
                *dest = palette_remap[*src];
                ++src;
                ++dest;
                if (!--left) {
                    dest += pitch - 600;
                    left = 600;
                }
            }
        } else if (run > 0) {
            color = *src;
            color = palette_remap[color];
            ++src;
            while (run--) {
                *dest++ = color;
                if (!--left) {
                    dest += pitch - 600;
                    left = 600;
                }
            }
        } else break;
    }
    unlockFrame();
}

void gfx_setfade(float, byte *, byte, byte, byte);
void fade_color(float, unsigned char *, int, int, int, unsigned char *);
void gfx_makecrossfade(float, unsigned char *, unsigned char *, unsigned char *);
void wait_palette(void);

/* 00426edc */
void options_runintro1(void)
{
    unsigned char palette[768];
    switch (playing_intro) {
    case 1:
        timer_frame();
        clearVideo();
        gfx_setfade(0, first_intro, 0, 0, 0);
        unrle_pic(first_intro + 1536);
        end_frame();
        intro_time = 0;
        ++playing_intro;
        break;
    case 2:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        fade_color(intro_time, first_intro, 0, 0, 0, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + 1536);
        end_frame();
        break;
    case 3:
    case 5:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 3.0) {
            intro_time = 0;
            ++playing_intro;
        }
        timer_frame();
        break;
    case 4:
        intro_time += g_timing.g_frame_dt * 0.5;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        gfx_makecrossfade(intro_time, first_intro, first_intro + 768, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + 1536);
        end_frame();
        break;
    case 6:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 1.0) {
            intro_time = 1;
            playing_intro = 0;
        }
        fade_color(1.0 - intro_time, first_intro + 768, 0, 0, 0, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + 1536);
        end_frame();
        break;
    }
    if (!playing_intro || (can_skip && skip_key)) {
        if (can_skip && skip_key) check_level_keys();
        fade_color(0, first_intro + 768, 0, 0, 0, palette);
        timer_frame();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + 1536);
        end_frame();
        playing_intro = 0;
        clearVideo();
        options_setup_display();
        intro_active = 0;
    }
    if (!skip_key) can_skip = 1;
}

/* 00427210 */
void options_runintro2(void)
{
    unsigned char palette[768];
    switch (playing_intro) {
    case 1:
        timer_frame();
        clearVideo();
        gfx_setfade(0, first_intro, 0, 0, 0);
        unrle_pic(first_intro + 1536);
        end_frame();
        intro_time = 0;
        ++playing_intro;
        break;
    case 5:
        unrle_pic(second_intro + 1536);
        gfx_makecrossfade(1, second_intro, second_intro + 768, palette);
        timer_frame();
        wait_palette();
        end_frame();
        write_palette(0, 256, palette);
        unrle_pic(second_intro + 1536);
        end_frame();
        intro_time = 1;
        ++playing_intro;
        break;
    case 2:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        fade_color(intro_time, first_intro, 0, 0, 0, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + 1536);
        end_frame();
        break;
    case 3:
    case 6:
    case 8:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 3.0) {
            intro_time = 0;
            ++playing_intro;
        }
        timer_frame();
        break;
    case 4:
        intro_time += g_timing.g_frame_dt * 0.5;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        gfx_makecrossfade(intro_time, first_intro, first_intro + 768, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(first_intro + 1536);
        end_frame();
        break;
    case 7:
        intro_time += g_timing.g_frame_dt * 0.5;
        if (intro_time > 1.0) {
            intro_time = 1;
            ++playing_intro;
        }
        gfx_makecrossfade(intro_time, second_intro + 768, second_intro, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(second_intro + 1536);
        end_frame();
        break;
    case 9:
        intro_time += g_timing.g_frame_dt;
        if (intro_time > 1.0) {
            intro_time = 1;
            playing_intro = 0;
        }
        fade_color(1.0 - intro_time, second_intro, 0, 0, 0, palette);
        timer_frame();
        wait_palette();
        write_palette(0, 256, palette);
        unrle_pic(second_intro + 1536);
        end_frame();
        break;
    }
    if (!playing_intro || (can_skip && skip_key)) {
        if (can_skip && skip_key) check_level_keys();
        fade_color(0, second_intro + 768, 0, 0, 0, palette);
        timer_frame();
        write_palette(0, 256, palette);
        unrle_pic(second_intro + 1536);
        end_frame();
        playing_intro = 0;
        clearVideo();
        write_palette(0, 256, menu_palette);
        options_setup_display();
        intro_active = 0;
    }
    if (!skip_key) can_skip = 1;
}

/* 00427644 */
void intro_playmate(void)
{
    unsigned char *image;
    switch (playing_intro) {
    case 1:
        clearVideo();
        get_resource("MDKOPT", &image);
        setPalette(image);
        image += 772;
        showBitmap(image);
        end_frame();
        showBitmap(image);
        end_frame();
        options_openflic_nodisplay("MISC\\FLIC\\SHINY.FLC");
        timer_frame();
        intro_time = 0;
        ++playing_intro;
        if (!movie_buffer) playing_intro = 3;
        break;
    case 2:
        advance_movie(&movie);
        showBitmap(movie_buffer);
        end_frame();
        timer_frame();
        if (!movie_buffer || movie_done(&movie))
            ++playing_intro;
        break;
    case 3:
        if (movie_buffer) {
            showBitmap(movie_buffer);
            end_frame();
            close_movie(&movie);
            reset_movie();
            movie_buffer = NULL;
        }
        options_openflic_nodisplay("MISC\\FLIC\\PIE.FLC");
        timer_frame();
        intro_time = 0;
        ++playing_intro;
        if (!movie_buffer) playing_intro = 0;
        break;
    case 4:
        advance_movie(&movie);
        showBitmap(movie_buffer);
        end_frame();
        timer_frame();
        if (!movie_buffer || movie_done(&movie)) {
            playing_intro = 0;
            clearVideo();
        }
        break;
    }
    if (!playing_intro || (can_skip && skip_key)) {
        if (can_skip && skip_key) check_level_keys();
        playing_intro = 0;
        if (movie_buffer) {
            close_movie(&movie);
            reset_movie();
            movie_buffer = NULL;
        }
        clearVideo();
        options_setup_display();
        intro_active = 0;
    }
    if (!skip_key) can_skip = 1;
}

/* 00427898 */
void options_runintro(void)
{
    if (resource_exists("PLAYMATE"))
        intro_playmate();
    else if (!second_intro)
        options_runintro1();
    else
        options_runintro2();
}

/* 004278d0 */
void check_level_keys(void)
{
    if (function_keys[0]) requested_level = 3;
    if (function_keys[1]) requested_level = 4;
    if (function_keys[2]) requested_level = 5;
    if (function_keys[3]) requested_level = 6;
    if (function_keys[4]) requested_level = 7;
    if (function_keys[5]) requested_level = 8;
}

/* Preserve the source line number of the diagnostic below. */
































































































































































































































































































































































































































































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
    char path[32];
    int height, x, y, width, result;
    FILE *file;
    free_gif_pict();
    sprintf(path, "MISC\\MDKS_%3.3d.GIF", ++slide_index);
    file = OpenData(path, "rb");
    result = -1;
    if (file) {
        result = gif_read(file, &x, &y, &width, &height, &slide_palette, &slide_image);
        fclose(file);
    }
    if (result || width != 600 || height != 360) {
        free_gif_pict();
        if (slide_index <= 1) slide_index = -1;
        else slide_index = 0;
    }
}
