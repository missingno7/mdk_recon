/* Inferred path main/tr_alien.c from the PC function group. */
#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include "tr_actor.h"
#include "materials.h"
#include "motion.h"
#include "camera.h"
#include "drawtri.h"
#include "xform3d.h"
#include "world.h"
#include "chunks.h"
#include "mdkstate.h"

#include "fields.h"

/* A variable-length name precedes each four-byte command table offset. */
#ifdef MDK_NATIVE
#include "disk.h"
#define TABLE_COUNT(p) disk_int(p)
#define DELTA_FRAME(p) ((int16_t)mdk_u16le((const byte *)(p)))
#define TABLE_OFFSET(p) mdk_u32le(p)
#else
#define TABLE_COUNT(p) (*(int *)(p))
#define DELTA_FRAME(p) (*(short *)(p))
#define TABLE_OFFSET(p) (*(unsigned long *)(p))
#endif
extern badguy enemies[80];
extern int view_reset;
extern matdef *explosion_materials[];


#include "level.h"


extern alien_data *alternate_target;
extern Bullet bullets[3];

#include "tr_sounds.h"


extern alien_data aliens[400];

void SOUND_StopDup(s3d *snd);
void CHUNK_ReleaseChunk(chunk *me);
chunk *CHUNK_GetNewChunk(chunk *parent, int priority);
void CHUNK_Setup(chunk *, Point3D *, float, unsigned char, signed char);
void CHUNK_SetupDebris(chunk *me, alien_data *src, Object *obj, matdef **matlkup);
chunk *CHUNK_CreateSlime(float *srcmat, Point3D *dir, chunk *parent, float size);
void free_enemy_clone(badguy *enemy);
void hurt_damp(int, Point3D *);
float DISTANCE(Point3D *a, Point3D *b);
void destroy_alien0(alien_data *alien, Point3D *pos, float yaw);
void clear_commanders(alien_data *alien);

void show_arena(arena_struct *arena);
static void door_play_sound(alien_data *alien, char *name);

void toper_alien(alien_data *a);
void tgrav_alien(alien_data *a);
void tinertia_alien(alien_data *a);
void troll_alien(alien_data *a);
void tmove_bullet(Bullet *);
void handle_door_alien(alien_data *alien);
void handle_pendulum_alien(alien_data *alien);
void handle_cow_alien(alien_data *a);
void trun_pickup(alien_data *a);
void trun_thrownpickup(alien_data *a);
int change_alien_arena(alien_data *alien);
void suspend_alien(alien_data *a);
void resume_alien(alien_data *a);

void CalculateObjectTFBBOX(BoundBox *box, Object *obj, float *matrix);
float DISTANCE2(Point3D *a, Point3D *b);
float atand2pos(float y, float x);
void stats_registeralien(alien_data *me);
byte *cmdtab_get_setup(void);
void tcmd_alien(alien_data *alien);
alien_data *get_free_alien(arena_struct *arena);
badguy *make_enemy_clone(badguy *enemy);

void DrawAxisBox(Point3D *a, Point3D *b);
void DRAW_objects_nosort(Object *, int, float *, int);
void DRAW_CreatePolyList(Object *, int, float *, matdef **, int);
void d3d_submit_triangle(int, int, Point3D2D *, Point3D2D *, Point3D2D *,
                         TexUV *, TexUV *, TexUV *, int);

s3d *SOUND_Start3DDup(s3d **ownersptr, ssam *samp, int flags, Point3D *pos, Point3D *ownerpos, float *ownermat, int volume, float pitch, float distfade);
void animate_alien_model(alien_data *alien, int advance, AlienAnim *anim);
void mat3_mul_vec(float *, Point3D *, Point3D *);
void MakeBBox(BoundBox *box, Point3D *verts, int count);

#include "bsp_object.h"
#pragma pack(1)
typedef struct {
    char name[12];
    int nverts;
    float ascale;
    Point3D firstframe[1];
} AAPiece;

typedef struct {
    char name[12];
    int nverts;
    float dummyzero;
    byte rotfix, tlatefix;
    Point3D baseframe[1];
} AAPieceTF;
#pragma pack()

void anim_apply_matrix_track(int, Object *, AAPieceTF *);
void destroy_alien_quiet(alien_data *alien);

static void animate_blit_alien(alien_data *alien)
{
    matdef *mat;
    int frame_count;

    alien->iframeno = (int)(alien->frameno += g_timing.g_frame_dt * alien->framespd);
    mat = mat_find_mat_fromall(alien->blit.name);
    if (mat->bitmap == 0) {
        alien->iframeno = 0;
        alien->frameno = 0;
        return;
    }
    frame_count = mat->opts >> 16;
    while (alien->iframeno >= frame_count) {
        alien->iframeno -= frame_count;
        alien->frameno -= frame_count;
    }
    if (alien->iframeno < 0) {
        alien->iframeno = 0;
        alien->frameno = 0;
    }
}
void animate_alien(alien_data *alien)
{
    AlienAnim *anim;
    badguy *model;
    int advance, last_frame;
    float sound_frame;

    if (alien->atype == 0xffff) {
        animate_blit_alien(alien);
        return;
    }
    model = alien->model;
    if (model == enemies) {
        /* On this explosion path the upper material options word is the animation frame count. */
        advance = model->matlkup[0]->opts >> 16;
        alien->frameno += FIELD(g_frame_dt_ticks);
        if (!(alien->flags & 0x4000)) {
            if (advance <= alien->frameno) {
                destroy_alien_quiet(alien);
                return;
            }
        } else if (advance <= alien->frameno) {
            alien->iframeno = advance - 1;
            return;
        }
        alien->iframeno = (int)alien->frameno;
        return;
    }
    if ((alien->animpause >= 0 && alien->iframeno == alien->animpause)
        || alien->animpause == -256) {
        alien->frameno = alien->iframeno;
        return;
    }
    anim = alien->anim;
    if (anim == 0)
        return;

    if (alien->soundno && *alien->soundno != 0
        && alien->frameno < (sound_frame = alien->soundfr)
        && anim->speed * alien->framespd * FIELD(g_frame_dt) + alien->frameno >= sound_frame) {
        ssam *sample = SOUND_Lookup(alien->soundno);
        SOUND_Start3DDup(0, sample, 0x1000e, &alien->pos, 0, 0, 32767, 1.0f, 50.0f);
        alien->soundno = 0;
    }
    alien->frameno += anim->speed * alien->framespd * FIELD(g_frame_dt);
    if (alien->animpause >= 0 && alien->iframeno < alien->animpause
        && (int)alien->frameno >= alien->animpause) {
        alien->frameno = alien->animpause;
    }

    last_frame = anim->nframes - 1;
    if (alien->frameno >= last_frame) {
        if (alien->flags & 8) {
            advance = (int)(alien->frameno - alien->iframeno);
            if (alien->frameno >= anim->nframes)
                alien->frameno -= (float)anim->nframes;
        } else {
            alien->frameno = last_frame;
            advance = (int)(alien->frameno - alien->iframeno);
        }
    } else {
        advance = (int)(alien->frameno - alien->iframeno);
    }

    animate_alien_model(alien, advance, anim);
    if (alien->iframeno == anim->nframes - 1 && !(alien->flags & 8)
        && alien->iframeno != alien->animpause) {
        alien->animpause = -256;
    }
}


void animate_alien_model(alien_data *alien, int advance, AlienAnim *anim)
{
    badguy *model;
    Point3D *offsets, *refs;
    int i, j;
    int nrefs;
    int step, frame;
    int flag;
    Object *obj;
    Point3D moved;
    AAPiece *piece;
    signed char *delta;
    int delta_frame;

    if (!anim)
        return;

    model = alien->model;
    offsets = (Point3D *)(anim->offpieces + anim->npieces);
#ifdef MDK_NATIVE
    nrefs = disk_int((byte *)(offsets + anim->nframes));
    refs = (Point3D *)((byte *)(offsets + anim->nframes) + sizeof(int));
#else
    nrefs = *(int *)(offsets + anim->nframes);
    refs = (Point3D *)((int *)(offsets + anim->nframes) + 1);
#endif
    for (step = 0; step < advance; ++step) {
        if (alien->animpause >= 0 && alien->iframeno == alien->animpause) {
            alien->frameno = alien->iframeno;
            return;
        }
        ++alien->iframeno;
        flag = alien->iframeno >= anim->nframes;
        if (flag)
            alien->iframeno = 0;
        frame = alien->iframeno;
        if ((frame > 0 || flag) && !(alien->flags & 0x80000000UL)) {
            float rate;
            mat3_mul_vec(alien->rmat, &offsets[frame], &moved);
            rate = 1.0f / g_timing.g_frame_dt;
            alien->push.x += moved.x * rate;
            alien->push.y += moved.y * rate;
            alien->push.z += moved.z * rate;
        }
        if (nrefs > 8)
            nrefs = 8;
        for (i = 0; i < nrefs; ++i)
            model->refs[i] = refs[i * anim->nframes + frame];

        for (i = 0; i < model->numobjs; ++i) {
            obj = &model->objlist[i];
            for (j = 0; j < anim->npieces; ++j) {
                piece = (AAPiece *)((byte *)&anim->npieces + anim->offpieces[j]);
                if (strmatch(obj->oname, piece->name))
                    break;
            }
            if (j == anim->npieces)
                continue;

            flag = 0;
            if (piece->ascale == 0) {
                anim_apply_matrix_track(frame, obj, (AAPieceTF *)piece);
                flag = 1;
            } else if (frame == 0) {
                for (j = 0; j < obj->nverts; ++j) {
                    obj->verts[j].x = piece->firstframe[j].x;
                    obj->verts[j].y = piece->firstframe[j].y;
                    obj->verts[j].z = piece->firstframe[j].z;
                }
                flag = 1;
            } else {
                Point3D *frame_end = piece->firstframe + obj->nverts;

                delta = (signed char *)frame_end;
                delta_frame = DELTA_FRAME(delta);
                delta += sizeof(short);
                while (delta_frame >= 0 && delta_frame < frame) {
                    int nverts = obj->nverts;

                    delta += nverts * 3;
                    delta_frame = DELTA_FRAME(delta);
                    delta += sizeof(short);
                }
                if (delta_frame == frame) {
                    for (j = 0; j < obj->nverts; ++j) {
                        obj->verts[j].x += delta[0] * piece->ascale;
                        obj->verts[j].y += delta[1] * piece->ascale;
                        obj->verts[j].z += delta[2] * piece->ascale;
                        delta += 3;
                    }
                    flag = 1;
                }
            }
            if (flag)
                MakeBBox(&obj->bbox, obj->verts, obj->nverts);
        }
        if (alien->animpause >= 0 && alien->iframeno == alien->animpause) {
            alien->frameno = alien->iframeno;
            return;
        }
    }
}
#include "inasm.h"

#define TRACK_FIXED_BASE 32768

/* Door movement phases. */
#define DOOR_OPEN 1
#define DOOR_OPENING 2
#define DOOR_CLOSING 4
#define DOOR_CLOSED 8

