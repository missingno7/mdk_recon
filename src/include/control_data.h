#ifndef MDK_CONTROL_DATA_H
#define MDK_CONTROL_DATA_H

/* PS1 KeyInput and ControlData field order, with PC floating-point axes. */
#pragma pack(1)
typedef union {
    int values[31]; /* The indexed view has 31 slots, one for each field of the named input record below. */
    struct {
        int left, right, up, down, jump, side, fire, sniper, turbo, sturbo;
        int lookup, lookdown, zoomin, zoomout, zoomin1, zoomout1;
        int item1, item2, item3, item4, item5, item6, item7, item8, item9, item0;
        int itemnext, itemprev, itemuse, sidestepleft, sidestepright;
    };
} KeyInput;

typedef struct {
    float sniper_turn_accel, sniper_turn_max, sniper_pitch_accel, sniper_pitch_max;
    float sniper_zoomin_accel, sniper_zoomin_max;
    float sidestep_accel, sidestep_max, turn_accel, turn_max, move_accel, move_max;
    float slide_rot_speed, slide_go_speed;
    float droid_turn_accel, droid_turn_max, droid_move_accel, droid_move_max;
    float snow_turn_speed, snow_move_speed;
    float bomber_x_accel, bomber_x_max, bomber_y_accel, bomber_y_max;
    float endlev_lr, endlev_ud;
    float fall_x_accel, fall_x_max, fall_y_accel, fall_y_max;
    float stream_x_accel, stream_y_accel;
    int want_zoom, mouse4turn, jump, sniper, fire, itemuse, itemnext, itemprev;
    int lookup, lookdown;
    int item1, item2, item3, item4, item5, item6, item7, item8, item9, item0;
} ControlData;


#pragma pack()
extern KeyInput keyinput;
extern ControlData control;
void control_endlev(void);

#endif
