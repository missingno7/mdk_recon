/* Inferred path main/ddraw.c from the PC function group. */
#include <stdio.h>
#include <string.h>
#include "mdk.h"
#include "menu.h"
#include "ddraw_pc.h"

enum { MAX_DRAW_DRIVERS = 8, DRIVER_NAME_LENGTH = 128 };

#pragma pack(1)
typedef struct {
    DrawGUID *guid;
    DrawGUID saved_guid;
    char description[DRIVER_NAME_LENGTH], name[DRIVER_NAME_LENGTH];
} DrawDriver;
#pragma pack()

extern const DrawGUID IID_IDirectDraw2;
extern HWND main_window;
extern int windowed_mode, use_default_driver, double_buffered;
extern int video_left, video_top;
extern void *text_font;
extern char video_error_message[];
extern unsigned pack_rgb565(byte, byte, byte);
extern unsigned pack_rgb555(byte, byte, byte);
extern unsigned (*pack_color)(byte, byte, byte);

DirectDraw *direct_draw = NULL;
DirectDraw2 *direct_draw2 = NULL;
Surface *primary_surface = NULL;
Surface *back_surface = NULL;
Surface *render_target = NULL;
DrawPalette *direct_draw_palette = NULL;
static int frame_locked = 0;

static DrawDriver draw_drivers[MAX_DRAW_DRIVERS];
unsigned red_mask_16;
static DrawCaps dd_hardware_caps;
unsigned green_mask_16;
static DrawCaps dd_software_caps;
static SurfaceDesc frame_desc;
static int dd_driver_count;

void start_screen_display(void)
{
}

