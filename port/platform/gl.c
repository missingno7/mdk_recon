#include "gl.h"
#include "gl_api.h"
#include "native2d.h"
#include <stdio.h>
#include <string.h>

GLFunctions gl;
bool gl_enabled;
static SDL_GLContext context;
static GLuint background, overlay;
static Uint16 *frame;
static Uint16 snapshot[640 * 480], unmarked[640 * 480], staging[640 * 480];
static Uint32 changes[640 * 480];
static bool drawing, cpu_access, clear_depth, scene_drawn;
static bool cpu_background, have_target;
static int view_left, view_top;
static int max_size, samples;
static bool profile;
static Uint64 layer_ns, frame_ns, scenes, overlays, frame_overlays;

typedef struct {
    int w, h;
    GLuint scene, color, depth, resolve, resolved_color;
} Target;
static Target target;

static SDL_Rect viewport(SDL_Window *window)
{
    int w, h;
    SDL_GetWindowSizeInPixels(window, &w, &h);
    int width = SDL_min(w, h * 4 / 3), height = SDL_min(h, w * 3 / 4);
    return (SDL_Rect){(w - width) / 2, (h - height) / 2, width, height};
}

static GLuint attachment(GLenum point, GLenum format, int w, int h, int msaa)
{
    GLuint rb;
    gl.GenRenderbuffers(1, &rb);
    gl.BindRenderbuffer(GL_RENDERBUFFER, rb);
    gl.RenderbufferStorageMultisample(GL_RENDERBUFFER, msaa, format, w, h);
    gl.FramebufferRenderbuffer(GL_FRAMEBUFFER, point, GL_RENDERBUFFER, rb);
    return rb;
}

static void destroy_target(Target *t)
{
    GLuint buffers[] = {t->color, t->depth, t->resolved_color};
    GLuint fbos[] = {t->scene, t->resolve};
    gl.DeleteRenderbuffers(3, buffers);
    gl.DeleteFramebuffers(2, fbos);
    SDL_zero(*t);
}

static bool allocate_target(int w, int h)
{
    Target t = {.w = w, .h = h};
    gl.GenFramebuffers(1, &t.scene);
    gl.BindFramebuffer(GL_FRAMEBUFFER, t.scene);
    t.color = attachment(GL_COLOR_ATTACHMENT0, GL_RGBA8, w, h, samples);
    if (video.depth)
        t.depth = attachment(GL_DEPTH_ATTACHMENT, GL_DEPTH_COMPONENT24, w, h, samples);
    bool ok = gl.CheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE;
    if (samples && ok) {
        gl.GenFramebuffers(1, &t.resolve);
        gl.BindFramebuffer(GL_FRAMEBUFFER, t.resolve);
        t.resolved_color = attachment(GL_COLOR_ATTACHMENT0, GL_RGBA8, w, h, 0);
        ok = gl.CheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE;
    }
    if (gl.GetError() != GL_NO_ERROR || !ok) {
        destroy_target(&t);
        return false;
    }
    destroy_target(&target);
    have_target = false;
    target = t;
    return true;
}

static bool resize_target(SDL_Rect rect)
{
    int w = SDL_max(1, (rect.w * video.scale + 50) / 100);
    int h = SDL_max(1, (rect.h * video.scale + 50) / 100);
    if (w > max_size) {
        h = SDL_max(1, (int)((Sint64)h * max_size / w));
        w = max_size;
    }
    if (target.w == w && target.h == h)
        return true;
    if (allocate_target(w, h))
        return true;
    if (samples) {
        fprintf(stderr, "mdk: cannot allocate multisample target, disabling MSAA\n");
        samples = 0;
        if (allocate_target(w, h))
            return true;
    }
    return target.scene != 0;
}

static GLuint screen_texture(void)
{
    GLuint id;
    gl.GenTextures(1, &id);
    gl.BindTexture(GL_TEXTURE_2D, id);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, video.linear ? GL_LINEAR : GL_NEAREST);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, video.linear ? GL_LINEAR : GL_NEAREST);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
    gl.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    gl.TexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 640, 480, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
    return id;
}

