/* Inferred path main/tr_bull.c from the PC function group. */
#include "tr_bull.h"
#include "state.h"
#include "plane.h"
#include "inasm.h"

#include "fields.h"
extern int stereo_eye;
#include "animation.h"
extern Animation *bullet_camera_anim;
bullet_data *current_mortar = NULL;
int bullet_overlay_left[2] = { 140, 70 };
int bullet_overlay_centre[2] = { 140, 70 };
int bullet_overlay_right[2] = { 140, 70 };
int bullet_camera_left[2] = { 72, 10 };
int bullet_camera_centre[2] = { 228, 0 };
int bullet_camera_right[2] = { 384, 10 };
extern void set_eye(int);
extern void sky_draw(int *, int *);
extern void gf_fillrect(int color, int left, int top, int right, int bottom);
extern void draw_anim(int, int, void *);

#include <string.h>
#include <math.h>
#include "3d_snd2.h"
extern badguy enemies[];
#include "tr_sounds.h"

extern int air_strike;

extern int find_named_enemy(char *name);
extern void GenerateBonesAirstrike(void);
extern int partmatch(char *name, char *header, int idindex);
extern int hit_vec_bbox_2(Point3D *p1, Point3D *p2, BoundBox *box, Point3D *inter, Point3D *slide);

#include "drawtri.h"
#include "materials.h"

extern void CalculateObjectTFBBOX(BoundBox *box, Object *obj, float *matrix);
extern void DRAW_CreatePolyList(Object *, int, float *, matdef **, int);
#include "bsp_object.h"

#include "motion.h"
extern float BulletTurn(bullet_data *b, Point3D *target);
extern void tpath_get_point(void *, float, Point3D *);
#include "world.h"

/* Projectile slots and homing delay. */
#define BULLET_SLOTS 3
#define HOMING_START_REMAINING 233

/* Damage targets and trace options. */
#define DAMAGE_PLAYER 1
#define DAMAGE_ACTORS 2
#define DAMAGE_WALLS 4
#define TRACE_NORMALIZE 0x10000

#define damp_position damp_loc.pos

#pragma pack(1)
typedef struct { int length; char path_data[36]; } MortarPathSegment;
typedef struct { int count; MortarPathSegment segment[1]; } MortarPath;
#pragma pack()

extern int FAN_Check(arena_struct *arena, Point3D *pos, Point3D *vel, int checktype);
extern int BSP_RegisterHit(arena_struct *arena, Triangle *tri, int damage, int hitkind, int hittype, Point3D *hitpos, Point3D *pos, Point3D *lastpos);
extern Triangle *intersect_bsp_gettri(void);
extern BspNode *intersect_bsp(Point3D *inp1, Point3D *inp2, BspNode *in_nodelist, Triangle *in_itrilist, Point3D *in_ivertlist, Point3D *outhitpt);
extern void create_ricochet(arena_struct *arena, Point3D *pos, char *name, int count, int kind);
extern void make_explosion(arena_struct *arena, Point3D *pos, float scale);
void damage_area(Point3D *origin,int amount,float radius,int score,alien_data *direct,int flags,int weapon);

extern float DISTANCE(Point3D *, Point3D *), DISTANCESQ(Point3D *, Point3D *);

extern int hit_vec_bbox_ugly(Point3D *p1, Point3D *p2, BoundBox *box);
extern void find_hit(Point3D *p1, Point3D *p2, alien_data *alien, int *aobjindx, int *atriindx);

Point3D mortar_extents = { .5f, .5f, .5f };

extern Triangle *cyl_bsp_coll(Point3D *,Point3D *,Point3D *,Point3D *,int,BspNode *,Triangle *,Point3D *,float,Plane3D **,void (*)(Plane3D *,Triangle *,Point3D *,int));
extern void stats_registeralienkill(alien_data *), destroy_alien1(alien_data *);
extern int rounds_hit;

extern float damp_hurtmeter;
extern void hurt_damp(int,Point3D *), destroy_alien(alien_data *,Point3D *,float);

