#include "platform/render.h"
#include "platform/layout.h"
#include "fall_3d.h"
#undef NDEBUG
#include <assert.h>
#include <string.h>

Camera camera;
FALL3D fall;
GlassColours glass_rgba_or_stream_alpha;
struct MaterialLists materials;

int strmatch(char *a, char *b)
{
    return strcmp(a, b) == 0;
}

void debug_error(const char *error)
{
    fprintf(stderr, "%s\n", error);
    assert(0);
}

static void test_layout(void)
{
    const struct { int w, h; SDL_Rect page, view; } cases[] = {
        {2560, 1440, {320, 0, 1920, 1440}, {80, 0, 2400, 1440}},
        {1920, 1440, {0, 0, 1920, 1440}, {0, 144, 1920, 1152}},
        {1280, 960, {0, 0, 1280, 960}, {0, 96, 1280, 768}},
        {3440, 1440, {760, 0, 1920, 1440}, {520, 0, 2400, 1440}}
    };
    for (size_t i = 0; i < SDL_arraysize(cases); ++i) {
        Placement page = page_placement(cases[i].w, cases[i].h);
        Placement view = view_placement(cases[i].w, cases[i].h);
        SDL_Rect area = placed_rect(view, 20, 60, 600, 360);
        assert(SDL_RectsEqual(&page.pixels, &cases[i].page));
        assert(SDL_RectsEqual(&area, &cases[i].view));
    }
    Placement view = view_placement(2560, 1440);
    SDL_Rect shake = placed_rect(view, 24, 56, 600, 360);
    assert(shake.x == 96 && shake.y == 16 && shake.w == 2400 && shake.h == 1440);
    SDL_Rect crop = placed_rect(view, 64, 60, 512, 360);
    assert(crop.x == 256 && crop.y == 0 && crop.w == 2048 && crop.h == 1440);
    SDL_Rect original = placed_rect(page_placement(1920, 1440), 20, 60, 600, 360);
    assert(original.x == 60 && original.y == 180 && original.w == 1800 && original.h == 1080);

    StateStruct saved = GAME_STATE;
    GAME_STATE.game_state = ModeTraversal;
    GAME_STATE.menu_mode = SubModeNone;
    assert(!gameplay_view(false, true) && gameplay_view(true, false));
    video.fill = false;
    assert(!gameplay_view(true, true));
    video.fill = true;
    GAME_STATE.game_state = ModeStream;
    assert(gameplay_view(true, true));
    GAME_STATE.menu_mode = SubModeAbort;
    assert(!gameplay_view(true, true));
    GAME_STATE.menu_mode = SubModeNone;
    GAME_STATE.game_state = ModeStats;
    assert(!gameplay_view(true, true));
    GAME_STATE.game_state = ModeFreefall;
    assert(!gameplay_view(true, true));
    fall.time = 1;
    assert(gameplay_view(false, true) && !gameplay_view(false, false));
    fall.time = 0;
    GAME_STATE = saved;
}

