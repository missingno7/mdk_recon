/* Inferred path: share/winsound.c. */
#include "mdk.h"
#include "3d_snd2.h"
#include "window.h"
#include <stdio.h>
#include <string.h>

#define E_INVALIDARG 0x80070057UL
#define DSERR_ALLOCATED 0x8878000aUL

/* Mac spellings with the established PC linkage names. */
#define SndUnInitialize SndExit
#define SndSetVolume SndVolume
#define SndSetRate SndFrequency
#define SndUnLoad SndFree

/* These are the DirectSound PCM format, buffer descriptor and vtable views. Status PLAYING and play
 * LOOPING are separate flag words. */
typedef struct DirectSound DirectSound;
typedef struct SoundBuffer SoundBuffer;

typedef struct {
    unsigned short format, channels;
    DWORD samples_per_sec, bytes_per_sec;
    unsigned short block_align, bits_per_sample;
} PcmFormat;

typedef struct {
    DWORD size, flags, bytes, reserved;
    PcmFormat *format;
} SoundBufferDesc;

#pragma pack(1)
typedef struct {
    SoundBuffer *buffer;
    s3d *sound;
    unsigned char flags, channels, align, bits;
    DWORD rate, bytes;
    void *samples;
} BufferSlot;
#pragma pack()

typedef struct {
    LONG (__stdcall *QueryInterface)(DirectSound *, const GUID *, void **);
    DWORD (__stdcall *AddRef)(DirectSound *);
    DWORD (__stdcall *Release)(DirectSound *);
    LONG (__stdcall *CreateSoundBuffer)(DirectSound *, const SoundBufferDesc *, SoundBuffer **, void *);
    LONG (__stdcall *GetCaps)(DirectSound *, void *);
    LONG (__stdcall *DuplicateSoundBuffer)(DirectSound *, SoundBuffer *, SoundBuffer **);
    LONG (__stdcall *SetCooperativeLevel)(DirectSound *, HWND, DWORD);
} DirectSoundMethods;

typedef struct {
    LONG (__stdcall *QueryInterface)(SoundBuffer *, const GUID *, void **);
    DWORD (__stdcall *AddRef)(SoundBuffer *);
    DWORD (__stdcall *Release)(SoundBuffer *);
    LONG (__stdcall *GetCaps)(SoundBuffer *, void *);
    LONG (__stdcall *GetCurrentPosition)(SoundBuffer *, DWORD *, DWORD *);
    LONG (__stdcall *GetFormat)(SoundBuffer *, PcmFormat *, DWORD, DWORD *);
    LONG (__stdcall *GetVolume)(SoundBuffer *, LONG *);
    LONG (__stdcall *GetPan)(SoundBuffer *, LONG *);
    LONG (__stdcall *GetFrequency)(SoundBuffer *, DWORD *);
    LONG (__stdcall *GetStatus)(SoundBuffer *, DWORD *);
    LONG (__stdcall *Initialize)(SoundBuffer *, DirectSound *, const SoundBufferDesc *);
    LONG (__stdcall *Lock)(SoundBuffer *, DWORD, DWORD, void **, DWORD *, void **, DWORD *, DWORD);
    LONG (__stdcall *Play)(SoundBuffer *, DWORD, DWORD, DWORD);
    LONG (__stdcall *SetCurrentPosition)(SoundBuffer *, DWORD);
    LONG (__stdcall *SetFormat)(SoundBuffer *, const PcmFormat *);
    LONG (__stdcall *SetVolume)(SoundBuffer *, LONG);
    LONG (__stdcall *SetPan)(SoundBuffer *, LONG);
    LONG (__stdcall *SetFrequency)(SoundBuffer *, DWORD);
    LONG (__stdcall *Stop)(SoundBuffer *);
    LONG (__stdcall *Unlock)(SoundBuffer *, void *, DWORD, void *, DWORD);
} SoundBufferMethods;

struct DirectSound { const DirectSoundMethods *vt; };
struct SoundBuffer { const SoundBufferMethods *vt; };