void reset_bullet_camera(bullet_data *b);
void BulletHitWall(arena_struct *arena, bullet_data *b, int hitmode, int strength, Point3D *hit, Point3D *oldpos);
void bullet_grenade_explode(bullet_data *b,int amount,float radius,alien_data *hit);
int check_part_in_area(BoundBox *box,Point3D *centre,Point3D *origin,int amount,float radius,float *distance);
int BULLET_TraceTarget(Point3D *start,Point3D *direction,float length,Point3D *hit, alien_data **hit_alien,BspNode **hit_node,int flags,int exclude,int include);
void calc_bullet_camera(int index)
{
    bullet_data *b = &bullets[index];
    Point3D up, right;
    float pitch, dx, roll_s, yaw_s, yaw_c, pitch_s, roll_c;
    Point3D forward;
    float dy, pitch_c;
    if (b->type == 4) {
        dx = b->pos.x-b->campos.x;
        dy = b->pos.y-b->campos.y;
        VIEW.vpn_ang = 90.0f - atand2pos(dy, dx);
        pitch = -b->zspeed * 0.5;
        if (pitch > 60.0f) pitch = 60.0f;
        else if (pitch < (float)-60.0) pitch = -60.0f;
    } else {
        pitch = b->vpnz;
        VIEW.vpn_ang = 90.0f - b->vpn;
    }
    sincosd(VIEW.vpn_ang, &yaw_s, &yaw_c);
    sincosd(pitch, &pitch_s, &pitch_c);
    VIEW.vpn.x = -yaw_s * pitch_c;
    VIEW.vpn.z = pitch_s;
    VIEW.vpn.y = -yaw_c * pitch_c;
    VIEW.vpn_final_zang = pitch;
    VIEW.vpn_final_sin_zang = pitch_s;
    VIEW.vpn_final_cos_zang = pitch_c;
    VIEW.vrp = b->campos;
    sincosd(0, &roll_s, &roll_c);
    VIEW.vup.x = yaw_c*roll_s + yaw_s*roll_c*pitch_s;
    VIEW.vup.y = -yaw_s*roll_s + yaw_c*roll_c*pitch_s;
    VIEW.vup.z = roll_c*pitch_c;
    VIEW.width = VIEW.defwidth = b->camwidth;
    if (index == 0) { VIEW.size[0]=140; VIEW.size[1]=70; VIEW.topleft[0]=72; VIEW.topleft[1]=10; VIEW.centre[0]=141; VIEW.centre[1]=44; camera.scale[0]=1; camera.scale[1]=2; }
    else if (index == 1) { VIEW.size[0]=140; VIEW.size[1]=70; VIEW.topleft[0]=228; VIEW.topleft[1]=0; VIEW.centre[0]=297; VIEW.centre[1]=34; camera.scale[0]=1; camera.scale[1]=2; }
    else { VIEW.size[0]=140; VIEW.size[1]=70; VIEW.topleft[0]=384; VIEW.topleft[1]=10; VIEW.centre[0]=453; VIEW.centre[1]=44; camera.scale[0]=1; camera.scale[1]=2; }
    camera.scale[2]=-1;
    right.x=VIEW.vup.y*VIEW.vpn.z-VIEW.vup.z*VIEW.vpn.y;
    right.y=VIEW.vup.z*VIEW.vpn.x-VIEW.vup.x*VIEW.vpn.z;
    right.z=VIEW.vup.x*VIEW.vpn.y-VIEW.vup.y*VIEW.vpn.x;
    forward=VIEW.vpn;
    up.x=forward.y*right.z-forward.z*right.y;
    up.y=forward.z*right.x-forward.x*right.z;
    up.z=forward.x*right.y-forward.y*right.x;
    VIEW.orth_mat[0][0]=camera.scale[0]*right.x;
    VIEW.orth_mat[0][1]=camera.scale[0]*right.y;
    VIEW.orth_mat[0][2]=camera.scale[0]*right.z;
    VIEW.orth_mat[0][3]=-(right.x*VIEW.vrp.x+right.y*VIEW.vrp.y+right.z*VIEW.vrp.z)*camera.scale[0];
    up.x=-up.x; up.y=-up.y; up.z=-up.z;
    VIEW.orth_mat[1][0]=camera.scale[1]*up.x;
    VIEW.orth_mat[1][1]=camera.scale[1]*up.y;
    VIEW.orth_mat[1][2]=camera.scale[1]*up.z;
    VIEW.orth_mat[1][3]=-(up.x*VIEW.vrp.x+up.y*VIEW.vrp.y+up.z*VIEW.vrp.z)*camera.scale[1];
    VIEW.orth_mat[2][0]=camera.scale[2]*forward.x;
    VIEW.orth_mat[2][1]=camera.scale[2]*forward.y;
    VIEW.orth_mat[2][2]=camera.scale[2]*forward.z;
    VIEW.orth_mat[2][3]=-(forward.x*VIEW.vrp.x+forward.y*VIEW.vrp.y+forward.z*VIEW.vrp.z)*camera.scale[2];
}

void draw_bview(int index)
{
    bullet_data *b = &bullets[index];
    if (!b->state || b->timer <= 0) return;
    xform_set_scr(index+2);
    {
        arena_struct *saved = FIELD(damp_arena); FIELD(damp_arena) = 0;
        if (damp_loc.arenashow && !damp_loc.mat_loading) draw_arena(damp_loc.arenashow);
        draw_arena(saved);
        FIELD(damp_arena) = saved;
    }
}
void do_bullet_camera(int index, int *sky, int *sky2, int x1,
                      int y1, int x2, int y2, int cx, int cy, int pass)
{
    Animation *anim;
    int colour;
    if (!bullets[index].state) colour = 0;
    else if (bullets[index].timer <= 0) {
        if (bullets[index].state == 4) colour = 3;
        else if (bullets[index].state == 3) colour = 60;
        else colour = 244;
    } else {
        colour = -1;
        if (!pass) {
            calc_bullet_camera(index);
            if (FIELD(stereo)) {
                if (!stereo_eye) set_eye(-1);
                else set_eye(1);
            }
            if (GAME_STATE.drawscreen) sky_draw(sky, sky2);
            draw_bview(index);
            return;
        }
    }
    if (GAME_STATE.drawscreen && pass == 1 && colour != -1) {
        if (bullets[index].state == 4) {
            anim = bullet_camera_anim;
            draw_anim(cx, cy, (char *)anim + anim->offset[bullets[index].frame / 2]);
            if (!FIELD(stereo) || stereo_eye == 1) {
                colour = FIELD(g_frame_ticks);
                if (colour > 2) colour = 2;
                bullets[index].frame += colour;
                if (bullets[index].frame >= bullet_camera_anim->frames * 2)
                    bullets[index].frame = bullet_camera_anim->frames * 2 - 1;
            }
        } else gf_fillrect(colour, x1, y1, x2, y2);
    }
}

void draw_bullet_views(int pass)
{
    Camera saved;
    memcpy(&saved,&camera,sizeof(camera));
    damp_loc.bullet_view = 1;
    do_bullet_camera(0, bullet_camera_left,bullet_overlay_left,72,10,211,79,141,44,pass);
    do_bullet_camera(1, bullet_camera_centre,bullet_overlay_centre,228,0,367,69,297,34,pass);
    do_bullet_camera(2, bullet_camera_right,bullet_overlay_right,384,10,523,79,453,44,pass);
    damp_loc.bullet_view = 0;
    memcpy(&camera,&saved,sizeof(camera));
}

