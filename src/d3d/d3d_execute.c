/* Inferred path d3d/d3d_execute.c from the PC function group. */
#include "d3d_execute.h"
#include "palette_win32.h"
#include "win_types.h"
#include "render_texture.h"
#include <string.h>

struct Batch *current_batch = NULL;
unsigned int execute_render_state = 0;
unsigned long execute_texture_handle = 0;

extern int max_batch_vertices, execute_buffer_bytes;
extern ExecuteDevice *d3d_device;
extern ExecuteViewport *d3d_viewport;
extern int renderer_options;
extern unsigned int device_caps;
extern unsigned long alpha_shade_mode;
extern unsigned long background_handle;
extern int video_left, video_top;

extern int scene_count;
extern matdef sky_material;
extern TextureSlot texture_resident;

extern RGBQUAD palette_rgb[256];
extern int backdrop_origin_x, backdrop_origin_y;

int load_texture_surface(TextureSlot *);
unsigned pack_rgb888(byte red, byte green, byte blue);
void d3d_unlock_batch(struct Batch *);

#define INSTRUCTION(batch) ((ExecuteInstruction *)(batch)->next_instruction)
#define STATE(batch) ((ExecuteState *)(batch)->next_instruction)
#define PROCESS(batch) ((ExecuteProcessVertices *)(batch)->next_instruction)
#define TRIANGLE(batch) ((ExecuteTriangle *)(batch)->next_instruction)
#define LINE(batch) ((ExecuteLine *)(batch)->next_instruction)

#define ADVANCE(batch, type) ((batch)->next_instruction = (byte *)((type *)(batch)->next_instruction + 1))

#define EMIT_INSTRUCTION(batch, op, type, n) do { \
    INSTRUCTION(batch)->opcode = (op); \
    INSTRUCTION(batch)->size = sizeof(type); \
    INSTRUCTION(batch)->count = (n); \
    ADVANCE((batch), ExecuteInstruction); \
} while (0)

#define EMIT_STATE(batch, id, argument) do { \
    STATE(batch)->state = (id); \
    STATE(batch)->value = (argument); \
    ADVANCE((batch), ExecuteState); \
} while (0)

int execute_state_count, execute_texture_count;