static bool initialize(SDL_Window *window, int vsync)
{
    context = SDL_GL_CreateContext(window);
    if (!context)
        return false;
#define LOAD_GL(name, type) \
    gl.name = (type)SDL_GL_GetProcAddress("gl" #name); \
    if (!gl.name) return SDL_SetError("missing gl" #name);
    GL_FUNCTIONS(LOAD_GL)
#undef LOAD_GL
    if (!gl_scene_init())
        return false;
    gl.GetIntegerv(GL_MAX_RENDERBUFFER_SIZE, &max_size);
    int limit;
    gl.GetIntegerv(GL_MAX_SAMPLES, &limit);
    samples = SDL_min(video.samples, limit);
    gl.ClearColor(0, 0, 0, 1);
    background = screen_texture();
    overlay = screen_texture();
    if (!resize_target(viewport(window)))
        return SDL_SetError("cannot allocate GL scene framebuffer");
    if (!SDL_GL_SetSwapInterval(vsync) && vsync == -1)
        SDL_GL_SetSwapInterval(1);
    profile = SDL_getenv("MDK_RENDER_STATS") != NULL;
    scenes = overlays = layer_ns = 0;
    fprintf(stderr, "mdk: OpenGL %s, %s, scene %dx%d, MSAA %d\n",
            gl.GetString(GL_VERSION), gl.GetString(GL_RENDERER), target.w, target.h, samples);
    return true;
}

SDL_Window *gl_open(const char *title, SDL_WindowFlags flags, int vsync)
{
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_FLAGS, SDL_GL_CONTEXT_FORWARD_COMPATIBLE_FLAG);
    SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER, 1);
    SDL_Window *window = SDL_CreateWindow(title, video.width, video.height,
                                         flags | SDL_WINDOW_OPENGL | SDL_WINDOW_HIGH_PIXEL_DENSITY);
    if (window && initialize(window, vsync)) {
        gl_enabled = true;
        return window;
    }
    fprintf(stderr, "mdk: enhanced renderer unavailable (%s), using original\n", SDL_GetError());
    gl_close();
    if (window)
        SDL_DestroyWindow(window);
    SDL_GL_ResetAttributes();
    return NULL;
}

void gl_close(void)
{
    if (profile && scenes)
        fprintf(stderr, "mdk: %llu scenes, %llu overlays, CPU layer %.3f ms/scene\n",
                (unsigned long long)scenes, (unsigned long long)overlays, layer_ns / 1e6 / scenes);
    draw2d_reset();
    have_target = cpu_background = scene_drawn = false;
    if (context)
        SDL_GL_DestroyContext(context);
    context = NULL;
    SDL_zero(target);
    gl_enabled = drawing = cpu_access = profile = false;
}

void gl_repaint(void)
{
    if (drawing)
        gl_flush();
    drawing = cpu_access = false;
    cpu_background = true;
}

/* Fallback for CPU writes between draws. Keep palette writes distinct
 * from the snapshot even if they repeat a background colour. */
static Uint16 mark[65536];

static void update_marks(void)
{
    static unsigned short palette[256];
    static bool ready;
    static const Uint16 steps[] = {0x0001, 0x0020, 0x0800, 0x0021, 0x0801, 0x0820, 0x0821,
                                   0x0002, 0x0040, 0x1000, 0x0003, 0x0060, 0x1800};
    static Uint8 used[65536 / 8];
    if (ready && !memcmp(palette, palette_remap, sizeof palette))
        return;
    memcpy(palette, palette_remap, sizeof palette);
    ready = true;
    SDL_zeroa(used);
    for (int i = 0; i < 256; ++i)
        used[palette[i] >> 3] |= 1 << (palette[i] & 7);
    for (int value = 0; value < 65536; ++value) {
        mark[value] = (Uint16)(value ^ 0x0821);
        for (size_t i = 0; i < SDL_arraysize(steps); ++i) {
            Uint16 m = (Uint16)(value ^ steps[i]);
            if (!(used[m >> 3] & (1 << (m & 7)))) {
                mark[value] = m;
                break;
            }
        }
    }
}

void gl_cpu_access(Uint16 *pixels)
{
    frame = pixels;
    if (!drawing)
        cpu_background = true;
    if (drawing && !cpu_access) {
        Uint64 start = profile ? SDL_GetTicksNS() : 0;
        update_marks();
        memcpy(unmarked, frame, sizeof unmarked);
        for (int i = 0; i < 640 * 480; ++i)
            snapshot[i] = frame[i] = mark[frame[i]];
        cpu_access = true;
        if (profile)
            frame_ns += SDL_GetTicksNS() - start;
    }
}

