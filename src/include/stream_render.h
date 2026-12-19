#ifndef MDK_STREAM_RENDER_H
#define MDK_STREAM_RENDER_H

#include "traverse.h"
#include "stats.h"
#include "bsp.h"
#include "win_api.h"
#include <stddef.h>

enum { STREAM_LAYERS = 32, STREAM_POINTS = 16, STREAM_PLANES = 32 };

#pragma pack(1)
typedef struct tun {
    int currentviewdepth, currentcreatedepth;
    Point3D points[STREAM_LAYERS][STREAM_POINTS];
    Plane3D planes[STREAM_LAYERS][STREAM_PLANES];
    float mats[STREAM_LAYERS][12];
    byte colours[STREAM_LAYERS][STREAM_PLANES];
    alien_data *aliens[STREAM_LAYERS];
    float daz, del, dtw, radius;
    int fadeout, currentcolour, targetcolour;
    float colourfade;
    byte lut[768];
    ssam *wind, *hitside, *hurt[7], *rescue, *apple;
    s3d *windsound;
    byte *bg, *planetbmp;
    int planetdims[3];
    float fadepalettein;
    void *save_anim, *fly_anim, *hvr_anim, *wave_anim, *gunt_anim;
    alien_data *kurt, *gunter, *prof, *bones, *planet, *power150;
    byte *lightbmp;
    int laststream;
    float maxdangles, minradius, maxradius;
} tun;
#pragma pack()

typedef char StreamSize[(sizeof(void *) != 4 || (sizeof(tun) == 0x6630)) ? 1 : -1];
typedef char StreamMatsOffset[(sizeof(void *) != 4 || (offsetof(tun, mats) == 0x5808)) ? 1 : -1];
typedef char StreamAliensOffset[(sizeof(void *) != 4 || (offsetof(tun, aliens) == 0x6208)) ? 1 : -1];
typedef char StreamKurtOffset[(sizeof(void *) != 4 || (offsetof(tun, kurt) == 0x6604)) ? 1 : -1];
typedef char StreamAlienSize[(sizeof(void *) != 4 || (sizeof(alien_data) == 0x32e)) ? 1 : -1];
typedef char StreamAlienRmatOffset[(sizeof(void *) != 4 || (offsetof(alien_data, rmat) == 0xac)) ? 1 : -1];
typedef char StreamAlienSpeedOffset[(sizeof(void *) != 4 || (offsetof(alien_data, speed) == 0x34)) ? 1 : -1];

typedef struct StreamSurface StreamSurface;
typedef struct StreamDirectDraw StreamDirectDraw;
typedef void (WINAPI *StreamComMethod)(void);

#include "ddraw_types.h"
typedef struct {
    StreamComMethod query_interface, add_ref;
    unsigned long (WINAPI *release)(StreamSurface *);
    StreamComMethod add_attached_surface, add_overlay_dirty_rect;
    long (WINAPI *blt)(StreamSurface *, RECT *, StreamSurface *, RECT *, DWORD, void *);
    StreamComMethod blt_batch, blt_fast, delete_attached_surface, enum_attached_surfaces;
    StreamComMethod enum_overlay_z_orders, flip, get_attached_surface, get_blt_status;
    StreamComMethod get_caps, get_clipper, get_color_key, get_dc, get_flip_status;
    StreamComMethod get_overlay_position, get_palette, get_pixel_format, get_surface_desc;
    StreamComMethod initialize, is_lost;
    long (WINAPI *lock)(StreamSurface *, RECT *, SurfaceDesc *, DWORD, void *);
    StreamComMethod release_dc, restore, set_clipper, set_color_key, set_overlay_position, set_palette;
    long (WINAPI *unlock)(StreamSurface *, void *);
} StreamSurfaceVtable;
struct StreamSurface {
    StreamSurfaceVtable *vtbl;
};

typedef struct {
    StreamComMethod query_interface, add_ref, release, compact, create_clipper, create_palette;
    long (WINAPI *create_surface)(StreamDirectDraw *, SurfaceDesc *, StreamSurface **, void *);
} StreamDirectDrawVtable;
struct StreamDirectDraw {
    StreamDirectDrawVtable *vtbl;
};

typedef char SurfaceDescSize[(sizeof(void *) != 4 || (sizeof(SurfaceDesc) == 108)) ? 1 : -1];
extern StreamDirectDraw *direct_draw;
extern StreamSurface *stream_background_surface, *render_target;
extern byte texture_palette[256][3];
extern unsigned short (*pack_color)(byte, byte, byte);
extern int video_left, video_top, stereo_offset;
extern int stream_frame;
/* This unit's private COM and rendering declarations preserve its original declaration order. */
const char *d3d_error_string(long);

#define STREAM_BLT() render_target->vtbl->blt( \
    render_target, &dest, stream_background_surface, &src, 0x01000000UL, NULL)

#include "blit.h"
#include "bsp_object.h"
extern BLIT stream_planet_blit;
void STREAM_DrawLight(BspObject *);
void STREAM_DrawPlanet(BspObject *);
void draw_alien(BspObject *);
void DrawObjects(BspObject *, int);
void suspend_scene(void), resume_scene(void);
void d3d_submit_triangle(int, int, struct Vertex *, struct Vertex *, struct Vertex *,
                         TexUV *, TexUV *, TexUV *, int);
extern Point3D stream_camera_up;