void d3d_reset_batch(struct Batch *batch)
{
    begin_batch(batch);
    execute_render_state = 0;
    execute_texture_handle = 0;
    execute_texture_count = 0;
    execute_state_count = 0;

    EMIT_INSTRUCTION(current_batch, OP_RENDER_STATE, ExecuteState, 19);
    /* The packed Direct3D line pattern uses repeat 0xffff and pattern 0x0010. */
    EMIT_STATE(current_batch, RS_LINE_PATTERN, 0x10ffff);
    EMIT_STATE(current_batch, RS_TEXTURE_HANDLE, 0);
    EMIT_STATE(current_batch, RS_TEXTURE_BLEND, TEXTURE_MODULATE);
    EMIT_STATE(current_batch, RS_ALPHA_BLEND, 0);
    EMIT_STATE(current_batch, RS_STIPPLED_ALPHA, 0);
    EMIT_STATE(current_batch, RS_STIPPLE, 0);
    EMIT_STATE(current_batch, RS_SPECULAR, 0);
    EMIT_STATE(current_batch, RS_FILL_MODE, FILL_SOLID);
    EMIT_STATE(current_batch, RS_SHADE_MODE, SHADE_FLAT);
    EMIT_STATE(current_batch, RS_Z_ENABLE, 0);
    EMIT_STATE(current_batch, RS_Z_WRITE, 0);
    EMIT_STATE(current_batch, RS_CULL_MODE, CULL_NONE);
    EMIT_STATE(current_batch, RS_TEXTURE_PERSPECTIVE, 1);
    EMIT_STATE(current_batch, RS_DITHER, 0);
    EMIT_STATE(current_batch, RS_ANTIALIAS, 0);
    if ((renderer_options & OPT_BILINEAR) & device_caps) {
        EMIT_STATE(current_batch, RS_TEXTURE_MAG, FILTER_LINEAR);
        EMIT_STATE(current_batch, RS_TEXTURE_MIN, FILTER_LINEAR);
    } else {
        EMIT_STATE(current_batch, RS_TEXTURE_MAG, FILTER_NEAREST);
        EMIT_STATE(current_batch, RS_TEXTURE_MIN, FILTER_NEAREST);
    }
    if (device_caps & OPT_SUBPIXEL) {
        EMIT_STATE(current_batch, RS_SUBPIXEL, 1);
        EMIT_STATE(current_batch, RS_SUBPIXEL_X, 1);
    } else {
        EMIT_STATE(current_batch, RS_SUBPIXEL, 0);
        EMIT_STATE(current_batch, RS_SUBPIXEL_X, 0);
    }
    EMIT_INSTRUCTION(current_batch, OP_RENDER_STATE, ExecuteState, 2);
    EMIT_STATE(current_batch, RS_DEST_BLEND, BLEND_INV_SRC_ALPHA);
    EMIT_STATE(current_batch, RS_SRC_BLEND, BLEND_SRC_ALPHA);
    EMIT_INSTRUCTION(current_batch, OP_LIGHT_STATE, ExecuteState, 1);
    STATE(current_batch)->state = LIGHT_MATERIAL;
    /* Keep this scoped copy for the original Watcom instruction sequence. */
    {
        unsigned long material = background_handle;
        STATE(current_batch)->value = material;
    }
    ADVANCE(current_batch, ExecuteState);
    end_batch(batch);
}

void begin_batch(struct Batch *batch)
{
    current_batch = batch;
    if (batch->locked)
        return;

    memset(&batch->desc, 0, sizeof(batch->desc));
    batch->desc.size = sizeof(batch->desc);
    if (batch->buffer->methods->lock(batch->buffer, &batch->desc) != 0) {
        debug_error("Cannot lock execute buffer");
        return;
    }
    memset(batch->desc.data, 0, execute_buffer_bytes);
    batch->open_lines = NULL;
    batch->process_vertices = NULL;
    batch->vertex_count = 0;
    batch->line_count = 0;
    batch->point_count = 0;
    {
        ExecuteVertex *vertices = batch->desc.data;
        batch->locked = 1;
        batch->vertices = vertices;
        batch->next_vertex = vertices;
        batch->instructions = (byte *)(vertices + max_batch_vertices);
        batch->next_instruction = batch->instructions;
    }
    batch->open_triangles = batch->points = batch->open_lines;
}

void d3d_unlock_batch(struct Batch *batch)
{
    long result;

    if (!batch->locked)
        return;

    result = batch->buffer->methods->unlock(batch->buffer);
    if (!result) {
        current_batch = NULL;
        batch->locked = 0;
    } else {
        debug_error("Cannot unlock execute buffer");
        debug_error(d3d_error_string(result));
    }
}

/* The original can submit the previous counts even when the batch was never locked. */
void end_batch(struct Batch *batch)
{
    ExecuteData data;
    long result;

    if (batch->locked) {
        INSTRUCTION(batch)->opcode = OP_EXIT;
        INSTRUCTION(batch)->size = 0;
        INSTRUCTION(batch)->count = 0;
        ADVANCE(batch, ExecuteInstruction);
        d3d_unlock_batch(batch);
    }

    memset(&data, 0, sizeof(data));
    data.size = sizeof(data);
    data.vertex_count = batch->vertex_count;
    data.instruction_offset = batch->instructions - (byte *)batch->vertices;
    data.instruction_length = batch->next_instruction - batch->instructions;

    result = batch->buffer->methods->set_execute_data(batch->buffer, &data);
    if (result) {
        debug_error("Error setting execute data");
        debug_error(d3d_error_string(result));
    } else {
        result = d3d_device->methods->execute(d3d_device, batch->buffer,
                                                 d3d_viewport, EXECUTE_UNCLIPPED);
        if (result) {
            debug_error("Error executing execute buffer");
            debug_error(d3d_error_string(result));
        }
    }
}

