/* Inferred path d3d/texture.c from the PC function group. */
#include "win_types.h"
#include "ddraw_types.h"

int texture_memory_limit = 65536;
int max_texture_size = 256;
int texture_creation = 1;
int explosion_count = 0;

/* The upper word records square and power-of-two restrictions. */
extern DWORD texture_formats;
extern int renderer_options;
extern int sky_texture_offset, sky_texture_shifted;
extern int scene_count;

/* Watcom groups uninitialized objects by their first declarations. */
struct TextureSlot texture_waiting_list, texture_resident, texture_free_list;
PixelFormat texture_rgb8, texture_format_565;

#include "render_texture.h"

TextureSlot texture_slots[512];
byte texture_palette[256 * 3];
#define texture_free (texture_free_list.next)
#define texture_waiting (texture_waiting_list.next)

#include <stdio.h>
#include <string.h>

#define DDSCAPS_TEXTURE 0x1000
#define DDSD_TEXTURE_DESC 0x1007
#define DDPCAPS_TEXTURE_PALETTE 0x44
#define DDSCAPS_STAGING_TEXTURE 0x1800
#define DDSCAPS_VIDEO_TEXTURE 0x04005000
#define DDCKEY_SRCBLT 8

matdef *explosion_materials[26];

extern void *d3d_device;
extern RenderDDraw *direct_draw2;
extern const RenderGuid IID_IDirect3DTexture;
extern char diagnostic_buffer[];

/* texture_memory_total also occupies a word in the D3D demo. Its purpose is unknown.
 * Only texture_mem_after is read, to check whether the upload consumed video memory. */
DWORD texture_memory_total, texture_mem_after;

int texture_log2(int value);
TextureSlot *prepare_texture(const byte *, const byte *, int, int, int);
int setup_texture_desc(TextureSlot *);
void free_texture_slot(TextureSlot *);
void evict_texture(TextureSlot *);
void copy_indexed(byte *, int, TextureSlot *);
void copy_mapped(unsigned short *, int, TextureSlot *, const unsigned short *);
void scale_indexed(byte *, int, TextureSlot *);
void scale_mapped(unsigned short *, int, TextureSlot *, const unsigned short *);

void upload_565(void *, int, TextureSlot *);
void upload_555(void *, int, TextureSlot *);
void upload_argb1555(void *, int, TextureSlot *, int);
void upload_argb4444(void *, int, TextureSlot *, int);

matdef sky_material;

void texture_start_level(void)
{
}

void constrain_texture_size(int width, int height, int *out_width, int *out_height)
{
    *out_width = width;
    *out_height = height;
    if (*out_width > max_texture_size)
        *out_width = max_texture_size;
    if (*out_height > max_texture_size)
        *out_height = max_texture_size;

    /* The third byte contains square-only and power-of-two constraints in bits zero and one. */
    if (((byte *)&texture_formats)[2] & 3) {
        width = 1 << texture_log2(*out_width);
        if (width != *out_width)
            *out_width = width;
        width = 1 << texture_log2(*out_height);
        if (width != *out_height)
            *out_height = width;
    }
    if (((byte *)&texture_formats)[2] & 1) {
        /* Both original tests select tall textures. Wide textures stay rectangular on square-only
         * devices. */
        if (*out_height > *out_width) {
            while (*out_height != *out_width) {
                *out_width *= 2;
                if (*out_width != *out_height)
                    *out_height >>= 1;
            }
        } else if (*out_width < *out_height) {
            /* The retail code repeats the first comparison with reversed operands. */
            while (*out_height != *out_width) {
                *out_height *= 2;
                if (*out_width != *out_height)
                    *out_width >>= 1;
            }
        }
    }
}

matdef explosion_frames[25];
PixelFormat texture_argb1555, texture_argb4444;

