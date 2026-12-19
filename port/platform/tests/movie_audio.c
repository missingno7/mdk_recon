#include "game/movie/mve_internal.h"
#include "game/movie/mve_player.h"
#include <SDL3/SDL_timer.h>
#undef NDEBUG
#include <assert.h>

IDirectSound *movie_audio_device(void);

void test_movie_audio(void)
{
    MovieWaveFormat format = {.channels = 2, .samplesPerSecond = 22050, .bitsPerSample = 16};
    MovieSoundDesc desc = {.bufferBytes = 44100, .format = &format};
    MovieSoundCaps caps = {0};
    IDirectSound *device = movie_audio_device();
    IDirectSoundBuffer *sound;
    assert(device && !device->lpVtbl->CreateSoundBuffer(device, &desc, &sound, NULL));
    const MovieSoundBufferVtable *ops = sound->lpVtbl;
    assert(!ops->GetCaps(sound, &caps) && caps.bufferBytes == desc.bufferBytes);
    DWORD play, write, flags, first, second;
    void *a, *b;
    assert(!ops->Lock(sound, desc.bufferBytes - 8, 24, &a, &first, &b, &second, 0));
    assert(a && b && first == 8 && second == 16);
    assert(!ops->Unlock(sound, a, first, b, second));
    assert(!ops->SetCurrentPosition(sound, 100));
    assert(!ops->GetCurrentPosition(sound, &play, &write) && play == 100);
    assert(!ops->Play(sound, 0, 0, DSBPLAY_LOOPING));
    assert(!ops->GetStatus(sound, &flags) && (flags & DSBSTATUS_PLAYING));
    for (int i = 0; i < 100 && play == 100; ++i) {
        SDL_Delay(10);
        assert(!ops->GetCurrentPosition(sound, &play, &write));
    }
    assert(play != 100 && play < desc.bufferBytes);
    assert(!ops->Stop(sound));
    assert(!ops->GetStatus(sound, &flags) && !(flags & DSBSTATUS_PLAYING));
    ops->Release(sound);
}
