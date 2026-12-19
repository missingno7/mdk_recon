#ifndef MDK_3D_SND2_H
#define MDK_3D_SND2_H

#include "geometry.h"

#pragma pack(1)
#ifdef MDK_NATIVE
/* Native runtime record. List and loader code takes addresses of pointer members. */
#pragma pack(push, 8)
#endif
typedef struct ssam {
    struct ssam *next;
    int sampflags, basevolume, basefreq;
    void *data;
    char *name;
} ssam;
#ifdef MDK_NATIVE
#pragma pack(pop)
#endif

typedef struct s3d {
    struct s3d *next, *prev;
    int flags;
    struct s3d **ownersptr;
    Point3D *ownerpos;
    float *ownermat;
    Point3D pos;
    float lastdist;
    ssam *sample;
    void *instance;
    int volume;
    float pitch, minfadedist;   /* PC stores minfadedist but uses fixed thresholds. */
    int currentvolume, currentpan, currentfreq;
} s3d;

/* WAV images in the sound banks have a 16- or 18-byte fmt chunk.
 * The longer form may also include a fact chunk before data. */
typedef struct {
    unsigned riff, length, wave, fmt, fmtlen;
    unsigned short format, channels;
    unsigned rate, bytes_per_sec;
    unsigned short align;
    union {
        struct { unsigned short bits; unsigned tag, size; } pcm;
        struct { unsigned bits, tag, size; } extended;
        struct { unsigned bits, fact, factsize, count, tag, size; } with_fact;
    } u;
} Wave;
#pragma pack()
void SOUND_Silence(void);
void SOUND_UnLoadAll(void);
void SOUND_Process(float *rmat);
void SOUND_Pause(void);
void SOUND_Resume(void);
void SOUND_UnLoad(ssam *samp);
ssam *SOUND_Load(char *, Wave *, int, int);
ssam *SOUND_Lookup(char *name);
s3d *SOUND_GetPlay(ssam *samp);
s3d *SOUND_SpotEffectDup(ssam *samp);
s3d *SOUND_SpotEffectOne(ssam *samp, int restart);
void SOUND_StopOne(ssam *samp);

/* Sound directory flag for embedded non-audio data. */
#define SOUND_NON_AUDIO 0x8000

#endif