/* The explosion material's frame count must fit the two fixed arrays. */
void explosion_textures_init(void)
{
    matdef *source = NULL;
    int i;
    for (i = 0; i < materials.nummatdefs; ++i) {
        if (strmatch(materials.matdeflist[i].name, "EXPLODE")) {
            source = &materials.matdeflist[i];
            break;
        }
    }
    if (!source) {
        debug_error("D3D :- Explosion texture not found");
        return;
    }
    explosion_materials[0] = source;
    for (i = 1; i < (source->opts >> 16); ++i) {
        explosion_frames[i - 1] = *source;
        explosion_frames[i - 1].bitmap += i * source->xsize * source->ysize;
        explosion_frames[i - 1].texture = NULL;
        explosion_materials[i] = &explosion_frames[i - 1];
        create_texture(&explosion_frames[i - 1]);
    }
    explosion_count = source->opts >> 16;
}

void explosion_textures_finit(void)
{
    int i;
    for (i = 1; i < explosion_count; ++i)
        release_texture(&explosion_frames[i - 1]);
    explosion_count = 0;
}

void sky_setup(void)
{
    sky_material.xsize = g_sky_wrap_width + 4;
    sky_material.ysize = g_sky_height;
    if (sky_texture_shifted)
        sky_material.bitmap = g_sky_pixels + sky_texture_offset;
    else
        sky_material.bitmap = g_sky_pixels;
    create_texture(&sky_material);
}

void sky_release_texture(void)
{
    release_texture(&sky_material);
}

void query_free_texture_memory(DWORD *total, DWORD *available)
{
    DWORD caps = DDSCAPS_TEXTURE;
    long result;
    result = direct_draw2->methods->GetAvailableVidMem(direct_draw2, &caps, total, available);
    if (result) {
        debug_error("Cannot get free texture memory");
        debug_error(d3d_error_string(result));
    }
}

int texture_surface_changes_memory(SurfaceDesc *desc)
{
    DWORD before, after;
    RenderSurface *surface;
    RenderTexture *texture;
    long result;
    query_free_texture_memory(NULL, &before);
    result = direct_draw->methods->CreateSurface(direct_draw, desc, &surface, NULL);
    if (result) {
        debug_error("Error while creating a texture surface");
        debug_error(d3d_error_string(result));
        return 0;
    }
    surface->methods->QueryInterface(surface, &IID_IDirect3DTexture, (void **)&texture);
    query_free_texture_memory(NULL, &after);
    texture->methods->Release(texture);
    surface->methods->Release(surface);
    sprintf(diagnostic_buffer, "before size was %d, after size was %d", before, after);
    debug_error(diagnostic_buffer);
    if (after == before)
        return 0;
    return 1;
}

/* The original ORs the default into the saved size bits. Preserve the resulting menu index. */
void setup_texture_limits(void)
{
    if (texture_formats & FORMAT_PALETTE8) {
        max_texture_size = 256;
        texture_memory_limit = 65536;
        renderer_options |= 0x80000000UL;
    } else {
        max_texture_size = 128;
        texture_memory_limit = 65536;
        renderer_options |= 0x40000000UL;
    }
}

void set_palette(const byte *source, int entry_size)
{
    const byte *src = source;
    byte *dest = texture_palette;
    int i;
    if (entry_size == 3) {
        for (i = 0; i < 256; ++i) {
            *dest++ = src[0];
            *dest++ = src[1];
            *dest++ = src[2];
            src += entry_size;
        }
    } else {
        for (i = 0; i < 256; ++i) {
            *dest++ = src[2];
            *dest++ = src[1];
            *dest++ = src[0];
            src += entry_size;
        }
    }
}

void setup_material_textures(int flags)
{
    int i;
    texture_creation = flags & 1;
    if (flags & 2) {
        for (i = 0; i < materials.nummatdefs; ++i)
            create_texture(&materials.matdeflist[i]);
        if (materials.matdefolist) {
            for (i = 0; i < materials.nummatodefs; ++i)
                create_texture(&materials.matdefolist[i]);
        }
    }
}

void create_texture(matdef *material)
{
    if ((texture_creation & 1) && material->bitmap && !material->texture)
        material->texture = prepare_texture(material->bitmap, texture_palette,
            material->xsize, material->ysize, material->opts);
}