enum {
    SLOT_USED = 1, SLOT_DUPLICATE = 2, SLOT_ACTIVE = 4,
    SLOT_PAUSED = 8, SLOT_LOOP = 16,
    DSB_PLAYING = 1, DSB_LOOPING = 1,
    DS_NORMAL = 1,
    DSB_CONTROL_PAN = 0x40, DSB_CONTROL_VOLUME = 0x80,
    DSB_CONTROL_FREQUENCY = 0x20, DSB_STATIC = 2,
    SOUND_SLOT_COUNT = 256
};
/* The original scales zero to -2500 hundredths of a decibel. */
#define DSB_VOLUME(volume) ((int)((volume) * (2500.0 / 32767.0)) - 2500)

extern void SOUND_FinishedCallback(s3d *);
LONG __stdcall DirectSoundCreate_thunk(const GUID *, DirectSound **, void *);

DirectSound *direct_sound = 0;
int direct_sound_ready = 0;
BufferSlot sound_buffers[SOUND_SLOT_COUNT];

/* Uncalled conversion to DirectSound attenuation. D51 reviews the boundary.
 * The name is reconstructed. */
int dsb_volume(int volume)
{
    return DSB_VOLUME(volume);
}

static BufferSlot *alloc_sound_buffer(void)
{
    int i;
    for (i = 0; i < SOUND_SLOT_COUNT; ++i) {
        if (!(sound_buffers[i].flags & SLOT_USED)) {
            sound_buffers[i].flags = SLOT_USED;
            return &sound_buffers[i];
        }
    }
    return 0;
}

static void release_sound_buffer(BufferSlot *slot)
{
    if (slot->buffer) {
        slot->buffer->vt->Release(slot->buffer);
        slot->buffer = 0;
    }
}

void free_sound_buffer(BufferSlot *slot)
{
    release_sound_buffer(slot);
    slot->flags = 0;
}

static DWORD sound_buffer_status(BufferSlot *slot)
{
    DWORD status;
    if (!slot)
        status = 0;
    else if (!slot->buffer)
        status = 0;
    else
        /* GetStatus must write the output word. The original also returns it on failure. */
        slot->buffer->vt->GetStatus(slot->buffer, &status);
    return status;
}

void dump_sound_buffers(void)
{
    int i;
    BufferSlot *slot;
    char message[100];
    slot = sound_buffers;
    for (i = 0; i < SOUND_SLOT_COUNT; ++i, ++slot) {
        if (slot->flags & SLOT_USED) {
            /* The diagnostic prints pointer values through the PC's 32-bit integer format. */
            sprintf(message, "%2d : dsb %X snd %X flg %d stat %X",
                    i, slot->buffer, slot->sound, slot->flags, sound_buffer_status(slot));
            debug_error(message);
        }
    }
}

/* Both routines remove finished buffers. This pass considers duplicate slots alone. */
static void collect_sound_duplicates(void)
{
    int i;
    for (i = 0; i < SOUND_SLOT_COUNT; i++) {
        BufferSlot *slot = &sound_buffers[i];
        if (!(slot->flags & SLOT_USED))
            continue;
        if ((slot->flags & SLOT_DUPLICATE) &&
            !(slot->flags & SLOT_PAUSED) && !(sound_buffer_status(slot) & DSB_PLAYING)) {
            if (slot->flags & SLOT_ACTIVE)
                SOUND_FinishedCallback(slot->sound);
            release_sound_buffer(slot);
            slot->sound = 0;
            slot->flags = 0;
        }
    }
}