#define EMIT_RENDER_STATE_HEADER(header) do { \
    if (!(header)) { \
        current_batch->open_lines = NULL; \
        current_batch->open_triangles = NULL; \
        (header) = INSTRUCTION(current_batch); \
        EMIT_INSTRUCTION(current_batch, OP_RENDER_STATE, ExecuteState, 1); \
    } else { \
        ++(header)->count; \
    } \
} while (0)

#define BACKDROP_MATERIAL(id) ((id) <= MATERIAL_BACKDROP_LAST && (id) >= MATERIAL_BACKDROP_FIRST)
#define COLOR_WITH_ALPHA(color) \
    (((unsigned long)(color).a << 24) | pack_rgb888((color).r, (color).g, (color).b))
#define DIM_COLOR_WITH_ALPHA(color) \
    (((unsigned long)(color).a << 24) | pack_rgb888((color).r >> 1, (color).g >> 1, (color).b >> 1))

void d3d_set_material(int material, TextureSlot **texture, unsigned long *diffuse, int smooth)
{
    ExecuteInstruction *state_header = NULL;
    unsigned int state, changed;
    matdef *entry;

    if (texture != NULL) {
        if (material >= 0) {
            entry = materials.matdefindx[material];
            if (entry) {
                TextureSlot *slot = entry->texture;
                *texture = slot;
            } else {
                *texture = NULL;
            }
        } else if (BACKDROP_MATERIAL(material)) {
            *texture = sky_material.texture;
        } else {
            *texture = NULL;
        }
        if (*texture) {
            if ((*texture)->used_in_scene == 0) {
                load_texture_surface(*texture);
            } else if ((*texture)->used_in_scene != scene_count) {
                if ((*texture)->next)
                    (*texture)->next->prev = (*texture)->prev;
                (*texture)->prev->next = (*texture)->next;
                (*texture)->prev = texture_resident.prev;
                (*texture)->next = &texture_resident;
                texture_resident.prev = *texture;
                (*texture)->prev->next = *texture;
                (*texture)->used_in_scene = scene_count;
            }
        }
    }

    if (texture == NULL || *texture == NULL) {
        if (material <= MATERIAL_GLASS_FIRST && material >= MATERIAL_GLASS_LAST) {
            int color = MATERIAL_GLASS_FIRST - material;
            unsigned shade;
            if (renderer_options & OPT_STIPPLED_ALPHA)
                *diffuse = DIM_COLOR_WITH_ALPHA(glass_rgba_or_stream_alpha.diffuse[color]);
            else
                *diffuse = COLOR_WITH_ALPHA(glass_rgba_or_stream_alpha.diffuse[color]);
            shade = alpha_shade_mode;
            state = shade | STATE_ALPHA;
        } else if (material < MATERIAL_SKIP) {
            unsigned shade;
            material = MATERIAL_TINT_FIRST - material;
            if (renderer_options & OPT_STIPPLED_ALPHA)
                *diffuse = DIM_COLOR_WITH_ALPHA(glass_rgba_or_stream_alpha.diffuse[material]);
            else
                *diffuse = COLOR_WITH_ALPHA(glass_rgba_or_stream_alpha.diffuse[material]);
            shade = alpha_shade_mode;
            state = shade | STATE_ALPHA;
        } else if (material >= 0) {
            *diffuse = pack_rgb888(palette_rgb[1].rgbRed, palette_rgb[1].rgbGreen,
                                    palette_rgb[1].rgbBlue);
            state = 0;
        } else {
            material = -material & 255;
            *diffuse = pack_rgb888(palette_rgb[material].rgbRed, palette_rgb[material].rgbGreen,
                                    palette_rgb[material].rgbBlue);
            state = 0;
        }
        if (!texture && ((renderer_options & device_caps) & OPT_SMOOTH_STREAM))
            state |= STATE_GOURAUD;
    } else {
        *diffuse = 0xffffffffUL;
        if (BACKDROP_MATERIAL(material))
            state = STATE_TEXTURE | STATE_BACKDROP;
        else
            state = STATE_TEXTURE;

        if ((*texture)->handle != execute_texture_handle) {
            EMIT_RENDER_STATE_HEADER(state_header);
            EMIT_STATE(current_batch, RS_TEXTURE_HANDLE, (*texture)->handle);
            execute_texture_handle = (*texture)->handle;
        }
        if ((*texture)->options & 1) {
            if (renderer_options & OPT_TEXTURE_ALPHA)
                state |= alpha_shade_mode | STATE_ALPHA | STATE_MODULATE_ALPHA;
            else
                state |= STATE_ALPHA;
        }
    }

    if (smooth)
        state |= STATE_GOURAUD;
    if (state == execute_render_state)
        return;
    changed = execute_render_state ^ state;

    if (changed & STATE_MODULATE_ALPHA) {
        EMIT_RENDER_STATE_HEADER(state_header);
        if (state & STATE_MODULATE_ALPHA)
            EMIT_STATE(current_batch, RS_TEXTURE_BLEND, TEXTURE_MODULATE_ALPHA);
        else
            EMIT_STATE(current_batch, RS_TEXTURE_BLEND, TEXTURE_MODULATE);
    }
    if ((changed & STATE_TEXTURE) && (execute_render_state & STATE_TEXTURE)) {
        EMIT_RENDER_STATE_HEADER(state_header);
        EMIT_STATE(current_batch, RS_TEXTURE_HANDLE, 0);
        execute_texture_handle = 0;
    }
    if (changed & STATE_GOURAUD) {
        EMIT_RENDER_STATE_HEADER(state_header);
        if (execute_render_state & STATE_GOURAUD)
            EMIT_STATE(current_batch, RS_SHADE_MODE, SHADE_FLAT);
        else
            EMIT_STATE(current_batch, RS_SHADE_MODE, SHADE_GOURAUD);
    }
    if (changed & STATE_ALPHA) {
        EMIT_RENDER_STATE_HEADER(state_header);
        if (execute_render_state & STATE_ALPHA) {
            if (renderer_options & OPT_STIPPLED_ALPHA) {
                ++state_header->count;
                EMIT_STATE(current_batch, RS_STIPPLED_ALPHA, 0);
                EMIT_STATE(current_batch, RS_STIPPLE, 0);
            } else {
                EMIT_STATE(current_batch, RS_ALPHA_BLEND, 0);
            }
        } else {
            if (renderer_options & OPT_STIPPLED_ALPHA) {
                ++state_header->count;
                EMIT_STATE(current_batch, RS_STIPPLED_ALPHA, 1);
                EMIT_STATE(current_batch, RS_STIPPLE, 1);
            } else {
                EMIT_STATE(current_batch, RS_ALPHA_BLEND, 1);
            }
        }
    }
    execute_render_state = state;
}