void release_texture(matdef *material)
{
    if (material->texture)
        free_texture_slot(material->texture);
    material->texture = NULL;
}

int texture_log2(int value)
{
    int mask = 1 << 30;
    int power = 30;
    while (!(value & mask)) {
        mask >>= 1;
        if (--power == 0)
            break;
    }
    return power;
}

void init_texture_pool(void)
{
    int i;
    for (i = 0; i < 511; ++i) {
        texture_slots[i].next = &texture_slots[i + 1];
        texture_slots[i + 1].prev = &texture_slots[i];
    }
    texture_slots[511].next = NULL;
    texture_slots[0].prev = &texture_free_list;
    texture_free = texture_slots;
    texture_resident.next = texture_resident.prev = &texture_resident;
    texture_free_list.prev = NULL;
    texture_waiting_list.prev = NULL;
    texture_waiting = NULL;
}

void free_all_texture_slots(void)
{
    while (texture_resident.next != &texture_resident)
        free_texture_slot(texture_resident.next);
    while (texture_waiting)
        free_texture_slot(texture_waiting);
}

void refresh_colors(void)
{
    while (texture_resident.next != &texture_resident)
        evict_texture(texture_resident.next);
}

TextureSlot *alloc_texture_slot(void)
{
    TextureSlot *slot = texture_free;
    if (slot) {
        texture_free = slot->next;
        if (texture_free)
            texture_free->prev = &texture_free_list;
        memset(slot, 0, sizeof(*slot));
        slot->next = texture_waiting;
        slot->prev = &texture_waiting_list;
        if (slot->next)
            slot->next->prev = slot;
        slot->prev->next = slot;
    }
    return slot;
}

void free_texture_slot(TextureSlot *slot)
{
    if (slot) {
        if (slot->interface) {
            slot->interface->methods->Unload(slot->interface);
            slot->interface->methods->Release(slot->interface);
        }
        if (slot->surface)
            slot->surface->methods->Release(slot->surface);
        slot->interface = NULL;
        slot->surface = NULL;
        if (slot->next)
            slot->next->prev = slot->prev;
        slot->prev->next = slot->next;
        slot->next = texture_free;
        texture_free = slot;
        if (slot->next)
            slot->next->prev = slot;
        slot->prev = &texture_free_list;
    }
}

TextureSlot *prepare_texture(const byte *pixels, const byte *palette,
    int width, int height, int options)
{
    TextureSlot *slot = alloc_texture_slot();
    if (!slot)
        return slot;
    slot->width = width;
    slot->height = height;
    slot->stride = width;
    slot->options = options;
    slot->inv_width = 1.0 / width;
    slot->inv_height = 1.0 / height;
    slot->used_in_scene = 0;
    slot->interface = NULL;
    slot->surface = NULL;
    slot->pixels = pixels;
    slot->palette = palette;
    if (setup_texture_desc(slot))
        return slot;
    free_texture_slot(slot);
    return NULL;
}

PixelFormat texture_format_555;

int setup_texture_desc(TextureSlot *slot)
{
    memset(&slot->desc, 0, sizeof(slot->desc));
    slot->desc.size = sizeof(slot->desc);
    /* The surface pitch calculation writes the PC's 32-bit dimensions through int pointers. */
    constrain_texture_size(slot->width, slot->height, (int *)&slot->desc.width,
        (int *)&slot->desc.height);
    slot->inv_width = 1.0 / slot->width;
    slot->inv_height = 1.0 / slot->height;
    slot->desc.flags |= DDSD_TEXTURE_DESC;
    slot->desc.pixel_format.size = sizeof(slot->desc.pixel_format);
    if ((slot->options & 1) && (renderer_options & OPT_TEXTURE_ALPHA)) {
        if (texture_formats & FORMAT_ARGB1555)
            slot->desc.pixel_format = texture_argb1555;
        else
            slot->desc.pixel_format = texture_argb4444;
    } else if (texture_formats & FORMAT_PALETTE8) {
        slot->desc.pixel_format = texture_rgb8;
    } else if (texture_formats & FORMAT_RGB565) {
        slot->desc.pixel_format = texture_format_565;
    } else if (texture_formats & FORMAT_RGB555) {
        slot->desc.pixel_format = texture_format_555;
    } else if (texture_formats & FORMAT_ARGB1555) {
        slot->desc.pixel_format = texture_argb1555;
    }
    else
        return 0;
    return 1;
}

