#include "backend.h"
#include <math.h>

enum { SOUND_SLOT_COUNT = 256, MIX_RATE = 48000 };
typedef struct BufferSlot {
    float *samples;
    int frames, rate;
    bool duplicate, active, playing, paused, loop;
    double position, step;
    float gain, left, right;
    struct s3d *sound;
} BufferSlot;

static BufferSlot sound_buffers[SOUND_SLOT_COUNT];
static SDL_AudioStream *output;
int direct_sound_ready;
extern void SOUND_FinishedCallback(struct s3d *);

static BufferSlot *alloc_sound_buffer(void)
{
    for (int i = 0; i < SOUND_SLOT_COUNT; ++i)
        if (!sound_buffers[i].samples)
            return &sound_buffers[i];
    return NULL;
}

/* SDL calls this with the stream locked. Only the game thread invokes
 * SOUND_FinishedCallback, when it collects stopped voices. */
static void SDLCALL mix(void *unused, SDL_AudioStream *stream, int additional, int total)
{
    float block[512 * 2];
    (void)unused;
    (void)total;
    while (additional > 0) {
        int bytes = SDL_min(additional, (int)sizeof block);
        SDL_zeroa(block);
        for (int i = 0; i < SOUND_SLOT_COUNT; ++i) {
            BufferSlot *slot = &sound_buffers[i];
            if (!slot->playing || slot->paused)
                continue;
            for (int j = 0; j < bytes / 8; ++j) {
                int a = (int)slot->position;
                int b = a + 1;
                if (b == slot->frames)
                    b = slot->loop ? 0 : a;
                float t = (float)(slot->position - a);
                const float *p = slot->samples + 2 * a;
                const float *q = slot->samples + 2 * b;
                block[2*j] += (p[0] + (q[0] - p[0]) * t) * slot->gain * slot->left;
                block[2*j+1] += (p[1] + (q[1] - p[1]) * t) * slot->gain * slot->right;
                slot->position += slot->step;
                if (slot->position >= slot->frames) {
                    if (!slot->loop) {
                        slot->playing = false;
                        break;
                    }
                    slot->position = fmod(slot->position, slot->frames);
                }
            }
        }
        SDL_PutAudioStreamData(stream, block, bytes);
        additional -= bytes;
    }
}

int SndInit(void)
{
    SDL_AudioSpec spec = {SDL_AUDIO_F32, 2, MIX_RATE};
    if (output || !SDL_InitSubSystem(SDL_INIT_AUDIO))
        return 0;
    output = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &spec, mix, NULL);
    if (!output || !SDL_ResumeAudioStreamDevice(output)) {
        if (output)
            SDL_DestroyAudioStream(output);
        output = NULL;
        SDL_QuitSubSystem(SDL_INIT_AUDIO);
        return 0;
    }
    direct_sound_ready = 1;
    return 1;
}

void SndExit(void)
{
    if (!output)
        return;
    SDL_DestroyAudioStream(output);
    output = NULL;
    direct_sound_ready = 0;
    for (int i = 0; i < SOUND_SLOT_COUNT; ++i)
        if (!sound_buffers[i].duplicate)
            SDL_free(sound_buffers[i].samples);
    SDL_zeroa(sound_buffers);
    SDL_QuitSubSystem(SDL_INIT_AUDIO);
}

void *SndLoad(void *samples, int bytes, int bits, int channels, int rate, int align, int volume)
{
    (void)volume;
    if (!output || !samples || bytes <= 0 || rate <= 0 || (bits != 8 && bits != 16) ||
        (channels != 1 && channels != 2) || align != channels * bits / 8 || bytes % align)
        return NULL;
    BufferSlot *slot = alloc_sound_buffer();
    SDL_AudioSpec src = {bits == 8 ? SDL_AUDIO_U8 : SDL_AUDIO_S16LE, channels, rate};
    SDL_AudioSpec dest = {SDL_AUDIO_F32, 2, rate};
    Uint8 *converted;
    int length;
    if (!slot || !SDL_ConvertAudioSamples(&src, samples, bytes, &dest, &converted, &length))
        return NULL;
    slot->samples = (float *)converted;
    slot->frames = length / 8;
    slot->rate = rate;
    return slot;
}

