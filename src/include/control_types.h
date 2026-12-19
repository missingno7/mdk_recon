#ifndef MDK_CONTROL_TYPES_H
#define MDK_CONTROL_TYPES_H

#include "control_data.h"
#define BUTTON_JUMP 0x0004
#define BUTTON_LOOK_UP 0x0008
#define BUTTON_LOOK_DOWN 0x0010
#define BUTTON_USE_ITEM 0x0020
#define BUTTON_NEXT_ITEM 0x0040
#define BUTTON_PREV_ITEM 0x0080
#define BUTTON_ZOOM_IN 0x0100
#define BUTTON_ZOOM_OUT 0x0200
#define BUTTON_SIDE 0x0400
#define BUTTON_SIDE_LEFT 0x0800
#define BUTTON_SIDE_RIGHT 0x1000
#define BUTTON_FORWARD 0x2000
#define BUTTON_BACK 0x4000
#define BUTTON_TURBO 0x8000

#include "mouse.h"
#include "joystick.h"
#include <fields.h>


void frame_hook(void);
void input_read_axes(void);
struct alien_data;
void control_freefall(struct alien_data *);
void control_stream(void);

#endif