void create_bullet(void)
{
    int i;
    alien_data *focus;
    /* An airstrike dispatches directly to its animation before any ordinary projectile slot is reserved. */
    bullet_data *b;
    float c, s;
    if (player.bullets_loaded == 5) {
        if (damp_loc.airstrike && !player.air_strike) {
            if (GAME_STATE.level_index>=4) player.air_strike=1;
            --player.nbullets_loaded;
            player.load_time += 1.0;
            --player.bullets[5];
            if (!player.nbullets_loaded) player.load_time = 3.0;
            GenerateBonesAirstrike();
        } else SOUND_SpotEffectOne(traverse_sounds.airstrike_error_sound,1);
        return;
    }
    for (i=0; i<BULLET_SLOTS && bullets[i].state; ++i) { }
    if (i==BULLET_SLOTS) return;
    damp_loc.bullet_hyst=0;
    SOUND_SpotEffectDup(traverse_sounds.sniper_shot_sample);
    b=&bullets[i];
    memset(b,0,sizeof(*b));
    b->state=1; b->enemy=&enemies[1]; b->pos=VIEW.vrp;
    b->vpn=damp_loc.vpn;
    b->arena=damp_loc.arena;
    b->camwidth=2.0;
    b->vpnz=VIEW.vpn_zang+damp_loc.lookud;
    switch (player.bullets_loaded) {
    case 0: b->type=0; b->moveme=BulletMoveNormal; b->timer=75; b->speed=1100.0; break;
    case 1: b->timer=240; b->type=1; b->moveme=BulletMoveHome; b->speed=400.0;
            --player.bullets[1]; b->enemy=&enemies[find_named_enemy("SW_HOME")]; break;
    case 2: b->type=2; b->moveme=BulletMoveNormal; b->timer=75; b->speed=1100.0;
            --player.bullets[2]; b->enemy=&enemies[find_named_enemy("SW_SGREN")]; break;
    case 3: b->timer=240; b->type=3; b->moveme=BulletMoveHome; b->speed=400.0;
            --player.bullets[3]; b->enemy=&enemies[find_named_enemy("SW_HGREN")]; break;
    case 4: b->timer=450; b->type=4; b->moveme=BulletMoveGrenade;
            --player.bullets[4]; sincosd(b->vpnz,&s,&c);
            b->speed=c*150.0f; b->zspeed=s*(float)-150.0;
            b->enemy=&enemies[find_named_enemy("SW_LGREN")]; break;
    }
    player.load_time += 1.0; --player.nbullets_loaded;
    if (!player.nbullets_loaded) player.load_time=3.0;
    if (damp_loc.enemylock) {
        focus = damp_loc.lockalien;
        b->lockalien = focus;
        if (player.bullets_loaded==1 || player.bullets_loaded==3) {
            badguy *model=b->lockalien->model;
            Point3D ray,hit;
            float dist,nearest;
            int j;
            b->lockpart=0;
            for (j=0; j<model->numobjs; ++j) {
                if (strstr(model->objlist[j].oname,"HEAD")) { b->lockpart=&model->objlist[j]; b->lockindex=j; break; }
                if (damp_loc.lockalien->flags & 0x2000) {
                    if (!partmatch(model->objlist[j].oname,(char *)damp_loc.lockalien->context,damp_loc.lockalien->idindex)) continue;
                    ray.x=b->pos.x-VIEW.norm_mat[2][0]*10000.0;
                    ray.y=b->pos.y-VIEW.norm_mat[2][1]*10000.0;
                    ray.z=b->pos.z-VIEW.norm_mat[2][2]*10000.0;
                    if (hit_vec_bbox_2(&b->pos,&ray,&model->objlist[j].tf_bbox,&hit,0)) {
                        dist=(float)sqrt(hit.x*hit.x+hit.y*hit.y+hit.z*hit.z);
                        /* The original ranks candidates by distance from the world origin. */
                        if (!b->lockpart || dist<nearest) { nearest=dist; b->lockpart=&model->objlist[j]; b->lockindex=j; }
                    }
                }
            }
        }
    } else {
        b->lockalien=0;
        b->lockpart=0;
    }
    ++damp_loc.stats.num_sg_shots;
}

int partmatch(char *name, char *header, int idindex)
{
    char c, *c1, *c2;
    c=name[idindex];
    if (c < '0' || c > '9') return 0;
    c1=name;
    c2=header;
    while ((c = *c2++) != 0) {
        if (c != *c1++) return 0;
    }
    return 1;
}

void setup_bullet_draw(bullet_data *b)
{
    int i;
    badguy *enemy=b->enemy;
    Point3D corner;
    Point3D2D projected;
    b->bbox.min.x=b->bbox.min.y=b->bbox.min.z=1.0e29f;
    b->bbox.max.x=b->bbox.max.y=b->bbox.max.z=-1.0e29f;
    for (i=0;i<enemy->numobjs;i++)
        CalculateObjectTFBBOX(&b->bbox,&enemy->objlist[i],b->rmat);
    if (b->type)
        make_xform_deg_xyzs(0,90.0f,b->vpn+180.0f,0.5f,b->pos.x,b->pos.y,b->pos.z,b->rmat);
    else
        make_xform_deg_xyzs(b->tilt,0,b->vpn+180.0f,1.0f,b->pos.x,b->pos.y,b->pos.z,b->rmat);
    matmult(VIEW.orth_mat[0],b->rmat,b->tform);
    b->minsx=b->minsy=999999; b->maxsx=b->maxsy=-999999;
    for (i=0;i<8;i++) {
        if (i&1) corner.x=b->bbox.max.x; else corner.x=b->bbox.min.x;
        if (i&2) corner.y=b->bbox.max.y; else corner.y=b->bbox.min.y;
        if (i&4) corner.z=b->bbox.max.z; else corner.z=b->bbox.min.z;
        project_point(VIEW.orth_mat[0],&corner,&projected);
        if (!i) b->maxz=b->minz=projected.z;
        else if (projected.z<b->minz) b->minz=projected.z;
        else if (projected.z>b->maxz) b->maxz=projected.z;
        if (projected.z>0.05) {
            if (projected.sx<b->minsx) b->minsx=(int)projected.sx;
            if (projected.sx>b->maxsx) b->maxsx=(int)projected.sx;
            if (projected.sy<b->minsy) b->minsy=(int)projected.sy;
            if (projected.sy>b->maxsy) b->maxsy=(int)projected.sy;
        }
    }
}