void evict_texture(TextureSlot *slot)
{
    if (slot->interface) {
        slot->interface->methods->Unload(slot->interface);
        slot->interface->methods->Release(slot->interface);
    }
    if (slot->surface)
        slot->surface->methods->Release(slot->surface);
    if (slot->surface_palette)
        slot->surface_palette->methods->Release(slot->surface_palette);
    slot->surface_palette = NULL;
    slot->interface = NULL;
    slot->surface = NULL;
    if (slot->next)
        slot->next->prev = slot->prev;
    slot->prev->next = slot->next;
    slot->next = texture_waiting;
    texture_waiting = slot;
    if (slot->next)
        slot->next->prev = slot;
    slot->prev = &texture_waiting_list;
    slot->used_in_scene = 0;
}

/* Try a video-memory transfer and retry after eviction. The error-detection option also compares
 * available memory. */
int load_texture_surface(TextureSlot *slot)
{
    unsigned short key;
    RenderSurface *staging = NULL;
    DWORD previous_memory;
    RenderTexture *staging_texture = NULL;
    SurfaceDesc locked;
    DWORD color_key[2];
    int retries;
    long result;
    void **texture;
    byte entries[256][4];

    setup_texture_desc(slot);
    slot->desc.caps = DDSCAPS_STAGING_TEXTURE;
    result = direct_draw->methods->CreateSurface(direct_draw, &slot->desc, &staging, NULL);
    if (result) {
        debug_error("Error creating directdraw surface for texture");
        debug_error(d3d_error_string(result));
        return 0;
    }
    memset(&locked, 0, sizeof(locked));
    locked.size = sizeof(locked);
    result = staging->methods->Lock(staging, NULL, &locked, 1, NULL);
    if (result)
        goto failed;
    if ((slot->options & 1) && (renderer_options & OPT_TEXTURE_ALPHA)) {
        if (texture_formats & FORMAT_ARGB1555)
            upload_argb1555(locked.pixels, locked.pitch, slot, 1);
        else
            upload_argb4444(locked.pixels, locked.pitch, slot, 1);
    } else if (texture_formats & FORMAT_PALETTE8) {
        copy_indexed(locked.pixels, locked.pitch, slot);
    } else if (texture_formats & FORMAT_RGB565) {
        upload_565(locked.pixels, locked.pitch, slot);
    } else if (texture_formats & FORMAT_RGB555) {
        upload_555(locked.pixels, locked.pitch, slot);
    } else if (texture_formats & FORMAT_ARGB1555) {
        upload_argb1555(locked.pixels, locked.pitch, slot, 0);
    }
    staging->methods->Unlock(staging, locked.pixels);
    result = staging->methods->QueryInterface(staging, &IID_IDirect3DTexture,
        (void **)&staging_texture);
    if (result)
        goto failed;

    retries = 0;
    for (;;) {
        query_free_texture_memory(NULL, &previous_memory);
        slot->desc.caps = DDSCAPS_VIDEO_TEXTURE;
        result = direct_draw->methods->CreateSurface(direct_draw, &slot->desc, &slot->surface, NULL);
        if (result)
            goto retry;
        if (texture_formats & FORMAT_PALETTE8) {
            convert_palette_rgb32(entries, 0, 256, texture_palette);
            /* The retry releases the texture and surface, but the original can overwrite the palette
             * pointer on the next attempt. */
            result = direct_draw->methods->CreatePalette(direct_draw, DDPCAPS_TEXTURE_PALETTE,
                entries, &slot->surface_palette, NULL);
            if (result)
                goto failed;
            result = slot->surface->methods->SetPalette(slot->surface, slot->surface_palette);
            if (result)
                goto failed;
        }
        if ((slot->options & 1) && !(renderer_options & OPT_TEXTURE_ALPHA)) {
            if (texture_formats & FORMAT_PALETTE8) {
                color_key[0] = color_key[1] = 0;
            } else {
                PaletteColor black = { 0, 0, 0, 0 };

                if (texture_formats & FORMAT_RGB565)
                    palette_565(&key, 0, 1, (const byte *)&black);
                else
                    palette_555(&key, 0, 1, (const byte *)&black);
                color_key[0] = color_key[1] = key;
            }
            slot->surface->methods->SetColorKey(slot->surface, DDCKEY_SRCBLT, color_key);
        }
        texture = (void **)&slot->interface;
        result = slot->surface->methods->QueryInterface(slot->surface, &IID_IDirect3DTexture, texture);
        if (result)
            goto retry;
        result = slot->interface->methods->Load(slot->interface, staging_texture);
        if (result)
            goto retry;
        result = slot->interface->methods->GetHandle(slot->interface, d3d_device,
            &slot->handle);
        if (result || !slot->handle)
            goto retry;
        query_free_texture_memory(NULL, &texture_mem_after);
        if (!texture_mem_after || (renderer_options & OPT_D3D_ERRORS) ||
            texture_mem_after != previous_memory)
            break;

retry:
        if (slot->interface)
            slot->interface->methods->Release(slot->interface);
        if (slot->surface)
            slot->surface->methods->Release(slot->surface);
        slot->interface = NULL;
        slot->surface = NULL;
        if (++retries > 8 || texture_resident.next == &texture_resident ||
            texture_resident.next->used_in_scene == scene_count)
            goto failed;
        evict_texture(texture_resident.next);
    }
    staging->methods->Release(staging);
    staging_texture->methods->Release(staging_texture);
    if (slot->next)
        slot->next->prev = slot->prev;
    slot->prev->next = slot->next;
    slot->prev = texture_resident.prev;
    slot->next = &texture_resident;
    texture_resident.prev = slot;
    slot->prev->next = slot;
    slot->used_in_scene = scene_count;
    return 1;

failed:
    debug_error(d3d_error_string(result));
    if (staging)
        staging->methods->Release(staging);
    if (staging_texture)
        staging_texture->methods->Release(staging_texture);
    if (slot->interface)
        slot->interface->methods->Release(slot->interface);
    if (slot->surface)
        slot->surface->methods->Release(slot->surface);
    if (slot->surface_palette)
        slot->surface_palette->methods->Release(slot->surface_palette);
    slot->surface_palette = NULL;
    slot->interface = NULL;
    slot->surface = NULL;
    slot->handle = 0;
    slot->used_in_scene = 0;
    staging = NULL;
    staging_texture = NULL;
    return 0;
}

