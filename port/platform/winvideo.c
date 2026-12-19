#include "backend.h"
#include "gl.h"
#include <string.h>

int video_left = 20, video_top = 60;
int previous_video_left = 20, previous_video_top = 60;

void move_video_view(long left, long top, long previous_left, long previous_top)
{
    present_screen();
    /* Screen shake must never expose pixels from an earlier frame. */
    memset(screen_pixels(), 0, 640 * 480 * sizeof(unsigned short));
    previous_video_top = (int)previous_top;
    video_left = (int)SDL_clamp(left, 0, 40);
    video_top = (int)SDL_clamp(top, 0, 120);
    previous_video_left = (int)previous_left;
}

void end_frame(void)
{
    previous_video_left = video_left;
    previous_video_top = video_top;
    video_left = 20;
    video_top = 60;
    present_screen();
    if (previous_video_left != video_left || previous_video_top != video_top)
        memset(screen_pixels(), 0, 640 * 480 * sizeof(unsigned short));
}

void present_indexed_frame(const byte *bitmap)
{
    gl_repaint(true);
    previous_video_left = video_left;
    previous_video_top = video_top;
    video_left = 20;
    video_top = 60;
    expand_video_pixels(screen_pixels(), bitmap, 640 * 480);
    present_screen();
}

void clearVideo(void)
{
    gl_repaint(false);
    memset(screen_pixels(), 0, 640 * 480 * sizeof(unsigned short));
    present_screen();
}

static void fill_view(int color)
{
    unsigned short *pixels;
    int pitch;
    lockFrame(&pixels, &pitch);
    for (int y = 0; y < 360; ++y)
        draw_palette_span(pixels + y * (pitch / 2), color, 600);
    unlockFrame();
}

void start_frame(void)
{
    gl_repaint(false);
    memset(screen_pixels(), 0, 640 * 480 * sizeof(unsigned short));
    fill_view(0);
}

void clear_frame_color(void)
{
    gl_repaint(false);
    fill_view(16);
}

void showBitmap(byte *src)
{
    gl_repaint(false);
    unsigned short *frame;
    int pitch;
    lockFrame(&frame, &pitch);
    for (int row = 0; row < 360; ++row)
        expand_video_pixels(frame + row * (pitch / 2), src + row * 600, 600);
    unlockFrame();
}

void expand_video_pixels(unsigned short *dest, const byte *src, unsigned count)
{
    while (count--)
        *dest++ = palette_remap[*src++];
}

void draw_palette_span(unsigned short *dest, int color, int count)
{
    unsigned short value = palette_remap[color];
    while (count-- > 0)
        *dest++ = value;
}