void anim_apply_matrix_track(int frame, Object *obj, AAPieceTF *piece)
{
#ifdef MDK_NATIVE
    short key[12];
#else
    short *key;
#endif
    float mat[12];
    int i;

#ifdef MDK_NATIVE
    memcpy(key, (byte *)(piece->baseframe + obj->nverts) + frame * sizeof key, sizeof key);
#else
    key = (short *)(piece->baseframe + obj->nverts);
    key += 12 * frame;
#endif

    mat[0] = (float)key[0] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[1] = (float)key[1] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[2] = (float)key[2] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[3] = (float)key[3] / (TRACK_FIXED_BASE >> piece->tlatefix);
    mat[4] = (float)key[4] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[5] = (float)key[5] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[6] = (float)key[6] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[7] = (float)key[7] / (TRACK_FIXED_BASE >> piece->tlatefix);
    mat[8] = (float)key[8] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[9] = (float)key[9] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[10] = (float)key[10] / (TRACK_FIXED_BASE >> piece->rotfix);
    mat[11] = (float)key[11] / (TRACK_FIXED_BASE >> piece->tlatefix);

    for (i = 0; i < obj->nverts; ++i)
        inasm_MAT_vecmult34(mat, &piece->baseframe[i], &obj->verts[i]);
}


void draw_alien(BspObject *object)
{
    alien_data *alien = object->owner.alien;
    badguy *model = alien->model;
    float *matrix = TRANSFORM(alien).tform;
    matdef **saved_mats;
    matdef *saved_frame;
    int i;

    if (model == enemies) {
        saved_frame = model->matlkup[0];
        if (alien->iframeno < 0)
            alien->iframeno = 0;
        model->matlkup[0] = explosion_materials[alien->iframeno];
        saved_mats = materials.matdefindx;
        materials.matdefindx = model->matlkup;
        DRAW_objects_nosort(model->objlist, model->numobjs, matrix, alien->objhideflags);
        materials.matdefindx = saved_mats;
        model->matlkup[0] = saved_frame;
    } else if (!GAME_STATE.interobject_polysort) {
        saved_mats = materials.matdefindx;
        materials.matdefindx = model->matlkup;
        if (object->partflags == 0)
            DRAW_objects(model->objlist, model->numobjs, matrix, alien->objhideflags);
        else
            DRAW_objects(model->objlist, model->numobjs, matrix, alien->objhideflags | ~object->partflags);
        materials.matdefindx = saved_mats;
    } else {
        if (object->partflags == 0) {
            DRAW_CreatePolyList(model->objlist, model->numobjs, matrix,
                                model->matlkup, alien->objhideflags);
        } else {
            DRAW_CreatePolyList(model->objlist, model->numobjs, matrix,
                                model->matlkup, alien->objhideflags | ~object->partflags);
        }
    }

    if (view_reset) {
        for (i = 0; i < model->numobjs; ++i) {
            if (object->partflags == 0 || (object->partflags & (1UL << i))) {
                DrawAxisBox(&model->objlist[i].tf_bbox.min, &model->objlist[i].tf_bbox.max);
            }
        }
        DrawAxisBox(&alien->bbox.min, &alien->bbox.max);
    }
}

void draw_blit_alien(BspObject *object)
{
    alien_data *alien = object->owner.alien;
    Point3D2D pos, points[4];
    TexUV uv[4];
    TexUV *uv_origin;
    matdef *mat, **saved_mats;
    int frame, size[2];

    project_point(VIEW.orth_mat[0], &alien->pos, &pos);
    if (pos.z < 0.05)
        return;

    mat = mat_find_mat_fromall(alien->blit.name);
    if (!mat->bitmap || !alien->model->blit->mmask2.uv)
        return;

    frame = mat->opts >> 16;
    while (alien->iframeno >= frame) {
        alien->iframeno -= frame;
        alien->frameno -= frame;
    }
    if (alien->iframeno < 0) {
        alien->iframeno = 0;
        alien->frameno = 0;
    }

    size[0] = (int)(VIEW.size[0] * alien->blit.width * 256.0f * (1.0f / (pos.z * VIEW.width)));
    size[1] = (int)(VIEW.size[0] * alien->blit.height * 256.0f * (1.0f / (pos.z * VIEW.width)));
    points[0].sx = pos.sx - (size[0] >> 9);
    points[0].sy = pos.sy - (size[1] >> 9);
    points[1].sx = pos.sx + (size[0] >> 9);
    points[2].sy = pos.sy + (size[1] >> 9);
    if (points[0].sx >= 600 || points[1].sx <= 0 || points[0].sy >= 360 || points[2].sy <= 0)
        return;

    frame = alien->iframeno;
    uv_origin = &alien->model->blit->mmask2.uv[frame];
    uv[0] = *uv_origin;
    uv[1].u = uv_origin->u + mat->xsize;
    uv[1].v = uv_origin->v;
    uv[2].u = uv_origin->u;
    uv[2].v = uv_origin->v + mat->ysize;
    uv[3].u = uv_origin->u + mat->xsize;
    uv[3].v = uv_origin->v + mat->ysize;

    points[0].z = points[1].z = points[2].z = points[3].z = pos.z;
    if (points[0].sx < 0) {
        uv[0].u -= points[0].sx * 256.0f / size[0] * mat->xsize;
        uv[2].u = uv[0].u;
        points[0].sx = points[2].sx = 0;
    } else {
        points[2].sx = points[0].sx;
    }
    if (points[1].sx > 600) {
        uv[1].u -= (points[1].sx - 600.0f) * 256.0f / size[0] * mat->xsize;
        uv[3].u = uv[1].u;
        points[1].sx = points[3].sx = 600.0f;
    } else {
        points[3].sx = points[1].sx;
    }
    if (points[0].sy < 0) {
        uv[0].v -= points[0].sy * 256.0f / size[1] * mat->ysize;
        uv[1].v = uv[0].v;
        points[0].sy = points[1].sy = 0;
    } else {
        points[1].sy = points[0].sy;
    }
    if (points[2].sy > 360) {
        uv[2].v -= (points[2].sy - 360.0f) * 256.0f / size[1] * mat->ysize;
        uv[3].v = uv[2].v;
        points[2].sy = points[3].sy = 360.0f;
    } else {
        points[3].sy = points[2].sy;
    }

    {
        matdef *frame_atlas = alien->model->blit;
        saved_mats = materials.matdefindx;
        materials.matdefindx = &frame_atlas;
        d3d_submit_triangle(0, 0, &points[0], &points[1], &points[2],
                            &uv[0], &uv[1], &uv[2], 0);
        d3d_submit_triangle(0, 0, &points[1], &points[3], &points[2],
                            &uv[1], &uv[3], &uv[2], 0);
        materials.matdefindx = saved_mats;
    }
}

int setup_alien_draw(alien_data *alien)
{
    badguy *model = alien->model;
    int clips = -1;
    Point3D2D projected;
    int i, rn;
    float turn;
    Point3D corner;

    alien->bbox.min.x = alien->bbox.min.y = alien->bbox.min.z = 1.0e29f;
    alien->bbox.max.x = alien->bbox.max.y = alien->bbox.max.z = -1.0e29f;

    if (alien->flags & 1) {
        if (alien->wobbleRising > 0) {
            alien->tilt += 2.0f;
            if (alien->tilt >= 10) {
                alien->tilt = 10.0f;
                alien->wobbleRising = -1;
            }
        } else {
            alien->tilt -= 2.0f;
            if (alien->tilt <= -10) {
                alien->tilt = -10.0f;
                alien->wobbleRising = 1;
            }
        }
    } else if (!(alien->flags & 0x80)) {
        turn = (alien->vpn - alien->last_vpn) / g_timing.dt_ticks;
        if (turn > 2)
            turn = 2.0f;
        else if (turn < -2)
            turn = -2.0f;
        alien->last_vpn = alien->vpn;
        alien->tilt -= turn;
        alien->tilt *= 0.95;
        if (alien->tilt > 10)
            alien->tilt = 10.0f;
        else if (alien->tilt < -10)
            alien->tilt = -10.0f;

        if (alien->path && (alien->flags & 0x200)) {
            float newvpnz;
            float rise;
            float run;

            run = DISTANCE2(&alien->pos, &alien->lastpos);
            rise = alien->pos.z - alien->lastpos.z;
            newvpnz = atand2pos(rise, run);
            if (newvpnz - alien->vpnz > 180)
                newvpnz -= 360.0f;
            if (newvpnz - alien->vpnz < -180)
                newvpnz += 360.0f;
            alien->vpnz = alien->vpnz * 0.8 + newvpnz * 0.2;
            /* The original pitch wrap tests adjust yaw. Preserve the writes to vpn. */
            if (alien->vpnz >= 360)
                alien->vpn -= 360.0f;
            if (alien->vpnz < 0)
                alien->vpn += 360.0f;
        }
    }

    if (alien->flags & 0x40) {
        alien->rmat[0] = alien->rotation[0] * alien->scale;
        alien->rmat[1] = alien->rotation[1] * alien->scale;
        alien->rmat[2] = alien->rotation[2] * alien->scale;
        alien->rmat[3] = alien->pos.x;
        alien->rmat[4] = alien->rotation[3] * alien->scale;
        alien->rmat[5] = alien->rotation[4] * alien->scale;
        alien->rmat[6] = alien->rotation[5] * alien->scale;
        alien->rmat[7] = alien->pos.y;
        alien->rmat[8] = alien->rotation[6] * alien->scale;
        alien->rmat[9] = alien->rotation[7] * alien->scale;
        alien->rmat[10] = alien->rotation[8] * alien->scale;
        alien->rmat[11] = alien->pos.z + alien->flooroff;
    } else {
        make_xform_deg_xyzs(alien->tilt, alien->vpnz, alien->vpn, alien->scale,
                            alien->pos.x, alien->pos.y, alien->pos.z, alien->rmat);
    }
    for (rn = 0; rn < model->numobjs; ++rn) {
        if (!(alien->objhideflags & (1UL << rn)))
            CalculateObjectTFBBOX(&alien->bbox, &model->objlist[rn], alien->rmat);
    }
    matmult(VIEW.orth_mat[0], alien->rmat, TRANSFORM(alien).tform);

    alien->minsx = alien->minsy = 999999;
    alien->maxsx = alien->maxsy = -999999;
    for (i = 0; i < 8; ++i) {
        if (i & 1)
            corner.x = alien->bbox.max.x;
        else
            corner.x = alien->bbox.min.x;
        if (i & 2)
            corner.y = alien->bbox.max.y;
        else
            corner.y = alien->bbox.min.y;
        if (i & 4)
            corner.z = alien->bbox.max.z;
        else
            corner.z = alien->bbox.min.z;
        project_point(VIEW.orth_mat[0], &corner, &projected);
        clips &= projected.clipflags;
        if (i == 0) {
            alien->maxz = alien->minz = projected.z;
        } else if (projected.z < alien->minz) {
            alien->minz = projected.z;
        } else if (projected.z > alien->maxz) {
            alien->maxz = projected.z;
        }
        if (projected.z > 0.05) {
            if (alien->minsx > projected.sx)
                alien->minsx = (int)projected.sx;
            if (alien->maxsx < projected.sx)
                alien->maxsx = (int)projected.sx;
            if (alien->minsy > projected.sy)
                alien->minsy = (int)projected.sy;
            if (alien->maxsy < projected.sy)
                alien->maxsy = (int)projected.sy;
        }
    }

    for (rn = 0; rn < 8; ++rn)
        transformPoint(alien->rmat, &model->refs[rn], &alien->refs[rn]);

    if (clips)
        return 0;
    if (!(alien->flags & 0x30) && damp_loc.sniper && damp_loc.snipergo && model != enemies
        && !damp_loc.bullet_view && alien->minsx < 331 && alien->maxsx > 267
        && alien->minsy < 251 && alien->maxsy > 187) {
        if (damp_loc.enemylock) {
            if (damp_loc.lockalien->minz > alien->minz)
                damp_loc.lockalien = alien;
        } else {
            damp_loc.lockalien = alien;
            damp_loc.enemylock = 1;
        }
    }
    return 1;
}

