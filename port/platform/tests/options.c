/* Core calls made by the original options page and its optional 3D demo. */
#include "platform/render.h"
#include "menu.h"
#include "mdkmem.h"
#include "xform3d.h"
#include "mouse.h"
#undef NDEBUG
#include <assert.h>

KeyInfo keys;
MouseStruct mouse;
Timing g_timing;
byte menu_palette[768];
static int frames;
static int down, click;

void SOUND_Process(float *matrix) { (void)matrix; }
int options_up(void) { return 0; }
int options_down(void) { return down; }
int options_left(void) { return 0; }
int options_right(void) { return 0; }
int options_click(void) { return click; }
void finish_frame(void) { ++frames; }
void draw_pointer(int x, int y) { (void)x; (void)y; }
char *gf_text_find(const char *id) { (void)id; return "Quit"; }
void gf_text_bigcen(int a, int y, char *s) { (void)a; (void)y; (void)s; }
void gf_text_smallcen(int a, int y, char *s) { gf_text_bigcen(a, y, s); }
void gf_text_smallleft(int a, int x, int y, char *s) { (void)x; gf_text_bigcen(a, y, s); }

void *MemAllocMsg(unsigned long n, char *s, char *p, unsigned short line)
{
    (void)n; (void)s; (void)p; (void)line;
    assert(0);
    return NULL;
}
void mem_free(void *p, char *s, unsigned short line) { (void)p; (void)s; (void)line; assert(0); }
void matvec_normalise(Point3D *p) { (void)p; assert(0); }
float sind(float a) { (void)a; assert(0); return 0; }
void sincosd(float a, float *s, float *c) { (void)a; (void)s; (void)c; assert(0); }
void project_point(float *m, Point3D *p, Point3D2D *v) { (void)m; (void)p; (void)v; assert(0); }
void draw_line_3d(Point3D2D *a, Point3D2D *b, int c) { (void)a; (void)b; (void)c; assert(0); }
void draw_effect(Point3D2D *a, Point3D2D *b, int c, int d) { (void)d; draw_line_3d(a,b,c); }
void draw_tri(Point3D2D *a, Point3D2D *b, Point3D2D *c, TexUV *u, TexUV *v, TexUV *w, int m)
{
    (void)c; (void)u; (void)v; (void)w;
    draw_line_3d(a,b,m);
}
void STREAM_DrawClippedTri(Point3D2D *a, Point3D2D *b, Point3D2D *c, int x, int y, int z)
{
    (void)c; (void)y; (void)z;
    draw_line_3d(a,b,x);
}

void test_video_options(void)
{
    VideoOptions saved = video;
    assert(video.enhanced && video.full_size && video.linear && !video.depth);
    assert(video.fill);
    mdk_video_option("view", "original");
    assert(!video.fill);
    mdk_video_option("view", "unknown");
    assert(video.fill);
    mdk_video_option("view", "fill");
    assert(video.fill);
    assert(video.width == 1280 && video.height == 960 && video.scale == 100);
    assert(video.ui_filter == UI_SHARP);
    mdk_video_option("ui_filter", "linear");
    assert(video.ui_filter == UI_LINEAR);
    mdk_video_option("ui_filter", "nearest");
    assert(video.ui_filter == UI_NEAREST);
    mdk_video_option("ui_filter", "sharp");
    assert(video.ui_filter == UI_SHARP);
    mdk_video_option("ui_filter", "unknown");
    assert(video.ui_filter == UI_SHARP);
    mdk_video_option("renderer", "original");
    mdk_video_option("texture_filter", "nearest");
    mdk_video_option("texture_size", "game");
    mdk_video_option("fullscreen", "desktop");
    mdk_video_option("depth", "on");
    mdk_video_option("vsync", "adaptive");
    mdk_video_option("msaa", "8");
    mdk_video_option("anisotropy", "16");
    mdk_video_option("render_scale", "125");
    mdk_video_option("window", "1920x1080");
    assert(!video.enhanced && !video.linear && !video.full_size && video.fullscreen && video.depth);
    assert(video.vsync == -1 && video.samples == 8 && video.anisotropy == 16);
    assert(video.width == 1920 && video.height == 1080 && video.scale == 125);
    mdk_video_option("window", "1920x1080extra");
    mdk_video_option("msaa", "3");
    mdk_video_option("anisotropy", "17");
    mdk_video_option("render_scale", "0");
    assert(video.width == saved.width && video.height == saved.height && video.scale == saved.scale);
    assert(video.samples == saved.samples && video.anisotropy == saved.anisotropy);
    video = saved;
}

void test_options(void)
{
    unsigned initial = renderer_options;
    open_d3d();
    assert(GAME_STATE.menu_mode == SubModeD3D && !video.enhanced);
    /* Dummy video falls back to original. Its fourth row opens Direct3D. */
    down = 1;
    for (int i = 0; i < 3; ++i)
        update_d3d_options();
    down = 0;
    click = 1;
    update_d3d_options();
    assert(renderer_options == initial);
    update_d3d_options();
    assert(frames == 4 && config.modified && renderer_options == (initial ^ 1));
    click = 0;
    keys.escape_key = 1;
    update_d3d_options();
    assert(GAME_STATE.menu_mode == SubModeD3D);
    update_d3d_options();
    assert(GAME_STATE.menu_mode == SubModeOptions);
}
