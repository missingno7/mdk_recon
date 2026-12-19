#include "platform/backend.h"
#include "state.h"
#include "mouse.h"
#include "core/bni.h"
#include "core/files.h"
#include "core/picture.h"
#undef NDEBUG
#include <assert.h>

#include "config.h"

StateStruct quit_game;
ConfigStruct cddata;

static int completions;
void SOUND_FinishedCallback(struct s3d *snd)
{
    (void)snd;
    ++completions;
}

void test_movie_audio(void);

static void test_audio(void)
{
    byte data[160] = {128};
    assert(SndInit());
    test_movie_audio();
    void *sample = SndLoad(data, sizeof data, 8, 1, 8000, 1, 0);
    assert(sample);
    void *a = SndPlay(sample, 32767, 8000, 0, 1, NULL);
    void *b = SndPlay(sample, 16384, 4000, 0, 1, NULL);
    assert(a == sample && b && a != b);
    SndPause(a);
    SndPan(b, 8192);
    SndVolume(b, 4000);
    SndFrequency(b, 11025);
    SndStop(b);
    SndPoll();
    assert(completions == 1);
    SndResume(a);
    SndStop(a);
    SndPoll();
    assert(completions == 2);
    assert(SndPlay(sample, 32767, 8000, 0, 0, NULL));
    for (int i = 0; i < 100 && completions == 2; ++i) {
        SDL_Delay(10);
        SndPoll();
    }
    assert(completions == 3);
    SndFree(sample);
    SndExit();
}

static void test_screen(void)
{
    static byte image[640 * 480];
    byte palette[768] = {0};
    unsigned short *view;
    int pitch;
    palette[3] = 255;
    palette[49] = 255;
    write_palette(0, 256, palette);
    read_palette(palette);
    assert(palette[3] == 255 && palette_remap[1] == 0xf800);
    config.brightness = 1;
    write_palette(0, 1, palette);
    assert(palette_remap[0] == 0x1082);
    config.brightness = 0;
    set_palette_range(0, 1, palette);
    flush_palette();
    set_palette_effect(128, 128);
    assert(palette_effect.rgbGreen == 128 && palette_effect.rgbReserved == 255);
    start_screen_display();
    start_frame();
    lockFrame(&view, &pitch);
    assert(pitch == 1280 && view == screen_pixels() + 60 * 640 + 20);
    unlockFrame();
    clear_frame_color();
    assert(view[0] == 0x07e0 && view[-1] == 0);
    image[0] = image[600 * 360 - 1] = 1;
    showBitmap(image);
    assert(view[0] == 0xf800 && view[359 * 640 + 599] == 0xf800);
    move_video_view(16, 55, 20, 60);
    assert(!view[0] && video_left == 16);
    showBitmap(image);
    assert(screen_pixels()[55 * 640 + 16] == 0xf800);
    end_frame();
    assert(!screen_pixels()[55 * 640 + 16]);
    present_indexed_frame(image);
    assert(video_left == 20 && screen_pixels()[0] == 0xf800);
    clearVideo();
    assert(!screen_pixels()[0]);
}

static void test_menu(const char *root)
{
    MdkArchive archive;
    MdkPicture picture;
    char error[256];
    size_t size;
    assert(mdk_files_set_root(root, error, sizeof error));
    assert(mdk_bni_load(&archive, "MISC\\OPTIONS.BNI"));
    const byte *entry = mdk_bni_find(&archive, "MDKOPT", &size);
    assert(mdk_picture_parse(&picture, entry, size));
    assert(picture.width == 600 && picture.height == 360);
    clearVideo();
    write_palette(0, 256, (byte *)picture.palette);
    showBitmap((byte *)picture.pixels);
    end_frame();
    const unsigned short *pixels = screen_pixels();
    for (int y = 0; y < 480; ++y) {
        for (int x = 0; x < 640; ++x) {
            unsigned expected = 0;
            if (x >= 20 && x < 620 && y >= 60 && y < 420) {
                int index = picture.pixels[(y - 60) * 600 + x - 20];
                const byte *rgb = picture.palette + 3 * index;
                expected = (rgb[0] >> 3) * 2048 + (rgb[1] >> 2) * 32 + (rgb[2] >> 3);
            }
            assert(pixels[y * 640 + x] == expected);
        }
    }
    mdk_bni_free(&archive);
}