void draw_bullet(BspObject *object)
{
    bullet_data *b=&bullets[object->owner.id];
    float *transform=b->tform;
    badguy *enemy=b->enemy;
    matdef **saved;
    if (b->minsx>=600 || b->minsy>=360 || b->maxsx<0 || b->maxsy<0) return;
    if (!GAME_STATE.interobject_polysort) {
        saved=materials.matdefindx;
        materials.matdefindx=enemy->matlkup;
        DRAW_objects(enemy->objlist,enemy->numobjs,transform,0);
        materials.matdefindx=saved;
    } else DRAW_CreatePolyList(enemy->objlist,enemy->numobjs,transform,enemy->matlkup,0);
}

void reset_bullet_camera(bullet_data *b)
{
    float sv,cv,cz,sz;
    sincosd(b->vpn,&sv,&cv);
    sincosd(b->vpnz,&sz,&cz);
    b->campos.x=b->pos.x-b->camdist*cv*cz;
    b->campos.y=b->pos.y-b->camdist*sv*cz;
    b->campos.z=b->pos.z+b->camdist*sz;
}
void tmove_bullet(bullet_data *b)
{
    Point3D oldpos, velocity;
    arena_struct *wall_arena, *arena;
    Triangle *triangle;
    int tri, hitpart;
    float s;
    alien_data *hit_alien=0;
    Plane3D *plane;
    BspNode *node;
    int i, hittri;
    float reflect_xy, side, reflect_z, normal_speed, c;
    Point3D hit;
    int part;
    alien_data *a;
    if (b->state>1 && b->view_ticks>0) {
        if (b->timer>0) {
            b->timer-=g_timing.ticks;
            if (b->type!=4 && b->type!=2 && b->type!=3) {
                b->camdist-=g_timing.g_frame_dt*5.0f;
                reset_bullet_camera(b);
            }
        }
        b->view_ticks-=g_timing.ticks;
        if (b->view_ticks<=0) b->state=0;
        return;
    }
    oldpos=b->pos;
    b->moveme(b);
    if (!(b->bflags&1)) {
        Point3D *pos;

        for (i=0,pos=&b->pos;i<2;i++) {
            if (!i) a=damp_loc.arena->alive_alien;
            else {
                if (!damp_loc.arenashowon || !damp_loc.arenashow || damp_loc.mat_loading) continue;
                a=damp_loc.arenashow->alive_alien;
            }
            for (;a;a=a->next) {
                if (!a->alive || !a->hitpts || (a->flags&0x10) || (a->flags&0x20)) continue;
                if (hit_vec_bbox_ugly(&oldpos,pos,&a->bbox)) {
                    find_hit(&oldpos,pos,a,&part,&tri);
                    if (part>=0) { hit_alien=a; hitpart=part; hittri=tri; }
                }
            }
        }
        if (b->type==4) {
            arena=damp_loc.arena;
            triangle=cyl_bsp_coll(&oldpos,pos,&mortar_extents,&hit,0,arena->nodes,arena->tris,arena->verts,0,&plane,0);
            if (!triangle) {
                arena=damp_loc.arenashow;
                if (arena && !damp_loc.mat_loading)
                    triangle=cyl_bsp_coll(&oldpos,pos,&mortar_extents,&hit,0,arena->nodes,arena->tris,arena->verts,0,&plane,0);
            }
            if (triangle) {
                current_mortar=b;
                reflect_xy=1.75f; reflect_z=1.75f;
                if (BSP_RegisterHit(arena,triangle,0,1,b->type,&hit,&b->pos,&oldpos)&2) {
                    reflect_xy=1.05f; reflect_z=1.25f;
                }
                sincosd(b->vpn,&s,&c);
                velocity.x=b->speed*c; velocity.y=b->speed*s; velocity.z=b->zspeed;
                inasm_MAT_dot((Point3D *)plane, &velocity, &normal_speed);
                velocity.x-=reflect_xy*normal_speed*plane->A;
                velocity.y-=reflect_xy*normal_speed*plane->B;
                velocity.z-=reflect_z*normal_speed*plane->C;
                b->pos=hit; b->zspeed=velocity.z;
                if (b->zspeed>0 && b->zspeed<4) b->zspeed=0;
                b->speed=(float)sqrt(velocity.x*velocity.x+velocity.y*velocity.y);
                if (b->speed>0.0) b->vpn=atand2pos(velocity.y,velocity.x);
                if (b->timer>15 && b->speed<0.5 && b->zspeed<1.0) b->timer=15;
            }
        } else {
            arena=damp_loc.arena;
            wall_arena=arena;
            node=intersect_bsp(&oldpos,pos,arena->nodes,arena->tris,arena->verts,&hit);
            if (!node) {
                arena=damp_loc.arenashow;
                wall_arena=arena;
                if (arena && !damp_loc.mat_loading)
                    node=intersect_bsp(&oldpos,pos,arena->nodes,arena->tris,arena->verts,&hit);
            }
            if (node) {
                inasm_MAT_planedist(&oldpos, &node->pln, &side);
                if (side<=0) side=-1.0; else side=1.0;
                hit.x+=side*node->pln.A; hit.y+=side*node->pln.B; hit.z+=side*node->pln.C;
                if (b->type==2 || b->type==3) {
                    BulletHitWall(wall_arena,b,1,0,&hit,&oldpos);
                    b->pos=hit; bullet_grenade_explode(b,150,25.0f,0); return;
                }
                b->state=4; b->timer=0; b->view_ticks=30; b->frame=0;
                BulletHitWall(wall_arena,b,1,8,&hit,&oldpos);
                return;
            }
        }
    }
    b->timer-=g_timing.ticks;
    if (b->type==4 && b->timer<=0) { bullet_grenade_explode(b,150,50.0f,hit_alien); return; }
    if (b->pos.z < b->arena->bounds[0].z || b->timer<=0) {
        b->state=4; b->timer=0; b->view_ticks=30; b->frame=0;
    }
    if (hit_alien) {
        if (b->type==2 || b->type==3 || b->type==4) {
            if (b->type==4) bullet_grenade_explode(b,150,50.0f,hit_alien);
            else bullet_grenade_explode(b,150,25.0f,hit_alien);
            if (hit_alien->hitPart<=0) {
                hit_alien->hitPart=hitpart+1;
                hit_alien->lost_part=hitpart+1;
                hit_alien->hitType=b->type;
            }
            hit_alien->contact=b->pos;
            hit_alien->hitCount=hittri;
            hit_alien->hitAngle=b->vpn;
            hit_alien->hitPitch=b->vpnz;
            ++damp_loc.stats.num_sg_hits;
            return;
        }
        hit_alien->hitPart=-2;
        hit_alien->hitType=b->type;
        hit_alien->contact=b->pos;
        hit_alien->lost_part=hitpart+1;
        hit_alien->hitCount=hittri;
        hit_alien->hitAngle=b->vpn;
        hit_alien->hitPitch=b->vpnz;
        if (hit_alien->hitpts<INDESTRUCTIBLE_HP) hit_alien->hitpts-=8;
        ++damp_loc.stats.num_sg_hits;
        if (hit_alien->hitpts<=0) {
            stats_registeralienkill(hit_alien);
            destroy_alien1(hit_alien);
            b->state=2; b->timer=30; b->view_ticks=b->timer+15; b->frame=0; b->camdist=15;
            reset_bullet_camera(b);
        } else {
            create_ricochet(hit_alien->arena,&hit_alien->contact,hit_alien->hitsound,3,hit_alien->hitFlags);
            b->state=3; b->timer=30; b->view_ticks=b->timer+15; b->frame=0; b->camdist=15;
            reset_bullet_camera(b);
            hit_alien->hitPart=hitpart+1;
        }
    } else if (b->type!=4) b->tilt+=g_timing.g_frame_dt*720.0f;
}

