/* PC sound manager. PS1 STUB.CPP supplies the shared record and API names. */
#include <stdio.h>
#include <string.h>
#include <math.h>

#include "3d_snd2.h"
#include "config.h"

#define VOICES 64
#define SAMPLES 128
#define INITIALIZED 1
#define ENABLED 2
#define SPHERE 0x100
#define CONIC 0x200
#define MODE (SPHERE | CONIC)
#define LOOP 1
#define MUSIC 2

#define FULL_VOLUME 1
#define ATTENUATE 2
#define PAN 4
#define DOPPLER 8
#define SPATIAL (ATTENUATE | PAN | DOPPLER)
#define FIXED 0x100
#define OWN_POS 0x10000
#define FOLLOW 0x20000
#define OFFSET_POS 0x40000
#define PAUSED 0x20000000
#define FINISHED 0x40000000
#define STOPPED 0x80000000

#pragma pack(1)
/* The DB names this block for its first word, the sound mode flags. */
static struct {
    int flags;
    float refmat[12];
    int cb_on_stop;
    s3d activesounds, inactivesounds, sounds[VOICES];
    ssam *activesamples, *inactivesamples, samples[SAMPLES];
} sound_mode;
#pragma pack()

extern int SndInit(void);
extern void SndExit(void);
extern void SndVolume(void *, int);
extern void SndFrequency(void *, int);
extern void SndPan(void *, int);
extern void *SndPlay(void *, int, int, int, int, s3d *);
extern void SndStop(void *);
extern void SndPoll(void);
extern void SndPause(void *);
extern void SndResume(void *);
extern void *SndLoad(void *, int, int, int, int, int, int);
extern void SndFree(void *);

static s3d *SOUND_GetSound(void);

static void SOUND_ProcessSound(s3d *);
static void SOUND_ProcessConicSound(s3d *);
/* UNRESOLVED: sound state address unbound */
void SOUND_Init(int do_enable)
{
    int i;
    memset(&sound_mode, 0, sizeof(sound_mode));
    for (i = 0; i < VOICES - 1; ++i) {
        sound_mode.sounds[i+1].prev = &sound_mode.sounds[i];
        sound_mode.sounds[i].next = &sound_mode.sounds[i+1];
    }
    sound_mode.sounds[0].prev = &sound_mode.inactivesounds;
    sound_mode.sounds[VOICES-1].next = &sound_mode.inactivesounds;
    sound_mode.inactivesounds.next = &sound_mode.sounds[0];
    sound_mode.inactivesounds.prev = &sound_mode.sounds[VOICES-1];
    sound_mode.activesounds.next = sound_mode.activesounds.prev = &sound_mode.activesounds;
    for (i = 0; i < SAMPLES - 1; ++i)
        sound_mode.samples[i].next = &sound_mode.samples[i+1];
    sound_mode.inactivesamples = sound_mode.samples;
    if (do_enable && SndInit()) {
        sound_mode.flags = INITIALIZED | ENABLED | SPHERE;
        sound_mode.cb_on_stop = 1;
    }
}
/* UNRESOLVED: sound state address unbound */
void SOUND_UnInit(void)
{
    if (!(sound_mode.flags & INITIALIZED))
        return;
    SOUND_Silence();
    SOUND_FreeAll();
    sound_mode.flags = 0;
    SndExit();
}
/* UNRESOLVED: sound state address unbound */
void SOUND_SetConicSpace(void)
{
    sound_mode.flags = (sound_mode.flags & ~MODE) | CONIC;
}
/* UNRESOLVED: sound state address unbound */
void SOUND_SetSphereSpace(void)
{
    sound_mode.flags = (sound_mode.flags & ~MODE) | SPHERE;
}