static void collect_finished_sounds(void)
{
    int i;
    for (i = 0; i < SOUND_SLOT_COUNT; i++) {
        BufferSlot *slot = &sound_buffers[i];
        if (!(slot->flags & SLOT_USED))
            continue;
        if (!(slot->flags & SLOT_PAUSED) &&
            !(sound_buffer_status(slot) & DSB_PLAYING)) {
            if (slot->flags & SLOT_ACTIVE)
                SOUND_FinishedCallback(slot->sound);
            if (slot->flags & SLOT_DUPLICATE) {
                release_sound_buffer(slot);
                slot->sound = 0;
                slot->flags = 0;
            } else {
                slot->flags &= ~SLOT_ACTIVE;
            }
        }
    }
}

/* The original ignores alternate and leaves the interface pointer set after release. Preserve the
 * one-shot initialization behavior. */
static int SoundInit(int alternate)
{
    LONG result;

    /* The PC code branches twice on the same pointer test. */
    if (direct_sound)
        return 0;
    if (!direct_sound) {
        direct_sound_ready = DirectSoundCreate_thunk(0, &direct_sound, 0) == 0;
        if (direct_sound_ready) {
            result = direct_sound->vt->SetCooperativeLevel(direct_sound, game_window, DS_NORMAL);
            direct_sound_ready = result == 0;
            if (result == (LONG)DSERR_ALLOCATED)
                debug_error("SoundInit Failed: Resources in Use");
            else if (result == (LONG)E_INVALIDARG)
                debug_error("SoundInit Failed: Invalid Parameter");
            memset(sound_buffers, 0, sizeof(sound_buffers));
        }
        if (!direct_sound_ready)
            debug_error("DirectSound Init Failed");
    }
    return direct_sound_ready;
}

int SndInit(void)
{
    return SoundInit(0);
}

int SndInitAlternate(void)
{
    return SoundInit(1);
}

void SndUnInitialize(void)
{
    if (direct_sound_ready) {
        direct_sound->vt->Release(direct_sound);
        direct_sound_ready = 0;
    }
}

void SndSetVolume(void *handle, int volume)
{
    if (direct_sound_ready) {
        BufferSlot *slot = handle;
        int level = DSB_VOLUME(volume);
        if (slot->buffer)
            slot->buffer->vt->SetVolume(slot->buffer, level);
    }
}

void SndSetRate(void *handle, int rate)
{
    BufferSlot *slot = handle;
    if (direct_sound_ready && slot->buffer)
        slot->buffer->vt->SetFrequency(slot->buffer, rate);
}

void SndPan(void *handle, int pan)
{
    BufferSlot *slot = handle;
    if (direct_sound_ready && slot->buffer)
        /* The signed game pan scales to the DirectSound range of -10000 through 9999. */
        slot->buffer->vt->SetPan(slot->buffer, (pan * 10000) >> 15);
}

/* The original takes no action on a failed lock after creating the PCM buffer. */
static void create_sample_buffer(BufferSlot *slot, int options)
{
    PcmFormat wave;
    SoundBuffer *buffer;
    DWORD locked_bytes;
    void *samples;
    SoundBufferDesc desc;

    memset(&wave, 0, sizeof(wave));
    wave.channels = slot->channels;
    wave.samples_per_sec = slot->rate;
    wave.block_align = slot->align;
    wave.bits_per_sample = slot->bits;
    wave.bytes_per_sec = wave.samples_per_sec * wave.block_align;
    wave.format = 1;

    memset(&desc, 0, sizeof(desc));
    desc.size = sizeof(desc);
    desc.flags = DSB_STATIC | DSB_CONTROL_FREQUENCY | DSB_CONTROL_PAN | DSB_CONTROL_VOLUME;
    desc.bytes = slot->bytes;
    desc.format = &wave;

    if (direct_sound->vt->CreateSoundBuffer(direct_sound, &desc, &buffer, 0) != 0)
        return;
    if (buffer->vt->Lock(buffer, 0, slot->bytes, &samples, &locked_bytes, 0, 0, 0) != 0)
        return;
    if (locked_bytes < slot->bytes)
        slot->bytes = locked_bytes;
    memcpy(samples, slot->samples, slot->bytes);
    buffer->vt->Unlock(buffer, samples, locked_bytes, 0, 0);
    slot->buffer = buffer;
}