void setup_alien_defaults(alien_data *alien)
{
    char name[32];
    byte *entry, *table;
    int count, i;

    alien->hitpts = 10;
    alien->maxspeed = 50;
    alien->accel = 10;
    alien->decel = 15;
    alien->framespd = 30;
    alien->ainertia = 64;
    alien->ginertia = 32;
    alien->scale = 1;
    alien->rmat[0] = alien->rmat[5] = alien->rmat[10] = 1;
    alien->pathspd = 1;
    alien->touchscale = 1;
    alien->hitrange = 1000;


    sprintf(name, "%s$%s", alien->arena->name, alien->model->ename);
    table = cmdtab_get_setup();
    count = TABLE_COUNT(table);
    entry = table + sizeof(int);
    for (i = 0; i < count; ++i) {
        if (strmatch(name, (char *)entry + 1))
            break;
        entry += *entry + 1 + sizeof(long);
    }
    if (i < count) {
        entry += *entry + 1;
        alien->cmdptr = command_table + TABLE_OFFSET(entry);
        tcmd_alien(alien);
        alien->cmdptr = 0;
    }
    setup_alien_draw(alien);
    stats_registeralien(alien);
}


void arena_aliens(arena_struct *arena)
{
    int remaining;
    Hotspot *spot;
    alien_data *alien;
    int count, i;
    byte *table, *entry;
    char name[32];

    remaining = arena->nhot;
    for (spot = arena->hotlist; remaining > 0; --remaining, ++spot) {
        if (spot->type == 2) {
            for (alien = arena->alive_alien; alien; alien = alien->next) {
                if (alien->alive && alien->atype == (spot->info >> 16) && alien->id == (spot->info & 0xffff)
                    && alien->origin.x == spot->pos.x && alien->origin.y == spot->pos.y
                    && alien->origin.z == spot->pos.z)
                    break;
            }
            if (alien)
                continue;
            alien = get_free_alien(arena);
            if (!alien)
                continue;
            alien->model = make_enemy_clone(&enemies[spot->info >> 16]);
            if (!alien->model)
                alien->model = enemies;
            alien->atype = spot->info >> 16;
            alien->id = spot->info & 0xffff;
            alien->pos.x = alien->origin.x = spot->pos.x;
            alien->pos.y = alien->origin.y = spot->pos.y;
            alien->pos.z = alien->origin.z = spot->pos.z;
            alien->lastpos = alien->pos;
            alien->arena = arena;
            alien->ambient = 0;
            for (i = 0; i < 8; ++i)
                alien->wounds[i] = 0;
            setup_alien_defaults(alien);
            alien->timeout = 7;

            sprintf(name, "%s$%s_%d", arena->name, alien->model->ename, alien->id);
            table = command_table + 16;
            count = TABLE_COUNT(table);
            entry = table + sizeof(int);
            for (i = 0; i < count; ++i) {
                if (strmatch(name, (char *)entry + 1))
                    break;
                entry += *entry + 1 + sizeof(long);
            }
            if (i < count) {
                entry += *entry + 1;
                alien->cmdptr = command_table + TABLE_OFFSET(entry);
            }
        } else if (spot->type == 4) {
            for (alien = arena->alive_alien; alien; alien = alien->next) {
                if (alien->alive && alien->atype == spot->info
                    && alien->origin.x == spot->pos.x && alien->origin.y == spot->pos.y
                    && alien->origin.z == spot->pos.z)
                    break;
            }
            if (alien)
                continue;
            alien = get_free_alien(arena);
            if (!alien)
                continue;
            alien->model = make_enemy_clone(&enemies[spot->info]);
            if (!alien->model)
                alien->model = enemies;
            alien->atype = spot->info;
            alien->pos.x = alien->origin.x = spot->pos.x;
            alien->pos.y = alien->origin.y = spot->pos.y;
            alien->pos.z = alien->origin.z = spot->pos.z;
            alien->lastpos = alien->pos;
            alien->arena = arena;
            setup_alien_defaults(alien);
            alien->hitpts = 1;
            alien->flags |= 0x2008a0;

            sprintf(name, "%s$%s", arena->name, alien->model->ename);
            table = command_table + 16;
            count = TABLE_COUNT(table);
            entry = table + sizeof(int);
            for (i = 0; i < count; ++i) {
                if (strmatch(name, (char *)entry + 1))
                    break;
                entry += *entry + 1 + sizeof(long);
            }
            if (i < count) {
                entry += *entry + 1;
                alien->cmdptr = command_table + TABLE_OFFSET(entry);
            }

            if (strmatch("SW_DUMMY", alien->model->ename)) {
                for (i = 0; i < alien->model->numobjs; ++i) {
                    if (strmatch("SW_DUMMY", alien->model->objlist[i].oname)) {
                        alien->objhideflags |= 1UL << i;
                        break;
                    }
                }
            }
        }
    }
}

void tpath_get_point(PathData *path, float time, Point3D *out)
{
    int segment;
    float t, deltax, deltay, deltaz;
    /* Declaration order preserves Watcom's stack offsets for these coefficients. */
    float cx, dx, ax, ay, by, cy, dy, bz, az, bx, cz, dz;

    for (segment = path->nkeys - 2; segment > 0; --segment) {
        if (path->keys[segment].time < time)
            break;
    }
    deltax = path->keys[segment + 1].pos.x - path->keys[segment].pos.x;
    ax = path->keys[segment].outgoing.x + path->keys[segment + 1].incoming.x - 2.0f * deltax;
    bx = 3.0f * deltax - 2.0f * path->keys[segment].outgoing.x - path->keys[segment + 1].incoming.x;
    cx = path->keys[segment].outgoing.x;
    dx = path->keys[segment].pos.x;
    deltay = path->keys[segment + 1].pos.y - path->keys[segment].pos.y;
    ay = path->keys[segment].outgoing.y + path->keys[segment + 1].incoming.y - 2.0f * deltay;
    by = 3.0f * deltay - 2.0f * path->keys[segment].outgoing.y - path->keys[segment + 1].incoming.y;
    cy = path->keys[segment].outgoing.y;
    dy = path->keys[segment].pos.y;
    deltaz = path->keys[segment + 1].pos.z - path->keys[segment].pos.z;
    az = path->keys[segment].outgoing.z + path->keys[segment + 1].incoming.z - 2.0f * deltaz;
    bz = 3.0f * deltaz - 2.0f * path->keys[segment].outgoing.z - path->keys[segment + 1].incoming.z;
    cz = path->keys[segment].outgoing.z;
    dz = path->keys[segment].pos.z;

    t = (time - path->keys[segment].time) / (path->keys[segment + 1].time - path->keys[segment].time);
    out->x = ((ax * t + bx) * t + cx) * t + dx;
    out->y = ((ay * t + by) * t + cy) * t + dy;
    out->z = ((az * t + bz) * t + cz) * t + dz;
}
void tpath_alien(alien_data *alien)
{
    float dz, inc, newvpn, xdiff;
    PathData *path;
    Point3D pt1;
    float ydiff;
    int npts;
    Point3D lastpos, rel;

    lastpos = alien->pos;
    path = alien->path;
    xdiff = alien->pos.x;
    ydiff = alien->pos.y;
    if (alien->pathpause >= 0 && (int)alien->pathidx == alien->pathpause)
        return;

    if (alien->flags & 0x10000000UL) {
        float sinaz, targetspd, cosaz;

        sincosd(FIELD(damp_vpn), &sinaz, &cosaz);
        rel.x = alien->pos.x - damp_loc.pos.x;
        rel.y = alien->pos.y - damp_loc.pos.y;
        /* View depth is the horizontal separation along the facing direction. */
        rel.z = rel.x * cosaz + rel.y * sinaz;
        if (rel.z > alien->pathSpeed.threshold + 5.0)
            targetspd = alien->pathSpeed.slow;
        else if (rel.z < alien->pathSpeed.threshold - 5.0)
            targetspd = alien->pathSpeed.fast;
        else
            targetspd = alien->pathSpeed.middle;

        if (alien->pathspd > targetspd) {
            alien->pathspd -= (alien->pathSpeed.fast - alien->pathSpeed.slow) * FIELD(g_frame_dt) * 0.5;
            if (alien->pathspd < targetspd)
                alien->pathspd = targetspd;
        } else {
            alien->pathspd += (alien->pathSpeed.fast - alien->pathSpeed.slow) * FIELD(g_frame_dt) * 0.5;
            if (alien->pathspd > targetspd)
                alien->pathspd = targetspd;
        }
    }

    inc = FIELD(g_frame_dt_ticks) * alien->pathspd;
    if (inc >= 0.0) {
        if (alien->pathpause >= 0 && alien->pathidx <= alien->pathpause
            && alien->pathidx + inc >= alien->pathpause)
            alien->pathidx = alien->pathpause;
        else
            alien->pathidx += FIELD(g_frame_dt_ticks) * alien->pathspd;

        {
            int a = path->keys[path->nkeys - 1].time;
            npts = a - 1;
        }
        if (alien->flags & 0x400) {
            int a = npts - 1;
            if (alien->pathidx >= a) {
                alien->path = 0;
                alien->pathidx = a;
            }
        } else if (alien->pathidx >= npts) {
            alien->pathidx -= npts;
        }
    } else {
        if (alien->pathpause >= 0 && alien->pathidx >= alien->pathpause
            && alien->pathidx + inc <= alien->pathpause)
            alien->pathidx = alien->pathpause;
        else
            alien->pathidx += FIELD(g_frame_dt_ticks) * alien->pathspd;

        {
            int b = path->keys[path->nkeys - 1].time;
            npts = b - 1;
        }
        if (alien->flags & 0x400) {
            int b = 0;
            if (alien->pathidx < b) {
                alien->path = 0;
                alien->pathidx = b;
            }
        } else if (alien->pathidx < 0) {
            alien->pathidx += npts;
        }
    }

    tpath_get_point(path, alien->pathidx, &alien->pos);
    alien->pos.x += alien->pathoff.x;
    alien->pos.y += alien->pathoff.y;
    if (!(alien->flags & 0x08000000UL))
        alien->pos.z += alien->pathoff.z;
    else
        alien->pos.z = lastpos.z;

    if (alien->pathleftoff != 0 && alien->pathidx > 0.5) {
        float vpn, sinta;
        Point3D pt2;
        float costa;

        tpath_get_point(path, alien->pathidx - 0.5, &pt1);
        tpath_get_point(path, alien->pathidx, &pt2);
        vpn = atand2pos(pt2.y - pt1.y, pt2.x - pt1.x);
        sincosd(vpn, &sinta, &costa);
        alien->pos.x -= alien->pathleftoff * (double)sinta;
        alien->pos.y += alien->pathleftoff * costa;
    }

    if (!(alien->flags & 0x10000)) {
        xdiff = alien->pos.x - xdiff;
        ydiff = alien->pos.y - ydiff;
        if (fabs(xdiff) + fabs(ydiff) > (float)(FIELD(g_frame_dt) * 0.5)) {
            newvpn = atand2pos(ydiff, xdiff);
            if (alien->pathangle != 0) {
                newvpn += alien->pathangle;
                if (newvpn >= 360)
                    newvpn -= 360.0f;
                if (newvpn < 0)
                    newvpn += 360.0f;
            }
            alien->vpn = newvpn;
        }
    }
    if (alien->flags & 0x08000000UL) {
        dz = 1.0 / FIELD(g_frame_dt);
        alien->push.x += (alien->pos.x - lastpos.x) * dz;
        alien->push.y += (alien->pos.y - lastpos.y) * dz;
        alien->pos = lastpos;
    }
}