void reacquire_texture_handles(void)
{
    TextureSlot *slot;
    slot = &texture_resident;
    while ((slot = slot->next) != &texture_resident) {
        if (slot->interface->methods->GetHandle(slot->interface, d3d_device, &slot->handle)
            || !slot->handle)
            debug_error("reacquiring texture handle failed");
    }
}

void upload_565(void *dest, int pitch, TextureSlot *slot)
{
    unsigned short colors[256];
    int i;
    palette_565(colors, 0, 256, slot->palette);
    for (i = 1; i < 256; ++i) {
        if (colors[i] == 0)
            colors[i] = 1;
    }
    copy_mapped(dest, pitch, slot, colors);
}

void upload_555(void *dest, int pitch, TextureSlot *slot)
{
    unsigned short colors[256];
    int i;
    palette_555(colors, 0, 256, slot->palette);
    for (i = 1; i < 256; ++i) {
        if (colors[i] == 0)
            colors[i] = 1;
    }
    copy_mapped(dest, pitch, slot, colors);
}

void upload_argb1555(void *dest, int pitch, TextureSlot *slot, int transparent)
{
    unsigned short colors[256];
    int i;
    palette_555(colors, 0, 256, slot->palette);
    for (i = 0; i < 256; ++i)
        colors[i] |= 0x8000;
    if (transparent)
        colors[0] ^= 0x8000;
    copy_mapped(dest, pitch, slot, colors);
}

