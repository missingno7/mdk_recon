/* Inferred path main/winvideo.c from the PC function group. */
#include "menu.h"
#include "video.h"
#include "ddraw_surface.h"
int video_left = VIEW_LEFT, video_top = VIEW_TOP;
int previous_video_left = VIEW_LEFT, previous_video_top = VIEW_TOP;
extern Surface *primary_surface, *back_surface, *render_target;
#include "fields.h"
#include "state.h"
#include "inasm_pc.h"
/* Each position assumes its top coordinate immediately follows its left coordinate. */
typedef struct { int x, y; } ScreenPos;
#define VIDEO_POS (*(ScreenPos *)&video_left)
#define PREVIOUS_VIDEO_POS (*(ScreenPos *)&previous_video_left)
#include "palette_win32.h"

#define PAGE_HEIGHT 480
#define PAGE_WIDTH 640

extern RGBQUAD palette_rgb[256];
/* The two previous view positions identify the borders to clear on each page of the flip chain. */
void move_video_view(long left, long top, long previous_left, long previous_top)
{
    BltFx fx;
    RECT rect;
    long min_left, strip_width;

    if (primary_surface->lpVtbl->IsLost(primary_surface) == DDERR_SURFACELOST)
        primary_surface->lpVtbl->Restore(primary_surface);

    /* Only the descriptor fields required by the requested DirectDraw operation are initialized. */
    fx.size = sizeof(fx);
    fx.fill_color = 0;
    min_left = VIDEO_POS.x;
    if (VIDEO_POS.x < PREVIOUS_VIDEO_POS.x) {
        rect.left = VIDEO_POS.x + VIEW_WIDTH_PIXELS;
        rect.right = PREVIOUS_VIDEO_POS.x + 601;
        rect.top = VIDEO_POS.y;
        rect.bottom = VIDEO_POS.y + VIEW_HEIGHT_PIXELS;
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
    video_left = VIEW_LEFT;
    video_top = VIEW_TOP;
    if (primary_surface->lpVtbl->IsLost(primary_surface) == DDERR_SURFACELOST)
        primary_surface->lpVtbl->Restore(primary_surface);
    if (GAME_STATE.double_buffer)
        primary_surface->lpVtbl->Flip(primary_surface, 0, DDFLIP_WAIT);
}

void present_indexed_frame(const byte *bitmap)
{
    SurfaceDesc desc;
    int pitch, row;
    const byte *src;
    unsigned short *dest;

    previous_video_left = video_left;
    previous_video_top = video_top;
    video_left = VIEW_LEFT;
    video_top = VIEW_TOP;
    if (primary_surface->lpVtbl->IsLost(primary_surface) == DDERR_SURFACELOST)
        primary_surface->lpVtbl->Restore(primary_surface);

    desc.size = sizeof(desc);
    if (render_target->lpVtbl->Lock(render_target, 0, &desc, DDLOCK_WAIT, 0))
        return;
    src = bitmap;
    dest = desc.pixels;
    pitch = desc.pitch >> 1;
    for (row = 0; row < PAGE_HEIGHT; ++row) {
        inasm_remap_row(dest, src, PAGE_WIDTH, palette_remap);
        src += PAGE_WIDTH;
        dest += pitch;
    }
    render_target->lpVtbl->Unlock(render_target, 0);

    if (FIELD(double_buffered)) {
        primary_surface->lpVtbl->Flip(primary_surface, 0, DDFLIP_WAIT);
        desc.size = sizeof(desc);
        if (back_surface->lpVtbl->Lock(back_surface, 0, &desc, DDLOCK_WAIT, 0))
            return;
        src = bitmap;
        dest = desc.pixels;
        pitch = desc.pitch >> 1;
        for (row = 0; row < PAGE_HEIGHT; ++row) {
            inasm_remap_row(dest, src, PAGE_WIDTH, palette_remap);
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
    if (GAME_STATE.double_buffer) {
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
    rect.right = rect.left + VIEW_WIDTH_PIXELS;
    rect.bottom = rect.top + VIEW_HEIGHT_PIXELS;
    fx.size = sizeof(fx);
    /* The original passes a 24-bit palette colour to the 16-bit fill. */
    fx.fill_color = (palette_rgb[0].rgbRed << 16) | (palette_rgb[0].rgbGreen << 8) | palette_rgb[0].rgbBlue;
    render_target->lpVtbl->Blt(render_target, &rect, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
}
void clear_frame_color(void)
{
    BltFx fx;
    RECT rect;
    rect.left = video_left;
    rect.top = video_top;
    rect.right = rect.left + VIEW_WIDTH_PIXELS;
    rect.bottom = rect.top + VIEW_HEIGHT_PIXELS;
    fx.size = sizeof(fx);
    /* Palette entry 16 supplies the clear colour. */
    fx.fill_color = (palette_rgb[16].rgbRed << 16) | (palette_rgb[16].rgbGreen << 8) | palette_rgb[16].rgbBlue;
    render_target->lpVtbl->Blt(render_target, &rect, 0, 0, DDBLT_WAIT | DDBLT_COLORFILL, &fx);
}
void showBitmap(byte *src)
{
    unsigned short *frame;
    int pitch;

    lockFrame(&frame, &pitch);
    pitch >>= 1;
    inasm_remap_frame(frame, src, palette_remap, pitch * 2 - 1200);
    unlockFrame();
}
void expand_video_pixels(unsigned short *dest, const byte *src, unsigned count)
{
    inasm_remap_pixels(dest, src, palette_remap, count);
}

void draw_palette_span(unsigned short *dest, int color, int count)
{
    unsigned short value = palette_remap[color];
    while (count-- > 0)
        *dest++ = value;
}

/* This unused original routine locks the frame without unlocking it. */
void draw_video_rows(int offset, int width, int height)
{
    /* The original local layout keeps pitch and destination together in that order. */
    struct {
        int pitch;
        unsigned short *dest;
    } frame;
    lockFrame(&frame.dest, &frame.pitch);
    frame.pitch >>= 1;
    frame.dest += (offset / VIEW_WIDTH_PIXELS) * frame.pitch + offset % VIEW_WIDTH_PIXELS;
    while (height-- > 0) {
        draw_palette_span(frame.dest, 16, width);
        frame.dest += frame.pitch;
    }
}
