#include "render.h"
#include "gl.h"
#include <math.h>

/* SDL queues the draws. The game passes the batch by address only. */
struct Batch { int active; };
struct Batch main_batch, *current_batch;

void begin_batch(struct Batch *batch)
{
    current_batch = batch;
    batch->active = 1;
}

void end_batch(struct Batch *batch)
{
    batch->active = 0;
    current_batch = NULL;
}

static SDL_FColor diffuse(int material)
{
    RenderColor color;
    if (material <= -1024 && material >= -1027) {
        color = glass_rgba_or_stream_alpha.diffuse[-1024 - material];
    } else if (material < -1028 && material >= -1029 - 383) {
        color = glass_rgba_or_stream_alpha.diffuse[-1029 - material];
    } else {
        RGBQUAD entry = palette_rgb[material >= 0 ? 1 : -material & 255];
        color = (RenderColor){entry.rgbBlue, entry.rgbGreen, entry.rgbRed, 255};
    }
    unsigned rgb = pack_rgb888(color.r, color.g, color.b);
    return (SDL_FColor){(rgb >> 16) / 255.0f, ((rgb >> 8) & 255) / 255.0f,
                        (rgb & 255) / 255.0f, color.a / 255.0f};
}

static void submit(struct Vertex *vertices, TexUV *uv, RenderColor *colors, int material,
                   int count, bool projected)
{
    if (material == -1028 || count < 3)
        return;
    bool sky = material >= -1010 && material <= -990;
    TextureSlot *slot = NULL;
    if (!colors) {
        if (sky)
            slot = sky_material.texture;
        else if (material >= 0 && materials.active_textures && materials.active_textures[material])
            slot = materials.active_textures[material]->texture;
    }
    SDL_Texture *image = gl_enabled ? NULL : texture_image(slot);
    unsigned texture = gl_enabled ? texture_gl_image(slot) : 0;
    SDL_FColor flat = image || texture ? (SDL_FColor){1, 1, 1, 1} : diffuse(material);
    SDL_Vertex triangle[3] = {0};
    float depth[3] = {0};
    bool blend = colors || flat.a < 1 || (material <= -1024 && material >= -1412);
    for (int i = 0; i < count; ++i) {
        struct Vertex *v = vertices + i;
        SDL_Vertex *out = &triangle[SDL_min(i, 2)];
        out->position = (SDL_FPoint){v->x + video_left, v->y + video_top};
        out->color = flat;
        if (colors) {
            RenderColor c = colors[(renderer_options & 2) ? i : 0];
            out->color = (SDL_FColor){c.r / 255.0f, c.g / 255.0f, c.b / 255.0f, c.a / 255.0f};
        } else if (image || texture) {
            if (sky) {
                out->tex_coord.x = (backdrop_origin_x + v->x) * slot->inv_width;
                out->tex_coord.y = (material * 8 + 8360 - backdrop_origin_y + (int)v->y) * slot->inv_height;
            } else if (uv) {
                out->tex_coord.x = uv[i].u * slot->inv_width;
                out->tex_coord.y = uv[i].v * slot->inv_height;
            }
        }
        /* Point3D2D.z aliases position[2]. Vertex.z instead covers clipflags. */
        if (gl_enabled)
            depth[SDL_min(i, 2)] = projected ? v->position[2] : 1;
        if (i >= 2) {
            if (gl_enabled) {
                gl_triangle(triangle, depth, texture, sky, blend, projected);
            } else {
#if !SDL_VERSION_ATLEAST(3, 4, 0)
                SDL_Vertex clipped[3];
                for (int j = 0; j < 3; ++j) {
                    clipped[j] = triangle[j];
                    clipped[j].tex_coord.x = SDL_clamp(clipped[j].tex_coord.x, 0.0f, 1.0f);
                    clipped[j].tex_coord.y = SDL_clamp(clipped[j].tex_coord.y, 0.0f, 1.0f);
                }
                SDL_RenderGeometry(scene_renderer, image, clipped, 3, NULL, 0);
#else
                SDL_RenderGeometry(scene_renderer, image, triangle, 3, NULL, 0);
#endif
            }
            triangle[1] = triangle[2];
            depth[1] = depth[2];
        }
    }
}

void d3d_submit_triangle(int mode, int shade, struct Vertex *a, struct Vertex *b,
                         struct Vertex *c, TexUV *uv_a, TexUV *uv_b, TexUV *uv_c, int material)
{
    (void)mode;
    if (material == -1028)
        return;
    struct Vertex vertices[] = {*a, *b, *c};
    TexUV uv[3] = {0};
    if (material >= 0 && uv_a && uv_b && uv_c) {
        uv[0] = *uv_a;
        uv[1] = *uv_b;
        uv[2] = *uv_c;
    }
    /* Direct billboards and the palette flash use shade 0. The performance
     * menu assigns artificial depths to its rotating test triangles. */
    submit(vertices, uv, NULL, material, 3, shade && GAME_STATE.menu_mode != SubModePerf);
}

void d3d_submit_colored_triangle(struct Vertex *a, struct Vertex *b, struct Vertex *c,
                                 int material, RenderColor *color_a, RenderColor *color_b,
                                 RenderColor *color_c)
{
    if (material == -1028)
        return;
    struct Vertex vertices[] = {*a, *b, *c};
    RenderColor colors[] = {*color_a, *color_b, *color_c};
    submit(vertices, NULL, colors, material, 3, true);
}

void d3d_submit_fan(struct Vertex *vertices, TexUV *uv, int material, int count)
{
    submit(vertices, uv, NULL, material, count, true);
}

void d3d_submit_colored_fan(struct Vertex *vertices, RenderColor *colors, int material, int count)
{
    submit(vertices, NULL, colors, material, count, true);
}

void d3d_submit_line(struct Vertex *a, struct Vertex *b, int material_a, int material_b)
{
    SDL_FColor ca = diffuse(material_a), cb = diffuse(material_b);
    if (gl_enabled) {
        if (material_a != -1028 && material_b != -1028)
            gl_line(a, b, ca, cb, material_a == material_b);
        return;
    }
    float dx = b->x - a->x, dy = b->y - a->y;
    int steps = (int)ceilf(SDL_max(fabsf(dx), fabsf(dy)));
    if (!steps || material_a == material_b) {
        SDL_SetRenderDrawColorFloat(scene_renderer, ca.r, ca.g, ca.b, ca.a);
        SDL_RenderLine(scene_renderer, a->x + video_left, a->y + video_top,
                       b->x + video_left, b->y + video_top);
        return;
    }
    /* SDL_RenderLine has only one draw color. Interpolate the two endpoints. */
    for (int i = 0; i <= steps; ++i) {
        float t = (float)i / steps;
        SDL_SetRenderDrawColorFloat(scene_renderer, ca.r + (cb.r - ca.r) * t,
                                    ca.g + (cb.g - ca.g) * t, ca.b + (cb.b - ca.b) * t,
                                    ca.a + (cb.a - ca.a) * t);
        SDL_RenderPoint(scene_renderer, roundf(a->x + dx * t) + video_left,
                        roundf(a->y + dy * t) + video_top);
    }
}