void stop_screen_display(void)
{
}
/* UNRESOLVED: unproved relocation targets */
static int WINAPI enumerate_draw_driver(DrawGUID *guid, char *description,
                                       char *name, void *context)
{
    HRESULT status;

    if (dd_driver_count >= MAX_DRAW_DRIVERS)
        return 1;
    if (guid) {
        if (DirectDrawCreate(guid, &direct_draw, NULL))
            return 1;
        memset(&dd_hardware_caps, 0, sizeof dd_hardware_caps);
        memset(&dd_software_caps, 0, sizeof dd_software_caps);
        dd_software_caps.dwSize = dd_hardware_caps.dwSize = sizeof dd_hardware_caps;
        status = direct_draw->lpVtbl->GetCaps(direct_draw, &dd_hardware_caps, &dd_software_caps);
        direct_draw->lpVtbl->Release(direct_draw);
        direct_draw = NULL;
        if (status || (dd_hardware_caps.dwCaps & DDCAPS_NOHARDWARE))
            return 1;
        draw_drivers[dd_driver_count].guid = &draw_drivers[dd_driver_count].saved_guid;
        memcpy(draw_drivers[dd_driver_count].guid, guid, sizeof *guid);
    } else {
        draw_drivers[dd_driver_count].guid = NULL;
    }
    strcpy(draw_drivers[dd_driver_count].description, description);
    strcpy(draw_drivers[dd_driver_count].name, name);
    ++dd_driver_count;
    return 1;
}
/* UNRESOLVED: same-size */
int init_direct_draw(void)
{
    SurfaceDesc desc;
    PixelFormat pixel_format;
    SurfaceCaps caps;
    DrawDriver *driver;
    int i;
    HRESULT status;

    dd_driver_count = 0;
    DirectDrawEnumerateA(enumerate_draw_driver, NULL);
    driver = draw_drivers;
    if (use_default_driver)
        driver->guid = NULL;
    else if (dd_driver_count > 1) {
        for (i = 1; i < dd_driver_count; ++i)
            if (draw_drivers[i].guid != NULL)
                driver = &draw_drivers[i];
    } else if (dd_driver_count != 1) {
        driver->guid = NULL;
    }

    if (DirectDrawCreate(driver->guid, &direct_draw, NULL)) {
        debug_error("DirectDrawCreate failed");
        return 0;
    }
    if (direct_draw->lpVtbl->QueryInterface(direct_draw, &IID_IDirectDraw2, (void **)&direct_draw2)) {
        debug_error("Cannot find DirectDraw2 Interface");
        return 0;
    }
    dd_software_caps.dwSize = dd_hardware_caps.dwSize = sizeof dd_hardware_caps;
    if (direct_draw->lpVtbl->GetCaps(direct_draw, &dd_hardware_caps, &dd_software_caps))
        debug_error("Could not get video device caps");

    if (windowed_mode)
        status = direct_draw->lpVtbl->SetCooperativeLevel(direct_draw, main_window, DDSCL_NORMAL);
    else
        status = direct_draw->lpVtbl->SetCooperativeLevel(
            direct_draw, main_window, DDSCL_FULLSCREEN | DDSCL_EXCLUSIVE | DDSCL_NOWINDOWCHANGES);
    if (status) {
        debug_error("SetCoop1 failed");
        return 0;
    }
    if (!windowed_mode && direct_draw->lpVtbl->SetDisplayMode(direct_draw, 640, 480, 16)) {
        debug_error("SetDisplayMode failed");
        return 0;
    }
    memset(&desc, 0, sizeof desc);
    desc.size = sizeof desc;
    if (windowed_mode) {
        double_buffered = 0;
        desc.flags = DDSD_CAPS;
        desc.caps = DDSCAPS_PRIMARYSURFACE | DDSCAPS_3DDEVICE;
        status = direct_draw->lpVtbl->CreateSurface(direct_draw, &desc, &primary_surface, NULL);
        if (status) {
            sprintf(video_error_message, "CreateSurface failed: %X", status);
            debug_error(video_error_message);
            return 0;
        }
    } else {
        double_buffered = 1;
        desc.flags = DDSD_CAPS | DDSD_BACKBUFFERCOUNT;
        desc.caps = DDSCAPS_PRIMARYSURFACE | DDSCAPS_3DDEVICE |
                                 DDSCAPS_VIDEOMEMORY | DDSCAPS_COMPLEX | DDSCAPS_FLIP;
        desc.back_buffers = 1;
        status = direct_draw->lpVtbl->CreateSurface(direct_draw, &desc, &primary_surface, NULL);
        if (status) {
            double_buffered = 0;
            desc.flags = DDSD_CAPS;
            desc.back_buffers = 0;
            desc.caps = DDSCAPS_PRIMARYSURFACE | DDSCAPS_3DDEVICE | DDSCAPS_VIDEOMEMORY;
            status = direct_draw->lpVtbl->CreateSurface(direct_draw, &desc, &primary_surface, NULL);
            if (status) {
                desc.caps = DDSCAPS_PRIMARYSURFACE | DDSCAPS_3DDEVICE;
                status = direct_draw->lpVtbl->CreateSurface(direct_draw, &desc, &primary_surface, NULL);
            }
        }
        if (status) {
            sprintf(video_error_message, "CreateSurface failed: %X", status);
            debug_error(video_error_message);
            return 0;
        }
    }

    memset(&pixel_format, 0, sizeof pixel_format);
    pixel_format.size = sizeof pixel_format;
    primary_surface->lpVtbl->GetPixelFormat(primary_surface, &pixel_format);
    if (pixel_format.green_mask == 0x7e0) {
        pack_color = pack_rgb565;
        red_mask_16 = 0xf800;
        green_mask_16 = 0x7e0;
    } else {
        pack_color = pack_rgb555;
        red_mask_16 = 0x7c00;
        green_mask_16 = 0x3e0;
    }

    if (double_buffered) {
        memset(&caps, 0, sizeof caps);
        caps.caps = DDSCAPS_BACKBUFFER | DDSCAPS_3DDEVICE;
        status = primary_surface->lpVtbl->GetAttachedSurface(primary_surface, &caps, &back_surface);
        if (status) {
            debug_error("GetAttached failed");
            return 0;
        }
        render_target = back_surface;
    } else {
        back_surface = NULL;
        render_target = primary_surface;
    }

    text_font = CreateFontA(24, 0, 0, 0, 400, 0, 0, 0, 0, 0, 0, 0, 2, "Comic Sans MS");
    if (windowed_mode)
        status = direct_draw->lpVtbl->SetCooperativeLevel(direct_draw, main_window, DDSCL_NORMAL);
    else
        status = direct_draw->lpVtbl->SetCooperativeLevel(
            direct_draw, main_window, DDSCL_FULLSCREEN | DDSCL_EXCLUSIVE | DDSCL_ALLOWMODEX);
    if (status) {
        debug_error("SetCoop1 failed");
        return 0;
    }
    return 1;
}
/* UNRESOLVED: unproved relocation targets */
void shutdown_dd(void)
{
    if (direct_draw && primary_surface && back_surface && double_buffered)
        direct_draw->lpVtbl->FlipToGDISurface(direct_draw);
    if (back_surface)
        back_surface->lpVtbl->Release(back_surface);
    if (primary_surface)
        primary_surface->lpVtbl->Release(primary_surface);
    if (direct_draw_palette)
        direct_draw_palette->lpVtbl->Release(direct_draw_palette);
    if (direct_draw2)
        direct_draw2->lpVtbl->Release(direct_draw2);
    if (direct_draw)
        direct_draw->lpVtbl->Release(direct_draw);
}
/* UNRESOLVED: unproved relocation targets */
void lockFrame(unsigned short **pixels, int *pitch)
{
    if (frame_locked) {
        frame_locked = 1;
        *pixels = (unsigned short *)((char *)frame_desc.pixels + 2 * video_left +
                                     video_top * frame_desc.pitch);
        *pitch = frame_desc.pitch;
        return;
    } else {
        if (primary_surface->lpVtbl->IsLost(primary_surface) == DDERR_SURFACELOST)
            primary_surface->lpVtbl->Restore(primary_surface);
        memset(&frame_desc, 0, sizeof frame_desc);
        frame_desc.size = sizeof frame_desc;
        if (render_target->lpVtbl->Lock(render_target, NULL, &frame_desc, DDLOCK_WAIT, NULL))
            return;
    }
    frame_locked = 1;
    *pixels = (unsigned short *)((char *)frame_desc.pixels + 2 * video_left +
                                 video_top * frame_desc.pitch);
    *pitch = frame_desc.pitch;
}
/* UNRESOLVED: unproved relocation targets */
void unlockFrame(void)
{
    if (frame_locked) {
        render_target->lpVtbl->Unlock(render_target, frame_desc.pixels);
        frame_locked = 0;
    }
}