static void test_input(void)
{
    SDL_Event event = {0};
    int b, x, y, z;
    float axes[6];
    init_direct_input(NULL, game_window);
    pumpEvents();
    event.type = SDL_EVENT_KEY_DOWN;
    event.key.scancode = SDL_SCANCODE_UP;
    assert(SDL_PushEvent(&event));
    poll_keyboard();
    assert(key_bits->down[3] == 128);
    event.type = SDL_EVENT_KEY_UP;
    assert(SDL_PushEvent(&event));
    poll_keyboard();
    assert(!key_bits->down[3] && key_bits->pressed[3] == 128);
    /* In play the mouse gives relative motion. */
    GAME_STATE.game_state = 3;
    event.type = SDL_EVENT_MOUSE_MOTION;
    event.motion.xrel = 7;
    event.motion.yrel = -4;
    assert(SDL_PushEvent(&event));
    event.type = SDL_EVENT_MOUSE_BUTTON_DOWN;
    event.button.button = SDL_BUTTON_RIGHT;
    assert(SDL_PushEvent(&event));
    sample_mouse(&b, &x, &y, &z);
    assert(b == 2 && x == 7 && y == -4);
    sample_mouse(&b, &x, &y, &z);
    assert(b == 2 && !x && !y && !z);
    SDL_zero(event);
    event.type = SDL_EVENT_MOUSE_WHEEL;
    event.wheel.y = -1;
    assert(SDL_PushEvent(&event));
    sample_mouse(&b, &x, &y, &z);
    assert(z == -120);
    /* In menus the game's pointer follows the system cursor. */
    if (di_mouse_acquired) {
        int w, h;
        GAME_STATE.game_state = 0;
        sample_mouse(&b, &x, &y, &z);
        mouse.pointer_x = mouse.pointer_y = 0;
        SDL_GetWindowSize(game_window, &w, &h);
        SDL_zero(event);
        event.type = SDL_EVENT_MOUSE_MOTION;
        event.motion.x = w / 2.0f;
        event.motion.y = h / 2.0f;
        assert(SDL_PushEvent(&event));
        sample_mouse(&b, &x, &y, &z);
        assert(x == 320 - video_left && y == 240 - video_top);
    }
    joystick_caps(&b, &x);
    if (!b && !x) {
        SDL_VirtualJoystickDesc desc;
        SDL_INIT_INTERFACE(&desc);
        desc.type = SDL_JOYSTICK_TYPE_GAMEPAD;
        desc.naxes = 6;
        desc.nbuttons = 12;
        SDL_JoystickID id = SDL_AttachVirtualJoystick(&desc);
        assert(id);
        SDL_Joystick *stick = SDL_OpenJoystick(id);
        assert(stick);
        joystick_caps(&b, &x);
        assert(b >= 1 && x >= 2);
        assert(SDL_SetJoystickVirtualButton(stick, 0, true));
        assert(SDL_SetJoystickVirtualAxis(stick, 0, 32767));
        assert(SDL_SetJoystickVirtualAxis(stick, 1, 2000));
        sample_joystick(3, axes, &b);
        assert((b & 1) && axes[0] == 1 && axes[1] == 0);
        SDL_CloseJoystick(stick);
        assert(SDL_DetachVirtualJoystick(id));
    }
    sample_joystick(0, axes, &b);
    for (int i = 0; i < 6; ++i)
        assert(!axes[i]);
    shutdown_direct_input();
}

void test_render(void);
void test_options(void);
void test_video_options(void);

int main(int argc, char **argv)
{
    SDL_Event event = {0};
    unsigned long before = time_ms();
    test_video_options();
    mdk_platform_headless(1);
    assert(init_window(NULL, NULL, "", 0));
    assert(game_window && window_active);
    test_input();
    test_screen();
    test_audio();
    test_render();
    test_options();
    if (argc > 1)
        test_menu(argv[1]);
    wait_palette();
    SDL_Delay(2);
    assert(time_ms() != before);
    event.type = SDL_EVENT_QUIT;
    assert(SDL_PushEvent(&event));
    pumpEvents();
    assert(GAME_STATE.quit_game);
    close_window();
    assert(!game_window && !window_active);
    return 0;
}
