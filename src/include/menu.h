#ifndef MDK_MENU_H
#define MDK_MENU_H

#include "mdk.h"
#include "control.h"

extern byte menu_palette[];
void start_frame(void);
void end_frame(void);
void finish_frame(void);
void draw_pointer(int, int);
void draw_menu_text(int, int, char *);
void draw_text(int, int, int, char *);
void draw_centered(int, int, char *);
void gf_text_bigcen(int, int, char *);
int text_width(char *);
void outline_box(int, int, int, int, int);
void fill_box(int, int, int, int, int);
void timer_frame(void);
void lockFrame(unsigned short **, int *);
void unlockFrame(void);
void clearVideo(void);
void setPalette(byte *);
void resetPalette(void);
void read_palette(byte *);
void write_palette(int, int, byte *);
void showBitmap(byte *);
void showMessage(const char *);

void start_song(void);
void stop_song(void);
void init_options(int);
void end_options(void);
void resume_game(void);
void open_display(void);
void open_help(void);
void open_joystick(void);
void open_keyboard(void);
void open_load(void);
void open_mouse(void);
void open_options(void);
void open_performance(void);

#endif