void BulletHitWall(arena_struct *arena, bullet_data *b, int hitmode, int strength,
                   Point3D *hit, Point3D *oldpos)
{
    Triangle *triangle=intersect_bsp_gettri();
    if (BSP_RegisterHit(arena,triangle,strength,hitmode,b->type,hit,&b->pos,oldpos)&1)
        create_ricochet(arena,hit,0,1,2);
    else create_ricochet(arena,hit,0,3,1);
}

void BulletMoveNormal(bullet_data *b)
{
    float sv,cv,cz,sz;
    sincosd(b->vpn,&sv,&cv); sincosd(b->vpnz,&sz,&cz);
    b->pos.x += b->speed*g_timing.g_frame_dt*cv*cz;
    b->pos.y += b->speed*g_timing.g_frame_dt*sv*cz;
    b->pos.z -= b->speed*g_timing.g_frame_dt*sz;
    b->camdist += g_timing.g_frame_dt*10.0f;
    if (b->camdist>10.0f) b->camdist=10.0f;
    b->camwidth -= g_timing.g_frame_dt*0.5;
    if (b->camwidth<1.0f) b->camwidth=1.0f;
    b->campos.x=b->pos.x-b->camdist*cv*cz;
    b->campos.y=b->pos.y-b->camdist*sv*cz;
    b->campos.z=b->pos.z+b->camdist*sz;
}

void BulletMoveHome(bullet_data *b)
{
    if (b->lockalien && b->timer<=HOMING_START_REMAINING) {
        alien_data *a=b->lockalien;
        if (!a->alive) {
            b->lockalien=0;
            BulletMoveNormal(b);
            return;
        }
        else {
            BoundBox *box;
            Point3D target;
            float desired;
            /* The signed part mask can reach bit 31. Preserve the PC mask expression. */
            if (b->lockpart && !(HIDE_FLAGS(a)&(1<<b->lockindex))) box=&b->lockpart->tf_bbox;
            else { b->lockpart=0; box=&b->lockalien->bbox; }
            target.x=(box->min.x+box->max.x)*0.5;
            target.y=(box->min.y+box->max.y)*0.5;
            target.z=(box->min.z+box->max.z)*0.5;
            desired=BulletTurn(b,&target)>35.0f ? 100 : 250;
            if (b->speed>desired) { b->speed-=g_timing.g_frame_dt*500.0f; if (b->speed<desired) b->speed=desired; }
            else if (b->speed<desired) { b->speed+=g_timing.g_frame_dt*200.0f; if (b->speed>desired) b->speed=desired; }
        }
    }
    BulletMoveNormal(b);
}
/* Turns the bullet towards target. Returns the remaining angle error. */
float BulletTurn(bullet_data *b, Point3D *target)
{
    float dx, dy, dz, turn, delta, error;

    dx = target->x - b->pos.x;
    dy = target->y - b->pos.y;
    dz = target->z - b->pos.z;

    if (!dx && !dy) error = b->vpn;
    else error = atand2pos(dy, dx);
    delta = error - b->vpn;
    if (delta > 180.0f)
        delta -= (int)((delta + 180.0f) * (1.0f / 360.0f)) * 360.0;
    else if (delta < (float)-180.0)
        delta += (int)((180.0f - delta) * (1.0f / 360.0f)) * 360.0;

    turn = 540.0f;
    turn *= g_timing.g_frame_dt;
    {
        float yaw_error = (float)fabs(delta);
        error = yaw_error;
    }
    if (delta > 0.0f) {
        if (b->angvel[0] < 0.0) b->angvel[0] = 0;
        b->angvel[0] += turn;
        if (b->angvel[0] > 270) b->angvel[0] = 270;
    } else if (delta < 0.0f) {
        if (b->angvel[0] > 0.0) b->angvel[0] = 0;
        b->angvel[0] -= turn;
        if (b->angvel[0] < -270) b->angvel[0] = -270;
    } else b->angvel[0] = 0.0;

    turn = b->angvel[0] * g_timing.g_frame_dt;
    if (delta > 0) {
        if (turn > delta) turn = delta;
    } else if (delta < 0 && turn < delta) turn = delta;
    b->vpn += turn;
    if (b->vpn >= 360.0f) b->vpn -= 360.0f;
    if (b->vpn < 0) b->vpn += 360.0f;

    {
        double distance = sqrt(dx*dx + dy*dy);
        dx = (float)distance;
    }
    {
        float pitch = atand2pos(dz, dx);
        delta = 360.0f - pitch - b->vpnz;
    }
    if (delta > 180.0f)
        delta -= (int)((delta + 180.0f) * (1.0f / 360.0f)) * 360.0;
    else if (delta < (float)-180.0)
        delta = delta + (int)((180.0f - delta) * (1.0f / 360.0f)) * 360.0;
    error += (float)fabs(delta);

    {
        float dt = g_timing.g_frame_dt;
        turn = dt * 120.0f;
        if (delta > 0.0f) {
            if (turn > delta) turn = delta;
            b->vpnz += turn;
        } else if (delta < 0.0f) {
            if (turn > -delta) turn = -delta;
            b->vpnz -= turn;
        }
    }
    return error;
}