/* With a scene, its view covers the middle. The view's edge texels take the
 * colours just outside it, so filtering shows no line of old view pixels. */
static void draw_background(bool scene)
{
    const Uint16 *pixels = frame;
    if (scene) {
        int left = video_left, top = video_top, right = left + 599, bottom = top + 359;
        memcpy(staging, frame, sizeof staging);
        for (int x = left; x <= right; ++x) {
            if (top > 0)
                staging[top * 640 + x] = staging[(top - 1) * 640 + x];
            if (bottom < 479)
                staging[bottom * 640 + x] = staging[(bottom + 1) * 640 + x];
        }
        for (int y = top; y <= bottom; ++y) {
            if (left > 0)
                staging[y * 640 + left] = staging[y * 640 + left - 1];
            if (right < 639)
                staging[y * 640 + right] = staging[y * 640 + right + 1];
        }
        pixels = staging;
    }
    gl.BindTexture(GL_TEXTURE_2D, background);
    gl.TexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 640, 480, GL_RGB, GL_UNSIGNED_SHORT_5_6_5, pixels);
    gl_draw_screen(background);
}

/* Exact 565 comparisons, with transparent black for unchanged pixels.
 * Premultiplied blending keeps linearly sampled HUD edges clean. */
static void draw_changes(void)
{
    Uint64 start = profile ? SDL_GetTicksNS() : 0;
    cpu_access = false;
    bool changed = false;
    for (int row = 0; row < 640 * 480; row += 640) {
        if (!memcmp(frame + row, snapshot + row, 640 * sizeof *frame)) {
            memcpy(frame + row, unmarked + row, 640 * sizeof *frame);
            memset(changes + row, 0, 640 * sizeof *changes);
            continue;
        }
        changed = true;
        for (int i = row; i < row + 640; ++i) {
            Uint32 p = frame[i];
            if (p == snapshot[i]) {
                frame[i] = unmarked[i];
                changes[i] = 0;
            } else {
                Uint32 rgb = ((p & 0xf800) << 8) | ((p & 0x07e0) << 5) | ((p & 31) << 3);
                rgb |= ((rgb >> 5) & 0x070007) | ((rgb >> 6) & 0x000300);
                changes[i] = 0xff000000u | rgb;
            }
        }
    }
    if (changed) {
        gl.Disable(GL_SCISSOR_TEST);
        gl.BindTexture(GL_TEXTURE_2D, overlay);
        gl.TexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 640, 480, GL_BGRA, GL_UNSIGNED_BYTE, changes);
        gl_draw_screen(overlay);
        gl.Enable(GL_SCISSOR_TEST);
        ++frame_overlays;
    }
    if (profile)
        frame_ns += SDL_GetTicksNS() - start;
}

void gl_begin_scene(void)
{
    clear_depth = true;
}

void gl_prepare_draw(bool scene)
{
    scene_drawn |= scene;
    if (!drawing) {
        resize_target(viewport(mdk_window()));
        gl.BindFramebuffer(GL_FRAMEBUFFER, target.scene);
        gl.Viewport(0, 0, target.w, target.h);
        gl.Disable(GL_SCISSOR_TEST);
        Uint64 start = profile ? SDL_GetTicksNS() : 0;
        view_left = video_left;
        view_top = video_top;
        if (cpu_background || !have_target)
            draw_background(scene);
        have_target = true;
        cpu_background = false;
        if (profile)
            frame_ns += SDL_GetTicksNS() - start;
        int left = (video_left * target.w + 320) / 640;
        int bottom = ((120 - video_top) * target.h + 240) / 480;
        int right = ((video_left + 600) * target.w + 320) / 640;
        int top = ((480 - video_top) * target.h + 240) / 480;
        gl.Scissor(left, bottom, right - left, top - bottom);
        gl.Enable(GL_SCISSOR_TEST);
        drawing = clear_depth = true;
    }
    if (cpu_access || (scene && clear_depth))
        gl_flush();
    if (cpu_access)
        draw_changes();
    if (!scene)
        return;
    if (clear_depth && video.depth) {
        gl.DepthMask(GL_TRUE);
        gl.Clear(GL_DEPTH_BUFFER_BIT);
    }
    clear_depth = false;
}