void d3d_backdrop_uv(TextureSlot *texture, int material, struct Vertex *vertex,
                     ExecuteVertex *out)
{
    out->u = (backdrop_origin_x + vertex->x) * texture->inv_width;
    /* Each material step spans eight sky rows, with row zero at material -1045. */
    out->v = ((material * 8 + 8360 - backdrop_origin_y) + (int)vertex->y) * texture->inv_height;
}

/* The capacity guard counts vertices only. The following execute instructions share the same buffer. */
#define ENSURE_SPACE(n) do { \
    if (current_batch->vertex_count + (n) >= max_batch_vertices) { \
        struct Batch *batch = current_batch; \
        end_batch(batch); \
        begin_batch(batch); \
    } \
} while (0)

#define START_VERTEX_COPY() do { \
    if (current_batch->vertex_count == 0) { \
        EMIT_INSTRUCTION(current_batch, OP_PROCESS_VERTICES, ExecuteProcessVertices, 1); \
        current_batch->process_vertices = PROCESS(current_batch); \
        PROCESS(current_batch)->flags = PROCESS_COPY; \
        PROCESS(current_batch)->start = 0; \
        PROCESS(current_batch)->dest = 0; \
        PROCESS(current_batch)->count = 0; \
        PROCESS(current_batch)->reserved = 0; \
        ADVANCE(current_batch, ExecuteProcessVertices); \
    } \
} while (0)