/* The original ignores pan and leaves the reserved slot marked used when duplication fails. */
void *SndPlay(void *handle, int volume, int rate, int pan, int loop, s3d *sound)
{
    BufferSlot *slot;
    SoundBuffer *copy, *buffer;
    BufferSlot *duplicate;
    LONG result;

    if (!direct_sound_ready)
        return 0;

    collect_finished_sounds();
    slot = handle;
    if (sound_buffer_status(slot) & DSB_PLAYING) {
        collect_sound_duplicates();
        duplicate = alloc_sound_buffer();
        if (!duplicate)
            return 0;
        if (slot->buffer) {
            if (direct_sound->vt->DuplicateSoundBuffer(direct_sound, slot->buffer, &copy) != 0)
                return 0;
            duplicate->buffer = copy;
        }
        duplicate->flags |= SLOT_DUPLICATE;
        duplicate->samples = slot->samples;
        duplicate->bytes = slot->bytes;
        slot = duplicate;
    } else if (slot->flags & SLOT_ACTIVE) {
        SOUND_FinishedCallback(slot->sound);
    }

    if (!slot->buffer)
        create_sample_buffer(slot, 0);
    buffer = slot->buffer;
    if (!buffer)
        return 0;

    buffer->vt->SetVolume(buffer, DSB_VOLUME(volume));
    buffer->vt->SetFrequency(buffer, rate);
    slot->flags &= ~(SLOT_ACTIVE | SLOT_PAUSED | SLOT_LOOP);
    slot->flags |= SLOT_ACTIVE;
    slot->sound = sound;
    buffer->vt->SetCurrentPosition(buffer, 0);
    if (loop) {
        slot->flags |= SLOT_LOOP;
        result = buffer->vt->Play(buffer, 0, 0, DSB_LOOPING);
    } else {
        result = buffer->vt->Play(buffer, 0, 0, 0);
    }
    if (result)
        slot->flags &= ~SLOT_ACTIVE;
    return slot;
}

void SndStop(void *handle)
{
    BufferSlot *slot = handle;
    if (direct_sound_ready) {
        slot->flags &= ~SLOT_PAUSED;
        if (slot->buffer)
            slot->buffer->vt->Stop(slot->buffer);
    }
}

void SndPoll(void)
{
    collect_finished_sounds();
    collect_sound_duplicates();
}

void SndPause(void *handle)
{
    if (direct_sound_ready) {
        BufferSlot *slot;
        collect_finished_sounds();
        slot = handle;
        if (slot->flags & SLOT_PAUSED)
            return;
        if (!(slot->flags & SLOT_ACTIVE))
            return;
        if (slot->buffer)
            slot->buffer->vt->Stop(slot->buffer);
        slot->flags |= SLOT_PAUSED;
    }
}

void SndResume(void *handle)
{
    BufferSlot *slot;
    if (!direct_sound_ready)
        return;
    slot = handle;
    if (slot->flags & SLOT_PAUSED) {
        DWORD flags = (slot->flags & SLOT_LOOP) ? DSB_LOOPING : 0;
        if (slot->buffer)
            slot->buffer->vt->Play(slot->buffer, 0, 0, flags);
        slot->flags &= ~SLOT_PAUSED;
    }
}

void *SndLoad(void *samples, int bytes, int bits, int channels, int rate, int align, int volume)
{
    BufferSlot *slot;
    if (!direct_sound_ready)
        return 0;
    slot = alloc_sound_buffer();
    if (!slot)
        return 0;
    slot->samples = samples;
    slot->bytes = bytes;
    slot->bits = bits;
    slot->channels = channels;
    slot->rate = rate;
    slot->align = align;
    create_sample_buffer(slot, 0);
    return slot;
}

void SndUnLoad(void *handle)
{
    BufferSlot *slot = handle;
    if (direct_sound_ready) {
        collect_sound_duplicates();
        release_sound_buffer(slot);
        slot->flags = 0;
    }
}
