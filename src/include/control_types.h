#ifndef MDK_CONTROL_TYPES_H
#define MDK_CONTROL_TYPES_H

#include "control_data.h"

#include "mouse.h"
#include "joystick.h"
#include <fields.h>


void frame_hook(void);
void input_read_axes(void);
struct alien_data;
void control_freefall(struct alien_data *);
void control_stream(void);

#endif
