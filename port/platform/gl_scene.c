#include "gl.h"
#include "gl_api.h"
#include <math.h>
#include <stddef.h>

typedef struct {
    float x, y, depth;
    SDL_FPoint uv;
    SDL_FColor color;
} SceneVertex;

typedef struct {
    GLuint texture;
    bool test, write, blend;
    int first, count;
} Draw;

static SceneVertex vertices[12288];
static Draw draws[2048];
static int vertex_count, draw_count;
static GLint mode;
static float anisotropy;

/* The game has already divided by camera z. Reconstruct clip space so
 * smooth varyings use 1/z. A zero weight denotes the screen-mapped sky. */
static const char vertex_shader[] =
    "#version 330 core\n"
    "layout(location=0) in vec3 point;\n"
    "layout(location=1) in vec2 uv;\n"
    "layout(location=2) in vec4 color;\n"
    "out vec2 texcoord;\n"
    "out vec4 diffuse;\n"
    "void main() {\n"
    "    vec2 screen = point.xy / vec2(320, -240) + vec2(-1, 1);\n"
    "    float w = point.z == 0.0 ? 1.0 : point.z;\n"
    "    float z = point.z == 0.0 ? 1.0 : w - 0.1;\n"
    "    gl_Position = vec4(screen * w, z, w);\n"
    "    texcoord = uv;\n"
    "    diffuse = color;\n"
    "}\n";

static const char fragment_shader[] =
    "#version 330 core\n"
    "uniform sampler2D image;\n"
    "uniform int mode;\n"
    "in vec2 texcoord;\n"
    "in vec4 diffuse;\n"
    "out vec4 pixel;\n"
    "void main() {\n"
    "    if (mode == 0) pixel = diffuse;\n"
    "    else {\n"
    "        pixel = texture(image, texcoord);\n"
    "        if (mode == 1) {\n"
    "            if (pixel.a < 0.5) discard;\n"
    "            pixel.a = 1.0;\n"
    "        }\n"
    "    }\n"
    "}\n";

static bool attach(GLuint program, GLenum kind, const char *source)
{
    GLuint shader = gl.CreateShader(kind);
    gl.ShaderSource(shader, 1, &source, NULL);
    gl.CompileShader(shader);
    GLint ok;
    gl.GetShaderiv(shader, GL_COMPILE_STATUS, &ok);
    if (ok) {
        gl.AttachShader(program, shader);
    } else {
        char log[1024] = "";
        gl.GetShaderInfoLog(shader, sizeof log, NULL, log);
        SDL_SetError("GLSL compile: %s", log);
    }
    gl.DeleteShader(shader);
    return ok != 0;
}

bool gl_scene_init(void)
{
    vertex_count = draw_count = 0;
    GLuint program = gl.CreateProgram();
    if (!attach(program, GL_VERTEX_SHADER, vertex_shader) ||
        !attach(program, GL_FRAGMENT_SHADER, fragment_shader))
        return false;
    gl.LinkProgram(program);
    GLint ok;
    gl.GetProgramiv(program, GL_LINK_STATUS, &ok);
    if (!ok) {
        char log[1024] = "";
        gl.GetProgramInfoLog(program, sizeof log, NULL, log);
        return SDL_SetError("GLSL link: %s", log);
    }
    gl.UseProgram(program);
    mode = gl.GetUniformLocation(program, "mode");
    GLuint vao, vbo;
    gl.GenVertexArrays(1, &vao);
    gl.BindVertexArray(vao);
    gl.GenBuffers(1, &vbo);
    gl.BindBuffer(GL_ARRAY_BUFFER, vbo);
    gl.VertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, sizeof(SceneVertex), NULL);
    gl.VertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, sizeof(SceneVertex), (void *)offsetof(SceneVertex, uv));
    gl.VertexAttribPointer(2, 4, GL_FLOAT, GL_FALSE, sizeof(SceneVertex), (void *)offsetof(SceneVertex, color));
    for (GLuint i = 0; i < 3; ++i)
        gl.EnableVertexAttribArray(i);
    gl.DepthFunc(GL_LEQUAL);

    anisotropy = 1;
    if (video.linear && video.anisotropy > 1 &&
        (SDL_GL_ExtensionSupported("GL_EXT_texture_filter_anisotropic") ||
         SDL_GL_ExtensionSupported("GL_ARB_texture_filter_anisotropic"))) {
        GLfloat limit;
        gl.GetFloatv(GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT, &limit);
        anisotropy = SDL_min(limit, video.anisotropy);
    }
    return true;
}

