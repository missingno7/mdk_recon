#ifndef MDK_JOYSTICK_H
#define MDK_JOYSTICK_H
#define JOY_AXES 6
#pragma pack(1)
struct Joystick {
    int axis_mask, buttons;
    float axis[JOY_AXES];
};
#pragma pack()
extern struct Joystick live_joystick;

#endif