#define POINT_DOT(a, b) ((a).x * (b).x + (a).y * (b).y + (a).z * (b).z)
#define CROSS(out, a, b) { \
    (out).x = (a).y * (b).z - (a).z * (b).y; \
    (out).y = (a).z * (b).x - (a).x * (b).z; \
    (out).z = (a).x * (b).y - (a).y * (b).x; \
}
#define TEND_TO_ZERO(value) { \
    if ((value) > 0.0) { \
        (value) -= 1.0; \
        if ((value) < 0.0) (value) = 0.0f; \
    } else { \
        (value) += 1.0; \
        if ((value) > 0.0) (value) = 0.0f; \
    } \
}

#include "glass.h"

void stream_submit_colour_triangle(Point3D2D *, Point3D2D *, Point3D2D *, int,
                                   byte *, byte *, byte *);
void stream_submit_colour_polygon(Point3D2D *, StreamColour *, int, int);
void xform_pt3D2D(Point3D2D *pt);

void STREAM_DrawClippedTri(Point3D2D *, Point3D2D *, Point3D2D *, int, int, int);
int STREAM_DrawTri(Point3D2D *, Point3D2D *, Point3D2D *, Plane3D *, int, int, int);

extern tun stream;
extern matdef stream_light;
void HandleMessages(int), draw_hud(void);

extern byte menu_palette[768];
extern byte *light_luts;
extern char *hud_bitmap_names[];
typedef struct { byte red, green, blue, steps; } RampStop;
extern RampStop colour_ramp[];

typedef struct ColourTree ColourTree;
extern ColourTree bones_palette_tree;
void COL_GeneratePaletteTree(ColourTree *, byte *);
void COL_GenerateTransparencyLUT(ColourTree *, byte *, int, byte *);
void set_stereo_distance(int);
void FlushMessageQueue(void);
void clearVideo(void), clear_frame_color(void), end_frame(void);
void SOUND_SetSphereSpace(void);
void HUD_ReadBitmaps(char **names);
void STREAM_CreateBackground(void);
void zap_framerate(Timing *);
void timer_frame(void);
void write_palette(int, int, byte *);
void setPalette(byte *);
void save_stereo_camera(void), restore_stereo_camera(void);
void set_eye(int);
badguy *make_enemy_clone(badguy *enemy);

#define LOAD_STREAM_SOUND(sample, name, loop) { \
    binfile_get_raw(name, &data); \
    (sample) = SOUND_Load(name, (Wave *)data, 0x7fff, loop); \
}
#define LOAD_STREAM_MODEL(enemy, name) { \
    binfile_get_raw(name, &data); \
    strcpy((enemy).ename, name); \
    setup_one_ob(data, 1, &(enemy)); \
    alloc_enemy(&(enemy)); \
}
#define STORE_STREAM_CHANNEL(ch) \
    glass_rgba_or_stream_alpha.stream[i].rgba[ch] = \
    glass_rgba_or_stream_alpha.stream[i + 64].rgba[ch] = \
    glass_rgba_or_stream_alpha.stream[i + 128].rgba[ch] = \
    glass_rgba_or_stream_alpha.stream[i + 192].rgba[ch] = \
    glass_rgba_or_stream_alpha.stream[i + 256].rgba[ch] = \
    glass_rgba_or_stream_alpha.stream[i + 320].rgba[ch] = lut[6 + ch]

#define MAKE_STREAM_LUT(layer, alpha) \
    COL_GenerateTransparencyLUT(&bones_palette_tree, lut + 6, alpha, \
                                light_luts + ((layer) * 64 + i) * 256)

void STREAM_init(void);
alien_data *STREAM_GetAlien(float depth, int layer);
void STREAM_AddLayer(void);
alien_data *STREAM_CreateLightBlob(float depth, Point3D *offset, float speed);
alien_data *STREAM_CreatePlanet(float depth);
void STREAM_FreeAlien(alien_data *alien);
int STREAM_action(void);
void STREAM_RenderFrame(void);
void STREAM_HandleLightBlob(alien_data *);
void STREAM_HandleGunter(alien_data *);
void STREAM_HandlePower150(alien_data *);
void control_stream(void);
float cos_deg(float);
#include "control_data.h"
#define STORE_STREAM_POSITION(alien) { \
    (alien)->pos.x = (alien)->rmat[3]; \
    (alien)->pos.y = (alien)->rmat[7]; \
    (alien)->pos.z = (alien)->rmat[11]; \
}
#define MOVE_TOWARD(value, target, step) { \
    if ((value) > (target)) { \
        (value) -= (step); \
        if ((value) < (target)) (value) = (target); \
    } else { \
        (value) += (step); \
        if ((value) > (target)) (value) = (target); \
    } \
}

void STREAM_HandlePlayer(void);
float STREAM_DetectCollisions(Point3D *pos, float depth);
int STREAM_MoveAlienToLayer(alien_data *alien, int layer);
void STREAM_HandleBones(void);
void STREAM_HandleProf(alien_data *alien);
void STREAM_GetPosInStream(Point3D *pos, float depth);
void STREAM_GetLookMatInStream(float *, float, float);
void STREAM_CreateCamera(Point3D *, float);
void STREAM_Draw(void);
void STREAM_DrawBG(void);
void STREAM_ReleaseBackground(void);

void free_enemy_clone(badguy *enemy);
void SOUND_StopDup(s3d *snd);
void HUD_FreeBitmaps(void);
void animate_alien(alien_data *);
float DISTANCE(Point3D *a, Point3D *b);
void mat_normalise3x4(float *);
void matvec_normalise(Point3D *vec);

#endif
