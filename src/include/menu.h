#ifndef MDK_MENU_H
#define MDK_MENU_H

#include "mdk.h"
#include "control.h"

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
