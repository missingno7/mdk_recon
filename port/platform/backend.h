#ifndef MDK_BACKEND_H
#define MDK_BACKEND_H

#include <SDL3/SDL_audio.h>
#include <SDL3/SDL_events.h>
#include <SDL3/SDL_init.h>
#include <SDL3/SDL_render.h>
#include <SDL3/SDL_timer.h>
#include <SDL3/SDL_version.h>
#include "platform.h"

SDL_Window *mdk_window(void);
SDL_Renderer *mdk_renderer(void);
bool mdk_apply_vsync(void);
extern void *game_instance, *game_window;
extern int window_active, force_software, force_hel;
int init_window(void *instance, void *previous, char *command, int show);
void close_window(void);
void pumpEvents(void);
unsigned time_ms(void);

#include "keys.h"
extern int cursor_dx, cursor_dy, cursor_buttons, di_mouse_acquired, di_keyboard_acquired;
extern KeyState keyboard_state;
extern unsigned char extended_scan_codes[128];
void init_direct_input(void *, void *);
void shutdown_direct_input(void);
void sample_mouse(int *, int *, int *, int *);
void joystick_caps(int *, int *);
void sample_joystick(int, float *, int *);
void reset_input(void);
void mouse_event(const SDL_Event *);
void keyboard_event(const SDL_KeyboardEvent *);
void update_scan_code(int, int, int);

#include "glass.h"
extern unsigned short palette_remap[256];
extern int video_left, video_top, previous_video_left, previous_video_top;
extern RGBQUAD palette_rgb[256], palette_effect;
extern unsigned short (*pack_color)(byte, byte, byte);
extern SDL_Renderer *scene_renderer;
bool init_screen(void);
void shutdown_screen(void);
void start_screen_display(void);
void stop_screen_display(void);
unsigned short *screen_pixels(void);
void present_screen(void);
void capture_presented_frame(void);
void lockFrame(unsigned short **, int *);
void unlockFrame(void);
void move_video_view(long, long, long, long);
void end_frame(void);
void present_indexed_frame(const byte *);
void clearVideo(void);
void start_frame(void);
void clear_frame_color(void);
void showBitmap(byte *);
void expand_video_pixels(unsigned short *, const byte *, unsigned);
void draw_palette_span(unsigned short *, int, int);
unsigned pack_rgb888(byte, byte, byte);
void write_palette(int, int, byte *);
void store_palette(int, int, byte *);
void read_palette(byte *);
void set_palette_range(int, int, byte *);
void flush_palette(void);
void set_palette_effect(int, int);
void wait_palette(void);

struct s3d;
int SndInit(void);
void SndExit(void);
void *SndLoad(void *, int, int, int, int, int, int);
void *SndPlay(void *, int, int, int, int, struct s3d *);
void SndVolume(void *, int);
void SndFrequency(void *, int);
void SndPan(void *, int);
void SndPause(void *);
void SndResume(void *);
void SndStop(void *);
void SndPoll(void);
void SndFree(void *);

#endif