void test_render(void)
{
    test_layout();
    byte palette[768] = {0};
    byte pixels[16] = {2,2,2,2, 2,2,2,2, 2,2,2,2, 2,2,2,2};
    matdef mat = {.xsize=4, .ysize=4, .bitmap=pixels, .opts=1};
    matdef *entry = &mat;
    struct Vertex v[4] = {{.x=0,.y=0}, {.x=32,.y=0}, {.x=32,.y=32}, {.x=0,.y=32}};
    TexUV uv[4] = {{0,0},{4,0},{4,4},{0,4}};
    RenderColor colors[4] = {{255,0,0,255},{255,0,0,255},{255,0,0,255},{255,0,0,255}};
    palette[3] = palette[7] = 255;
    write_palette(0, 256, palette);
    set_palette(palette, 3);
    materials.active_textures = &entry;
    materials.main = &mat;
    materials.main_count = 1;
    texture_start_level();
    setup_material_textures(3);
    assert(mat.texture);
    start_frame();
    begin_scene();
    begin_batch(&main_batch);
    unsigned short *view;
    int pitch;
    d3d_submit_triangle(0, 1, v, v+1, v+2, NULL, NULL, NULL, -1);
    suspend_scene();
    lockFrame(&view, &pitch);
    assert(view[5*640+16] == 0xf800);
    unlockFrame();
    resume_scene();
    d3d_submit_fan(v, uv, 0, 4);
    screen_pixels();
    assert(view[5*640+16] == 0x07e0 && view[16*640+5] == 0x07e0);
    palette[7] = 0;
    palette[8] = 255;
    set_palette(palette, 3);
    d3d_submit_fan(v, uv, 0, 4);
    screen_pixels();
    assert(view[5*640+16] == 31);
    palette[7] = 255;
    palette[8] = 0;
    set_palette(palette, 3);
    TextureSlot *slot = mat.texture;
    slot->width = 2;
    slot->height = 2;
    slot->stride = 4;
    pixels[4] = pixels[5] = 1;
    evict_texture(slot);
    assert(load_texture_surface(slot));
    TexUV small[4] = {{0,0},{2,0},{2,2},{0,2}};
    d3d_submit_fan(v, small, 0, 4);
    screen_pixels();
    assert(view[24*640+5] == 0xf800);
    assert(view[5*640+16] == 0x07e0);
#if SDL_VERSION_ATLEAST(3, 4, 0)
    TexUV wrapped[4] = {{2,2},{4,2},{4,4},{2,4}};
    clear_frame_color();
    d3d_submit_fan(v, wrapped, 0, 4);
    screen_pixels();
    assert(view[24*640+5] == 0xf800 && view[5*640+16] == 0x07e0);
#endif
    memset(pixels, 0, sizeof pixels);
    evict_texture(mat.texture);
    assert(load_texture_surface(mat.texture));
    d3d_submit_triangle(0, 1, v, v+1, v+2, small, small+1, small+2, 0);
    screen_pixels();
    assert(view[5*640+16] == 0x07e0);
    d3d_submit_colored_triangle(v, v+1, v+2, -1029, colors, colors+1, colors+2);
    d3d_submit_colored_fan(v, colors, -1029, 4);
    d3d_submit_fan(v, NULL, -1028, 4);
    d3d_submit_triangle(0, 0, NULL, NULL, NULL, NULL, NULL, NULL, -1028);
    d3d_submit_colored_triangle(NULL, NULL, NULL, -1028, NULL, NULL, NULL);
    d3d_submit_line(v, v+1, -1, -2);
    end_batch(&main_batch);
    end_scene();
    assert(view[5*640+16] == 31 && view[16*640+5] == 31);
    assert(view[0] == 0xf800 && view[32] == 0x07e0);
    glass_rgba_or_stream_alpha.glass[0][0] = 255;
    draw_box_shadow(0, 16, 5, 16, 5);
    assert(view[5*640+16] == 0xf81f);
    glass_rgba_or_stream_alpha.diffuse[0] = (RenderColor){0,0,255,128};
    begin_scene();
    d3d_submit_fan(v, NULL, -1024, 4);
    end_scene();
    unsigned short blended = view[16*640+5];
    assert((blended >> 11) >= 14 && (blended >> 11) <= 17);
    assert((blended & 31) >= 14 && (blended & 31) <= 17);
    refresh_colors();
    release_texture(&mat);
    mat.xsize = mat.ysize = 2;
    mat.opts = 3 << 16;
    strcpy(mat.name, "EXPLODE");
    explosion_textures_init();
    assert(explosion_materials[2]->bitmap == pixels + 8);
    assert(explosion_materials[2]->texture);
    explosion_textures_finit();
    assert(!explosion_materials[2]->texture);
    materials = (struct MaterialLists){0};

    byte sky[] = {1,2,0,0,0,0};
    POINT size = {6, 3};
    g_sky_pixels = sky;
    g_sky_wrap_width = 2;
    g_sky_height = 1;
    g_sky_top_color = 1;
    g_sky_bottom_color = 2;
    sky_setup();
    assert(sky_material.texture);
    backdrop_setup();
    refresh_display();
    sky_draw(NULL, &size);
    assert(view[0] == 0xf800 && view[1280] == 0x07e0);
    assert(view[640] == 0x07e0 && view[641] == 0xf800 && view[645] == 0xf800);
    sky_release_texture();
    backdrop_release();
    g_sky_pixels = NULL;
}