/* Emit an empty triangle instruction when needed to align the next triangle data. */
#define ALIGN_TRIANGLES() do { \
    if (((unsigned long)current_batch->next_instruction & 7) == 0) \
        EMIT_INSTRUCTION(current_batch, OP_TRIANGLE, ExecuteTriangle, 0); \
} while (0)

#define BEGIN_TRIANGLES(n) do { \
    if (current_batch->open_triangles == NULL) { \
        ALIGN_TRIANGLES(); \
        current_batch->open_lines = NULL; \
        current_batch->open_triangles = INSTRUCTION(current_batch); \
        EMIT_INSTRUCTION(current_batch, OP_TRIANGLE, ExecuteTriangle, (n)); \
    } else { \
        current_batch->open_triangles->count += (n); \
    } \
} while (0)

#define EMIT_TRIANGLE(a, b, c, f) do { \
    TRIANGLE(current_batch)->v1 = (a); \
    TRIANGLE(current_batch)->v2 = (b); \
    TRIANGLE(current_batch)->v3 = (c); \
    TRIANGLE(current_batch)->flags = (f); \
    ADVANCE(current_batch, ExecuteTriangle); \
} while (0)

#define END_VERTICES(n) do { \
    current_batch->vertex_count += (n); \
    current_batch->process_vertices->count += (n); \
} while (0)

#define COPY_POSITION(out, in) do { \
    (out).x = (in).x + video_left; \
    (out).y = (in).y + video_top; \
    (out).z = (in).position[2]; \
} while (0)

#define COPY_UV(out, in, u_scale, v_scale) do { \
    (out).u = (in).u * (u_scale); \
    (out).v = (in).v * (v_scale); \
} while (0)

#define ARGB(color) (((unsigned long)(color).a << 24) | ((unsigned long)(color).r << 16) | \
                     ((unsigned long)(color).g << 8) | (color).b)

void d3d_submit_triangle(int unused_mode, int unused_shade, struct Vertex *a, struct Vertex *b,
                         struct Vertex *c, TexUV *uv_a, TexUV *uv_b, TexUV *uv_c,
                         int material)
{
    ExecuteVertex *out;
    float scale_v;
    unsigned long color;
    TextureSlot *texture;
    float scale_u;

    if (material == MATERIAL_SKIP)
        return;

    ENSURE_SPACE(3);
    START_VERTEX_COPY();
    out = current_batch->next_vertex;
    current_batch->next_vertex += 3;

    d3d_set_material(material, &texture, &color, 0);
    if (texture != NULL) {
        if (BACKDROP_MATERIAL(material)) {
            d3d_backdrop_uv(texture, material, a, &out[0]);
            d3d_backdrop_uv(texture, material, b, &out[1]);
            d3d_backdrop_uv(texture, material, c, &out[2]);
            out[0].rhw = 1.0f;
            out[1].rhw = 1.0f;
            out[2].rhw = 1.0f;
        } else {
            scale_u = texture->inv_width;
            scale_v = texture->inv_height;
            COPY_UV(out[0], *uv_a, scale_u, scale_v);
            COPY_UV(out[1], *uv_b, scale_u, scale_v);
            COPY_UV(out[2], *uv_c, scale_u, scale_v);
            out[0].rhw = 1.0f / a->position[2];
            out[1].rhw = 1.0f / b->position[2];
            out[2].rhw = 1.0f / c->position[2];
        }
    } else {
        out[0].rhw = 1.0f;
        out[1].rhw = 1.0f;
        out[2].rhw = 1.0f;
    }

    COPY_POSITION(out[0], *a);
    COPY_POSITION(out[1], *b);
    COPY_POSITION(out[2], *c);
    out[0].specular = out[1].specular = out[2].specular = 0;
    out[0].diffuse = out[1].diffuse = out[2].diffuse = color;

    BEGIN_TRIANGLES(1);
    EMIT_TRIANGLE(current_batch->vertex_count, current_batch->vertex_count + 1,
                  current_batch->vertex_count + 2, TRIANGLE_START);
    END_VERTICES(3);
}