void gl_draw_screen(GLuint texture)
{
    static const SceneVertex quad[] = {
        {0, 0, 1, {0,0}, {1,1,1,1}}, {0, 480, 1, {0,1}, {1,1,1,1}},
        {640, 0, 1, {1,0}, {1,1,1,1}}, {640, 480, 1, {1,1}, {1,1,1,1}}
    };
    gl.Disable(GL_DEPTH_TEST);
    gl.Enable(GL_BLEND);
    gl.BlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    gl.BindTexture(GL_TEXTURE_2D, texture);
    gl.Uniform1i(mode, 2);
    gl.BufferData(GL_ARRAY_BUFFER, sizeof quad, quad, GL_STREAM_DRAW);
    gl.DrawArrays(GL_TRIANGLE_STRIP, 0, 4);
}

void gl_flush(void)
{
    if (!vertex_count)
        return;
    gl.BufferData(GL_ARRAY_BUFFER, vertex_count * sizeof *vertices, vertices, GL_STREAM_DRAW);
    gl.BlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    for (int i = 0; i < draw_count; ++i) {
        const Draw *d = draws + i;
        (d->test ? gl.Enable : gl.Disable)(GL_DEPTH_TEST);
        gl.DepthMask(d->write);
        (d->blend ? gl.Enable : gl.Disable)(GL_BLEND);
        gl.Uniform1i(mode, d->texture ? 1 : 0);
        gl.BindTexture(GL_TEXTURE_2D, d->texture);
        gl.DrawArrays(GL_TRIANGLES, d->first, d->count);
    }
    vertex_count = draw_count = 0;
}

static SceneVertex *reserve(int count, GLuint texture, bool test, bool write, bool blend)
{
    gl_prepare_draw();
    if (vertex_count + count > (int)SDL_arraysize(vertices) || draw_count == (int)SDL_arraysize(draws))
        gl_flush();
    Draw *prev = draw_count ? &draws[draw_count - 1] : NULL;
    if (prev && prev->texture == texture && prev->test == test && prev->write == write && prev->blend == blend)
        prev->count += count;
    else
        draws[draw_count++] = (Draw){texture, test, write, blend, vertex_count, count};
    SceneVertex *out = vertices + vertex_count;
    vertex_count += count;
    return out;
}

void gl_triangle(const SDL_Vertex triangle[3], const float depth[3], GLuint texture,
                 bool sky, bool blend, bool projected)
{
    for (int i = 0; i < 3; ++i)
        if (!(depth[i] > 0) || !isfinite(depth[i]))
            projected = false;
    bool test = video.depth && (projected || sky);
    SceneVertex *v = reserve(3, texture, test, test && !sky && !blend, blend);
    for (int i = 0; i < 3; ++i) {
        const SDL_Vertex *s = triangle + i;
        float z = sky ? 0 : projected ? SDL_max(0.05f, depth[i]) : 1;
        v[i] = (SceneVertex){s->position.x, s->position.y, z, s->tex_coord, s->color};
    }
}

/* A line covers one logical pixel even on devices restricted to 1px GL lines.
 * In particular, adjacent horizontal airstrike spans must meet. */