void tpath_play(alien_data *alien)
{
    tpath_get_point(alien->path, alien->pathidx, &alien->pos);
    alien->pos.x += alien->pathoff.x;
    alien->pos.y += alien->pathoff.y;
    alien->pos.z += alien->pathoff.z;
}

void tmove_aliens(arena_struct *arena)
{
    alien_data *alien, *next;
    int i;

    for (alien = arena->alive_alien; alien; alien = next) {
        next = alien->next;
        if (!alien->alive)
            continue;
        if (alien->target_kind == 1)
            alternate_target = alien;
        if (alien->flags & 0x100000)
            handle_door_alien(alien);
        if (alien->flags & 0x400000)
            handle_pendulum_alien(alien);
        if (alien->flags & 0x40000000UL) {
            handle_cow_alien(alien);
            if (!alien->hitpts)
                continue;
        }
        /* After a successful relink, skip this actor for the rest of the pass. The neighbor can have its
         * own pass. */
        if (alien->newarena && change_alien_arena(alien))
            continue;
        if (alien->cmdptr)
            tcmd_alien(alien);
        if (!alien->alive)
            continue;
        if (alien->path)
            tpath_alien(alien);
        toper_alien(alien);
        if (!alien->alive)
            continue;
        tgrav_alien(alien);
        tinertia_alien(alien);
        if (!alien->alive)
            continue;
        if (alien->flags & 0x1000) {
            trun_thrownpickup(alien);
            if (!alien->alive)
                continue;
        } else if (alien->flags & 0x200000) {
            trun_pickup(alien);
        }
        animate_alien(alien);
        if (!alien->alive)
            continue;

        alien->moved.x = (alien->pos.x - alien->lastpos.x) * (1.0f / g_timing.dt_ticks);
        alien->moved.y = (alien->pos.y - alien->lastpos.y) * (1.0f / g_timing.dt_ticks);
        alien->moved.z = (alien->pos.z - alien->lastpos.z) * (1.0f / g_timing.dt_ticks);
        if (alien->flags & 0x40)
            troll_alien(alien);
        if (damp_loc.alienplat == alien) {
            damp_loc.pos.x += alien->pos.x - damp_loc.alienplat->lastpos.x;
            damp_loc.pos.y += alien->pos.y - damp_loc.alienplat->lastpos.y;
            damp_loc.pos.z += alien->pos.z - damp_loc.alienplat->lastpos.z;
            damp_loc.vpn += alien->vpn - damp_loc.alienplat->last_vpn;
        }
        alien->lastpos = alien->pos;
        alien->last_vpn = alien->vpn;
    }

    for (i = 0; i != 3; ++i) {
        if (!bullets[i].active)
            continue;
        tmove_bullet(bullets + i);
    }
}

int change_alien_arena(alien_data *alien)
{
    arena_struct *arena = alien->arena;
    alien_data *previous;

    if (arena != alien->newarena) {
        if (alien == arena->alive_alien) {
            arena->alive_alien = alien->next;
        } else {
            previous = arena->alive_alien;
            while (previous->next && previous->next != alien)
                previous = previous->next;
            if (!previous->next) {
                debug_error("Alien is not in linked list it should be in");
                alien->newarena = 0;
                return 0;
            }
            previous->next = alien->next;
        }

        alien->next = alien->newarena->alive_alien;
        alien->newarena->alive_alien = alien;
        if (alien->flags & 0x100000)
            alien->door.otherArena = alien->arena;
        alien->arena = alien->newarena;
        alien->newarena = 0;
        if (alien->flags & 0x100000) {
            alien->vpn += 180.0f;
            if (alien->vpn >= 360)
                alien->vpn -= 360.0f;
        }

        if (alien->arena != damp_loc.arena && alien->arena != damp_loc.arenashow) {
            suspend_alien(alien);
            return 1;
        }
        resume_alien(alien);
        return 1;
    }
    alien->newarena = 0;
    debug_error("Alien has NOT changed arenas");
    return 0;
}


void make_explosion(arena_struct *arena, Point3D *pos, float scale)
{
    alien_data *alien;
    float dx, dy, dz, yaw, pitch;

    dx = VIEW.vrp.x - pos->x;
    dy = VIEW.vrp.y - pos->y;
    dz = VIEW.vrp.z + 3.0f - pos->z;
    yaw = atand2pos(dy, dx);
    dx = sqrt(dx * dx + dy * dy);
    if (fabs(dx) > 5.0 || fabs(dz) > 8.0)
        pitch = atand2pos(dz, dx);
    else
        pitch = 0;

    alien = get_free_alien(arena);
    if (!alien)
        return;

    alien->model = enemies;
    alien->atype = 0;
    alien->pos = *pos;
    alien->origin = *pos;
    alien->arena = arena;
    setup_alien_defaults(alien);
    alien->iframeno = -1;
    alien->frameno = -1;
    alien->vpn = yaw;
    alien->flags |= 0x20;
    alien->hitpts = 0;
    alien->vpnz = pitch;
    alien->last_vpn = yaw;
    alien->scale = scale;
    SOUND_Start3DDup(0, traverse_sounds.explosion_sound, 0x10006, pos, 0, 0, 32767, 1.0f, 200.0f);
}

void handle_door_alien(alien_data *alien)
{
    Point3D d;
    float dist;

    if (alien->arena != damp_loc.arena && alien->door.otherArena == damp_loc.arena)
        alien->newarena = alien->door.otherArena;

    if (alien->door.flags & DOOR_OPENING) {
        if (!alien->anim || alien->animpause == -256) {
            alien->door.flags &= 0x70;
            alien->door.flags |= DOOR_OPEN;
            door_play_sound(alien, alien->door.opened);
        }
    } else if (alien->door.flags & DOOR_CLOSING) {
        if (!alien->anim || alien->animpause == -256) {
            alien->door.flags &= 0xf0;
            alien->door.flags |= DOOR_CLOSED;
            show_arena(0);
            door_play_sound(alien, alien->door.closed);
        }
    }

    d.x = alien->pos.x - damp_loc.pos.x;
    d.y = alien->pos.y - damp_loc.pos.y;
    d.z = alien->pos.z - damp_loc.pos.z;
    dist = d.x * d.x + d.y * d.y + d.z * d.z;
    if (dist < alien->door.radius * alien->door.radius) {
        if (!(alien->door.flags & 0x43)) {
            alien->anim = alien->door.open;
            alien->frameno = -1;
            alien->flags &= ~8UL;
            alien->iframeno = -1;
            alien->animpause = -1;
            alien->door.flags &= 0xf0;
            alien->door.flags |= 2;
            alien->framespd = 30;

            if (alien->door.otherArena != damp_loc.arena &&
                (!damp_loc.arenashowon || alien->door.otherArena != damp_loc.arenashow))
                show_arena(alien->door.otherArena);
            else if (alien->arena != damp_loc.arena && (!damp_loc.arenashowon || alien->arena != damp_loc.arenashow))
                show_arena(alien->arena);
            door_play_sound(alien, alien->door.opening);
        }
    } else if (!(alien->door.flags & 0x2c)) {
        alien->frameno = -1;
        alien->iframeno = -1;
        alien->animpause = -1;
        alien->framespd = 30;
        alien->flags &= ~8UL;
        alien->anim = alien->door.close;
        alien->door.flags &= 0xf0;
        alien->door.flags |= 4;
        door_play_sound(alien, alien->door.closing);
    }

    if (alien->door.flags & 8) {
        alien->objhideflags |= alien->door.hideOpen;
        if ((alien->door.flags & 0x40) && !(alien->door.visibility & 1))
            alien->objhideflags &= ~alien->door.hideClosed;
        else
            alien->objhideflags |= alien->door.hideClosed;
    } else {
        alien->objhideflags |= alien->door.hideClosed;
        alien->objhideflags &= ~alien->door.hideOpen;
    }

    if (alien->door.flags & 0x10) {
        if (alien->door.flags & 1)
            alien->flags |= 0x10;
        else
            alien->flags &= ~0x10UL;
    }
}

static void door_play_sound(alien_data *alien, char *name)
{
    if (name && *name != 0)
        SOUND_Start3DDup(0, SOUND_Lookup(name), 0x10006, &alien->pos, 0, 0, 32767, 1.0f, 200.0f);
}

void handle_pendulum_alien(alien_data *alien)
{
    float sine, cosine, speed;
    float yawcos, yawsin, delta, step;

    /* Position uses the angle sampled before pitch integration. This speed update uses frame ticks. */
    sincosd(alien->vpnz, &sine, &cosine);
    speed = alien->pendulum.speed;
    alien->pendulum.speed -= sine * alien->pendulum.accel * g_timing.dt_ticks;
    alien->vpnz += alien->pendulum.speed * alien->pendulum.accel * g_timing.dt_ticks;

    sincosd(alien->vpn, &yawsin, &yawcos);
    alien->pos.x = alien->origin.x + yawcos * sine * alien->pendulum.length;
    alien->pos.y = alien->origin.y + yawsin * sine * alien->pendulum.length;
    alien->pos.z = alien->origin.z - cosine * alien->pendulum.length;

    if (alien->pendulum.speed * speed <= 0.0) {
        if (alien->vpn >= 360)
            alien->vpn -= 360.0f;
        if (alien->vpn < 0)
            alien->vpn += 360.0f;
        delta = atand2pos(damp_loc.pos.y - alien->origin.y, damp_loc.pos.x - alien->origin.x) - alien->vpn;
        if (delta < -180)
            delta += 360.0f;
        if (delta > 180)
            delta -= 360.0f;
        if (delta < -90)
            delta += 180.0f;
        if (delta > 90)
            delta -= 180.0f;
        if (delta > 15)
            delta = 15.0f;
        else if (delta < -15)
            delta = -15.0f;
        alien->pendulum.targetYaw = alien->vpn + delta;
    }

    step = g_timing.g_frame_dt * 10.0f;
    if (alien->vpn < alien->pendulum.targetYaw) {
        alien->vpn += step;
        if (alien->vpn > alien->pendulum.targetYaw)
            alien->vpn = alien->pendulum.targetYaw;
    } else if (alien->vpn > alien->pendulum.targetYaw) {
        alien->vpn -= step;
        if (alien->vpn < alien->pendulum.targetYaw)
            alien->vpn = alien->pendulum.targetYaw;
    }
    alien->line[0][0] = alien->pos;
    alien->line[0][1] = alien->origin;
    alien->lineflags = 1;
    alien->linecolour = 1;
}