void d3d_submit_colored_triangle(struct Vertex *a, struct Vertex *b, struct Vertex *c,
                                 int material, RenderColor *color_a, RenderColor *color_b,
                                 RenderColor *color_c)
{
    struct Batch *batch;
    ExecuteVertex *out;
    unsigned long color;

    if (material == MATERIAL_SKIP)
        return;

    ENSURE_SPACE(3);
    START_VERTEX_COPY();
    batch = current_batch;
    out = batch->next_vertex;
    batch->next_vertex += 3;

    d3d_set_material(material, NULL, &color, 0);
    out[0].rhw = 1.0f / a->position[2];
    out[1].rhw = 1.0f / b->position[2];
    out[2].rhw = 1.0f / c->position[2];
    COPY_POSITION(out[0], *a);
    COPY_POSITION(out[1], *b);
    COPY_POSITION(out[2], *c);
    out[0].specular = out[1].specular = out[2].specular = 0;
    out[0].diffuse = ARGB(*color_a);
    out[1].diffuse = ARGB(*color_b);
    out[2].diffuse = ARGB(*color_c);

    BEGIN_TRIANGLES(1);
    EMIT_TRIANGLE(current_batch->vertex_count, current_batch->vertex_count + 1,
                  current_batch->vertex_count + 2, TRIANGLE_START);
    END_VERTICES(3);
}

void d3d_submit_fan(struct Vertex *vertices, TexUV *uv, int material, int count)
{
    ExecuteVertex *out;
    unsigned long color;
    TextureSlot *texture;
    int i;

    if (material == MATERIAL_SKIP)
        return;

    ENSURE_SPACE(count);
    if (current_batch->vertex_count == 0) {
        ExecuteProcessVertices *process;
        EMIT_INSTRUCTION(current_batch, OP_PROCESS_VERTICES, ExecuteProcessVertices, 1);
        current_batch->process_vertices = process = PROCESS(current_batch);
        process->flags = PROCESS_COPY;
        PROCESS(current_batch)->start = 0;
        PROCESS(current_batch)->dest = 0;
        PROCESS(current_batch)->count = 0;
        PROCESS(current_batch)->reserved = 0;
        ADVANCE(current_batch, ExecuteProcessVertices);
    }
    out = current_batch->next_vertex;
    current_batch->next_vertex = out + count;

    d3d_set_material(material, &texture, &color, 0);
    if (texture != NULL) {
        if (BACKDROP_MATERIAL(material)) {
            for (i = 0; i < count; ++i) {
                d3d_backdrop_uv(texture, material, &vertices[i], &out[i]);
                out[i].rhw = 1.0f;
            }
        } else {
            float scale_u = texture->inv_width;
            float scale_v = texture->inv_height;
            for (i = 0; i < count; ++i) {
                COPY_UV(out[i], uv[i], scale_u, scale_v);
                out[i].rhw = 1.0 / vertices[i].position[2];
            }
        }
    } else {
        int j;
        for (j = 0; j < count; ++j)
            out[j].rhw = 1.0f;
    }

    for (i = 0; i < count; ++i) {
        COPY_POSITION(out[i], vertices[i]);
        out[i].specular = 0;
        out[i].diffuse = color;
    }

    BEGIN_TRIANGLES(count - 2);
    EMIT_TRIANGLE(current_batch->vertex_count, current_batch->vertex_count + 1,
                  current_batch->vertex_count + 2, TRIANGLE_START);
    for (i = 3; i < count; ++i) {
        unsigned short base;
        TRIANGLE(current_batch)->v1 = current_batch->vertex_count;
        TRIANGLE(current_batch)->v2 = current_batch->vertex_count + i - 1;
        base = current_batch->vertex_count;
        TRIANGLE(current_batch)->v3 = base + i;
        TRIANGLE(current_batch)->flags = TRIANGLE_EVEN;
        ADVANCE(current_batch, ExecuteTriangle);
    }
    END_VERTICES(count);
}