static int get_config_vol(int flags, int invol)
{
    if (flags & MUSIC)
        return invol * soundmusic / 100;
    return invol * soundfx / 100;
}
/* UNRESOLVED: sound state address unbound */
static void SOUND_ReleaseDup(s3d *snd)
{
    snd->next->prev = snd->prev;
    snd->prev->next = snd->next;
    sound_mode.inactivesounds.next->prev = snd;
    snd->next = sound_mode.inactivesounds.next;
    snd->prev = &sound_mode.inactivesounds;
    sound_mode.inactivesounds.next = snd;
    if (snd->ownersptr) {
        *snd->ownersptr = NULL;
        snd->ownersptr = NULL;
    }
}
/* UNRESOLVED: sound state address unbound */
void SOUND_StopDup(s3d *snd)
{
    if (!(sound_mode.flags & ENABLED) || !snd)
        return;
    if (snd->ownersptr) {
        *snd->ownersptr = NULL;
        snd->ownersptr = NULL;
    }
    if (!(snd->flags & (FINISHED | STOPPED)))
        SndStop(snd->instance);
    snd->flags |= STOPPED;
    if (!sound_mode.cb_on_stop)
        SOUND_ReleaseDup(snd);
    SndPoll();
}
/* UNRESOLVED: sound state address unbound */
void sound_stop(ssam *samp)
{
    s3d *snd, *next;
    if (!samp)
        return;
    for (snd = sound_mode.activesounds.next; snd != &sound_mode.activesounds; snd = next) {
        next = snd->next;
        if (samp == snd->sample)
            SOUND_StopDup(snd);
    }
}
/* UNRESOLVED: needs sound_find_voice_ */
int sound_is_playing(ssam *samp)
{
    if (sound_find_voice(samp))
        return 1;
    return 0;
}
/* UNRESOLVED: unplaced CONST pool */
s3d *sound_play_3d(s3d **ownersptr, ssam *samp, int flags, Point3D *pos,
                   Point3D *ownerpos, float *ownermat, int volume, float pitch, float distfade)
{
    s3d *snd;
    char msg[80];
    int vol;
    if (!samp)
        return NULL;
    snd = SOUND_GetSound();
    if (!snd)
        return NULL;
    snd->sample = samp;
    snd->flags = flags;
    if (pos)
        snd->pos = *pos;
    snd->ownersptr = ownersptr;
    if (ownersptr)
        *ownersptr = snd;
    snd->ownerpos = ownerpos;
    snd->ownermat = ownermat;
    snd->volume = volume;
    if (flags & FULL_VOLUME)
        snd->currentvolume = volume;
    else
        snd->currentvolume = 0;
    snd->pitch = pitch;
    snd->minfadedist = distfade;
    snd->lastdist = -1;
    snd->currentpan = 0;
    snd->currentfreq = samp->basefreq * pitch;
    vol = get_config_vol(samp->sampflags, snd->currentvolume);
    snd->instance = SndPlay(samp->data, vol,
                            snd->currentfreq, snd->currentpan, samp->sampflags & LOOP, snd);
    if (!snd->instance) {
        sprintf(msg, "SndPlay failed for %s", samp->name);
        debug_error(msg);
        SOUND_ReleaseDup(snd);
        return NULL;
    }
    return snd;
}
/* UNRESOLVED: needs sound_stop_, sound_play_3d_ */
s3d *sound_restart_3d(s3d **ownersptr, ssam *samp, int flags, Point3D *pos,
                      Point3D *ownerpos, float *ownermat, int volume, float pitch, float distfade)
{
    sound_stop(samp);
    return sound_play_3d(ownersptr, samp, flags, pos, ownerpos, ownermat, volume, pitch, distfade);
}
/* UNRESOLVED: unplaced CONST pool */
s3d *sound_play_2d(ssam *samp)
{
    s3d *snd;
    char msg[80];
    int vol;
    if (!samp)
        return NULL;
    snd = SOUND_GetSound();
    if (!snd)
        return NULL;
    snd->flags = FULL_VOLUME;
    snd->sample = samp;
    snd->currentvolume = snd->volume = samp->basevolume;
    snd->currentfreq = samp->basefreq;
    snd->ownersptr = NULL;
    snd->pitch = 1;
    snd->minfadedist = 0;
    snd->lastdist = -1;
    snd->currentpan = 0;
    vol = get_config_vol(samp->sampflags, snd->currentvolume);
    snd->instance = SndPlay(samp->data, vol,
                            snd->currentfreq, snd->currentpan, samp->sampflags & LOOP, snd);
    if (!snd->instance) {
        sprintf(msg, "SndPlay failed for %s", samp->name);
        debug_error(msg);
        SOUND_ReleaseDup(snd);
        return NULL;
    }
    return snd;
}
/* UNRESOLVED: needs sound_find_voice_, sound_stop_ */
s3d *sound_play_2d_ex(ssam *samp, int restart)
{
    s3d *snd;
    if (restart) {
        sound_stop(samp);
        snd = sound_play_2d(samp);
    } else {
        snd = sound_find_voice(samp);
        if (!snd)
            snd = sound_play_2d(samp);
    }
    return snd;
}
/* UNRESOLVED: unplaced CONST pool */
s3d *sound_play_2d_freq(ssam *samp, int freq)
{
    s3d *snd;
    char msg[80];
    int vol;
    if (!samp)
        return NULL;
    snd = SOUND_GetSound();
    if (!snd)
        return NULL;
    snd->flags = FULL_VOLUME;
    snd->sample = samp;
    snd->currentvolume = snd->volume = samp->basevolume;
    snd->ownersptr = NULL;
    snd->pitch = 1;
    snd->minfadedist = 0;
    snd->lastdist = -1;
    snd->currentpan = 0;
    snd->currentfreq = freq;
    vol = get_config_vol(samp->sampflags, snd->currentvolume);
    snd->instance = SndPlay(samp->data, vol,
                            snd->currentfreq, snd->currentpan, samp->sampflags & LOOP, snd);
    if (!snd->instance) {
        sprintf(msg, "SndPlay failed for %s", samp->name);
        debug_error(msg);
        SOUND_ReleaseDup(snd);
        return NULL;
    }
    return snd;
}
/* UNRESOLVED: needs sound_find_voice_, sound_play_2d_freq_ */
s3d *sound_play_2d_freq_ex(ssam *samp, int restart, int freq)
{
    s3d *snd;
    if (restart) {
        sound_stop(samp);
        snd = sound_play_2d_freq(samp, freq);
    } else {
        snd = sound_find_voice(samp);
        if (!snd)
            snd = sound_play_2d_freq(samp, freq);
        else {
            snd->currentfreq = freq;
            SndFrequency(snd->instance, freq);
        }
    }
    return snd;
}
/* UNRESOLVED: sound state address unbound */
void SOUND_NewVolume(void)
{
    s3d *snd, *next;
    for (snd = sound_mode.activesounds.next; snd != &sound_mode.activesounds; snd = next) {
        next = snd->next;
        if (!(snd->flags & PAUSED))
            SndVolume(snd->instance, get_config_vol(snd->sample->sampflags, snd->currentvolume));
    }
}
/* UNRESOLVED: sound state address unbound */
void SOUND_Pause(void)
{
    s3d *snd, *next;
    for (snd = sound_mode.activesounds.next; snd != &sound_mode.activesounds; snd = next) {
        next = snd->next;
        if (!(snd->flags & PAUSED)) {
            SndPause(snd->instance);
            snd->flags |= PAUSED;
        }
    }
}
/* UNRESOLVED: sound state address unbound */
void SOUND_PauseEffects(void)
{
    s3d *snd, *next;
    for (snd = sound_mode.activesounds.next; snd != &sound_mode.activesounds; snd = next) {
        next = snd->next;
        if (!(snd->flags & PAUSED) && !(snd->sample->sampflags & MUSIC)) {
            SndPause(snd->instance);
            snd->flags |= PAUSED;
        }
    }
}
/* UNRESOLVED: sound state address unbound */
void SOUND_Resume(void)
{
    s3d *snd, *next;
    for (snd = sound_mode.activesounds.next; snd != &sound_mode.activesounds; snd = next) {
        next = snd->next;
        if (snd->flags & PAUSED) {
            SndResume(snd->instance);
            snd->flags &= ~PAUSED;
        }
    }
    SOUND_NewVolume();
}
/* UNRESOLVED: sound state address unbound */
void SOUND_Silence(void)
{
    s3d *snd, *next;
    for (snd = sound_mode.activesounds.next; snd != &sound_mode.activesounds; snd = next) {
        next = snd->next;
        SOUND_StopDup(snd);
    }
    SOUND_Process(NULL);
}
/* UNRESOLVED: sound state address unbound */
static s3d *SOUND_GetSound(void)
{
    s3d *snd;
    if (!(sound_mode.flags & ENABLED) || sound_mode.inactivesounds.next == &sound_mode.inactivesounds)
        return NULL;
    snd = sound_mode.inactivesounds.next;
    sound_mode.inactivesounds.next = snd->next;
    snd->next->prev = &sound_mode.inactivesounds;
    sound_mode.activesounds.next->prev = snd;
    snd->next = sound_mode.activesounds.next;
    snd->prev = &sound_mode.activesounds;
    sound_mode.activesounds.next = snd;
    return snd;
}
/* UNRESOLVED: sound state address unbound */
s3d *sound_find_voice(ssam *samp)
{
    s3d *snd;
    if (!samp)
        return NULL;
    SndPoll();
    for (snd = sound_mode.activesounds.next; snd != &sound_mode.activesounds; snd = snd->next)
        if (samp == snd->sample && !(snd->flags & (FINISHED | STOPPED)))
            return snd;
    return NULL;
}