void BulletMoveGrenadePath(bullet_data *b)
{
    MortarPath *path=b->mortar_path;
    float dx,dist,dy,last;
    int end=path->segment[path->count-1].length-1;
    b->speed+=g_timing.dt_ticks;
    last=(float)end;
    if (b->speed >= last) {
        b->timer=0; b->speed=last;
    } else b->timer=99;
    tpath_get_point(path,b->speed,&b->pos);
    dx=b->pos.x-damp_position.x; dy=b->pos.y-damp_position.y;
    dist=(float)sqrt(dx*dx+dy*dy); if (!dist) dist=1;
    b->campos.x=b->pos.x-b->camdist*dx*(1.0f/dist);
    b->campos.y=b->pos.y-b->camdist*dy*(1.0f/dist);
    b->campos.z=b->pos.z+b->camdist*0.25;
}

void mortar_path(unsigned char *path)
{
    bullet_data *b=current_mortar;
    if (b && b->type==4 && !(b->bflags&1)) {
        b->moveme=BulletMoveGrenadePath; b->speed=0;
        b->mortar_path=path; b->bflags|=1;
    }
}

void BulletMoveGrenade(bullet_data *b)
{
    float s,ratio,dx,dist,dy,zoffset;
    Point3D vel;
    ratio=b->speed+(float)fabs(b->zspeed);
    if (ratio==0.0) ratio=1;
    else ratio=b->speed/ratio;
    b->speed-=ratio*60.0f*g_timing.g_frame_dt;
    if (b->speed<0) b->speed=0;
    if (b->zspeed>0.0) {
        b->zspeed-=(1.0-ratio)*60.0*g_timing.g_frame_dt;
        if (b->zspeed<0) b->zspeed=0;
    }
    b->zspeed-=g_timing.g_frame_dt*32.0;
    /* The original reduces horizontal speed only when the current arena's fan test succeeds. */
    if (b->zspeed< -220.0) b->zspeed=-220.0f;
    vel.x=vel.y=0; vel.z=b->zspeed;
    if (FAN_Check(damp_loc.arena,&b->pos,&vel,4)) {
        b->speed*=0.25; b->zspeed=vel.z;
    } else if (damp_loc.arenashow && !damp_loc.mat_loading && FAN_Check(damp_loc.arenashow,&b->pos,&vel,4)) {
        b->zspeed=vel.z;
    }
    sincosd(b->vpn,&s,&ratio);
    b->pos.x+=b->speed*g_timing.g_frame_dt*ratio;
    b->pos.y+=b->speed*g_timing.g_frame_dt*s;
    b->pos.z+=b->zspeed*g_timing.g_frame_dt;
    b->camdist+=g_timing.g_frame_dt*10.0f; if (b->camdist>10) b->camdist=10;
    b->camwidth-=g_timing.g_frame_dt*0.5; if (b->camwidth<1) b->camwidth=1;
    dx=b->pos.x-damp_loc.pos.x; dy=b->pos.y-damp_loc.pos.y;
    dist=(float)sqrt(dx*dx+dy*dy); if (!dist) dist=1;
    if (b->zspeed<0) zoffset=b->zspeed*0.005f; else zoffset=0;
    b->campos.x=b->pos.x-b->camdist*dx*(1.0f/dist);
    b->campos.y=b->pos.y-b->camdist*dy*(1.0f/dist);
    b->campos.z=b->pos.z-b->camdist*zoffset;
}

void bullet_grenade_explode(bullet_data *b,int amount,float radius,alien_data *hit)
{
    damage_area(&b->pos,amount,radius,1,hit,DAMAGE_ACTORS | DAMAGE_WALLS,-7);
    damage_area(&b->pos,(int)(amount*0.5),radius,1,hit,DAMAGE_PLAYER,-7);
    make_explosion(b->arena,&b->pos,2.0f);
    b->state=5; b->timer=30; b->frame=0; b->view_ticks=b->timer;
}

