#include "render.h"
#include "gl.h"

int max_texture_size = 128;
int texture_creation = 1;
int explosion_count;
matdef *explosion_materials[26], explosion_frames[25], sky_material;
byte texture_palette[768];

typedef struct {
    TextureSlot slot;
    SDL_Texture *image;
    unsigned gl_image;
} Texture;
static Texture textures[512];

void texture_start_level(void)
{
}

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
    if (!source || (source->opts >> 16) > 26) {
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
    if (!g_sky_pixels)
        return;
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

void set_palette(const byte *source, int stride)
{
    const byte *src = source;
    byte *dest = texture_palette;
    int i;
    if (stride == 3) {
        for (i = 0; i < 256; ++i) {
            *dest++ = src[0];
            *dest++ = src[1];
            *dest++ = src[2];
            src += stride;
        }
    } else {
        for (i = 0; i < 256; ++i) {
            *dest++ = src[2];
            *dest++ = src[1];
            *dest++ = src[0];
            src += stride;
        }
    }
    refresh_colors();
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
    if (!(texture_creation & 1) || !material->bitmap || material->texture)
        return;
    for (size_t i = 0; i < SDL_arraysize(textures); ++i) {
        TextureSlot *slot = &textures[i].slot;
        if (slot->pixels)
            continue;
        slot->width = slot->stride = material->xsize;
        slot->height = material->ysize;
        slot->options = material->opts;
        slot->pixels = material->bitmap;
        slot->palette = texture_palette;
        material->texture = slot;
        return;
    }
}

void release_texture(matdef *material)
{
    TextureSlot *slot = material->texture;
    if (slot) {
        evict_texture(slot);
        SDL_zero(*slot);
        material->texture = NULL;
    }
}

void refresh_colors(void)
{
    for (size_t i = 0; i < SDL_arraysize(textures); ++i)
        if (textures[i].image || textures[i].gl_image)
            evict_texture(&textures[i].slot);
}

void free_all_texture_slots(void)
{
    refresh_colors();
    SDL_zeroa(textures);
    sky_material.texture = NULL;
    explosion_count = 0;
}

void evict_texture(TextureSlot *slot)
{
    if (!slot)
        return;
    Texture *texture = (Texture *)slot;
    if (texture->gl_image)
        gl_release(texture->gl_image);
    texture->gl_image = 0;
    if (texture->image)
        SDL_DestroyTexture(texture->image);
    texture->image = NULL;
    slot->used_in_scene = 0;
}

/* scale_mapped advances 16.16 source coordinates, including when capped. */
void expand_texture(const TextureSlot *slot, const Uint32 *colors, SDL_Surface *surface)
{
    Uint64 xstep = ((Uint64)slot->width << 16) / surface->w;
    Uint64 ystep = ((Uint64)slot->height << 16) / surface->h;
    Uint64 sy = 0;
    for (int y = 0; y < surface->h; ++y, sy += ystep) {
        Uint64 sx = 0;
        const byte *src = slot->pixels + (sy >> 16) * slot->stride;
        Uint32 *dest = (Uint32 *)((byte *)surface->pixels + y * surface->pitch);
        for (int x = 0; x < surface->w; ++x, sx += xstep)
            dest[x] = colors[src[sx >> 16]];
    }
}

int load_texture_surface(TextureSlot *slot)
{
    if (!slot || !slot->pixels || (!scene_renderer && !gl_enabled) || slot->width <= 0 ||
        slot->height <= 0 || slot->stride < slot->width)
        return 0;
    evict_texture(slot);
    int w = SDL_min(slot->width, max_texture_size);
    int h = SDL_min(slot->height, max_texture_size);
    SDL_Surface *surface = SDL_CreateSurface(w, h, SDL_PIXELFORMAT_ARGB8888);
    if (!surface)
        return 0;
    Uint32 colors[256];
    for (int i = 0; i < 256; ++i) {
        const byte *p = slot->palette + i * 3;
        colors[i] = 0xff000000u | pack_rgb888(p[0], p[1], p[2]);
    }
    if (slot->options & 1)
        colors[0] = 0;

    expand_texture(slot, colors, surface);
    Texture *texture = (Texture *)slot;
    if (gl_enabled)
        texture->gl_image = gl_upload(slot, colors, surface);
    else
        texture->image = SDL_CreateTextureFromSurface(scene_renderer, surface);
    SDL_DestroySurface(surface);
    if (!texture->image && !texture->gl_image)
        return 0;
    if (texture->image) {
        SDL_SetTextureBlendMode(texture->image, slot->options & 1 ? SDL_BLENDMODE_BLEND : SDL_BLENDMODE_NONE);
        SDL_SetTextureScaleMode(texture->image, renderer_options & 1 ? SDL_SCALEMODE_LINEAR : SDL_SCALEMODE_NEAREST);
    }
    slot->inv_width = 1.0f / slot->width;
    slot->inv_height = 1.0f / slot->height;
    slot->used_in_scene = scene_count ? scene_count : 1;
    return 1;
}

SDL_Texture *texture_image(TextureSlot *slot)
{
    if (!slot || (!slot->used_in_scene && !load_texture_surface(slot)))
        return NULL;
    return ((Texture *)slot)->image;
}

unsigned texture_gl_image(TextureSlot *slot)
{
    if (!slot || (!slot->used_in_scene && !load_texture_surface(slot)))
        return 0;
    return ((Texture *)slot)->gl_image;
}
