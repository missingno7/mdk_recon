#ifndef MDK_CONTROL_H
#define MDK_CONTROL_H

#include "config.h"

extern signed char game_state, menu_mode;
extern int quit_game, sound_only, escape_key;
extern int pointer_x, pointer_y, mouse_dx, mouse_dy, mouse_button;
int options_up(void);
int options_down(void);
int options_left(void);
int options_right(void);
int options_click(void);
int read_key(void);
void pumpEvents(void);
void mouse_key_read(void);

#endif