int check_part_in_area(BoundBox *box,Point3D *centre,Point3D *origin,int amount,float radius,float *distance)
{
    float diameter=DISTANCE(&box->min,&box->max);
    Point3D hit;
    arena_struct *arena;
    centre->x=(box->min.x+box->max.x)*0.5;
    centre->y=(box->min.y+box->max.y)*0.5;
    centre->z=(box->min.z+box->max.z)*0.5;
    *distance=DISTANCESQ(origin,centre);
    *distance-=diameter*diameter*0.25;
    if (*distance>radius*radius) return 0;
    if (*distance<0) *distance=0;
    arena=damp_loc.arena;
    if (intersect_bsp(origin,centre,arena->nodes,arena->tris,arena->verts,&hit)) return 0;
    arena=damp_loc.arenashow;
    if (arena && !damp_loc.mat_loading &&
        intersect_bsp(origin,centre,arena->nodes,arena->tris,arena->verts,&hit)) return 0;
    if (*distance!=0) *distance=(float)sqrt(*distance);
    return (int)(amount*((radius-*distance)/radius));
}
void damage_area(Point3D *origin,int amount,float radius,int score,alien_data *direct,int flags,int weapon)
{
    Point3D dloc, alpos, hitpos;
    int pass, t, hitpower, i, wasshot, doflags;
    float mindist, dist, hitdistsq, avpn;
    alien_data *alien, *nalien;
    arena_struct *arena, *arena2;

    hitdistsq=radius*radius;

    if (flags&2) {
        for (pass=0; pass<2; pass++) {
            if (!pass) alien=damp_loc.arena->alive_alien;
            else if (damp_loc.arenashowon && damp_loc.arenashow) alien=damp_loc.arenashow->alive_alien;
            else continue;
            for (; alien; alien=nalien) {
                int maxhitpow;

                nalien=alien->next;
                if (!alien->alive || !alien->hitpts || (alien->flags&0x10) ||
                    (alien->flags&0x20) || alien==damp_loc.controlalien) continue;
                maxhitpow=0;
                wasshot=-2;
                if (alien->flags&0x2000) {
                    for (i=0; i<alien->model->numobjs; i++) {
                        if (alien->objhideflags&(1UL<<i)) continue;
                        if (!partmatch(alien->model->objlist[i].oname,
                                       alien->context,alien->idindex)) continue;
                        hitpower=check_part_in_area(&alien->model->objlist[i].tf_bbox,
                                                    &alpos,origin,amount,radius,&dist);
                        if (hitpower<=0) continue;
                        if (hitpower>maxhitpow) {
                            maxhitpow=hitpower;
                            mindist=dist;
                            hitpos=alpos;
                        }
                        alien->part_hp[i]-=hitpower;
                        if (alien->part_hp[i]<=0) {
                            alien->part_hp[i]=0;
                            wasshot=i+1;
                            alien->lost_part=i+1;
                            alien->hitCount=0;
                        }
                    }
                }

                if (alien!=direct) {
                    hitpower=check_part_in_area(&alien->bbox,&alpos,origin,amount,radius,&dist);
                    if (hitpower>0 && hitpower>maxhitpow) {
                        maxhitpow=hitpower;
                        mindist=dist;
                        hitpos=alpos;
                    }
                } else {
                    hitpos.x=(alien->bbox.min.x+alien->bbox.max.x)*0.5;
                    hitpos.y=(alien->bbox.min.y+alien->bbox.max.y)*0.5;
                    hitpos.z=(alien->bbox.min.z+alien->bbox.max.z)*0.5;
                    mindist=0;
                    maxhitpow=amount;
                }
                if (!maxhitpow || mindist>alien->hitrange) continue;

                avpn=atand2pos(hitpos.y-origin->y,hitpos.x-origin->x);
                if (alien->hitpts<INDESTRUCTIBLE_HP) alien->hitpts-=maxhitpow;
                alien->hitPart=wasshot;
                alien->hitType=weapon;
                alien->contact=hitpos;
                alien->hitPitch=0;
                alien->hitAngle=avpn;
                if (alien->hitpts<=0) {
                    if (score) stats_registeralienkill(alien);
                    destroy_alien(alien,&hitpos,avpn+180.0f);
                }
            }
        }
    }

    if (flags&1) {
        dloc=damp_loc.pos;
        dloc.z+=1;
        dist=DISTANCESQ(origin,&dloc);
        if (dist<0) dist=0;
        arena=damp_loc.arena;
        if (intersect_bsp(origin,&dloc,arena->nodes,arena->tris,arena->verts,&hitpos))
            dist=hitdistsq+1;
        else {
            arena=damp_loc.arenashow;
            if (arena && !damp_loc.mat_loading &&
                intersect_bsp(origin,&dloc,arena->nodes,arena->tris,arena->verts,&hitpos))
                dist=hitdistsq+1;
        }
        dist=sqrt(dist)*2.0;
        if (dist<radius) {
            hitpower=(int)(amount*((radius-dist)/radius));
            if (hitpower>15) hitpower=15;
            hurt_damp(hitpower,origin);
            damp_loc.hurtmeter*=2.0f;
        }
    }

    if (flags&4) {
        Triangle *tri, *tr;
        Point3D pnt;
        int no;

        for (pass=0; pass<2; pass++) {
            if (!pass) arena=damp_loc.arena;
            else if (damp_loc.arenashowon && damp_loc.arenashow) arena=damp_loc.arenashow;
            else continue;

            doflags=0;
            for (t=0; t<16; t++)
                if (arena->bspcolflg[t] || arena->bspviscmd[t]) doflags|=1<<t;
            if (!doflags) continue;

            tri=arena->tris;
            t=0;
            if (t>=arena->ntris) continue;
            do {
                Point3D *p1, *p2, *p3;

                if (tri->extra.flags&0x20) continue;
                no=(tri->extra.flags>>24)-1;
                /* A zero face group can produce a negative shift, and a high group can exceed the PC
                 * mask width. */
                if (!(doflags&(1u<<no))) continue;

                p1=&arena->verts[tri->t1];
                p2=&arena->verts[tri->t2];
                p3=&arena->verts[tri->t3];
                pnt.x=(p1->x+p2->x+p3->x)*0.3333333;
                pnt.y=(p1->y+p2->y+p3->y)*0.3333333;
                pnt.z=(p1->z+p2->z+p3->z)*0.3333333;
                dist=DISTANCESQ(origin,&pnt);
                if (dist>hitdistsq) continue;
                if (dist<0) dist=0;

                arena2=damp_loc.arena;
                if (intersect_bsp(origin,&pnt,arena2->nodes,arena2->tris,arena2->verts,&hitpos) &&
                    (tr=intersect_bsp_gettri()) && tr!=tri) {
                    if ((tr->extra.flags>>24)-1!=no) continue;
                    pnt=hitpos;
                    dist=DISTANCESQ(origin,&hitpos);
                } else {
                    arena2=damp_loc.arenashow;
                    if (arena2 && !damp_loc.mat_loading) {
                        if (intersect_bsp(origin,&pnt,arena2->nodes,arena2->tris,arena2->verts,&hitpos) &&
                            (tr=intersect_bsp_gettri()) && tr!=tri) {
                            if ((tr->extra.flags>>24)-1!=no) continue;
                            pnt=hitpos;
                            dist=DISTANCESQ(origin,&hitpos);
                        }
                    }
                }

                dist=sqrt(dist);
                hitpower=(int)(amount*((radius-dist)/radius));
                if (score) BSP_RegisterHit(arena,tri,hitpower,3,weapon,&pnt,&pnt,origin);
                else BSP_RegisterHit(arena,tri,hitpower,4,weapon,&pnt,&pnt,origin);
                doflags&=~(1u<<no);
            } while (t++, tri++, t<arena->ntris);
        }
    }
}