void destroy_alien0(alien_data *alien, Point3D *pos, float yaw)
{
    ssam *sample;
    badguy *debris_model;
    chunk *piece;
    int j;
    float dist;
    float height;
    int i;
    int n;
    float dz;
    float frame_height;
    arena_struct *arena;

    for (i = 0; i < 8; ++i) {
        if (!alien->wounds[i]) continue;
        CHUNK_ReleaseChunk(alien->wounds[i]);
        alien->wounds[i] = 0;
    }
    if (alien->ambient) {
        SOUND_StopDup(alien->ambient);
        alien->ambient = 0;
        alien->ambname = 0;
    }
    if (alien->action == 15)
        FIELD(exit_alarm_ticks) = 10;
    if (alien->diesound && *alien->diesound != 0)
        sample = SOUND_Lookup(alien->diesound);
    else
        sample = traverse_sounds.explosion_sound;
    SOUND_Start3DDup(0, sample, 0x10006, pos, 0, 0, 32767, 1.0f, 200.0f);

    dist = DISTANCE(&damp_loc.pos, pos);
    if (dist > 0) {
        damp_loc.flashlut += 1000.0f / dist;
        if (damp_loc.flashlut >= 150)
            damp_loc.flashlut = 150;
        else if (damp_loc.flashlut < 0)
            damp_loc.flashlut = 0;
    }

    arena = alien->arena;
    debris_model = alien->model->debris;
    if (debris_model && debris_model->overlaid && !debris_model->objlist) {
        debris_model = make_enemy_clone(debris_model);
        if (debris_model) {
            badguy **head = &damp_loc.debris_list;
            debris_model->debris = *head;
            *head = debris_model;
            debris_model->epad = 255;
        }
    }
    if (debris_model) {
        for (n = 0; n < debris_model->numobjs; ++n) {
            int hidden = 0;
            for (j = 0; j < alien->model->numobjs; ++j) {
                if (strmatch(alien->model->objlist[j].oname, debris_model->objlist[n].oname)) {
                    if (alien->objhideflags & (1UL << j))
                        hidden = 1;
                    break;
                }
            }
            if (!hidden) {
                piece = CHUNK_GetNewChunk((chunk *)&arena->chunk, 30);
                if (piece)
                    CHUNK_SetupDebris(piece, alien, &debris_model->objlist[n], debris_model->matlkup);
            }
        }
        if (FIELD(effects_detail)) {
            Point3D velocity;
            for (n = 0; n < 32; ++n) {
                velocity.x = (rand() - 0x4000) * (1.0 / 16384) + alien->moved.x;
                velocity.y = (rand() - 0x4000) * (1.0 / 16384) + alien->moved.y;
                velocity.z = (rand() - 0x800) * (1.0 / 16384) + alien->moved.z;
                if (!CHUNK_CreateSlime(alien->rmat, &velocity, (chunk *)&arena->chunk, rand() * 0.00005 + 5.0))
                    break;
            }
        }
    } else {
        for (n = 0; n < 16; ++n) {
            piece = CHUNK_GetNewChunk((chunk *)&arena->chunk, 20);
            if (piece)
                CHUNK_Setup(piece, &alien->pos, 1.0f, 48, 16);
        }
    }

    height = alien->bbox.max.z - alien->bbox.min.z;
    destroy_alien_quiet(alien);
    alien = get_free_alien(arena);
    if (!alien)
        return;

    frame_height = enemies[0].objlist[0].bbox.max.z - enemies[0].objlist[0].bbox.min.z;
    alien->model = enemies;
    alien->atype = 0;
    alien->pos = *pos;
    alien->origin = *pos;
    alien->arena = arena;
    setup_alien_defaults(alien);
    alien->vpn = yaw;
    dist = DISTANCE2(&VIEW.vrp, pos);
    dz = VIEW.vrp.z + 5.0;
    dz -= pos->z;
    if (fabs(dist) > 5.0 || fabs(dz) > 8.0)
        alien->vpnz = atand2pos(dz, dist);
    alien->last_vpn = yaw;
    alien->iframeno = -1;
    alien->frameno = -1;
    alien->hitpts = 0;
    alien->flags |= 0x20;
    alien->scale = height / frame_height * 1.5;
}

void destroy_alien(alien_data *alien, Point3D *pos, float yaw)
{
    if (alien->death_command) {
        alien->action = 0;
        alien->hitpts = 0;
        alien->pausetime = 0;
        alien->flags |= 0x20;
        alien->pauseloc = alien->cmdptr = alien->death_command;
        alien->death_command = 0;
        return;
    }
    destroy_alien0(alien, pos, yaw);
}

void destroy_alien1(alien_data *alien)
{
    Point3D pos = alien->pos;
    float dx, dy;

    pos.z += 3.0f;
    dx = damp_loc.pos.x - pos.x;
    dy = damp_loc.pos.y - pos.y;
    destroy_alien(alien, &pos, atand2pos(dy, dx));
}

void clear_commanders(alien_data *alien)
{
    int i;

    for (i = 0; i < 400; ++i) {
        if (aliens[i].commander == alien)
            aliens[i].commander = 0;
        if (aliens[i].gluealien == alien)
            aliens[i].gluealien = 0;
        if (aliens[i].buddy == alien)
            aliens[i].buddy = 0;
    }
    if (damp_loc.controlalien == alien) {
        damp_loc.controlalien = 0;
        hurt_damp(50, 0);
    }
    if (damp_loc.aliencoll == alien)
        damp_loc.aliencoll = 0;
}
void destroy_alien_quiet(alien_data *alien)
{
    int i;
    alien_data *next;
    arena_struct *arena;

    for (i = 0; i < 8; ++i) {
        if (!alien->wounds[i]) continue;
        CHUNK_ReleaseChunk(alien->wounds[i]);
        alien->wounds[i] = 0;
    }
    if (alien->ambient) {
        SOUND_StopDup(alien->ambient);
        alien->ambient = 0;
        alien->ambname = 0;
    }
    if (alien == alternate_target)
        alternate_target = 0;
    if (alien->action == 15)
        damp_loc.exit_alarm_ticks = 10;
    if (alien->model && alien->model != &enemies[0] && alien->model != &enemies[1])
        free_enemy_clone(alien->model);

    arena = alien->arena;
    next = alien->next;
    memset(alien, 0, sizeof(*alien));
    alien->next = next;
    alien->arena = arena;
    clear_commanders(alien);
}

void destroy_alien_quiet_ds(alien_data *alien)
{
    if (!alien->death_command) {
        destroy_alien_quiet(alien);
        return;
    }
    alien->action = 0;
    alien->hitpts = 0;
    alien->flags |= 0x20;
    alien->pausetime = 0;
    alien->pauseloc = alien->cmdptr = alien->death_command;
    alien->death_command = 0;
    if (alien->arena->bounds[0].z - 200.0f > alien->pos.z) {
        alien->pos.z = alien->arena->bounds[0].z - 150.0f;
        alien->vel.z = 0;
        alien->flags &= ~2UL;
    }
}

byte *cmdtab_get_init(void)
{
    return command_table + 16;
}

byte *cmdtab_get_obtab(void)
{
    byte *table = command_table + 16;
    int i, count;

    count = TABLE_COUNT(table);
    table += sizeof(int);
    for (i = 0; i < count; ++i)
        table += *table + 1 + sizeof(long);
    return table;
}

byte *cmdtab_get_setup(void)
{
#ifdef MDK_NATIVE
    byte *table = cmdtab_get_obtab();
    int i, count = TABLE_COUNT(table);
    table += sizeof(int);
#else
    int *header = (int *)cmdtab_get_obtab();
    int i, count = *header++;
    byte *table = (byte *)header;
#endif
    for (i = 0; i < count; ++i)
        table += *table + 1 + sizeof(long);
    return table;
}

byte *cmdtab_get_arena(void)
{
#ifdef MDK_NATIVE
    byte *table = cmdtab_get_setup();
    int i, count = TABLE_COUNT(table);
    table += sizeof(int);
#else
    int *header = (int *)cmdtab_get_setup();
    int i, count = *header++;
    byte *table = (byte *)header;
#endif
    for (i = 0; i < count; ++i)
        table += *table + 1 + sizeof(long);
    return table;
}

void cmdtab_get_arena_info(char *name, char *background, char *song)
{
    byte *table, *entry;
    int i, count;

    table = cmdtab_get_arena();
    entry = table + sizeof(int);
    count = TABLE_COUNT(table);
    for (i = 0; i < count; ++i) {
        if (strmatch(name, (char *)entry + 1)) {
            unsigned long offset = TABLE_OFFSET(entry + *entry + 1);
            entry = command_table + offset;
            strcpy(background, (char *)entry + 1);
            entry += *entry + 1;
            strcpy(song, (char *)entry + 1);
            return;
        }
        entry += *entry + 1 + sizeof(long);
    }
    *background = *song = 0;
}

byte *cmdtab_get_arena_control(char *name)
{
    byte *table, *entry;
    unsigned long offset;
    int i, count;

    table = cmdtab_get_arena();
    entry = table + sizeof(int);
    count = TABLE_COUNT(table);
    for (i = 0; i < count; ++i) {
        if (strmatch(name, (char *)entry + 1)) {
            byte *base = command_table;
            offset = TABLE_OFFSET(entry + *entry + 1);
            entry = base + offset;
            entry += *entry + 1;
            offset = TABLE_OFFSET(entry + *entry + 1);
            if (!offset)
                return 0;
            return base + offset;
        }
        entry += *entry + 1 + sizeof(long);
    }
    return 0;
}

static char *toothSound = "DROP";
char *levelSound = "NUKE";
alien_data *alternate_target = NULL;
extern AlienAnim *healthIdle, *healthRun, *wmibAnim, *nukeAnim, *holoAnim, *thumperAnim;
extern ssam *healthSound;

int find_named_enemy(char *name);
alien_data *gen_alien(arena_struct *, float, float, float, int, int, byte *, int);
float DISTANCESQ(Point3D *a, Point3D *b);
float TurnToAngle(float goal, float vpn, float speed);
void damage_area(Point3D *origin,int amount,float radius,int score,alien_data *direct,int flags,int weapon);
chunk *CHUNK_CreateStreamer(arena_struct *arena, Point3D *pos);

void trun_thumper(alien_data *a);
void trun_holodamp(alien_data *a);
void trun_seal(alien_data *a);
void trun_sbone(alien_data *a);
int Alien2AlienBBoxHit(alien_data *a, int exclude, int require, alien_data **hit);
void trun_twister(alien_data *a);
void trun_collectedpickup(alien_data *a);
void trun_ws_nuke(alien_data *a);
void trun_WMIB(alien_data *a);
int HideBonesTooth(alien_data *a, int tooth, Point3D *center);