/* Flush and select the single-sample scene as the read framebuffer.
 * The offscreen image survives swap for thumbnails and incremental draws. */
static void read_target(void)
{
    if (drawing) {
        gl_flush();
        if (cpu_access)
            draw_changes();
    }
    gl.Disable(GL_SCISSOR_TEST);
    gl.BindFramebuffer(GL_READ_FRAMEBUFFER, target.scene);
    if (target.resolve) {
        gl.BindFramebuffer(GL_DRAW_FRAMEBUFFER, target.resolve);
        gl.BlitFramebuffer(0, 0, target.w, target.h, 0, 0, target.w, target.h, GL_COLOR_BUFFER_BIT, GL_NEAREST);
        gl.BindFramebuffer(GL_READ_FRAMEBUFFER, target.resolve);
    }
}

int native2d_thumbnail(unsigned short *pixels)
{
    if (!gl_enabled || !have_target)
        return 0;
    read_target();
    GLuint thumb;
    gl.GenFramebuffers(1, &thumb);
    gl.BindFramebuffer(GL_FRAMEBUFFER, thumb);
    GLuint color = attachment(GL_COLOR_ATTACHMENT0, GL_RGBA8, 64, 45, 0);
    gl.BindFramebuffer(GL_READ_FRAMEBUFFER, target.resolve ? target.resolve : target.scene);
    int left = ((view_left + 44) * target.w + 320) / 640;
    int right = ((view_left + 556) * target.w + 320) / 640;
    int bottom = ((120 - view_top) * target.h + 240) / 480;
    int top = ((480 - view_top) * target.h + 240) / 480;
    gl.BlitFramebuffer(left, top, right, bottom, 0, 0, 64, 45, GL_COLOR_BUFFER_BIT, GL_LINEAR);
    gl.BindFramebuffer(GL_READ_FRAMEBUFFER, thumb);
    gl.ReadPixels(0, 0, 64, 45, GL_RGB, GL_UNSIGNED_SHORT_5_6_5, pixels);
    gl.BindFramebuffer(GL_FRAMEBUFFER, drawing ? target.scene : 0);
    if (drawing)
        gl.Enable(GL_SCISSOR_TEST);
    gl.DeleteRenderbuffers(1, &color);
    gl.DeleteFramebuffers(1, &thumb);
    return 1;
}

void gl_compose(void)
{
    SDL_Rect r = viewport(mdk_window());
    if (drawing || (!cpu_background && have_target)) {
        read_target();
        gl.BindFramebuffer(GL_DRAW_FRAMEBUFFER, 0);
        gl.Clear(GL_COLOR_BUFFER_BIT);
        gl.BlitFramebuffer(0, 0, target.w, target.h, r.x, r.y, r.x + r.w, r.y + r.h, GL_COLOR_BUFFER_BIT, GL_LINEAR);
        gl.BindFramebuffer(GL_READ_FRAMEBUFFER, 0);
    } else {
        have_target = false;
        gl.Disable(GL_SCISSOR_TEST);
        gl.BindFramebuffer(GL_FRAMEBUFFER, 0);
        gl.Clear(GL_COLOR_BUFFER_BIT);
        gl.Viewport(r.x, r.y, r.w, r.h);
        draw_background(false);
    }
}

void gl_present(void)
{
    gl_compose();
    capture_presented_frame();
    SDL_GL_SwapWindow(mdk_window());
    if (scene_drawn) {
        ++scenes;
        overlays += frame_overlays;
        layer_ns += frame_ns;
    }
    frame_overlays = frame_ns = 0;
    drawing = cpu_access = scene_drawn = false;
}

SDL_Surface *gl_capture(void)
{
    int w, h;
    SDL_GetWindowSizeInPixels(mdk_window(), &w, &h);
    SDL_Surface *surface = SDL_CreateSurface(w, h, SDL_PIXELFORMAT_RGB24);
    if (surface) {
        gl.ReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, surface->pixels);
        if (gl.GetError() != GL_NO_ERROR || !SDL_FlipSurface(surface, SDL_FLIP_VERTICAL)) {
            SDL_DestroySurface(surface);
            SDL_SetError("GL screenshot readback failed");
            return NULL;
        }
    }
    return surface;
}