void upload_argb4444(void *dest, int pitch, TextureSlot *slot, int transparent)
{
    unsigned short colors[256];
    int i;
    palette_444(colors, 0, 256, slot->palette);
    for (i = 0; i < 256; ++i)
        colors[i] |= 0xf000;
    if (transparent)
        colors[0] ^= 0xf000;
    copy_mapped(dest, pitch, slot, colors);
}

void copy_indexed(byte *dest, int pitch, TextureSlot *slot)
{
    int y;
    const byte *src;
    /* Both shrinking and enlarging use the same fixed-point sampler.
       The retail checks use the surface width for both axes. */
    /* The original compares the destination width with the slot height and uses the same scaler in both
     * inner arms. */
    if (slot->desc.width != slot->width || slot->desc.width != slot->height) {
        if (slot->desc.width < slot->width || slot->desc.width < slot->height)
            scale_indexed(dest, pitch, slot);
        else
            scale_indexed(dest, pitch, slot);
        return;
    }
    src = slot->pixels;
    for (y = 0; y < slot->height; ++y) {
        memcpy(dest, src, slot->width);
        src += slot->stride;
        dest += pitch;
    }
}

void copy_mapped(unsigned short *dest, int pitch, TextureSlot *slot,
    const unsigned short *colors)
{
    int y, x;
    const byte *src;
    unsigned short *pixel;

    /* Both shrinking and enlarging use the same fixed-point sampler.
       The retail checks use the surface width for both axes. */
    if (slot->desc.width != slot->width || slot->desc.width != slot->height) {
        if (slot->desc.width < slot->width || slot->desc.width < slot->height)
            scale_mapped(dest, pitch, slot, colors);
        else
            scale_mapped(dest, pitch, slot, colors);
        return;
    }
    src = slot->pixels;
    for (y = 0; y < slot->height; ++y) {
        pixel = dest;
        for (x = 0; x < slot->width; ++x)
            *pixel++ = colors[*src++];
        src += slot->stride - slot->width;
        dest = (unsigned short *)((byte *)dest + pitch);
    }
}

void scale_indexed(byte *dest, int pitch, TextureSlot *slot)
{
    const byte *src;
    byte *pixel;
    int xstep, ystep;
    unsigned x, y;
    int sy, sx;

    xstep = (int)(65536.0 * slot->width / slot->desc.width);
    ystep = (int)(65536.0 * slot->height / slot->desc.height);
    sy = 0;

    for (y = 0; y < slot->desc.height; ++y) {
        pixel = dest;
        src = slot->pixels + (sy >> 16) * slot->stride;
        sx = 0;
        for (x = 0; x < slot->desc.width; ++x) {
            *pixel++ = src[sx >> 16];
            sx += xstep;
        }
        sy += ystep;
        dest += pitch;
    }
}

void scale_mapped(unsigned short *dest, int pitch, TextureSlot *slot,
    const unsigned short *colors)
{
    const byte *src;
    unsigned short *pixel;
    unsigned x;
    int xstep, ystep;
    unsigned y;
    int sy, sx;

    xstep = (int)(65536.0 * slot->width / slot->desc.width);
    ystep = (int)(65536.0 * slot->height / slot->desc.height);
    sy = 0;

    for (y = 0; y < slot->desc.height; ++y) {
        src = slot->pixels + (sy >> 16) * slot->stride;
        pixel = dest;
        sx = 0;
        for (x = 0; x < slot->desc.width; ++x) {
            *pixel++ = colors[src[sx >> 16]];
            sx += xstep;
        }
        sy += ystep;
        dest = (unsigned short *)((byte *)dest + pitch);
    }
}