void SOUND_SetVolume(s3d *snd, int vol)
{
    if (!snd)
        return;
    snd->volume = snd->currentvolume = vol;
    SndVolume(snd->instance, get_config_vol(snd->sample->sampflags, snd->currentvolume));
}

void SOUND_FinishedCallback(s3d *snd)
{
    if (snd) {
        snd->flags |= FINISHED | STOPPED;
        if (snd->ownersptr) {
            *snd->ownersptr = NULL;
            snd->ownersptr = NULL;
        }
    }
}
/* UNRESOLVED: sound state address unbound, CONST pool */
void SOUND_Process(float *rmat)
{
    static int lastmode = -1;
    char msg[256];
    s3d *snd, *next;
    void (*process)(s3d *);

    if (!(sound_mode.flags & ENABLED))
        return;
    switch (sound_mode.flags & MODE) {
    case SPHERE:
        process = SOUND_ProcessSound;
        break;
    case CONIC:
        process = SOUND_ProcessConicSound;
        break;
    default:
        if ((sound_mode.flags & MODE) != lastmode) {
            sprintf(msg, "Unknown sound mode %x", sound_mode.flags & MODE);
            debug_error(msg);
        }
        lastmode = sound_mode.flags & MODE;
        process = SOUND_ProcessSound;
        break;
    }
    if (rmat)
        memcpy(sound_mode.refmat, rmat, sizeof(sound_mode.refmat));

    snd = sound_mode.activesounds.next;
    while (snd != &sound_mode.activesounds) {
        if (snd->flags & FINISHED) {
            next = snd->next;
            SOUND_ReleaseDup(snd);
            snd = next;
            continue;
        }
        if (snd->flags & STOPPED) {
            snd = snd->next;
            continue;
        }
        if (!(snd->flags & PAUSED)) {
            if ((snd->flags & FIXED) && snd->lastdist >= 0.0) {
                process(snd);
                if (snd->flags & SPATIAL) {
                    snd->flags &= ~(SPATIAL | FULL_VOLUME);
                    snd->flags |= FULL_VOLUME;
                }
                snd->flags ^= FIXED;
            } else {
                process(snd);
            }
        }
        snd = snd->next;
    }
}
/* UNRESOLVED: sound state address unbound, CONST pool */
static void SOUND_ProcessSound(s3d *me)
{
    Point3D q, world;
    float dist, factor;

    if (!(me->flags & SPATIAL))
        return;
    if (me->flags & OWN_POS)
        world = me->pos;
    else if (me->flags & FOLLOW)
        world = *me->ownerpos;
    else if (me->flags & OFFSET_POS) {
        world.x = me->ownerpos->x + me->ownermat[0]*me->pos.x
                + me->ownermat[1]*me->pos.y + me->ownermat[2]*me->pos.z;
        world.y = me->ownerpos->y + me->ownermat[4]*me->pos.x
                + me->ownermat[5]*me->pos.y + me->ownermat[6]*me->pos.z;
        world.z = me->ownerpos->z + me->ownermat[8]*me->pos.x
                + me->ownermat[9]*me->pos.y + me->ownermat[10]*me->pos.z;
    } else {
        world.x = world.y = world.z = 0;
    }
    q.x = sound_mode.refmat[0]*world.x + sound_mode.refmat[1]*world.y
        + sound_mode.refmat[2]*world.z + sound_mode.refmat[3];
    q.y = sound_mode.refmat[4]*world.x + sound_mode.refmat[5]*world.y
        + sound_mode.refmat[6]*world.z + sound_mode.refmat[7];
    q.z = sound_mode.refmat[8]*world.x + sound_mode.refmat[9]*world.y
        + sound_mode.refmat[10]*world.z + sound_mode.refmat[11];
    dist = q.x*q.x + q.y*q.y + q.z*q.z;
    if (dist > 0.0)
        dist = sqrt(dist);
    else
        dist = 1;

    if (me->lastdist >= 0.0 && (me->flags & DOPPLER)) {
        factor = 1.0 + (me->lastdist - dist) * 30 / (g_timing.g_frame_dt_ticks * 1100.0);
        if (factor < 0.25)
            factor = 0.25;
        else if (factor > 3.0)
            factor = 3.0;
        me->currentfreq = me->sample->basefreq * factor * me->pitch;
        SndFrequency(me->instance, me->currentfreq);
    }
    if (me->flags & PAN) {
        /* The PC mixes listener-space x and z with the back row of refmat. */
        factor = 1.0f / dist;
        q.x *= factor;
        q.y *= factor;
        q.z *= factor;
        me->currentpan = (q.z * sound_mode.refmat[8] - q.x * sound_mode.refmat[9]) * 32767;
        if (me->lastdist >= 0.0)
            SndPan(me->instance, me->currentpan);
    }
    if (me->flags & ATTENUATE) {
        if (dist < 20.0)
            me->currentvolume = me->volume;
        else if (dist > 250.0)
            me->currentvolume = 0;
        else
            me->currentvolume = me->volume * (250.0 - dist) * (1.0 / 230.0);
        if (me->lastdist >= 0.0) {
            int vol = get_config_vol(me->sample->sampflags, me->currentvolume);
            SndVolume(me->instance, vol);
        }
    }
    me->lastdist = dist;
}
/* UNRESOLVED: byte mismatch at +9 */
static void SOUND_ProcessConicSound(s3d *me)
{
    Point3D q, world;
    float dist, factor;

    if (!(me->flags & SPATIAL))
        return;
    if (me->flags & OWN_POS)
        world = me->pos;
    else if (me->flags & FOLLOW)
        world = *me->ownerpos;
    else if (me->flags & OFFSET_POS) {
        world.x = me->ownerpos->x + me->ownermat[0]*me->pos.x
                + me->ownermat[1]*me->pos.y + me->ownermat[2]*me->pos.z;
        world.y = me->ownerpos->y + me->ownermat[4]*me->pos.x
                + me->ownermat[5]*me->pos.y + me->ownermat[6]*me->pos.z;
        world.z = me->ownerpos->z + me->ownermat[8]*me->pos.x
                + me->ownermat[9]*me->pos.y + me->ownermat[10]*me->pos.z;
    } else {
        world.x = world.y = world.z = 0;
    }
    q.x = sound_mode.refmat[0]*world.x + sound_mode.refmat[1]*world.y
        + sound_mode.refmat[2]*world.z + sound_mode.refmat[3];
    q.y = sound_mode.refmat[4]*world.x + sound_mode.refmat[5]*world.y
        + sound_mode.refmat[6]*world.z + sound_mode.refmat[7];
    q.z = sound_mode.refmat[8]*world.x + sound_mode.refmat[9]*world.y
        + sound_mode.refmat[10]*world.z + sound_mode.refmat[11];
    dist = q.x*q.x + q.y*q.y + q.z*q.z;
    if (dist > 0.0)
        dist = sqrt(dist);

    if (me->lastdist >= 0.0 && (me->flags & DOPPLER)) {
        factor = 1.0 + (me->lastdist - dist) * 30 / (g_timing.g_frame_dt_ticks * 1100.0);
        if (factor < 0.25)
            factor = 0.25;
        else if (factor > 3.0)
            factor = 3.0;
        me->currentfreq = me->sample->basefreq * factor * me->pitch;
        SndFrequency(me->instance, me->currentfreq);
    }
    if (me->flags & ATTENUATE) {
        float gain;
        float radial = q.x*q.x + q.y*q.y;
        if (radial <= 4.0) {
            q.x = q.y = 0;
        } else {
            /* Subtract a two-unit radius before projecting into the scope. */
            radial = 2.0 / sqrt(radial);
            q.x -= q.x * radial;
            q.y -= q.y * radial;
            q.x = q.x * (2.0 / zoom);
            q.y = q.y * (2.0 / (zoom * 280 * (1.0f / 384)));
        }
        if (q.z > 0.0)
            me->currentvolume = 0;
        else {
            gain = (400 / zoom) * 0.75 / fabs(q.z);
            if (gain > 1.0)
                gain = 1;
            gain *= 1.3 - sqrt(q.x*q.x + q.y*q.y) / fabs(q.z);
            if (gain < 0.0)
                gain = 0;
            gain *= me->volume;
            if (gain > 32767.0)
                gain = 32767;
            me->currentvolume = gain;
        }
        if (me->lastdist >= 0.0) {
            int vol = get_config_vol(me->sample->sampflags, me->currentvolume);
            SndVolume(me->instance, vol);
        }
    }
    me->lastdist = dist;
}

