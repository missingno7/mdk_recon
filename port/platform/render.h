#ifndef MDK_PLATFORM_RENDER_H
#define MDK_PLATFORM_RENDER_H

#include "backend.h"
#include "drawtri.h"
#include "materials.h"
#include "camera.h"
#include "state.h"

/* sprite_draw edits the slot directly. Share the imported declaration on
 * Windows until the game headers shed the DirectDraw descriptors. */
#ifdef _WIN32
#include "render_texture.h"
#else
typedef struct { int32_t x, y; } POINT;
typedef struct TextureSlot {
    int width, height, options, stride;
    const byte *pixels, *palette;
    float inv_width, inv_height;
    int used_in_scene;
} TextureSlot;
#endif

extern int scene_count, max_texture_size;
extern unsigned renderer_options, device_caps;
extern struct Batch *current_batch;
void suspend_scene(void);
void resume_scene(void);
void restore_scene_state(void);
void d3d_submit_triangle(int, int, struct Vertex *, struct Vertex *, struct Vertex *,
                         TexUV *, TexUV *, TexUV *, int);
void d3d_submit_colored_triangle(struct Vertex *, struct Vertex *, struct Vertex *, int,
                                 RenderColor *, RenderColor *, RenderColor *);
void d3d_submit_fan(struct Vertex *, TexUV *, int, int);
void d3d_submit_colored_fan(struct Vertex *, RenderColor *, int, int);
void d3d_submit_line(struct Vertex *, struct Vertex *, int, int);
void draw_box_shadow(int, int, int, int, int);

extern byte texture_palette[768], *g_sky_pixels;
extern int g_sky_wrap_width, g_sky_height, g_sky_offset, g_sky_horizon_row;
extern int g_sky_bottom_color, g_sky_top_color, sky_texture_offset, sky_texture_shifted;
extern int backdrop_origin_x, backdrop_origin_y;
extern matdef sky_material, *explosion_materials[26];
void texture_start_level(void);
void setup_material_textures(int);
void explosion_textures_init(void);
void explosion_textures_finit(void);
void set_palette(const byte *, int);
void refresh_colors(void);
void free_all_texture_slots(void);
void evict_texture(TextureSlot *);
int load_texture_surface(TextureSlot *);
void expand_texture(const TextureSlot *, const Uint32 *, SDL_Surface *);
SDL_Texture *texture_image(TextureSlot *);
void sky_setup(void);
void sky_release_texture(void);
void sky_draw(POINT *, const POINT *);
void backdrop_setup(void);
void backdrop_release(void);
void refresh_display(void);
void open_d3d(void);
void update_d3d_options(void);
void open_video_menu(void);
bool update_video_menu(void);

#endif