#define PICKUP(a) ((a)->pickup)
void trun_pickup(alien_data *a)
{
    if ((a->flags & 0x20002) == 2) {
        if (a->status & 2) {
            a->flags |= 0x20000;
            a->pos.z += 1.5;
            a->flooroff = 1.5;
        } else if (a->vel.z < -15.0) {
            a->vel.z = -15;
            if (!PICKUP(a).chute) {
                int en = find_named_enemy("SW_CHUTE");
                if (en > 0) {
                    PICKUP(a).chute = gen_alien(a->arena, a->pos.x, a->pos.y, a->pos.z,
                                                1, en, NULL, 0);
                    if (PICKUP(a).chute) {
                        PICKUP(a).chute->flags = 0x820;
                        PICKUP(a).chute->gluePart = 0;
                        PICKUP(a).chute->glueRef = 0;
                        PICKUP(a).chute->gluealien = a;
                        PICKUP(a).chute->action = 74;
                        setup_alien_draw(PICKUP(a).chute);
                    }
                }
            }
        }
        return;
    }

    if (PICKUP(a).chute && PICKUP(a).chute->scale > 0.2) {
        PICKUP(a).chute->scale -= g_timing.g_frame_dt;
        if (PICKUP(a).chute->scale <= 0.2) {
            destroy_alien_quiet(PICKUP(a).chute);
            PICKUP(a).chute = NULL;
        }
    }

    if (strmatch(a->model->ename, "SW_H150")) {
        a->flooroff = 0;
        if (PICKUP(a).chute)
            return;

        if (!a->anim)
            goto try_idle;
        if (a->animpause != -256)
            goto active;

try_idle:
        {
            int limit = g_timing.ticks * 72;
            if (rand() < limit) {
                a->framespd = 30;
                a->animpause = -1;
                a->anim = healthIdle;
                a->frameno = 0;
                a->flags &= ~8;
                a->iframeno = -1;
                return;
            }
        }

active:
        if (a->anim == healthRun) {
            float angle, dx, dy;

            sincosd(a->vpn, &dy, &dx);
            a->push.x += dx * 40.0;
            a->push.y += dy * 40.0;
            dx = damp_loc.pos.x - a->pos.x;
            dy = damp_loc.pos.y - a->pos.y;
            angle = atand2pos(dy, dx) + 180;
            if (angle > 360.0)
                angle -= 360.0;
            a->vpn = TurnToAngle(angle, a->vpn, g_timing.g_frame_dt * 270.0);
            a->flags |= 2;
            if (dx * dx + dy * dy > 1000.0) {
                a->flags &= ~8;
                a->anim = healthIdle;
                a->frameno = 0;
                a->iframeno = -1;
            }
        } else if (DISTANCESQ(&damp_loc.pos, &a->pos) < 400.0) {
            a->framespd = 30;
            a->animpause = -1;
            a->frameno = 0;
            a->iframeno = -1;
            a->flags |= 8;
            a->anim = healthRun;
            SOUND_SpotEffectOne(traverse_sounds.runner_sample, 0);
        }
    } else if (!strmatch(a->model->ename, "SW_SEAL") && !strmatch(a->model->ename, "SW_SBONE")) {
        a->vpn += g_timing.g_frame_dt * 180.0;
    }
}


void trun_thrownpickup(alien_data *a)
{
    float s;
    alien_data *tooth;
    int model, n, exclude, require;
    Point3D pos;
    alien_data *hit;
    float c;
    ssam *sample;

    if (a->flags & 0x40000) {
        trun_collectedpickup(a);
        return;
    }
    if (a->flags & 0x4000) {
        switch (PICKUP(a).kind) {
        case 0x80:
            if (!player.air_strike) {
                if (!a->path) {
                    destroy_alien_quiet(a);
                    return;
                }
                n = (int)((a->pathidx - a->path->keys[2].time) * 10 * (1.0f / 30) + 5);
                if (n > PICKUP(a).tooth && n < 10) {
                    if (HideBonesTooth(a, PICKUP(a).tooth, &pos)) {
                        model = find_named_enemy("X_TOOTH");
                        if (model >= 0) {
                            tooth = gen_alien(a->arena, pos.x, pos.y, pos.z, 1, model, NULL, 0);
                            /* The original writes the tooth timer immediately after spawning. Preserve
                             * the unchecked result. */
                            PICKUP(tooth).ticks = 900;
                            tooth->ainertia = 0;
                            tooth->scale = 1;
                            PICKUP(tooth).kind = 5;
                            tooth->vel.z = -5;
                            tooth->flags |= 0x818a6;
                            setup_alien_draw(tooth);
                            tooth->ambname = toothSound;
                            sample = SOUND_Lookup(toothSound);
                            tooth->ambient = SOUND_Start3DDup(&tooth->ambient, sample,
                                                           0x2000e, &tooth->pos, &tooth->pos, NULL, 32767, 1, 50);
                        }
                    } else
                        debug_error("Bones tooth not found");
                    ++PICKUP(a).tooth;
                }
                damp_loc.activepowerup = 1;
                return;
            }
            if (!a->path || a->pathidx > (a->path->keys[2].time + a->path->keys[1].time) * .5) {
                if (a->path) {
                    a->vel.x = (a->pos.x - a->lastpos.x) * (1.0f / g_timing.g_frame_dt);
                    a->vel.y = (a->pos.y - a->lastpos.y) * (1.0f / g_timing.g_frame_dt);
                    a->vel.z = (a->pos.z - a->lastpos.z) * (1.0f / g_timing.g_frame_dt);
                    a->ainertia = 0;
                    a->path = NULL;
                    a->flags |= 6;
                }
                if (a->status & 3) {
                    damage_area(&a->pos, 450, 80, 1, NULL, 6, -6);
                    damage_area(&a->pos, 67, 80, 1, NULL, 1, -6);
                    destroy_alien1(a);
                    return;
                }
            }
            damp_loc.activepowerup = 1;
            return;
        case 2:
            trun_WMIB(a);
            damp_loc.activepowerup = 1;
            return;
        case 4:
            trun_thumper(a);
            damp_loc.activepowerup = 1;
            return;
        case 3:
            trun_twister(a);
            damp_loc.activepowerup = 1;
            return;
        case 1:
            trun_holodamp(a);
            return;
        case 7:
            trun_ws_nuke(a);
            return;
        case 8:
            trun_seal(a);
            return;
        case 9:
            trun_sbone(a);
            return;
        }
        return;
    }

    if (PICKUP(a).kind == 1)
        damp_loc.decoy = a;
    if (PICKUP(a).kind == 5) {
        if (++damp_loc.teeth_in_flight >= 3)
            damp_loc.activepowerup = 1;
    } else
        damp_loc.activepowerup = 1;
    if (a->scale < 1.0) {
        a->scale += g_timing.g_frame_dt * 3;
        if (a->scale > 1.0)
            a->scale = 1;
    }
    if (PICKUP(a).kind == 0x81 && a->vpnz > -90.0) {
        a->vpnz -= g_timing.g_frame_dt * 45;
        if (a->vpnz < -90.0)
            a->vpnz = -90;
    }
    if (PICKUP(a).kind == 8)
        a->tilt += g_timing.g_frame_dt * 30;
    if (PICKUP(a).kind != 4) {
        require = 0x1000000;
        exclude = 0x810;
        if (PICKUP(a).kind == 5 || PICKUP(a).kind == 0x81) {
            require = 0;
            if (PICKUP(a).kind == 0x81)
                exclude |= 0x20;
        }
        Alien2AlienBBoxHit(a, exclude, require, &hit);
        if (PICKUP(a).kind == 7 && (a->status & 16)) {
            a->vel.x = a->vel.y = 0;
            a->status &= ~16;
        }
    }
    PICKUP(a).ticks -= g_timing.ticks;
    if ((a->status & 0x13) || PICKUP(a).ticks <= 0) {
        if (PICKUP(a).kind == 4 && !(a->status & 2))
            return;

        a->flags |= 0x4000;
        a->flags &= ~6;
        a->status &= ~0x13;
        a->vel.x = a->vel.y = a->vel.z = 0;
        switch (PICKUP(a).kind) {
        case 1:
            PICKUP(a).ticks = 450;
            sincosd(a->vpn, &s, &c);
            a->vel.x = c * 5.0;
            a->vel.y = s * 5.0;
            a->ainertia = 0;
            a->framespd = 30;
            a->flags |= 6;
            break;
        case 2:
            a->framespd = 30;
            a->animpause = 0;
            a->iframeno = -1;
            a->frameno = 0;
            a->anim = wmibAnim;
            PICKUP(a).ticks = 600;
            break;
        case 4:
            a->animpause = -1;
            a->iframeno = -1;
            a->frameno = 0;
            a->framespd = 30;
            a->anim = thumperAnim;
            PICKUP(a).stage = 0;
            PICKUP(a).ticks = 30;
            trun_thumper(a);
            break;
        case 3:
            CHUNK_CreateStreamer(a->arena, &a->pos);
            PICKUP(a).ticks = 60;
            PICKUP(a).stage = 45;
            SOUND_SpotEffectOne(traverse_sounds.twister_sound, 0);
            break;
        case 5:
        case 0x81:
            damage_area(&a->pos, 150, 40, 1, hit, 6, -7);
            damage_area(&a->pos, 75, 40, 1, hit, 1, -7);
            make_explosion(a->arena, &a->pos, 2);
            destroy_alien_quiet(a);
            break;
        case 7:
            model = find_named_enemy("SW_NUKE");
            if (model == -1) {
                destroy_alien_quiet(a);
                return;
            }
            free_enemy_clone(a->model);
            a->model = make_enemy_clone(&enemies[model]);
            a->framespd = 30;
            a->animpause = -1;
            a->iframeno = -1;
            a->frameno = 1;
            PICKUP(a).ticks = 900;
            a->anim = nukeAnim;
            a->flags &= ~6;
            if (damp_loc.flashlut < 255)
                damp_loc.flashlut = 255;
            sample = SOUND_Lookup(levelSound);
            a->ambname = levelSound;
            a->ambient = SOUND_Start3DDup(&a->ambient, sample, 1, &a->pos, &a->pos, NULL, 32767, 1, 50);
            break;
        }
    }
}

extern int mortar_frames[];




void DAMP_ShakeScreen(float amount);
void stats_registeralienkill(alien_data *me);
AlienAnim *anim_find_localban(char *name);
int hit_bbox_bbox(BoundBox *a, BoundBox *b);
int hit_vec_bbox_2_noz(Point3D *p1, Point3D *p2, BoundBox *box, Point3D *inter, Point3D *slide);

void trun_thumper(alien_data *a)
{
    alien_data *other, *next;
    Point3D center;
    float dx, dy, angle;

    if (!a->anim || a->animpause == -256) {
        destroy_alien1(a);
        return;
    }
    if (a->iframeno < mortar_frames[PICKUP(a).stage])
        return;
    if (++PICKUP(a).stage >= 4 && damp_loc.standface)
        damp_loc.hurtmeter = 5;
    DAMP_ShakeScreen(5);
    for (other = a->arena->alive_alien; other; other = next) {
        next = other->next;
        if (!other->alive || other == a || (other->flags & 0x1030))
            continue;
        if (other->model && (strmatch(other->model->ename, "XE") || strmatch(other->model->ename, "XF")))
            continue;
        if (other->status & 2)
            other->vel.z += 5.0;
        center.x = (other->bbox.min.x + other->bbox.max.x) * .5;
        center.y = (other->bbox.min.y + other->bbox.max.y) * .5;
        center.z = (other->bbox.min.z + other->bbox.max.z) * .5;
        dx = center.x - damp_loc.pos.x;
        dy = center.y - damp_loc.pos.y;
        angle = atand2pos(dy, dx);
        if (other->hitpts < 65000)
            other->hitpts -= 4;
        other->hitPart = -1;
        other->hitType = -3;
        other->hitPitch = 0;
        other->hitAngle = angle;
        if (other->hitpts <= 0) {
            stats_registeralienkill(other);
            destroy_alien(other, &center, angle + 180);
        }
    }
}