/* UNRESOLVED: sound state address unbound, CONST pool */
ssam *snd_load(char *name, Wave *image, int volume, int flags)
{
    char msg[80];
    ssam *samp;
    void *data, *buf;
    int size, bits, vol;
    Wave *header;

    if (!(sound_mode.flags & INITIALIZED))
        return NULL;
    if (sound_find(name)) {
        sprintf(msg, "Duplicate sound %s", name);
        debug_error(msg);
        return NULL;
    }
    samp = sound_mode.inactivesamples;
    if (!samp) {
        debug_error("Out of sound samples");
        return NULL;
    }
    header = image;
    /* In the extended forms the PC reads bits together with cbSize. */
    if (header->fmtlen == 18) {
        if (image->u.extended.tag == 0x74636166) { /* fact */
            data = &image->u.with_fact + 1;
            size = image->u.with_fact.size;
            bits = image->u.with_fact.bits;
        } else {
            data = &image->u.extended + 1;
            size = image->u.extended.size;
            bits = image->u.extended.bits;
        }
    } else {
        data = &image->u.pcm + 1;
        size = image->u.pcm.size;
        bits = image->u.pcm.bits;
    }
    vol = get_config_vol(flags, volume);
    buf = SndLoad(data, size, bits, header->channels, header->rate, header->align, vol);
    if (!buf) {
        debug_error("SndLoad failed");
        return NULL;
    }
    sound_mode.inactivesamples = samp->next;
    samp->next = sound_mode.activesamples;
    sound_mode.activesamples = samp;
    samp->sampflags = flags;
    samp->basevolume = volume;
    samp->basefreq = header->rate;
    samp->data = buf;
    samp->name = name;
    return samp;
}
/* UNRESOLVED: sound state address unbound */
void SOUND_Free(ssam *samp)
{
    ssam **link;
    if (!samp)
        return;
    SndFree(samp->data);
    link = &sound_mode.activesamples;
    while (*link) {
        if (*link == samp)
            break;
        link = &(*link)->next;
    }
    if (*link) {
        *link = samp->next;
        samp->next = sound_mode.inactivesamples;
        sound_mode.inactivesamples = samp;
    }
}
/* UNRESOLVED: sound state address unbound */
void SOUND_FreeAll(void)
{
    ssam *samp, *next;
    for (samp = sound_mode.activesamples; samp; samp = next) {
        next = samp->next;
        SOUND_Free(samp);
    }
}
/* UNRESOLVED: sound state address unbound */
ssam *sound_find(char *name)
{
    ssam *samp;
    for (samp = sound_mode.activesamples; samp; samp = samp->next)
        if (strmatch(samp->name, name))
            break;
    return samp;
}
