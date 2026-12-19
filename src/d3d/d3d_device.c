/* Inferred path d3d/d3d_device.c from the PC function group. */
#include <string.h>
#include "mdk.h"
#include "d3d_device.h"
#include "win_types.h"

/* Texture format constraints. */
#define FORMAT_SQUARE_ONLY 0x10000
#define FORMAT_POW2 0x20000
#define FORMAT_ALPHA_USABLE 0x40000

/* Execute-buffer descriptor flags. */
#define D3DDD_MAXBUFFERSIZE 0x200
#define D3DDD_MAXVERTEXCOUNT 0x400
#define D3DDEB_BUFSIZE 1

int scene_count = 0;
int force_hel = 0;
Direct3D *direct3d = 0;
D3DDevice *d3d_device = 0;
D3DViewport *d3d_viewport = 0;
D3DMaterial *background_material = 0;

static MaterialDesc background;
DWORD background_handle;

extern DirectDrawSurface *render_target;
extern PixelFormat texture_rgb8, texture_format_565, texture_format_555;
extern PixelFormat texture_argb1555, texture_argb4444;

void setup_texture_limits(void);
static void init_background_material(void);

void begin_scene(void)
{
    BEGIN_SCENE();
}

void end_scene(void)
{
    END_SCENE();
}

static HRESULT WINAPI enum_texture_format(SurfaceDesc *surface, void *context)
{
    if (!(surface->flags & SURFACE_HEIGHT) &&
        !(surface->flags & SURFACE_RESERVED_0400) &&
        (surface->flags & SURFACE_PIXEL_FORMAT)) {
        switch (surface->pixel_format.bits) {
        case 8:
            if (surface->pixel_format.flags & PIXEL_PALETTE8) {
                debug_error("8bit");
                texture_formats |= FORMAT_PALETTE8;
                texture_rgb8 = surface->pixel_format;
            }
            break;
        case 16:
            if (surface->pixel_format.flags & PIXEL_RGB) {
                if (surface->pixel_format.green_mask == 0x7e0 &&
                    surface->pixel_format.red_mask == 0xf800) {
                    debug_error("565");
                    texture_formats |= FORMAT_RGB565;
                    texture_format_565 = surface->pixel_format;
                } else if (surface->pixel_format.green_mask == 0x3e0 &&
                    surface->pixel_format.red_mask == 0x7c00) {
                    if (surface->pixel_format.flags & PIXEL_ALPHA) {
                        debug_error("1555");
                        texture_formats |= FORMAT_ARGB1555;
                        texture_argb1555 = surface->pixel_format;
                    } else {
                        debug_error("555");
                        texture_formats |= FORMAT_RGB555;
                        texture_format_555 = surface->pixel_format;
                    }
                } else if ((surface->pixel_format.flags & PIXEL_ALPHA) &&
                    surface->pixel_format.red_mask == 0xf00 &&
                    surface->pixel_format.green_mask == 0xf0 &&
                    surface->pixel_format.blue_mask == 0xf) {
                    debug_error("4444");
                    texture_formats |= FORMAT_ARGB4444;
                    texture_argb4444 = surface->pixel_format;
                }
            }
            break;
        }
    }
    return ENUM_CONTINUE;
}