static float volume_gain(int volume)
{
    int level = (int)(volume * (2500.0 / 32767.0)) - 2500;
    return powf(10.0f, level / 2000.0f);
}

static void set_pan(BufferSlot *slot, int pan)
{
    int level = (SDL_clamp(pan, -32768, 32767) * 10000) >> 15;
    slot->left = level > 0 ? powf(10.0f, -level / 2000.0f) : 1;
    slot->right = level < 0 ? powf(10.0f, level / 2000.0f) : 1;
}

void SndVolume(void *handle, int volume)
{
    BufferSlot *slot = handle;
    if (output && slot) {
        SDL_LockAudioStream(output);
        slot->gain = volume_gain(volume);
        SDL_UnlockAudioStream(output);
    }
}

void SndFrequency(void *handle, int rate)
{
    BufferSlot *slot = handle;
    if (output && slot) {
        SDL_LockAudioStream(output);
        slot->step = (rate > 0 ? rate : slot->rate) / (double)MIX_RATE;
        SDL_UnlockAudioStream(output);
    }
}

void SndPan(void *handle, int pan)
{
    if (output && handle) {
        SDL_LockAudioStream(output);
        set_pan(handle, pan);
        SDL_UnlockAudioStream(output);
    }
}

void SndPoll(void)
{
    if (!output)
        return;
    SDL_LockAudioStream(output);
    for (int i = 0; i < SOUND_SLOT_COUNT; ++i) {
        BufferSlot *slot = &sound_buffers[i];
        if (slot->active && !slot->playing) {
            SOUND_FinishedCallback(slot->sound);
            slot->active = false;
            if (slot->duplicate)
                SDL_zero(*slot);
        }
    }
    SDL_UnlockAudioStream(output);
}

void *SndPlay(void *handle, int volume, int rate, int pan, int loop, struct s3d *sound)
{
    BufferSlot *slot = handle;
    if (!output || !slot || !slot->samples)
        return NULL;
    SndPoll();
    SDL_LockAudioStream(output);
    if (slot->playing && !slot->paused) {
        BufferSlot *duplicate = alloc_sound_buffer();
        if (!duplicate) {
            SDL_UnlockAudioStream(output);
            return NULL;
        }
        *duplicate = *slot;
        duplicate->duplicate = true;
        slot = duplicate;
    } else if (slot->active) {
        SOUND_FinishedCallback(slot->sound);
    }
    slot->gain = volume_gain(volume);
    slot->step = (rate > 0 ? rate : slot->rate) / (double)MIX_RATE;
    set_pan(slot, pan);
    slot->position = 0;
    slot->sound = sound;
    slot->active = slot->playing = true;
    slot->paused = false;
    slot->loop = loop != 0;
    SDL_UnlockAudioStream(output);
    return slot;
}

void SndStop(void *handle)
{
    BufferSlot *slot = handle;
    if (output && slot) {
        SDL_LockAudioStream(output);
        slot->playing = slot->paused = false;
        SDL_UnlockAudioStream(output);
    }
}

void SndPause(void *handle)
{
    BufferSlot *slot = handle;
    if (output && slot) {
        SndPoll();
        SDL_LockAudioStream(output);
        slot->paused = slot->playing;
        SDL_UnlockAudioStream(output);
    }
}

void SndResume(void *handle)
{
    BufferSlot *slot = handle;
    if (output && slot) {
        SDL_LockAudioStream(output);
        slot->paused = false;
        SDL_UnlockAudioStream(output);
    }
}

void SndFree(void *handle)
{
    BufferSlot *sample = handle;
    if (!output || !sample || !sample->samples)
        return;
    SDL_LockAudioStream(output);
    float *data = sample->samples;
    for (int i = 0; i < SOUND_SLOT_COUNT; ++i) {
        BufferSlot *slot = &sound_buffers[i];
        if (slot->samples == data) {
            if (slot->active)
                SOUND_FinishedCallback(slot->sound);
            SDL_zero(*slot);
        }
    }
    SDL_UnlockAudioStream(output);
    SDL_free(data);
}