void trun_holodamp(alien_data *a)
{
    damp_loc.decoy = a;
    PICKUP(a).ticks -= g_timing.ticks;
    if (!a->anim || a->animpause == -256) {
        if (a->ambient) {
            SOUND_StopDup(a->ambient);
            a->ambient = NULL;
            a->ambname = NULL;
        }
        a->ambname = "DUMMY";
        a->ambient = SOUND_Start3DDup(&a->ambient, traverse_sounds.droid_sound, 0x2000e, &a->pos, &a->pos, NULL, 32767, 1, 50);
        a->framespd = 30;
        a->animpause = -1;
        a->iframeno = -1;
        a->anim = holoAnim;
        a->frameno = 0;
        a->flags |= 8;
    }
    Alien2AlienBBoxHit(a, 0x810, 0x1100000, NULL);
    if (PICKUP(a).ticks <= 0) {
        damp_loc.decoy = NULL;
        destroy_alien1(a);
    }
}

void trun_seal(alien_data *a)
{
    if (a->vars[16] & 1) {
        a->scale = 1;
        a->flags &= ~0x200000;
    } else {
        if (PICKUP(a).ticks <= 600)
            a->flags |= 0x200000;
        PICKUP(a).ticks -= g_timing.ticks;
        if (PICKUP(a).ticks <= 0) {
            a->scale *= .9;
            if (a->scale < .1)
                destroy_alien1(a);
            return;
        }
    }
    if (!a->anim && !(a->vars[16] & 2)) {
        a->tilt = 0;
        a->flags |= 6;
        a->vars[16] |= 2;
        a->anim = anim_find_localban("XMT_LAND");
        a->framespd = 30;
        a->animpause = -1;
        a->iframeno = -1;
        a->frameno = 0;
        a->flags &= ~8;
    }
}

void trun_sbone(alien_data *a)
{
    if (a->vars[16] & 1) {
        a->scale = 1;
        a->flags &= ~0x200000;
    } else if (PICKUP(a).ticks <= 600)
        a->flags |= 0x200000;
    else
        PICKUP(a).ticks -= g_timing.ticks;
    if (!a->anim && !(a->vars[16] & 2)) {
        a->vars[16] |= 2;
        a->anim = anim_find_localban("XMT_LAND");
        a->framespd = 30;
        a->animpause = -1;
        a->iframeno = -1;
        a->frameno = 0;
        a->flags &= ~8;
    }
}
int Alien2AlienBBoxHit(alien_data *a, int exclude, int require, alien_data **hit)
{
    alien_data *other;
    arena_struct *arena;
    Object *obj;
    int i, j, contact, found = 0, count = 0;
    Point3D entry, delta, exit;
    BoundBox swept, expanded;

    delta.x = a->pos.x - a->lastpos.x;
    delta.y = a->pos.y - a->lastpos.y;
    delta.z = a->pos.z - a->lastpos.z;
    swept = a->bbox;
    if (delta.x < 0.0) swept.min.x += delta.x;
    else swept.max.x += delta.x;
    if (delta.y < 0.0) swept.min.y += delta.y;
    else swept.max.y += delta.y;
    if (delta.z < 0.0) swept.min.z += delta.z;
    else swept.max.z += delta.z;
    for (i = 0; i < 2; ++i) {
        if (!i)
            arena = damp_loc.arena;
        else if (damp_loc.arenashow && !damp_loc.mat_loading)
            arena = damp_loc.arenashow;
        else
            break;
        for (other = arena->alive_alien; other; other = other->next) {
            if (other == a || !other->alive || !other->hitpts || (other->flags & exclude))
                continue;
            if (require && !(other->flags & require))
                continue;
            if (!hit_bbox_bbox(&swept, &other->bbox))
                continue;
            obj = other->model->objlist;
            for (j = 0; j < other->model->numobjs; ++j, ++obj) {
                if (!hit_bbox_bbox(&swept, &obj->tf_bbox))
                    continue;
                expanded.min.x = obj->tf_bbox.min.x - (a->bbox.max.x - a->bbox.min.x);
                expanded.max.x = obj->tf_bbox.max.x + (a->bbox.max.x - a->bbox.min.x);
                expanded.min.y = obj->tf_bbox.min.y - (a->bbox.max.y - a->bbox.min.y);
                expanded.max.y = obj->tf_bbox.max.y + (a->bbox.max.y - a->bbox.min.y);
                expanded.min.z = obj->tf_bbox.min.z - (a->bbox.max.z - a->bbox.min.z);
                expanded.max.z = obj->tf_bbox.max.z + (a->bbox.max.z - a->bbox.min.z);
                contact = hit_vec_bbox_2_noz(&a->lastpos, &a->pos, &expanded, &entry, &exit);
                if (!contact)
                    continue;
                found = 1;
                a->status |= 16;
                if (hit)
                    *hit = other;
                if (contact == 2 || !count) {
                    count = 0;
                    a->pos = exit;
                } else
                    a->pos = entry;
                if (contact != 2)
                    ++count;
                if (a->flags & 0x80000) {
                    if (a->arena != other->arena)
                        a->newarena = other->arena;
                    else if (a->newarena)
                        a->newarena = NULL;
                }
            }
        }
    }
    return found;
}


void trun_twister(alien_data *a)
{
    chunk *stream;
    a->vpn += g_timing.g_frame_dt * 360.0;
    PICKUP(a).ticks -= g_timing.ticks;
    if (PICKUP(a).ticks < PICKUP(a).stage) {
        PICKUP(a).stage -= 15;
        stream = CHUNK_CreateStreamer(a->arena, &a->pos);
        if (stream)
            stream->dmat[4] = a->vpn;
    }
    if (PICKUP(a).ticks <= 0)
        destroy_alien1(a);
}

void trun_collectedpickup(alien_data *a)
{
    a->vpn -= g_timing.g_frame_dt * 360;
    if (PICKUP(a).ticks < 15)
        a->scale = PICKUP(a).ticks * (1.0f / 15);
    else
        a->scale = 1;
    a->pos.x = a->origin.x + (damp_loc.pos.x - a->origin.x) * (1.0 - a->scale);
    a->pos.y = a->origin.y + (damp_loc.pos.y - a->origin.y) * (1.0 - a->scale);
    a->pos.z = a->origin.z + (damp_loc.pos.z + 3 - a->origin.z) * (1.0 - a->scale);
    PICKUP(a).ticks -= g_timing.ticks;
    if (PICKUP(a).ticks <= 0)
        destroy_alien_quiet(a);
}
void trun_ws_nuke(alien_data *a)
{
    int i, flash;
    alien_data *other;
    arena_struct *arena;
    chunk *piece;

    if (!a->anim || a->animpause == -256) {
        for (i = 0; i < 2; ++i) {
            if (!i)
                arena = damp_loc.arena;
            else if (damp_loc.arenashow && !damp_loc.mat_loading)
                arena = damp_loc.arenashow;
            else
                break;
            for (other = arena->alive_alien; other; other = other->next) {
                if ((other->flags & 0x100000) && DISTANCESQ(&a->pos, &other->pos) < 2500) {
                    other->door.flags &= 31;
                    other->door.flags |= 128;
                }
            }
        }
        damage_area(&a->pos, 200, 60, 1, NULL, 6, -8);
        damage_area(&a->pos, 19, 60, 1, NULL, 1, -8);
        for (i = 0; i < 16; ++i) {
            piece = CHUNK_GetNewChunk((chunk *)&a->arena->chunk, 20);
            if (piece)
                CHUNK_Setup(piece, &a->pos, 1, 48, 16);
        }
        SOUND_Start3DDup(NULL, traverse_sounds.explosion_sound, 0x10006, &a->pos, NULL, NULL, 32767, 1, 200);
        destroy_alien_quiet(a);
    } else {
        if (damp_loc.shakesize < 3.0)
            damp_loc.shakesize = 3;
        if (a->frameno > 70) {
            flash = (int)((a->frameno - 70) * 255 / (a->anim->nframes - 70));
            if (flash > damp_loc.flashlut)
                damp_loc.flashlut = flash;
        }
    }
}

void trun_WMIB(alien_data *a)
{
    damp_loc.wmib = a;
    if (a->animpause == 0) {
        a->vpn += g_timing.g_frame_dt * 235;
        PICKUP(a).ticks -= g_timing.ticks;
        if (PICKUP(a).ticks <= 0)
            a->animpause = -1;
    } else if (!a->anim || a->animpause == -256) {
        damage_area(&a->pos, 450, 80, 1, NULL, 6, -9);
        damage_area(&a->pos, 67, 80, 1, NULL, 1, -9);
        make_explosion(a->arena, &a->pos, 3);
        destroy_alien_quiet(a);
        damp_loc.wmib = NULL;
    }
}

void activate_wmib(void)
{
    if (damp_loc.wmib && damp_loc.wmib->animpause >= 0)
        damp_loc.wmib->animpause = -1;
}

void MakeBBox(BoundBox *box, Point3D *verts, int count)
{
    float *p = (float *)verts;
    float minx, minz, miny, maxz, maxy, maxx;
    float x, z, y;
    if (!count)
        return;
    minx = maxx = *p++;
    miny = maxy = *p++;
    minz = maxz = *p++;
    while (--count) {
        x = *p++;
        if (x > maxx) maxx = x;
        else if (x < minx) minx = x;
        y = *p++;
        if (y > maxy) maxy = y;
        else if (y < miny) miny = y;
        z = *p++;
        if (z > maxz) maxz = z;
        else if (z < minz) minz = z;
    }
    box->min.x = minx;
    box->min.y = miny;
    box->min.z = minz;
    box->max.x = maxx;
    box->max.y = maxy;
    box->max.z = maxz;
}
void CalculateObjectTFBBOX(BoundBox *box, Object *obj, float *matrix)
{
    Point3D corner;
    Point3D points[8];
    float *p;
    float max_z, max_y, min_z, min_x, max_x, min_y;

    corner.x = obj->bbox.min.x;
    corner.y = obj->bbox.max.y;
    corner.z = obj->bbox.min.z;
    inasm_MAT_vecmult34(matrix, &corner, &points[7]);
    corner.y = obj->bbox.min.y;
    inasm_MAT_vecmult34(matrix, &corner, points);
    corner.x = obj->bbox.max.x;
    inasm_MAT_vecmult34(matrix, &corner, &points[1]);
    corner.y = obj->bbox.max.y;
    inasm_MAT_vecmult34(matrix, &corner, &points[2]);
    corner.z = obj->bbox.max.z;
    inasm_MAT_vecmult34(matrix, &corner, &points[3]);
    corner.x = obj->bbox.min.x;
    inasm_MAT_vecmult34(matrix, &corner, &points[4]);
    corner.y = obj->bbox.min.y;
    inasm_MAT_vecmult34(matrix, &corner, &points[5]);
    corner.x = obj->bbox.max.x;
    inasm_MAT_vecmult34(matrix, &corner, &points[6]);
    MakeBBox(&obj->tf_bbox, points, 8);

    p = (float *)&obj->tf_bbox;
    min_x = *p++;
    if (min_x > box->max.x)
        box->max.x = min_x;
    if (min_x < box->min.x)
        box->min.x = min_x;
    min_y = *p++;
    if (min_y > box->max.y)
        box->max.y = min_y;
    if (min_y < box->min.y)
        box->min.y = min_y;
    min_z = *p++;
    if (min_z > box->max.z)
        box->max.z = min_z;
    if (min_z < box->min.z)
        box->min.z = min_z;
    max_x = *p++;
    if (max_x > box->max.x)
        box->max.x = max_x;
    if (max_x < box->min.x)
        box->min.x = max_x;
    max_y = *p++;
    if (max_y > box->max.y)
        box->max.y = max_y;
    if (max_y < box->min.y)
        box->min.y = max_y;
    max_z = *p++;
    if (max_z > box->max.z)
        box->max.z = max_z;
    if (max_z < box->min.z)
        box->min.z = max_z;
}

