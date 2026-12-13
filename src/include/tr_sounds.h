#ifndef MDK_TR_SOUNDS_H
#define MDK_TR_SOUNDS_H

#include "3d_snd2.h"

/* Cleared together by trav_init_sounds. */
#pragma pack(1)
typedef struct {
    ssam *sniper_shot_sample, *scope_in, *scope_out;
    ssam *breath_sample, *chaingun_sample, *super_chaingun_sample;
    ssam *rico1_sample, *rico2_sample, *rico3_sample;
    ssam *alarm_sample, *alien_die_sample, *chute_start;
    ssam *chute_stop, *chute_loop, *land_sound;
    ssam *footstep1, *footstep2, *footstep3;
    ssam *footstep4, *explosion_sound, *overlay_song_a;
    ssam *overlay_song_b, *default_song_a, *default_song_b;
    ssam *grunt_fire_sample, *health_sound, *droid_sound;
    ssam *cow_sound, *reload_sample, *runner_sample;
    ssam *fan_sample, *twister_sound, *airstrike_error_sound;
    ssam *zoom_begin_sample, *sniper_lock_sample, *wmib_sound;
    ssam *bone_sound, *pickup_sound;
} TraverseSounds;
#pragma pack()
extern TraverseSounds traverse_sounds;

#endif
