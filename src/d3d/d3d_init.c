/* Inferred path d3d/d3d_init.c from the PC function group. */
#include "mdk.h"
#include "control.h"
#include "menu.h"
#include "d3d_device.h"

static int enumerated_device_count = 0;
EnumeratedDevice *selected_device = 0;
DWORD texture_formats = 0;
/* The initial options enable fades, subpixel rendering, smooth stream shading and bilinear filtering. */
DWORD renderer_options = OPT_SCREEN_FADES | OPT_SUBPIXEL | OPT_SMOOTH_STREAM | OPT_BILINEAR;
DWORD device_caps = 0;
/* Zero selects flat shading and STATE_GOURAUD selects smooth shading for alpha. */
DWORD alpha_shade_mode = 0;

static EnumeratedDevice devices[8];
ExecuteBatch main_batch;
ExecuteBatch *suspended_batch;
int is_software_device, max_batch_vertices, execute_buffer_bytes;

extern const GUID IID_IDirect3D;
extern int force_software;
extern DirectDraw *direct_draw;
extern ExecuteBatch *current_batch;

void clearVideo(void);
void init_texture_pool(void);
void free_all_texture_slots(void);
void d3d_reset_batch(ExecuteBatch *);
void end_batch(ExecuteBatch *);
void begin_batch(ExecuteBatch *);

static HRESULT WINAPI enum_device(GUID *guid, char *description, char *name,
                                  DeviceDesc *hardware, DeviceDesc *software,
                                  void *context)
{
    if (enumerated_device_count >= 8)
        goto done;
    if (hardware->flags) {
        if (force_software || force_hel ||
            /* The adapter must render at 16 bits and support perspective texture mapping. The capability
             * bits below select filtering, alpha modes and subpixel rendering. */
            !(hardware->renderDepth & 0x400) ||
            !(hardware->triangle.textureCaps & 1))
            goto done;
    } else if (!(software->colorModel & 2)) {
        goto done;
    }

    if (guid) {
        devices[enumerated_device_count].guidValue = *guid;
        devices[enumerated_device_count].guid =
            &devices[enumerated_device_count].guidValue;
    } else {
        devices[enumerated_device_count].guid = guid;
    }
    devices[enumerated_device_count].description = description;
    devices[enumerated_device_count].name = name;
    devices[enumerated_device_count].hardware = *hardware;
    devices[enumerated_device_count].software = *software;
    ++enumerated_device_count;
done:
    return ENUM_CONTINUE;
}

static int enumerate_devices(void)
{
    DeviceDesc *caps;
    int i;
    DWORD options;

    enumerated_device_count = 0;
    if (direct3d->lpVtbl->EnumDevices(direct3d, enum_device, 0)) {
        debug_error("Error enumerating devices");
        return 0;
    }
    if (!enumerated_device_count)
        return 0;
    for (i = 0; i < enumerated_device_count; ++i) {
        if (selected_device == 0)
            selected_device = &devices[i];
        else if (devices[i].hardware.flags != 0)
            selected_device = &devices[i];
    }
    debug_error(selected_device->description);
    if (selected_device->hardware.flags)
        caps = &selected_device->hardware;
    else
        caps = &selected_device->software;

    device_caps = 0;
    if (caps->triangle.textureFilterCaps & 2)
        device_caps = OPT_BILINEAR;
    if (caps->triangle.shadeCaps & 0x2000)
        device_caps |= OPT_STIPPLED_ALPHA;
    if (caps->triangle.shadeCaps & 0x1000) {
        alpha_shade_mode = 0;
        device_caps |= OPT_BLENDED_ALPHA;
    } else if (caps->triangle.shadeCaps & 0x4000) {
        device_caps |= OPT_BLENDED_ALPHA;
        alpha_shade_mode = 8;
    }
    if (caps->triangle.rasterCaps & 0x20)
        device_caps |= OPT_SUBPIXEL;
    if (caps->triangle.shadeCaps & 0x4000)
        device_caps |= OPT_SMOOTH_STREAM;

    if (device_caps & OPT_BLENDED_ALPHA) {
        renderer_options |= OPT_BLENDED_ALPHA;
        renderer_options &= ~OPT_STIPPLED_ALPHA;
    } else {
        options = renderer_options & ~(OPT_STIPPLED_ALPHA | OPT_BLENDED_ALPHA);
        if (device_caps & OPT_STIPPLED_ALPHA)
            options |= OPT_STIPPLED_ALPHA;
        renderer_options = options;
    }
    device_caps |= OPT_SCREEN_FADES;
    return 1;
}

static int query_direct3d(void)
{
    HRESULT error = direct_draw->lpVtbl->QueryInterface(direct_draw, &IID_IDirect3D,
                                                        (void **)&direct3d);
    if (error == 0)
        return 1;
    debug_error(d3d_error_string(error));
    return 0;
}

void shutdown_d3d(void)
{
    if (!direct3d)
        return;
    free_all_texture_slots();
    release_device();
    direct3d->lpVtbl->Release(direct3d);
    direct3d = 0;
}

int init_d3d(void)
{
    main_batch.buffer = 0;
    if (!query_direct3d())
        return 0;
    init_texture_pool();
    if (!enumerate_devices())
        return 0;
    if (!create_device())
        return 0;
    BEGIN_SCENE();
    d3d_reset_batch(&main_batch);
    END_SCENE();
    return 1;
}

#include "d3d_errors.inc"

void display_d3d_error(char *message)
{
    clearVideo();
    gf_text_smallcen(0, 100, message);
    end_frame();
    do {
        pumpEvents();
        mouse_key_read();
    } while (!escape_key);
}

void suspend_scene(void)
{
    suspended_batch = current_batch;
    if (suspended_batch)
        end_batch(suspended_batch);
    END_SCENE();
}

void resume_scene(void)
{
    BEGIN_SCENE();
    if (suspended_batch)
        begin_batch(suspended_batch);
}
