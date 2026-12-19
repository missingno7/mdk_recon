#ifndef MDK_FALL_3D_H
#define MDK_FALL_3D_H

#include "traverse.h"
#include "3d_snd2.h"

#include "glass.h"

/* PS1 fall3d, with PC floating point fields confirmed by the x87 accesses. */
#pragma pack(1)
typedef struct fall3d {
    void *fly_anim, *hit_anim, *bones_anim;
    alien_data *kurt, *bones;
    int lastfreefall, bonessound;
    int introsize[3][3];
    byte *introgfx[3], *introlut;
    int citysize[3];
    byte *citygfx[8];
    float cityframe;
    int picksize[3];
    byte *pickgfx;
    int flaresize[4][3];
    byte *flaregfx[4], *clouds[16];
    int cloudframe, cloudcolour;
    byte *base_bang;
    float camfallspeed, time, fade, fadespeed, fadetarget;
    float radarspeed, missileaimoffset;
    int missilesperradar, missilegap, radargap;
    byte *bg, *lut, *pod;
    int lastpodline;
    byte *cloudLUTs, *flareLUTs;
    struct {
        ssam *explode[2], *radar[2], *missile[2], *pickups[3], *kurt[12];
        ssam *windloop, *citygrind, *bones;
    } sounds;
    s3d *windsound, *citygrindsound;
    int npickups, timetillnextpickup, timetillnextradar;
    int nmissiles, timetillnextmissile, introtime;
    char *poweruplist;
} FALL3D;
#pragma pack()
extern FALL3D fall;
typedef char FallSize[(sizeof(void *) != 4 || (sizeof(fall) == 480)) ? 1 : -1];

/* Free-fall pickup names in the level data. */
#define FALL_PICKUP_NAME_BYTES 12

#endif
