#ifndef MDK_CONTROL_H
#define MDK_CONTROL_H

#include "config.h"

extern signed char game_state, menu_mode;
extern int quit_game, sound_only, escape_key;
extern int pointer_x, pointer_y, mouse_dx, mouse_dy, mouse_button;
int up_pressed(void);
int down_pressed(void);
int left_pressed(void);
int right_pressed(void);
int accept_pressed(void);
int read_key(void);
void pumpEvents(void);
void update_clock(void);

#endif