void suspend_alien(alien_data *a)
{
    if (a == alternate_target)
        alternate_target = NULL;
    /* Bits 0x1000 and 0x4000 send the original suspended actor to immediate destruction. The first can
     * also clear the decoy. */
    if (a->flags & 0x5000) {
        if ((a->flags & 0x1000) && PICKUP(a).kind == 1)
            damp_loc.decoy = NULL;
        if ((a->flags & 0x1000) && PICKUP(a).kind == 2)
            damp_loc.wmib = NULL;
        destroy_alien_quiet(a);
        return;
    }
    if (a->ambient) {
        SOUND_StopDup(a->ambient);
        a->ambient = NULL;
    }
    if (a->model && a->model != &enemies[0] && a->model != &enemies[1]) {
        free_enemy_clone(a->model);
        a->model = NULL;
        a->iframeno = -1;
        if (a->anim && a->animpause == -256)
            a->animpause = -1;
    }
}

badguy *make_blit_enemy_clone(char *txname, float dx, float dy, float dz);

void resume_alien(alien_data *a)
{
    int type, frame;
    unsigned flags;
    ssam *sample;
    if (!a->model) {
        type = a->atype;
        if (!type)
            a->model = &enemies[type];
        else if (type == 0xffff)
            a->model = make_blit_enemy_clone(a->blit.name, a->blit.width,
                                             a->blit.reserved_scale, a->blit.height);
        else {
            a->model = make_enemy_clone(&enemies[type]);
            if (a->anim) {
                a->iframeno = -1;
                flags = a->flags;
                a->flags |= 0x80000000;
                frame = (int)(a->frameno + 1);
                a->frameno = -1;
                animate_alien_model(a, frame, a->anim);
                a->flags = flags;
            }
        }
    }
    if (!a->ambient && a->ambname && *a->ambname) {
        sample = SOUND_Lookup(a->ambname);
        a->ambient = SOUND_Start3DDup(&a->ambient, sample, 0x2000e,
                                   &a->pos, &a->pos, NULL, 32767, 1, 50);
    }
}

#include "derivs.h"
#include "bsp.h"

extern Point3D strikeCylinder;

void airstrike_anim(int opt);
Triangle *cyl_bsp_coll(Point3D *, Point3D *, Point3D *, Point3D *, int, BspNode *,
                 Triangle *, Point3D *, float, Plane3D **,
                 void (*)(Plane3D *, Triangle *, Point3D *, int));

#define KEY_POS(k) (*(Point3D *)(k).pos)

alien_data *GenerateBonesAirstrike(void)
{
    arena_struct *arena = damp_loc.arena;
    float dx;
    alien_data *a;
    static unsigned char bp[256];
    PathData *path;
    Point3D delta, step;
    /* Group the approach points to keep their adjacent frame slots. */
    struct { Point3D start, collision; } approach;
    float dy;
    PosKey key[5];
    int model, i;

    /* The decimal reciprocals of 7 and 150 preserve the PC double constants. */
    airstrike_anim(0);
    sincosd(damp_loc.vpn, &dy, &dx);
    dx = -dx * 50.0;
    dy = -dy * 50.0;
    approach.start.x = damp_loc.pos.x + dx;
    approach.start.y = damp_loc.pos.y + dy;
    approach.start.z = arena->bounds[1].z + 30.0;
    model = find_named_enemy("X_STRIKE");
    if (model < 0)
        return NULL;
    a = gen_alien(arena, approach.start.x, approach.start.y, approach.start.z, 1, model, NULL, 0);
    /* The original assumes that a valid model can always be spawned. Preserve the unchecked
     * initialization. */
    a->flags = 0x85e20;
    a->hitpts = 65000;
    a->vpn = damp_loc.vpn;
    a->homein = damp_loc.airstriketarget;
    a->homein.z += 32.0;
    path = (PathData *)bp;
    KEY_POS(key[0]) = KEY_POS(key[1]) = approach.start;
    KEY_POS(key[2]) = a->homein;
    if (player.air_strike) {
        key[4].pos[0] = 2 * key[2].pos[0] - key[0].pos[0];
        key[4].pos[1] = 2 * key[2].pos[1] - key[0].pos[1];
        key[4].pos[2] = 2 * key[2].pos[2] - key[0].pos[2];
        key[3].pos[0] = (key[2].pos[0] + key[4].pos[0]) * .5;
        key[3].pos[1] = (key[2].pos[1] + key[4].pos[1]) * .5;
        key[3].pos[2] = (key[2].pos[2] + key[4].pos[2]) * .5;
    } else {
        key[4].pos[0] = key[2].pos[0];
        key[4].pos[1] = key[2].pos[1];
        key[4].pos[2] = key[0].pos[2];
        key[4].pos[0] = key[2].pos[0] * 2.0 - approach.start.x;
        key[4].pos[1] = key[2].pos[1] * 2.0 - approach.start.y;
        KEY_POS(key[3]) = KEY_POS(key[4]);
    }

    step.x = (key[2].pos[0] - key[0].pos[0]) * .09;
    step.y = (key[2].pos[1] - key[0].pos[1]) * .09;
    for (i = 0; i < 10; ++i) {
        key[1].pos[0] += step.x;
        key[1].pos[1] += step.y;
        if (cyl_bsp_coll(&KEY_POS(key[2]), &KEY_POS(key[1]), &strikeCylinder, &approach.collision, 0,
                         damp_loc.arena->nodes, damp_loc.arena->tris, damp_loc.arena->verts, 0, NULL, NULL))
            continue;
        if (!damp_loc.arenashow || damp_loc.mat_loading)
            break;
        if (cyl_bsp_coll(&KEY_POS(key[2]), &KEY_POS(key[1]), &strikeCylinder, &approach.collision, 0,
                          damp_loc.arenashow->nodes, damp_loc.arenashow->tris, damp_loc.arenashow->verts, 0, NULL, NULL))
            continue;
        break;
    }
    if (!player.air_strike) {
        if (i > 7)
            key[2].pos[2] += (key[0].pos[2] - key[2].pos[2]) * (i - 4) * (0.14285714285714285);
        step.x = (key[2].pos[0] - key[4].pos[0]) * .1;
        step.y = (key[2].pos[1] - key[4].pos[1]) * .1;
        for (i = 0; i < 10; ++i) {
            key[3].pos[0] += step.x;
            key[3].pos[1] += step.y;
            if (cyl_bsp_coll(&KEY_POS(key[2]), &KEY_POS(key[3]), &strikeCylinder, &approach.collision, 0,
                             damp_loc.arena->nodes, damp_loc.arena->tris, damp_loc.arena->verts, 0, NULL, NULL))
                continue;
            if (!damp_loc.arenashow || damp_loc.mat_loading)
                break;
            if (cyl_bsp_coll(&KEY_POS(key[2]), &KEY_POS(key[3]), &strikeCylinder, &approach.collision, 0,
                              damp_loc.arenashow->nodes, damp_loc.arenashow->tris, damp_loc.arenashow->verts, 0, NULL, NULL))
                continue;
            break;
        }
        if (i > 7)
            key[2].pos[2] += (key[0].pos[2] - key[2].pos[2]) * (i - 4) * (0.14285714285714285);
    }
    key[0].frame = 0;
    key[0].tens = 1;
    key[0].cont = .5;
    key[0].bias = .5;
    for (i = 0; i < 4; ++i) {
        delta.x = key[i].pos[0] - key[i + 1].pos[0];
        delta.y = key[i].pos[1] - key[i + 1].pos[1];
        delta.z = key[i].pos[2] - key[i + 1].pos[2];
        key[i + 1].frame = key[i].frame +
            (int)(sqrt(delta.x * delta.x + delta.y * delta.y + delta.z * delta.z) * 30.0 * 0.006666666666666666);
        key[i + 1].tens = 1;
        key[i + 1].cont = .5;
        key[i + 1].bias = .5;
    }
    CompAllDerivsOpen(5, key);
    path->nkeys = 5;
    for (i = 0; i < 5; ++i) {
        path->keys[i].time = key[i].frame;
        path->keys[i].pos.x = key[i].pos[0];
        path->keys[i].pos.y = key[i].pos[1];
        path->keys[i].pos.z = key[i].pos[2];
        path->keys[i].incoming.x = key[i].ds[0];
        path->keys[i].incoming.y = key[i].ds[1];
        path->keys[i].incoming.z = key[i].ds[2];
        path->keys[i].outgoing.x = key[i].dd[0];
        path->keys[i].outgoing.y = key[i].dd[1];
        path->keys[i].outgoing.z = key[i].dd[2];
    }
    a->pathoff.x = a->pathoff.y = a->pathoff.z = 0;
    a->pathpause = -1;
    a->pathidx = 1;
    a->pathspd = 1;
    PICKUP(a).kind = 0x80;
    a->path = path;
    return a;
}

int HideBonesTooth(alien_data *a, int tooth, Point3D *center)
{
    char name[12];
    Object *obj;
    int i;
    sprintf(name, "BOMB_%d", tooth);
    for (i = 0; i < a->model->numobjs; ++i) {
        if (strmatch(name, a->model->objlist[i].oname)) {
            a->objhideflags |= 1UL << i;
            if (center) {
                obj = &a->model->objlist[i];
                center->x = (obj->tf_bbox.min.x + obj->tf_bbox.max.x) * .5;
                center->y = (obj->tf_bbox.min.y + obj->tf_bbox.max.y) * .5;
                center->z = (obj->tf_bbox.min.z + obj->tf_bbox.max.z) * .5;
            }
            return 1;
        }
    }
    return 0;
}

int Alien_CheckTouchDamage(alien_data *, byte, int, int);

void handle_cow_alien(alien_data *a)
{
    Point3D target;
    int touched;
    if (!(a->flags & 32)) {
        touched = Alien_CheckTouchDamage(a, 2, 1000, 0);
        touched |= Alien_CheckTouchDamage(a, 1, 10, 0);
        if (touched)
            a->flags |= 32;
        if (!(a->status & 2)) {
            target = *a->cow.target;
            if (a->pos.x < target.x) {
                a->pos.x += g_timing.g_frame_dt * 50;
                if (a->pos.x > target.x) a->pos.x = target.x;
            }
            if (a->pos.x > target.x) {
                a->pos.x -= g_timing.g_frame_dt * 50;
                if (a->pos.x < target.x) a->pos.x = target.x;
            }
            if (a->pos.y < target.y) {
                a->pos.y += g_timing.g_frame_dt * 50;
                if (a->pos.y > target.y) a->pos.y = target.y;
            }
            if (a->pos.y > target.y) {
                a->pos.y -= g_timing.g_frame_dt * 50;
                if (a->pos.y < target.y) a->pos.y = target.y;
            }
        }
    }
    if (a->status & 2) {
        a->cow.delay -= g_timing.g_frame_dt;
        a->flags |= 32;
        if (a->cow.delay < 0)
            destroy_alien1(a);
    }
}