void d3d_submit_colored_fan(struct Vertex *vertices, RenderColor *colors, int material,
                            int count)
{
    ExecuteVertex *out;
    unsigned long color;
    int i;

    if (material == MATERIAL_SKIP)
        return;

    ENSURE_SPACE(count);
    START_VERTEX_COPY();
    out = current_batch->next_vertex;
    current_batch->next_vertex = out + count;

    d3d_set_material(material, NULL, &color, 0);
    for (i = 0; i < count; ++i) {
        out[i].rhw = 1.0 / vertices[i].position[2];
        COPY_POSITION(out[i], vertices[i]);
        out[i].specular = 0;
        out[i].diffuse = ARGB(colors[i]);
    }

    BEGIN_TRIANGLES(count - 2);
    EMIT_TRIANGLE(current_batch->vertex_count, current_batch->vertex_count + 1,
                  current_batch->vertex_count + 2, TRIANGLE_START);
    for (i = 3; i < count; ++i) {
        EMIT_TRIANGLE(current_batch->vertex_count, current_batch->vertex_count + i - 1,
                      current_batch->vertex_count + i, TRIANGLE_EVEN);
    }
    END_VERTICES(count);
}

void d3d_submit_line(struct Vertex *a, struct Vertex *b, int material_a, int material_b)
{
    ExecuteVertex *out;

    ENSURE_SPACE(2);
    START_VERTEX_COPY();
    out = current_batch->next_vertex;
    current_batch->next_vertex += 2;

    if (material_b == material_a) {
        d3d_set_material(material_a, NULL, &out[0].diffuse, 0);
        out[1].diffuse = out[0].diffuse;
    } else {
        d3d_set_material(material_a, NULL, &out[0].diffuse, 1);
        d3d_set_material(material_b, NULL, &out[1].diffuse, 1);
    }

    out[0].x = a->x + video_left;
    out[0].y = a->y + video_top;
    out[0].z = a->position[2];
    out[0].rhw = 1.0f / a->position[2];
    out[0].specular = 0;
    COPY_POSITION(out[1], *b);
    out[1].rhw = 1.0f / b->position[2];
    out[1].specular = 0;

    /* The original never opens a shared line header here, so each line emits its own instruction.
     * Preserve the unused branch. */
    if (current_batch->open_lines == NULL) {
        current_batch->open_triangles = NULL;
        ALIGN_TRIANGLES();
        EMIT_INSTRUCTION(current_batch, OP_LINE, ExecuteLine, 1);
    } else {
        ++current_batch->open_lines->count;
    }
    LINE(current_batch)->v1 = current_batch->vertex_count;
    LINE(current_batch)->v2 = current_batch->vertex_count + 1;
    ADVANCE(current_batch, ExecuteLine);
    END_VERTICES(2);
}
