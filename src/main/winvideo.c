/* Inferred path main/winvideo.c from the PC function group. */
#include "menu.h"
#include "video.h"
#include "ddraw_surface.h"
extern long video_left, video_top, previous_video_left, previous_video_top;
extern Surface *primary_surface, *back_surface, *render_target;
extern int double_buffered;
#include "state.h"
/* Two screen positions, each an x, y pair. */
typedef struct { long x, y; } ScreenPos;
#define VIDEO_POS (*(ScreenPos *)&video_left)
#define PREVIOUS_VIDEO_POS (*(ScreenPos *)&previous_video_left)
#include "palette_win32.h"
extern RGBQUAD palette_rgb[256];
void move_video_view(long left, long top, long previous_left, long previous_top)
{
    BltFx fx;
    RECT rect;
    long min_left, strip_width;

    if (primary_surface->lpVtbl->IsLost(primary_surface) == DDERR_SURFACELOST)
        primary_surface->lpVtbl->Restore(primary_surface);

    fx.size = sizeof(fx);
    fx.fill_color = 0;
    min_left = VIDEO_POS.x;
    if (VIDEO_POS.x < PREVIOUS_VIDEO_POS.x) {
        rect.left = VIDEO_POS.x + 600;
        rect.right = PREVIOUS_VIDEO_POS.x + 601;
        rect.top = VIDEO_POS.y;
        rect.bottom = VIDEO_POS.y + 360;
        strip_width = rect.right - rect.left;
        render_target->lpVtbl->Blt(render_target, &rect, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
    } else if (VIDEO_POS.x > PREVIOUS_VIDEO_POS.x) {
        min_left = PREVIOUS_VIDEO_POS.x;
        rect.left = PREVIOUS_VIDEO_POS.x - 1;
        rect.right = VIDEO_POS.x;
        rect.top = VIDEO_POS.y;
        rect.bottom = VIDEO_POS.y + 360;
        strip_width = rect.right - rect.left;
        render_target->lpVtbl->Blt(render_target, &rect, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
    } else {
        strip_width = 0;
    }

    strip_width += 600;
    if (PREVIOUS_VIDEO_POS.y > VIDEO_POS.y) {
        rect.left = min_left;
        rect.right = min_left + strip_width;
        rect.top = VIDEO_POS.y + 360;
        rect.bottom = PREVIOUS_VIDEO_POS.y + 361;
        render_target->lpVtbl->Blt(render_target, &rect, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
    } else if (PREVIOUS_VIDEO_POS.y < VIDEO_POS.y) {
        rect.left = min_left;
        rect.right = min_left + strip_width;
        rect.top = PREVIOUS_VIDEO_POS.y - 1;
        rect.bottom = VIDEO_POS.y;
        render_target->lpVtbl->Blt(render_target, &rect, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
    }
    if (GAME_STATE.double_buffer)
        primary_surface->lpVtbl->Flip(primary_surface, 0, DDFLIP_WAIT);
    PREVIOUS_VIDEO_POS.y = previous_top;
    VIDEO_POS.x = left;
    VIDEO_POS.y = top;
    PREVIOUS_VIDEO_POS.x = previous_left;
}

void end_frame(void)
{
    previous_video_left = video_left;
    previous_video_top = video_top;
    video_left = 20;
    video_top = 60;
    if (primary_surface->lpVtbl->IsLost(primary_surface) == DDERR_SURFACELOST)
        primary_surface->lpVtbl->Restore(primary_surface);
    if (double_buffered)
        primary_surface->lpVtbl->Flip(primary_surface, 0, DDFLIP_WAIT);
}

/* The inner conversion loops in the retail body have evidence of assembly. */
/* UNRESOLVED: shape */ void present_indexed_frame(const byte *bitmap)
{
    SurfaceDesc desc;
    const byte *src;
    unsigned short *dest;
    int pitch, row;
    unsigned column;

    previous_video_left = video_left;
    previous_video_top = video_top;
    video_left = 20;
    video_top = 60;
    if (primary_surface->lpVtbl->IsLost(primary_surface) == DDERR_SURFACELOST)
        primary_surface->lpVtbl->Restore(primary_surface);

    desc.size = sizeof(desc);
    if (render_target->lpVtbl->Lock(render_target, 0, &desc, DDLOCK_WAIT, 0))
        return;
    src = bitmap;
    dest = desc.pixels;
    pitch = desc.pitch >> 1;
    for (row = 0; row < 480; ++row) {
        for (column = 640; column != 0;) {
            unsigned short first, second;
            column -= 2;
            first = palette_remap[src[column]];
            second = palette_remap[src[column + 1]];
            dest[column] = first;
            dest[column + 1] = second;
        }
        src += 640;
        dest += pitch;
    }
    render_target->lpVtbl->Unlock(render_target, 0);

    if (double_buffered) {
        primary_surface->lpVtbl->Flip(primary_surface, 0, DDFLIP_WAIT);
        desc.size = sizeof(desc);
        if (back_surface->lpVtbl->Lock(back_surface, 0, &desc, DDLOCK_WAIT, 0))
            return;
        src = bitmap;
        dest = desc.pixels;
        pitch = desc.pitch >> 1;
        for (row = 0; row < 480; ++row) {
            for (column = 640; column != 0;) {
                unsigned short first, second;
                column -= 2;
                first = palette_remap[src[column]];
                second = palette_remap[src[column + 1]];
                dest[column] = first;
                dest[column + 1] = second;
            }
            src += 640;
            dest += pitch;
        }
        back_surface->lpVtbl->Unlock(back_surface, 0);
    }
}
void clearVideo(void)
{
    BltFx fx;
    if (primary_surface->lpVtbl->IsLost(primary_surface) == DDERR_SURFACELOST)
        primary_surface->lpVtbl->Restore(primary_surface);
    fx.size = sizeof(fx);
    fx.fill_color = 0;
    render_target->lpVtbl->Blt(render_target, 0, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
    if (double_buffered) {
        primary_surface->lpVtbl->Flip(primary_surface, 0, DDFLIP_WAIT);
        fx.size = sizeof(fx);
        fx.fill_color = 0;
        back_surface->lpVtbl->Blt(back_surface, 0, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
    }
}
void start_frame(void)
{
    BltFx fx;
    RECT rect;
    rect.left = video_left;
    rect.top = video_top;
    rect.right = rect.left + 600;
    rect.bottom = rect.top + 360;
    fx.size = sizeof(fx);
    fx.fill_color = (palette_rgb[0].rgbRed << 16) | (palette_rgb[0].rgbGreen << 8) | palette_rgb[0].rgbBlue;
    render_target->lpVtbl->Blt(render_target, &rect, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
}
void clear_frame_color(void)
{
    BltFx fx;
    RECT rect;
    rect.left = video_left;
    rect.top = video_top;
    rect.right = rect.left + 600;
    rect.bottom = rect.top + 360;
    fx.size = sizeof(fx);
    fx.fill_color = (palette_rgb[16].rgbRed << 16) | (palette_rgb[16].rgbGreen << 8) | palette_rgb[16].rgbBlue;
    render_target->lpVtbl->Blt(render_target, &rect, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
}
/* UNRESOLVED: shape */
void showBitmap(byte *src)
{
    unsigned short *frame, *dest;
    int pitch, row, group;
    lockFrame(&frame, &pitch);
    pitch >>= 1;
    dest = frame;
    pitch -= 600;
    for (row = 0; row < 360; ++row) {
        for (group = 0; group < 150; ++group) {
            unsigned short first = palette_remap[src[0]];
            unsigned short second = palette_remap[src[1]];
            unsigned short third = palette_remap[src[2]];
            unsigned short fourth = palette_remap[src[3]];
            dest[0] = first;
            dest[1] = second;
            dest[2] = third;
            dest[3] = fourth;
            src += 4;
            dest += 4;
        }
        dest += pitch;
    }
    unlockFrame();
}
/* UNRESOLVED: shape */
void expand_video_pixels(unsigned short *dest, const byte *src, unsigned count)
{
    while (count >= 4) {
        unsigned short first = palette_remap[src[0]];
        unsigned short second = palette_remap[src[1]];
        unsigned short third = palette_remap[src[2]];
        unsigned short fourth = palette_remap[src[3]];
        dest[0] = first;
        dest[1] = second;
        dest[2] = third;
        dest[3] = fourth;
        src += 4;
        dest += 4;
        count -= 4;
    }
    while (count--)
        *dest++ = palette_remap[*src++];
}

void draw_palette_span(unsigned short *dest, int color, int count)
{
    unsigned short value = palette_remap[color];
    while (count-- > 0)
        *dest++ = value;
}

void draw_video_rows(int offset, int width, int height)
{
    struct {
        int pitch;
        unsigned short *dest;
    } frame;
    lockFrame(&frame.dest, &frame.pitch);
    frame.pitch >>= 1;
    frame.dest += (offset / 600) * frame.pitch + offset % 600;
    while (height-- > 0) {
        draw_palette_span(frame.dest, 16, width);
        frame.dest += frame.pitch;
    }
}
