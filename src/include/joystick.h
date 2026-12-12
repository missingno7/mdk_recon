#ifndef MDK_JOYSTICK_H
#define MDK_JOYSTICK_H

#pragma pack(1)
struct Joystick {
    int mask, buttons;
    float axis[6];
};
#pragma pack()
extern struct Joystick live_joystick;

#endif
