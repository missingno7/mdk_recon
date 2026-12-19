/* MVE writes decoded PCM into a looping buffer and polls its play cursor.
 * The SDL stream lock protects both the cursor and the two writable spans. */
#include "game/movie/mve_internal.h"
#include "game/movie/mve_player.h"
#include <SDL3/SDL_audio.h>
#include <stdlib.h>
#include <string.h>

extern int direct_sound_ready;

typedef struct {
    IDirectSoundBuffer base;
    SDL_AudioStream *stream;
    DWORD size, cursor;
    byte pcm[];
} MovieAudio;

static void SDLCALL fill(void *userdata, SDL_AudioStream *stream, int additional, int total)
{
    MovieAudio *buffer = userdata;
    (void)total;
    while (additional > 0) {
        DWORD n = SDL_min((DWORD)additional, buffer->size - buffer->cursor);
        if (!SDL_PutAudioStreamData(stream, buffer->pcm + buffer->cursor, (int)n))
            break;
        buffer->cursor = (buffer->cursor + n) % buffer->size;
        additional -= (int)n;
    }
}

static DWORD release(IDirectSoundBuffer *base)
{
    MovieAudio *buffer = (MovieAudio *)base;
    SDL_DestroyAudioStream(buffer->stream);
    free(buffer);
    return 0;
}

static HRESULT caps(IDirectSoundBuffer *base, MovieSoundCaps *out)
{
    out->bufferBytes = ((MovieAudio *)base)->size;
    return 0;
}

static HRESULT position(IDirectSoundBuffer *base, DWORD *play, DWORD *write)
{
    MovieAudio *buffer = (MovieAudio *)base;
    if (!SDL_LockAudioStream(buffer->stream))
        return -1;
    *play = *write = buffer->cursor;
    SDL_UnlockAudioStream(buffer->stream);
    return 0;
}

static HRESULT status(IDirectSoundBuffer *base, DWORD *flags)
{
    MovieAudio *buffer = (MovieAudio *)base;
    *flags = SDL_AudioStreamDevicePaused(buffer->stream) ? 0 : DSBSTATUS_PLAYING;
    return 0;
}

static HRESULT lock(IDirectSoundBuffer *base, DWORD start, DWORD bytes,
                    void **a, DWORD *na, void **b, DWORD *nb, DWORD flags)
{
    MovieAudio *buffer = (MovieAudio *)base;
    (void)flags;
    if (start >= buffer->size || bytes > buffer->size || !SDL_LockAudioStream(buffer->stream))
        return -1;
    *a = buffer->pcm + start;
    *na = SDL_min(bytes, buffer->size - start);
    *nb = bytes - *na;
    *b = *nb ? buffer->pcm : NULL;
    return 0;
}

static HRESULT unlock(IDirectSoundBuffer *base, void *a, DWORD na, void *b, DWORD nb)
{
    (void)a;
    (void)na;
    (void)b;
    (void)nb;
    return SDL_UnlockAudioStream(((MovieAudio *)base)->stream) ? 0 : -1;
}

static HRESULT play(IDirectSoundBuffer *base, DWORD reserved, DWORD priority, DWORD flags)
{
    (void)reserved;
    (void)priority;
    (void)flags;
    return SDL_ResumeAudioStreamDevice(((MovieAudio *)base)->stream) ? 0 : -1;
}

static HRESULT seek(IDirectSoundBuffer *base, DWORD start)
{
    MovieAudio *buffer = (MovieAudio *)base;
    if (start >= buffer->size || !SDL_LockAudioStream(buffer->stream))
        return -1;
    SDL_ClearAudioStream(buffer->stream);
    buffer->cursor = start;
    SDL_UnlockAudioStream(buffer->stream);
    return 0;
}

static HRESULT stop(IDirectSoundBuffer *base)
{
    return SDL_PauseAudioStreamDevice(((MovieAudio *)base)->stream) ? 0 : -1;
}

static HRESULT create(IDirectSound *sound, MovieSoundDesc *desc, IDirectSoundBuffer **out, void *owner)
{
    static const MovieSoundBufferVtable ops = {
        .Release = release, .GetCaps = caps, .GetCurrentPosition = position,
        .GetStatus = status, .Lock = lock, .Unlock = unlock, .Play = play,
        .SetCurrentPosition = seek, .Stop = stop
    };
    (void)sound;
    (void)owner;
    const MovieWaveFormat *format = desc->format;
    SDL_AudioSpec spec = {format->bitsPerSample == 16 ? SDL_AUDIO_S16LE : SDL_AUDIO_U8,
                          format->channels, (int)format->samplesPerSecond};
    if (!desc->bufferBytes)
        return -1;
    MovieAudio *buffer = malloc(sizeof *buffer + desc->bufferBytes);
    if (!buffer)
        return -1;
    buffer->base.lpVtbl = &ops;
    buffer->size = desc->bufferBytes;
    buffer->cursor = 0;
    memset(buffer->pcm, spec.format == SDL_AUDIO_U8 ? 128 : 0, buffer->size);
    buffer->stream = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &spec, fill, buffer);
    if (!buffer->stream) {
        free(buffer);
        return -1;
    }
    *out = &buffer->base;
    return 0;
}

IDirectSound *movie_audio_device(void)
{
    static const MovieSoundVtable ops = {.CreateSoundBuffer = create};
    static IDirectSound device = {&ops};
    return direct_sound_ready ? &device : NULL;
}
