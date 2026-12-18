#ifndef MDK_CONTROL_H
#define MDK_CONTROL_H

#include "config.h"

#include "state.h"
extern int escape_key;
int options_up(void);
int options_down(void);
int options_left(void);
int options_right(void);
int options_click(void);
int read_key(void);
void pumpEvents(void);
void mouse_key_read(void);

#endif
