#ifndef MDK_CONTROL_TYPES_H
#define MDK_CONTROL_TYPES_H

#include "control_data.h"

#include "mouse.h"
#include "joystick.h"
extern int damp_sturbo, damp_jumping;
extern int detail_codes, key_tab;

void frame_hook(void);
void input_read_axes(void);
void control_freefall(void);
void control_stream(void);

#endif