int create_device(void)
{
    DeviceDesc caps;
    ViewportDesc viewport;
    ExecuteBufferDesc buffer;
    HRESULT error;

    if (d3d_device)
        release_device();
    if (!d3d_device && selected_device) {
        error = render_target->lpVtbl->QueryInterface(render_target, selected_device->guid,
                                                      (void **)&d3d_device);
        if (error) {
            debug_error("Cannot create D3D device");
            debug_error(d3d_error_string(error));
            d3d_device = 0;
            return 0;
        }

        debug_error("=========================");
        debug_error("Texture formats follows:-");
        texture_formats = 0;
        error = d3d_device->lpVtbl->EnumTextureFormats(d3d_device, enum_texture_format, 0);
        if (error) {
            debug_error("Error enumerating texture formats");
            debug_error(d3d_error_string(error));
            return 0;
        }

        if (selected_device->hardware.flags) {
            caps = selected_device->hardware;
            is_software_device = 0;
        } else {
            caps = selected_device->software;
            is_software_device = 1;
        }

        if (caps.triangle.textureCaps & TEXTURE_SQUARE) {
            texture_formats |= FORMAT_SQUARE_ONLY;
            debug_error("Texture must be square");
        }
        if (caps.triangle.textureCaps & TEXTURE_POW2) {
            texture_formats |= FORMAT_POW2;
            debug_error("Texture must be power of 2");
        }
        if ((texture_formats & (FORMAT_ARGB1555 | FORMAT_ARGB4444)) &&
            (caps.triangle.textureBlendCaps & BLEND_MODULATE_ALPHA)) {
            texture_formats |= FORMAT_ALPHA_USABLE;
            device_caps |= OPT_TEXTURE_ALPHA;
            if (!(caps.triangle.textureCaps & TEXTURE_TRANSPARENCY))
                renderer_options |= 4;
            debug_error("Can use alpha blended masked textures");
        }
        debug_error("=========================");

        if (direct3d->lpVtbl->CreateViewport(direct3d, &d3d_viewport, 0)) {
            debug_error("Cannot create viewport");
            return 0;
        }
        if (d3d_device->lpVtbl->AddViewport(d3d_device, d3d_viewport)) {
            debug_error("Cannot associate viewport with device");
            return 0;
        }
        memset(&viewport, 0, sizeof(viewport));
        viewport.size = sizeof(viewport);
        viewport.y = 0;
        viewport.x = 0;
        viewport.width = 640;
        viewport.height = 480;
        viewport.scaleX = 320.0f;
        viewport.scaleY = 240.0f;
        viewport.maxX = 1.0f;
        viewport.maxY = 1.0f;
        if (d3d_viewport->lpVtbl->SetViewport(d3d_viewport, &viewport)) {
            debug_error("Cannot initialise viewport parameters");
            return 0;
        }
    }

    execute_buffer_bytes = 65536;
    max_batch_vertices = 1024;
    if ((selected_device->hardware.flags & D3DDD_MAXBUFFERSIZE) && selected_device->hardware.maxBufferSize)
        execute_buffer_bytes = selected_device->hardware.maxBufferSize;
    /* The original uses the maximum vertex count as the buffer byte size. */
    if ((selected_device->hardware.flags & D3DDD_MAXVERTEXCOUNT) && selected_device->hardware.maxVertexCount)
        execute_buffer_bytes = selected_device->hardware.maxVertexCount;

    memset(&buffer, 0, sizeof(buffer));
    buffer.size = sizeof(buffer);
    buffer.buffer_size = execute_buffer_bytes;
    buffer.flags = D3DDEB_BUFSIZE;
    if (d3d_device->lpVtbl->CreateExecuteBuffer(d3d_device, &buffer,
                                                &main_batch.buffer, 0)) {
        debug_error("Cannot create execute buffer");
        return 0;
    }

    main_batch.locked = 0;
    main_batch.vertices = 0;
    main_batch.nextVertex = 0;
    main_batch.instructions = 0;
    main_batch.nextInstruction = 0;
    main_batch.auxiliaryHeader = 0;
    main_batch.stateHeader = 0;
    main_batch.vertexCount = 0;
    error = direct3d->lpVtbl->CreateMaterial(direct3d, &background_material, 0);
    if (error) {
        debug_error(d3d_error_string(error));
    } else {
        init_background_material();
        background_material->lpVtbl->GetHandle(background_material, d3d_device,
                                                &background_handle);
    }
    if (!d3d_device)
        return 0;
    setup_texture_limits();
    return 1;
}

static void init_background_material(void)
{
    memset(&background, 0, sizeof(background));
    background.size = sizeof(background);
    background.diffuse.r = 1.0f;
    background.diffuse.g = 1.0f;
    background.diffuse.b = 1.0f;
    background.ambient.r = 1.0f;
    background.ambient.g = 1.0f;
    background.ambient.b = 1.0f;
    background.specular.r = 0.0f;
    background.specular.g = 0.0f;
    background.specular.b = 0.0f;
    background.power = 0.0f;
    background.texture = 0;
    background.rampSize = 1;
    background_material->lpVtbl->SetMaterial(background_material, &background);
}

int release_device(void)
{
    if (d3d_device) {
        if (d3d_viewport) {
            d3d_viewport->lpVtbl->Release(d3d_viewport);
            d3d_viewport = 0;
        }
        if (main_batch.buffer) {
            main_batch.buffer->lpVtbl->Release(main_batch.buffer);
            main_batch.buffer = 0;
        }
        if (background_material) {
            background_material->lpVtbl->Release(background_material);
            background_material = 0;
        }
        d3d_device->lpVtbl->Release(d3d_device);
        d3d_device = 0;
    }
    return 1;
}