void gl_line(const struct Vertex *a, const struct Vertex *b, SDL_FColor ca, SDL_FColor cb, bool edge)
{
    float za = a->position[2], zb = b->position[2];
    /* BSP outlines straddle their own faces and fight with their depth. */
    bool projected = !edge && za > 0 && zb > 0 && za != zb && GAME_STATE.menu_mode != SubModeD3D;
    if (!projected)
        za = zb = 1;
    float dx = b->x - a->x, dy = b->y - a->y;
    float len = hypotf(dx, dy);
    float x = len ? 0.5f * dx / len : 0.5f, y = len ? 0.5f * dy / len : 0;
    float ax = video_left + a->x + 0.5f - x, ay = video_top + a->y + 0.5f - y;
    float bx = video_left + b->x + 0.5f + x, by = video_top + b->y + 0.5f + y;
    SceneVertex *v = reserve(6, 0, video.depth && projected, false, ca.a < 1 || cb.a < 1);
    v[0] = (SceneVertex){ax - y, ay + x, za, {0,0}, ca};
    v[1] = (SceneVertex){ax + y, ay - x, za, {0,0}, ca};
    v[2] = (SceneVertex){bx - y, by + x, zb, {0,0}, cb};
    v[3] = v[2];
    v[4] = v[1];
    v[5] = (SceneVertex){bx + y, by - x, zb, {0,0}, cb};
}

/* Flood the RGB of keyed texels from the nearest opaque texel across
 * wrapping edges. Alpha 1 marks visited holes until the flood finishes. */
static void fill_holes(Uint32 *pixels, int w, int h)
{
    int *queue = SDL_malloc((size_t)w * h * sizeof *queue);
    if (!queue)
        return;
    int tail = 0;
    for (int i = 0; i < w*h; ++i)
        if (pixels[i])
            queue[tail++] = i;
    for (int head = 0; head < tail; ++head) {
        int p = queue[head], x = p % w;
        int adjacent[] = {x ? p-1 : p+w-1, x+1 < w ? p+1 : p-w+1,
                          p >= w ? p-w : p+w*(h-1), p+w < w*h ? p+w : p-w*(h-1)};
        for (int j = 0; j < 4; ++j) {
            int k = adjacent[j];
            if (!pixels[k]) {
                pixels[k] = pixels[p] & 0x01ffffffu;
                queue[tail++] = k;
            }
        }
    }
    for (int i = 0; i < w*h; ++i)
        if (pixels[i] < 0xff000000u)
            pixels[i] &= 0xffffffu;
    SDL_free(queue);
}

GLuint gl_upload(const TextureSlot *slot, const Uint32 palette[256], SDL_Surface *scaled)
{
    SDL_Surface *surface = scaled;
    if (video.full_size && (slot->width != scaled->w || slot->height != scaled->h)) {
        SDL_Surface *full = SDL_CreateSurface(slot->width, slot->height, SDL_PIXELFORMAT_ARGB8888);
        if (full) {
            expand_texture(slot, palette, full);
            surface = full;
        }
    }
    int w = surface->w, h = surface->h;
    if ((slot->options & 1) && video.linear)
        fill_holes(surface->pixels, w, h);
    GLuint id;
    gl.GenTextures(1, &id);
    gl.BindTexture(GL_TEXTURE_2D, id);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, video.linear ? GL_LINEAR_MIPMAP_LINEAR : GL_NEAREST);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, video.linear ? GL_LINEAR : GL_NEAREST);
    if (anisotropy > 1)
        gl.TexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAX_ANISOTROPY_EXT, anisotropy);
    gl.TexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_BGRA, GL_UNSIGNED_BYTE, surface->pixels);
    if (video.linear)
        gl.GenerateMipmap(GL_TEXTURE_2D);
    if (surface != scaled)
        SDL_DestroySurface(surface);
    return id;
}

void gl_release(GLuint texture)
{
    gl_flush();
    gl.DeleteTextures(1, &texture);
}