int bullet_trace_airstrike_target(Point3D *target)
{
    Point3D above;
    arena_struct *arena;
    BspNode *node = NULL;
    if (damp_loc.activepowerup) return 0;
    if (!BULLET_TraceTarget(&VIEW.vrp,(Point3D *)VIEW.norm_mat[2],-5000.0f,target,0,0,3,0x30,0)) return 0;
    target->x+=(double)VIEW.norm_mat[2][0]; target->y+=(double)VIEW.norm_mat[2][1]; target->z+=(double)VIEW.norm_mat[2][2];
    above.x=target->x; above.y=target->y; above.z=target->z+1000.0;
    arena=FIELD(damp_arena);
    node=intersect_bsp(&above,target,arena->nodes,arena->tris,arena->verts,target);
    if (!node && (arena = FIELD(damp_arenashow)) && !FIELD(damp_mat_loading)) {
        node=intersect_bsp(&above,target,arena->nodes,arena->tris,arena->verts,target);
    }
    if (node) return 0;
    return 1;
}

int BULLET_TraceTarget(Point3D *start,Point3D *direction,float length,Point3D *hit,
                       alien_data **hit_alien,BspNode **hit_node,int flags,int exclude,int include)
{
    Point3D end;
    float scale;
    BspNode *node=0;
    alien_data *a,*found=0;
    int i,part,tri;
    if (flags&TRACE_NORMALIZE) {
        double norm=direction->x*direction->x+direction->y*direction->y+direction->z*direction->z;
        if (norm!=1.0) scale=length/(float)sqrt(norm);
        else scale=length;
    } else scale=length;
    end.x=start->x+direction->x*scale;
    end.y=start->y+direction->y*scale;
    end.z=start->z+direction->z*scale;
    if (flags&1) {
        for (i=0;i<2;i++) {
            if (!i) a=damp_loc.arena->alive_alien;
            else if (damp_loc.arenashowon && damp_loc.arenashow) a=damp_loc.arenashow->alive_alien;
            else a=0;
            for (;a;a=a->next) {
                if (!a->alive || !a->hitpts || (a->flags&exclude) ||
                    /* Each actor hit shortens end in place. Later candidates are tested only along the
                     * remaining segment. */
                    (include && !(a->flags&include))) continue;
                if (hit_vec_bbox_ugly(start,&end,&a->bbox)) {
                    find_hit(start,&end,a,&part,&tri);
                    if (part>=0) found=a;
                }
            }
        }
    }
    if (flags&2) {
        node=intersect_bsp(start,&end,damp_loc.arena->nodes,damp_loc.arena->tris,damp_loc.arena->verts,hit);
        if (!node && damp_loc.arenashow && !damp_loc.mat_loading)
            node=intersect_bsp(start,&end,damp_loc.arenashow->nodes,damp_loc.arenashow->tris,damp_loc.arenashow->verts,hit);
    }
    if (node) found=0;
    else if (found) *hit=end;
    else { *hit=end; return 0; }
    if (hit_node) *hit_node=node;
    if (hit_alien) *hit_alien=found;
    return 1;
}

int bulletIndex(bullet_move_fn fn)
{ /* These are saved movement callback IDs. They are separate from inventory ammunition types. */
    if (fn == BulletMoveHome) return 1;
    if (fn == BulletMoveGrenade) return 2;
    if (fn == BulletMoveGrenadePath) return 3;
    return 0;
}

bullet_move_fn bullet_index_to_fn(int index)
{
    if (index == 1) return BulletMoveHome;
    if (index == 2) return BulletMoveGrenade;
    if (index == 3) return BulletMoveGrenadePath;
    return BulletMoveNormal;
}

void bullet_fix_enemy(bullet_data *b)
{
    if (b && b->state) {
        b->enemy=&enemies[1];
        if (b->type==1) b->enemy=&enemies[find_named_enemy("SW_HOME")];
        else if (b->type==2) b->enemy=&enemies[find_named_enemy("SW_SGREN")];
        else if (b->type==3) b->enemy=&enemies[find_named_enemy("SW_HGREN")];
        else if (b->type==4) b->enemy=&enemies[find_named_enemy("SW_LGREN")];
    }
}
