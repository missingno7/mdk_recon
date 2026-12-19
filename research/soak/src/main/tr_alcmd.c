/* Inferred path main/tr_alcmd.c from PC diagnostics and the command function group.
 * The script decoding and state macros are reconstructed from repeated PC code. */
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "alien_views.h"
#include "overlay.h"
#include "namedfile.h"
#include "materials.h"
#include "blit.h"
#include "chunks.h"
#include "stats.h"

#include "level.h"
#include "tr_alcmd.h"

void move_home_fix(alien_data *a);
void give_order2(alien_data *a, int cmd, CmdParms *p, int *count, alien_data *sub);

/* The interpreter advances by bytes. Operands can start at any address. */
#ifdef MDK_NATIVE
#include "disk.h"
#define CMD_INT(p) disk_int(p)
#define CMD_FLOAT(p) disk_float(p)
#define CMD_USHORT(p) mdk_u16le(p)
#define CMD_SHORT(p) ((int16_t)mdk_u16le(p))
#else
#define CMD_INT(p) (*(int *)(p))
#define CMD_FLOAT(p) (*(float *)(p))
#define CMD_USHORT(p) (*(unsigned short *)(p))
#define CMD_SHORT(p) (*(short *)(p))
#endif

static float missing_var = 0;
static int missing_flags = 0;
/* Initial transform for CHUNK_CreateSlime. The command supplies translation. */
static float script_identity[3][4] = {
    { 1, 0, 0, 0 },
    { 0, 1, 0, 0 },
    { 0, 0, 1, 0 }
};


static void gosub_error(alien_data *a)
{
    char message[60];
    if (!SCRIPT(a).depth) {
        sprintf(message, "Gosub underflow on %s ID %d", (char *)a->model, ID(a));
        debug_error(message);
    } else {
        sprintf(message, "Gosub overflow on %s ID %d", (char *)a->model, ID(a));
        debug_error(message);
    }
}


void give_order(alien_data *a, int cmd, CmdParms *p, int who, char *name, int num)
{
    alien_data *sub, *next;
    int count = 0;
    if (who == 9) {
        if (!a->buddy) return;
        give_order2(a, cmd, p, &count, a->buddy);
        return;
    }
    for (sub = a->arena->alive_alien; sub; sub = next) {
        next = sub->next;
        if (!sub->alive) continue;
        if (sub == a) continue;
        if (sub->arena != a->arena) continue;
        if (who != 3 && !strmatch(name, sub->model->ename)) continue; /* Selector 8 leaves the name unset. */
        if (sub->commander && sub->commander != a) {
            if (sub->commander->rank >= a->rank) continue;
        }
        if (sub->report_rank < a->rank) continue;
        if ((who == 8 || who == 7) && sub->commander != a) continue;
        if (who == 5 && ID(sub) != num) continue;
        if (who == 6) {
            Point3D from, to, hit;
            if (DISTANCE(&a->pos, &sub->pos) > *(float *)&num) continue;
            from = a->pos;
            to = sub->pos;
            from.z += 8;
            to.z += 8;
            if (intersect_bsp(&from, &to, a->arena->nodes, a->arena->tris,
                              a->arena->verts, &hit)) continue;
        } else if (who == 10) {
            if (sub->pos.y < *(float *)&num) continue;
        }
        if (cmd == 7 && sub->ordercmdptr == p->dptr) continue;
        if (!sub->hitpts) continue;
        give_order2(a, cmd, p, &count, sub);
        if (who == 4) break;
    }
}


void give_order2(alien_data *a, int cmd, CmdParms *p, int *count, alien_data *sub)
{
    float c, s;
    switch (cmd) {
    case 7:
        sub->pausetime = 0;
        sub->cmdptr = p->dptr;
        sub->pauseloc = sub->cmdptr;
        sub->commander = a;
        SCRIPT(sub).depth = 0;
        TIMERS(sub)[SCRIPT(sub).depth] = 0;
        sub->ordercmdptr = p->dptr;
        break;
    case 252:
        if (SCRIPT(sub).depth >= GOSUB_LIMIT) gosub_error(sub);
        else {
            sub->gosubsr[SCRIPT(sub).depth] = sub->cmdptr;
            sub->gosubsl[SCRIPT(sub).depth] = sub->cmdptr;
            SCRIPT(sub).depth++;
            sub->pausetime = 0;
            sub->cmdptr = p->dptr;
            sub->pauseloc = sub->cmdptr;
            sub->commander = a;
            TIMERS(sub)[SCRIPT(sub).depth] = 0;
        }
        break;
    case 1:
        if (strmatch(sub->model->ename, "XE")) {
            s = 4;
            c = 2.5;
        } else s = c = 1;
        sub->homein2.x = (*count & 1) ? 1 : -1;
        sub->homein2.x *= (*count / 2 + 1) * 5 * s;
        sub->homein2.y = c * -4;
        sub->homein2.z = 8;
        sincosd(a->vpn, &s, &c);
        sub->homein.x = a->pos.x - sub->homein2.y*c + sub->homein2.x*s;
        sub->homein.y = a->pos.y - sub->homein2.y*s - sub->homein2.x*c;
        sub->homein.z = a->pos.z + sub->homein2.z;
        sub->commander = a;
        sub->action = cmd;
        sub->path = NULL;
        (*count)++;
        break;
    case 43:
        if (sub->arena == damp_loc.arena) {
            sub->homein = p->pos;
            sub->commander = a;
            sub->action = cmd;
            sub->path = NULL;
            move_home_fix(sub);
            STUCK(sub).count = 0;
            STUCK(sub).total = 0;
            STUCK(sub).diff.x = STUCK(sub).diff.y = STUCK(sub).diff.z = 0;
            sub->status &= ~8;
        }
    }
}


static float *get_var_ptr(alien_data *a, int type, int n)
{
    if (type == 2) {
        if (n >= 4 || n < 0) n = 0;
        return &SCRIPT(a).vars[n];
    }
    if (type == 1) {
        if (n >= 4 || n < 0) n = 0;
        return &a->arena->vars[n];
    }
    if (type == 0) {
        if (n >= 4 || n < 0) n = 0;
        return &damp_loc.vars[n];
    }
    if (n >= 4 || n < 0) n = 0;
    if (!a->buddy) return &missing_var;
    return &SCRIPT(a->buddy).vars[n];
}


static int *get_flag_ptr(alien_data *a, int type)
{
    if (type == 2) return &SCRIPT(a).flags;
    if (type == 1) return &a->arena->varflags;
    if (type == 0) return (int *)&damp_loc.varflags; /* PC int and unsigned long are both four bytes. */
    if (type == 5) {
        if (a->flags & 0x100000) return &a->target_flags;
        return &missing_flags;
    }
    if (!a->buddy) return &missing_flags;
    return &SCRIPT(a->buddy).flags;
}

byte *anim_find_localban(char *name)
{
    int size, n, i;
    byte *data, *entry;
    data = mto_arena_buffer();
    if (!data) return NULL;
    size = *(int *)data;
    data += size + 4;
    n = *(int *)data;
    entry = data + 12;
    for (i = 0; i < n; i++) {
        if (match_name(name, (char *)entry, 8)) break;
        entry += 12;
    }
    if (i == n) return NULL;
    entry += 8;
    return data + *(int *)entry;
}

void anim_resolve(byte **ref)
{
    char *name;
#ifdef MDK_NATIVE
    if (disk_int(*ref)) return;
#else
    if (**(int **)ref) return;
#endif
    name = (char *)*ref + 4;
    *ref = anim_find_localban(name);
}

/* 00440bc8..0045a184: alien command interpreter, candidate reconstruction. */
void special_130(alien_data *);
extern float dampyvpn;
extern Point3D dampyloc;
extern alien_data *alternate_target;

#define STOP_SCRIPT(a) { (a)->cmdptr = 0; SCRIPT(a).depth = 0; TIMERS(a)[SCRIPT(a).depth] = 0; return; }
#define READ_VALUE(dest) \
    vtype = *xcmdptr++; \
    if (vtype == 3) READ_SCALAR(dest) \
    else { vnum = *xcmdptr++; vptr = get_var_ptr(alien, vtype, vnum); dest = *vptr; }

#include "fields.h"
int opcompare(int type, float a, float b, float c);

#define READ_OFFSET(dest) { \
    (dest) = command_table + CMD_INT(xcmdptr); \
    xcmdptr += 4; \
}
#define READ_ANIMATION() { \
    READ_OFFSET(dptr) \
    anim_resolve(&dptr); \
    if (alien->anim != (void *)dptr || alien->animpause == -256) { \
        alien->anim = (void *)dptr; \
        alien->iframeno = -1; \
        alien->frameno = -1; \
        alien->animpause = -1; \
    } \
}
#define GET_STATE() { /* READ_OFFSET maps zero to the table. READ_STATE_TARGET maps zero to null. */ \
    state_cmd = *xcmdptr++; \
    if (state_cmd == 0xfe) { \
        READ_OFFSET(state_ptr) \
        READ_OFFSET(statee_ptr) \
    } else if (state_cmd == 0xfc || state_cmd == 12) { \
        READ_STATE_TARGET() \
    } \
}
#define STATE_ERROR() { \
    gosub_error(alien); \
    alien->cmdptr = NULL; \
    return; \
}
#define ENTER_STATE(dest) { \
    alien->cmdptr = (dest); \
    xcmdptr = alien->cmdptr; \
    TIMERS(alien)[SCRIPT(alien).depth] = 0; \
}
#define PUSH_STATE(dest) { \
    if (SCRIPT(alien).depth >= GOSUB_LIMIT) STATE_ERROR() \
    alien->gosubsr[SCRIPT(alien).depth] = xcmdptr; \
    alien->gosubsl[SCRIPT(alien).depth] = alien->cmdptr; \
    SCRIPT(alien).depth++; \
    ENTER_STATE(dest) \
}
#define SET_STATE() { \
    if (state_cmd == 0xfc || state_cmd == 0xfe) PUSH_STATE(state_ptr) \
    else if (state_cmd == 0xfd) { \
        if (!SCRIPT(alien).depth) STATE_ERROR() \
        SCRIPT(alien).depth--; \
        xcmdptr = alien->gosubsr[SCRIPT(alien).depth]; \
        alien->cmdptr = alien->gosubsl[SCRIPT(alien).depth]; \
    } else ENTER_STATE(state_ptr) \
}
#define ELSE_STATE() { \
    if (state_cmd == 0xfe) PUSH_STATE(statee_ptr) \
}
#define TEST_STATE(test) { \
    if (test) SET_STATE() else ELSE_STATE() \
}
#define READ_SCALAR(dest) { \
    (dest) = CMD_FLOAT(xcmdptr); \
    xcmdptr += 4; \
}
#define READ_COMPARE() { \
    cmptype = *xcmdptr++; \
    READ_SCALAR(fval) \
    if (cmptype == 7 || cmptype == 8) READ_SCALAR(fval2) \
}
#define APPLY_COMPARE(value) { \
    ival = opcompare(cmptype, value, fval, fval2); \
    TEST_STATE(ival) \
}

float dir_to_obj(Point3D *src, Point3D *obj);
#define READ_NAME(dest) { \
    if (*xcmdptr) (dest) = (char *)xcmdptr + 1; \
    else (dest) = (char *)xcmdptr; \
    xcmdptr += *xcmdptr + 1; \
}

float DISTANCE2(Point3D *a, Point3D *b);
#define BEGIN_COMPARE() { \
    READ_COMPARE() \
    GET_STATE() \
}
#define COMPARE_STATE(value) { \
    BEGIN_COMPARE() \
    APPLY_COMPARE(value) \
}
#define RELATIVE_ANGLE(point) { \
    xdiff = (point).x - alien->pos.x; \
    ydiff = (point).y - alien->pos.y; \
    dist = alien->vpn - atand2pos(ydiff, xdiff); \
    while (dist < 0) dist += 360; \
    while (dist > 360) dist -= 360; \
}

void mortar_path(byte *);

void tpath_play(alien_data *alien);


s3d *SOUND_Start3DOne(s3d **ownersptr, ssam *samp, int flags, Point3D *pos, Point3D *ownerpos, float *ownermat, int volume, float pitch, float distfade);
#define READ_POINT(point) { \
    READ_SCALAR((point).x) \
    READ_SCALAR((point).y) \
    READ_SCALAR((point).z) \
}

#define READ_INT(dest) { \
    (dest) = CMD_INT(xcmdptr); \
    xcmdptr += 4; \
}
#define READ_VARIABLE() { \
    vtype = *xcmdptr++; \
    vnum = *xcmdptr++; \
}

#define NORMALIZE_HEADING(angle) { \
    if ((angle) < 0.0) { \
        while ((angle) < 0) (angle) += 360.0; \
    } else { \
        while ((angle) >= 360.0) (angle) -= 360.0; \
    } \
}

#define READ_STATE_TARGET() { \
    state_ptr = command_table + CMD_INT(xcmdptr); \
    if (state_ptr == command_table) state_ptr = NULL; \
    xcmdptr += 4; \
}
#define SELECT_STATE(index, length) { \
    for (curmaxid = 0; curmaxid < (length); curmaxid++) { \
        if (curmaxid == (index)) READ_STATE_TARGET() \
        else READ_OFFSET(dptr) \
    } \
}
#define RANDOM_STATE(tag) { \
    count = *xcmdptr++; \
    if (count > 1) no = rndint(count); \
    else no = 0; \
    SELECT_STATE(no, count) \
    state_cmd = (tag); \
    SET_STATE() \
}
#define WEIGHTED_STATE(tag) { \
    int choice, total; \
    byte *start; \
    count = *xcmdptr++; \
    start = xcmdptr; \
    total = 0; \
    for (curmaxid = 0; curmaxid < count; curmaxid++) { \
        no = *xcmdptr++; \
        total += no; \
        READ_OFFSET(dptr) \
    } \
    choice = rndint(total); \
    xcmdptr = start; \
    total = 0; \
    for (curmaxid = 0; curmaxid < count; curmaxid++) { \
        no = *xcmdptr++; \
        total += no; \
        if (choice < total) { \
            READ_STATE_TARGET() \
            choice = 0x7ffffff; \
        } else READ_OFFSET(dptr) \
    } \
    state_cmd = (tag); \
    SET_STATE() \
}
#define TIMER_STATE() { \
    GET_STATE() \
    if ((unsigned short)TIMERS(alien)[SCRIPT(alien).depth] >= fval * 30.0f) { /* Timer wraps at 16 bits. */ \
        TIMERS(alien)[SCRIPT(alien).depth] = 0; \
        SET_STATE() \
    } else { \
        TIMERS(alien)[SCRIPT(alien).depth] += g_timing.ticks; \
        ELSE_STATE() \
    } \
}

void show_arenaname(char *name);
void load_arenaname(char *name);
void FAN_Deactivate(char *name, arena_struct *arena);
void FAN_DeactivateConveyor(char *name, arena_struct *arena);
void FAN_AffectsDamp(arena_struct *arena, char *name, int yesno);
void FAN_SetStrength(char *name, arena_struct *arena, float strength, float time);
void FAN_SetConveyorSpeed(char *name, arena_struct *arena, float speed, float time);
void FAN_Activate(int id, char *name, arena_struct *arena, int direction, int fadetype, float strength);
void SOUND_StopDup(s3d *snd);

void destroy_alien_quiet(alien_data *alien);
void bounce_alien(alien_data *a);
void DAMP_ShakeScreen(float amount);
void hurt_kurt(int, float);
void sniper_forceout(void);
void bsp_setcolour(int, short, arena_struct *);
void bsp_shatter(int no, float secs, float area, arena_struct *arena, float speed);

static byte *ALIEN_BlowPartOff(alien_data *, byte *, int);
byte *ALIEN_BlowPartOffNoBlood(alien_data *, byte *, int);

int damp_visible_loc(Point3D *pos, float maxdist);
Point3D *alien_floor_blu(alien_data *a, float back, float left, float up);
int damp_visible(alien_data *a, float maxdist, float maxang);
int alien_visible(alien_data *a, float mindist, float maxdist, float maxang);
int alien_wall_ad(alien_data *a, float ang, float dist);
int alien_target_fire(alien_data *a, float y, float z);
void find_hide(alien_data *a);
void move_hide(alien_data *a);
void find_jump_set(int type, alien_data *a);
void find_jump_turngo(alien_data *a, float rate);

void muse5_command(alien_data *alien, int command);
void CHUNK_ReleaseChunk(chunk *me);
chunk *CHUNK_CreateWound(alien_data *al, Point3D *pos, int ref1, int ref2);
chunk *CHUNK_GetNewChunk(chunk *parent, int priority);
void CHUNK_Setup(chunk *, Point3D *, float, byte, signed char);
void CHUNK_CreateBubble(Point3D *pos, arena_struct *arena);
int rand(void);
alien_data *get_free_alien(arena_struct *arena);
badguy *make_enemy_clone(badguy *enemy);
void setup_alien_defaults(alien_data *alien);
void CHUNK_CreateSlime(float *srcmat, Point3D *dir, chunk *parent, float size);
extern Bullet bullets[3];
void alien_object_center(alien_data *a, char *name, Point3D *cen);

void alien_get_buddy(int option, char *name, alien_data *a);
void scale_bbox(float scale, BoundBox *box);
int hit_bbox_albox(BoundBox *box, BoundBox *hit, alien_data *a);
void damage_area(Point3D *, int, float, int, alien_data *, int, int);
int solve_quadratic(float, float, float, float *, float *);
alien_data *gen_blit_alien(arena_struct *, float, float, float, float, float, float, char *, byte *);
void GenerateBLUPos(alien_data *a, Point3D *blu, Point3D *pos);
int find_max_id(char *name, arena_struct *arena);

arena_struct *find_arenaname(char *name);
alien_data *find_door_alien(arena_struct *, arena_struct *, int, int);
void change_alien_arena(alien_data *alien);
void texture_set_frame(matdef *, int, float);

void FAN_Create(char *name, arena_struct *arena, BoundBox *area, int direction, int fadetype, float strength);
void FAN_ActivateConveyor(int id, char *name, arena_struct *arena, float speed, Point3D *dir, float dU, float dV);
extern Point3D bsphitpos, bsphitdir;
void make_explosion(arena_struct *arena, Point3D *pos, float scale);
void bsp_set_vis(int no, int onoff, int ntris, Triangle *tris);

arena_struct *get_arena(char *name);
void trav_damp_collide(void);
void screen_flash_white(int, int);
int Alien_CheckTouchDamage(alien_data *, byte, int, int);
float DISTANCESQ(Point3D *a, Point3D *b);

void sliding_init(void);
void update_slide_speed(float slope, float side_slope);

void alien_target_place(alien_data *a, float xmin, float xmax, float y);
void angle_to_me_alien(alien_data *a, int opt, float hgt);
int ALIEN_FindPartN(alien_data *me, char *name);


void tcmd_alien(alien_data *alien)
{
    /* Declaration order affects Watcom stack homes throughout the switch. */
    char matchname[32];
    byte *dptr;
    byte *state_ptr, *statee_ptr;
    int op, cmd;
    byte *xcmdptr;
    int no, count, whonumb, en, curmaxid, vtype, vnum, ival, cmptype, onoff;
    int *fptr, whotype, opcount;
    int operand;
    float dist, dist2, ang, fval, fval2, sinta, costa, xdiff, ydiff, zdiff;
    float *vptr, xval, yval, zval, dpct, wpct;
    badguy *enemy;
    arena_struct *arena;
    char *whoname;
    int state_cmd;
    char *othername;
    CmdParms cmdprms;

    dampyloc = damp_loc.pos;
    dampyvpn = damp_loc.vpn;
    if (alien->target_kind != 2) {
        if (damp_loc.decoy) {
            dampyloc = damp_loc.decoy->pos;
            dampyvpn = damp_loc.decoy->vpn;
        } else if (alternate_target) {
            dampyloc = alternate_target->pos;
            dampyvpn = alternate_target->vpn;
        }
    }
    xcmdptr = alien->cmdptr;
    if (alien->pausetime > 0) {
        alien->pausetime -= g_timing.g_frame_dt;
        if (alien->pausetime > 0) return;
        alien->pausetime = 0;
        xcmdptr = alien->pauseloc;
    }
    enemy = alien->model;
    arena = alien->arena;
    opcount = 0;
    for (;;) {
        op = *xcmdptr++;
        if (op == 255) break;
        opcount++;
        if (opcount > MAX_SCRIPT_OPS) {
            sprintf(diagnostic_buffer, "Alien %s looped %d commands, off %lx", (char *)enemy, opcount, (unsigned long)(xcmdptr-command_table));
            debug_error(diagnostic_buffer);
            alien->cmdptr = 0;
            return;
        }
        switch (op) {
        case 2: {
                int reverse = 0;
                alien->path = (void *)(command_table + CMD_INT(xcmdptr));
                xcmdptr += 4;
                ival = *xcmdptr++;
                if (ival & 1) alien->flags |= 0x200;
                else alien->flags &= ~0x200;
                if (ival & 2) alien->flags |= 0x8000000;
                else alien->flags &= ~0x8000000;
                ival = *xcmdptr++;
                if (ival & 1) alien->flags |= 0x400;
                else alien->flags &= ~0x400;
                if (ival & 2) {
                    alien->pathspd = -1;
                    reverse = 1;
                }
                no = CMD_USHORT(xcmdptr);
                xcmdptr += 2;
                if (no || !reverse) alien->pathidx = no;
                else alien->pathidx = alien->path->keys[alien->path->nkeys - 1].time - 1;
                ival = *xcmdptr++;
                if (ival) {
                    Point3D point;
                    tpath_get_point(alien->path, alien->pathidx, &point);
                    alien->pathoff.x = alien->pos.x - point.x;
                    alien->pathoff.y = alien->pos.y - point.y;
                    alien->pathoff.z = alien->pos.z - point.z;
                } else {
                    READ_SCALAR(alien->pathoff.x)
                    READ_SCALAR(alien->pathoff.y)
                    READ_SCALAR(alien->pathoff.z)
                }
                alien->pathpause = -1;
                tpath_play(alien);
            }
            break;
        case 164: ival = *xcmdptr++;
            if (ival) {
                READ_SCALAR(alien->pathSpeed.threshold)
                READ_SCALAR(alien->pathSpeed.slow)
                READ_SCALAR(alien->pathSpeed.middle)
                READ_SCALAR(alien->pathSpeed.fast)
                alien->pathspd = alien->pathSpeed.middle;
                alien->flags |= 0x10000000;
            } else alien->flags &= ~0x10000000;
            break;
        case 20: alien->path = NULL; break;
        case 124: READ_SCALAR(alien->pathangle)
            break;
        case 21: READ_INT(alien->pathpause)
            if (alien->pathpause == -2) alien->pathpause = alien->pathidx;
            break;
        case 102: GET_STATE()
            TEST_STATE(!alien->path)
            break;
        case 28: {
                byte *path;
                READ_OFFSET(path)
                mortar_path(path);
            }
            break;
        case 198: {
                int part, hp;
                alien->flags |= 0x2000;
                READ_NAME(alien->context)
                alien->idindex = *xcmdptr++;
                READ_INT(hp)
                alien->command_value = CMD_INT(xcmdptr);
                xcmdptr += 4;
                for (part = 0; part < 8; part++)
                    alien->part_hp[part] = alien->part_max[part] = hp;
            }
            break;
        case 3: READ_ANIMATION()
            alien->flags &= ~8;
            if (alien->animpause >= 0) alien->animpause = -1;
            break;
        case 59: READ_ANIMATION()
            alien->flags |= 8;
            if (alien->animpause >= 0) alien->animpause = -1;
            break;
        case 244: ival = *xcmdptr++;
            READ_SCALAR(xdiff)
            if (!ival) damp_loc.indestructible = xdiff;
            else damp_loc.indestructible += xdiff;
            break;
        case 19: alien->animpause = -256;
            break;
        case 118: READ_INT(alien->animpause)
            alien->animpause--;
            break;
        case 4: cmd = *xcmdptr++;
            if (cmd == 7) {
                GET_STATE()
                cmdprms.dptr = state_ptr;
                if (state_cmd == 0xfc) cmd = 0xfc;
            } else if (cmd == 43) {
                float heading, range, side, forward;
                READ_SCALAR(forward)
                READ_SCALAR(side)
                range = DISTANCE(&dampyloc, &alien->pos);
                heading = dir_to_obj(&alien->pos, &dampyloc);
                sincosd(heading, &sinta, &costa);
                cmdprms.pos.x = alien->pos.x + forward * range * .01f * costa + side * range * .01f * sinta;
                cmdprms.pos.y = alien->pos.y + forward * range * .01f * sinta - side * range * .01f * costa;
                cmdprms.pos.z = dampyloc.z;
            }
            whotype = *xcmdptr++;
            if (whotype == 6 || whotype == 10) {
                float radius;
                READ_SCALAR(radius)
                whonumb = *(int *)&radius;
            }
            if (whotype == 2 || whotype == 7 || whotype == 4 || whotype == 5 ||
                whotype == 6 || whotype == 10) READ_NAME(whoname)
            if (whotype == 5) {
                READ_INT(whonumb)
            }
            give_order(alien, cmd, &cmdprms, whotype, whoname, whonumb);
            break;
        case 251: alien->target_kind = *xcmdptr++;
            if (!alien->target_kind && alternate_target == alien) alternate_target = NULL;
            else if (alien->target_kind == 2) {
                dampyloc = damp_loc.pos;
                dampyvpn = damp_loc.vpn;
            }
            break;
        case 5: READ_SCALAR(fval)
            if (damp_loc.sniper && damp_loc.snipergo > 0 && VIEW.width < fval) VIEW.width = fval;
            break;
        case 43: READ_SCALAR(dpct)
            READ_SCALAR(wpct)
            if (alien->arena == damp_loc.arena) {
                dist = DISTANCE(&dampyloc, &alien->pos);
                ang = dir_to_obj(&alien->pos, &dampyloc);
                sincosd(ang, &sinta, &costa);
                alien->homein.x = alien->pos.x + dpct * dist * .01f * costa + wpct * dist * .01f * sinta;
                alien->homein.y = alien->pos.y + dpct * dist * .01f * sinta - wpct * dist * .01f * costa;
                alien->homein.z = dampyloc.z + alien->flooroff;
                alien->action = 43;
                alien->path = NULL;
                move_home_fix(alien);
                STUCK(alien).count = 0;
                STUCK(alien).total = 0;
                STUCK(alien).diff.x = STUCK(alien).diff.y = STUCK(alien).diff.z = 0;
                alien->status &= ~8;
            }
            break;
        case 231: GET_STATE()
            TEST_STATE(!alien->action && STUCK(alien).count > 0)
            break;
        case 6: alien->action = 6; break;
        case 15: alien->action = 15; break;
        case 11: alien->rank = *xcmdptr++; break;
        case 73: alien->report_rank = *xcmdptr++;
            break;
        case 16: alien->hitpts = CMD_USHORT(xcmdptr);
            xcmdptr += 2;
            alien->max_hp = alien->hitpts;
            if (alien->hitpts >= 65000) alien->hitFlags = 1;
            else if (!alien->hitpts) {
                destroy_alien1(alien);
                return;
            }
            break;
        case 56: operand = CMD_SHORT(xcmdptr);
            xcmdptr += 2;
            if (operand < 0) {} /* dead test kept by the unoptimised build (D25) */
            if (alien->hitpts < 65000) alien->hitpts += operand;
            if (alien->hitpts <= 0) {
                alien->hitpts = 0;
                destroy_alien1(alien);
                return;
            }
            break;
        case 24: alien->soundfr = *xcmdptr++;
            alien->soundfr--;
            READ_NAME(alien->soundno)
            break;
        case 26: READ_NAME(alien->hitsound)
            break;
        case 25: READ_NAME(alien->diesound)
            break;
        case 89: {
                ssam *sample;
                byte ref;
                Point3D *source;
                int flags, mode;
                Point3D *pos, offset;
                s3d **voice = NULL;
                pos = &offset;
                mode = *xcmdptr++;
                flags = 14;
                source = NULL;
                if (mode & 16) {
                    flags |= 0x40000;
                    source = &alien->pos;
                    READ_POINT(offset)
                } else if (mode & 32) {
                    flags |= 0x20000;
                    ref = *xcmdptr++;
                    pos = &alien->refs[ref];
                    source = pos;
                } else if (mode & 64) {
                    flags |= 0x10000;
                    source = &offset;
                    READ_POINT(offset)
                } else {
                    if (mode & 4) flags |= 0x20000;
                    else flags |= 0x10000;
                    source = &alien->pos;
                    pos = &alien->pos;
                }
                if (mode & 4) {
                    voice = &alien->ambient;
                    alien->ambname = (char *)xcmdptr + 1;
                }
                READ_NAME(whoname)
                sample = SOUND_Lookup(whoname);
                if (FIELD(debug_enabled) && !sample) {
                    char message[200];
                    sprintf(message, "%s #%d sfx not found: %s", (char *)alien->model, ID(alien), whoname);
                    debug_error(message);
                }
                if (mode & 128) {
                    switch (mode & 3) {
                    case 0: SOUND_SpotEffectDup(sample); break;
                    case 1: SOUND_SpotEffectOne(sample, 1); break;
                    case 2: SOUND_SpotEffectOne(sample, 0); break;
                    }
                    break;
                }
                switch (mode & 3) {
                case 0:
                    SOUND_Start3DDup(voice, sample, flags, pos, source, alien->rmat, 32767, 1, 50);
                    break;
                case 1:
                    SOUND_Start3DOne(voice, sample, flags, pos, source, alien->rmat, 32767, 1, 50);
                    break;
                case 2: {
                    s3d *active = SOUND_GetPlay(sample);
                    if (!active)
                        SOUND_Start3DOne(voice, sample, flags, pos, source, alien->rmat, 32767, 1, 50);
                    break;
                }
                case 3: SOUND_StopOne(sample); break;
                }

            }
            break;
        case 249: ival = *xcmdptr++;
            GET_STATE()
            if (ival == 0) ival = alien->ambient ? 1 : 0;
            else if (ival == 1) {
                READ_NAME(whoname)
                ival = alien->ambient && strmatch(whoname, alien->ambname) ? 1 : 0;
            } else {
                /* The PC materializes both boolean conversions. */
                ival = (!alien->ambient ? 1 : 0) ? 1 : 0;
            }
            TEST_STATE(ival)
            break;
        case 233: {
                ssam *sample;
                READ_NAME(whoname)
                GET_STATE()
                sample = SOUND_Lookup(whoname);
                ival = SOUND_IsPlayingOne(sample);
                TEST_STATE(ival)
            }
            break;
        case 23: ival = *xcmdptr++;
            if (ival) {
                alien->flags |= 1;
                alien->context = (void *)1;
            } else {
                alien->flags &= ~1;
                alien->tilt = 0;
            }
            break;
        case 8: no = CMD_SHORT(xcmdptr);
            xcmdptr += 2;
            alien->vpn = no;
            NORMALIZE_HEADING(alien->vpn)
            break;
        case 218: READ_SCALAR(alien->vpnz)
            break;
        case 50: READ_VALUE(alien->maxspeed) break;
        case 51: READ_VALUE(alien->accel) break;
        case 52: READ_VALUE(alien->decel) break;
        case 53: READ_VALUE(alien->speed) break;
        case 58: READ_VALUE(alien->framespd)
            break;
        case 186: ival = *xcmdptr++; /* Mode byte, unused by the PC speed calculation. */
            READ_SCALAR(xdiff)
            if (ival) {} /* dead test, also on Mac PPC (D25) */
            ydiff = alien->speed;
            alien->framespd = ydiff * 30.0 / xdiff;
            break;
        case 91: READ_VALUE(alien->pathspd)
            break;
        case 82: READ_VALUE(alien->ainertia)
            break;
        case 55: READ_VALUE(alien->ginertia)
            break;
        case 12: RANDOM_STATE(12)
            break;
        case 252: RANDOM_STATE(252)
            break;
        case 253: state_cmd = 0xfd;
            SET_STATE()
            break;
        case 94: WEIGHTED_STATE(12)
            break;
        case 95: WEIGHTED_STATE(252)
            break;
        case 125: SCRIPT(alien).depth = 0; break;
        case 1: alien->cmdptr = xcmdptr; break;
        case 64: READ_VALUE(alien->pausetime)
            if (!alien->pausetime) alien->pausetime = .00001f;
            alien->pauseloc = xcmdptr;
            return;
        case 13: GET_STATE()
            if (FIELD(script_trigger) && FIELD(cheat_mode)) {
                SET_STATE()
                FIELD(script_trigger) = 0;
            } else ELSE_STATE()
            break;
        case 27: GET_STATE()
            TEST_STATE(damp_loc.alerting)
            break;
        case 44: GET_STATE()
            TEST_STATE(!alien->action)
            break;
        case 212: GET_STATE()
            if (alien->hitPart == -3) {
                SET_STATE()
                alien->hitPart = 0;
            } else ELSE_STATE()
            break;
        case 22: GET_STATE()
            if (alien->hitPart && alien->hitPart != -3) {
                SET_STATE()
                alien->hitPart = 0;
            } else ELSE_STATE()
            break;
        case 42: {
                int clear = 1;
                READ_NAME(whoname)
                if (!*whoname) {
                    clear = 0;
                    READ_NAME(whoname)
                }
                GET_STATE()
                if (alien->hitPart > 0 && alien->hitPart <= enemy->numobjs &&
                    (strmatch((char *)&enemy->objlist[alien->hitPart - 1], whoname) ||
                     strmatch(whoname, "ANY"))) {
                    SET_STATE()
                    if (clear) alien->hitPart = 0;
                } else ELSE_STATE()
            }
            break;
        case 195: no = *(signed char *)xcmdptr++;
            GET_STATE()
            TEST_STATE(alien->hitType == no)
            break;
        case 128: {
                int slot, kind;
                READ_NAME(whoname)
                slot = *xcmdptr++;
                kind = *xcmdptr++;
                if (!GAME_STATE.effects_detail) break;
                if (strmatch(whoname, "OFF") && slot == kind) {
                    if (!alien->wounds[slot]) break;
                    CHUNK_ReleaseChunk(alien->wounds[slot]);
                    alien->wounds[slot] = NULL;
                } else {
                    Point3D point;
                    if (alien->wounds[slot]) break;
                    point = alien->refs[slot];
                    alien->wounds[slot] = CHUNK_CreateWound(alien, &point, slot, kind);
                }
            }
            break;
        case 129: no = *xcmdptr++; /* Modes above two consume just the mode byte. */
            if (!no) xcmdptr = ALIEN_BlowPartOff(alien, xcmdptr, 0);
            else if (no == 1) xcmdptr = ALIEN_BlowPartOff(alien, xcmdptr, 1);
            else if (no == 2) xcmdptr = ALIEN_BlowPartOffNoBlood(alien, xcmdptr, 0);
            break;
        case 131: no = *xcmdptr++;
            if (no > 50) muse5_command(alien, no);
            else damp_loc.teleport.newarena = (arena_struct *)-1;
            break;
        case 130: special_130(alien); break;
        case 132: {
                Point3D point;
                int ref, chance;
                chance = *xcmdptr++;
                ref = *xcmdptr++;
                if ((ref & 255) != 255) point = alien->refs[ref];
                else READ_POINT(point)
                if (chance < 150) {
                    if (rand() % 100 < chance) CHUNK_CreateBubble(&point, arena);
                } else {
                    chance -= 150;
                    if (rand() % 100 < chance) {
                        chunk *ch;
                        point.x = alien->pos.x;
                        point.y = alien->pos.y;
                        point.z = alien->pos.z + 5.0;
                        ch = CHUNK_GetNewChunk((chunk *)&alien->arena->chunk, 0);
                        if (ch) CHUNK_Setup(ch, &point, .25f, 48, 16);
                    }
                }
            }
            break;
        case 17: GET_STATE()
            TEST_STATE(!alien->anim || alien->animpause == -256)
            break;
        case 92: count = CMD_USHORT(xcmdptr);
            xcmdptr += 2;
            GET_STATE()
            TEST_STATE(!alien->anim || alien->animpause == -256 || alien->iframeno >= count - 1)
            break;
        case 154: alien->cmdptr = xcmdptr - 1;
            count = CMD_SHORT(xcmdptr);
            xcmdptr += 2;
            if (!( (!alien->anim || alien->animpause == -256) ||
                   (count >= 0 && alien->iframeno >= count) ||
                   (count == -1 && (alien->iframeno == alien->animpause || alien->animpause < 0)) )) return;
            break;
        case 33: READ_INT(count)
            GET_STATE()
            TEST_STATE(!alien->path || count - 1 <= (int)alien->pathidx)
            break;
        case 18: READ_SCALAR(fval)
            TIMER_STATE()
            break;
        case 155: READ_VALUE(fval)
            TIMER_STATE()
            break;
        case 47: READ_SCALAR(fval)
            GET_STATE()
            fval *= 100.0f;
            no = rndint(10000);
            TEST_STATE(no < fval)
            break;
        case 48: READ_SCALAR(fval)
            GET_STATE()
            fval = g_timing.g_frame_dt / fval * 100.0f * 100.0f;
            no = rndint(10000);
            TEST_STATE(no < fval)
            break;
        case 14: dist = CMD_USHORT(xcmdptr);
            xcmdptr += 2;
            ang = *xcmdptr++;
            GET_STATE()
            TEST_STATE(damp_visible(alien, dist, ang))
            break;
        case 87: dist = CMD_USHORT(xcmdptr);
            xcmdptr += 2;
            dist2 = CMD_USHORT(xcmdptr);
            xcmdptr += 2;
            ang = *xcmdptr++;
            GET_STATE()
            TEST_STATE(alien_visible(alien, dist, dist2, ang))
            break;
        case 57: dist = CMD_USHORT(xcmdptr);
            xcmdptr += 2;
            ang = *xcmdptr++;
            GET_STATE()
            TEST_STATE(!damp_visible(alien, dist, ang))
            break;
        case 9: STOP_SCRIPT(alien)
        case 10: {
                alien_data *next, *sub;
                READ_NAME(whoname)
                count = *xcmdptr++;
                GET_STATE()
                no = 0;
                for (sub = arena->alive_alien; sub; sub = next) {
                    next = sub->next;
                    if (!sub->alive) continue;
                    if (sub->arena != arena) continue;
                    if (!strmatch(whoname, sub->model->ename)) continue;
                    if (sub->commander && sub->commander != alien) {
                        if (sub->commander->rank >= alien->rank) continue;
                    }
                    if (sub->report_rank < alien->rank) continue;
                    no++;
                }
                TEST_STATE(no == count)
            }
            break;
        case 29: count = *xcmdptr++;
            READ_NAME(whoname)
            READ_STATE_TARGET()
            for (en = 0; en < 80; en++)
                if (strmatch(whoname, enemies[en].ename)) break;
            if (en == 80) {
                char message[80];
                sprintf(message, "CreateChain %s not found", whoname);
                debug_error(message);
                break;
            }
            {
                alien_data *sub;
                onoff = -1;
                for (sub = arena->alive_alien; sub; sub = sub->next)
                    if (sub->alive && sub->commander == alien && ID(sub) > onoff) onoff = ID(sub);
                while (count-- > 0) {
                    sub = get_free_alien(arena);
                    if (!sub) break;
                    sub->model = make_enemy_clone(&enemies[en]);
                    if (!sub->model) {
                        sub->model = enemies;
                        break;
                    }
                    sub->atype = en;
                    sub->pos = sub->origin = alien->pos;
                    sub->lastpos = sub->pos;
                    sub->arena = arena;
                    setup_alien_defaults(sub);
                    sub->timeout = 7;
                    sub->action = 30;
                    sub->commander = alien;
                    sub->id = count + onoff + 1;
                    sub->cmdptr = state_ptr;
                }
            }
            break;
        case 31: count = *xcmdptr++;
            for (en = 0; en < count; en++) {
                READ_NAME(whoname)
                for (curmaxid = 0; curmaxid < enemy->numobjs; curmaxid++) {
                    othername = enemy->objlist[curmaxid].oname;
                    if (strmatch(othername, whoname) || strmatch(whoname, "ALL")) {
                        alien->objhideflags |= 1 << curmaxid;
                    }
                }
            }
            break;
        case 32: count = *xcmdptr++;
            for (en = 0; en < count; en++) {
                READ_NAME(whoname)
                for (curmaxid = 0; curmaxid < enemy->numobjs; curmaxid++) {
                    othername = enemy->objlist[curmaxid].oname;
                    if ((strmatch(othername, whoname) || strmatch(whoname, "ALL")) &&
                        !(*(unsigned *)alien->lineState & (1 << curmaxid))) {
                        alien->objhideflags &= ~(1 << curmaxid);
                    }
                }
            }
            break;
        case 63: ival = *xcmdptr++;
            if (ival) alien->flags &= ~16;
            else alien->flags |= 16;
            break;
        case 34: GET_STATE()
            if (!alien->commander) {
                SET_STATE()
                alien->action = 0;
            } else ELSE_STATE()
            break;
        case 35: ival = *xcmdptr++;
            if (ival) alien->flags |= 4;
            else alien->flags &= ~4;
            break;
        case 36: ival = *xcmdptr++;
            if (ival) alien->flags |= 2;
            else alien->flags &= ~2;
            break;
        case 135: {
                float level;
                READ_SCALAR(level)
                DAMP_ShakeScreen(level);
            }
            break;
        case 136: {
                float size;
                int absolute;
                float spread;
                Point3D velocity;
                int particles;
                particles = *xcmdptr++;
                READ_POINT(velocity)
                READ_SCALAR(spread)
                absolute = *xcmdptr++;
                READ_SCALAR(script_identity[0][3])
                READ_SCALAR(script_identity[1][3])
                READ_SCALAR(script_identity[2][3])
                READ_SCALAR(size)
                if (!GAME_STATE.effects_detail) {
                    if (particles <= 1) break;
                    particles = 1;
                }
                if (!absolute) {
                    script_identity[0][3] += alien->pos.x;
                    script_identity[1][3] += alien->pos.y;
                    script_identity[2][3] += alien->pos.z;
                }
                spread = spread * (1.0 / 32768.0);
                while (--particles != -1) {
                    Point3D motion;
                    motion.x = (rand() - 16384) * spread + velocity.x;
                    motion.y = (rand() - 16384) * spread + velocity.y;
                    motion.z = (rand() - 2048) * spread + velocity.z;
                    CHUNK_CreateSlime(*script_identity, &motion, (chunk *)&alien->arena->chunk, rand() * .0005 + size);
                }
            }
            break;
        case 37: GET_STATE()
            TEST_STATE(alien->status & 2)
            break;
        case 250: {
                float zmax, zmin, ymax, xmax, ymin, xmin;
                byte dimensions, found = 0;
                ival = *xcmdptr++;
                if (ival == 255) READ_NAME(whoname)
                dimensions = *xcmdptr++;
                if (dimensions == 2) {
                    READ_SCALAR(xmin)
                    READ_SCALAR(ymin)
                    READ_SCALAR(xmax)
                    READ_SCALAR(ymax)
                } else {
                    READ_SCALAR(xmin)
                    READ_SCALAR(ymin)
                    READ_SCALAR(zmin)
                    READ_SCALAR(xmax)
                    READ_SCALAR(ymax)
                    READ_SCALAR(zmax)
                }
                GET_STATE()
                if (ival == 255) {
                    alien_data *sub;
                    for (sub = arena->alive_alien; sub; sub = sub->next) {
                        if (!sub->alive || !sub->model || !strmatch(sub->model->ename, whoname)) continue;
                        if (!(sub->pos.x < xmin || sub->pos.x > xmax ||
                              sub->pos.y < ymin || sub->pos.y > ymax ||
                              (dimensions == 3 && (sub->pos.z < zmin || sub->pos.z > zmax)))) {
                            found = 1;
                            break;
                        }
                    }
                } else {
                    byte i;
                    for (i = 0; i < 3; i++) {
                        if (!bullets[i].active) continue;
                        switch (bullets[i].type) {
                        case 4: if (ival & 8) found = 1; break;
                        case 2: if (ival & 2) found = 1; break;
                        case 3: if (ival & 4) found = 1; break;
                        case 1: if (ival & 1) found = 1; break;
                        }
                        if (found) {
                            if (bullets[i].pos.x < xmin || bullets[i].pos.x > xmax ||
                                bullets[i].pos.y < ymin || bullets[i].pos.y > ymax ||
                                (dimensions == 3 && (bullets[i].pos.z < zmin || bullets[i].pos.z > zmax)))
                                found = 0;
                            else break;
                        }
                    }
                }
                TEST_STATE(found)
            }
            break;
        case 174: ival = *xcmdptr++;
            COMPARE_STATE(player.bullets[ival])
            break;
        case 175: {
                int i, total;
                ival = *xcmdptr++;
                BEGIN_COMPARE()
                total = 0;
                for (i = 0; i < player.npickups; i++)
                    if (player.pickups[i].type == ival) total += player.pickups[i].number;
                APPLY_COMPARE(total)
            }
            break;
        case 38: COMPARE_STATE(alien->vel.z)
            break;
        case 185: COMPARE_STATE(alien->speed)
            break;
        case 39: READ_VALUE(fval)
            sincosd(alien->vpn, &sinta, &costa);
            alien->push.x += fval * costa;
            alien->push.y += fval * sinta;
            break;
        case 201: READ_SCALAR(fval)
            READ_SCALAR(ang)
            sincosd(alien->vpn + ang, &sinta, &costa);
            alien->push.x += fval * costa;
            alien->push.y += fval * sinta;
            break;
        case 40: READ_VALUE(fval)
            alien->vpn += fval * g_timing.g_frame_dt;
            NORMALIZE_HEADING(alien->vpn)
            break;
        case 134: READ_VALUE(fval)
            alien->tilt += fval * g_timing.g_frame_dt;
            NORMALIZE_HEADING(alien->tilt)
            break;
        case 60: xdiff = dampyloc.x - alien->pos.x;
            ydiff = dampyloc.y - alien->pos.y;
            alien->vpn = atand2pos(ydiff, xdiff);
            NORMALIZE_HEADING(alien->vpn)
            break;
        case 193: ival = *xcmdptr++;
            switch (ival) {
            case 1:
                if (alien->vel.x != 0.0 && alien->vel.y != 0.0) alien->vpn = atand2pos(alien->vel.y, alien->vel.x);
                NORMALIZE_HEADING(alien->vpn)
                break;
            case 2:
                if (alien->vel.x != 0.0 && alien->vel.y != 0.0) alien->vpn = atand2pos(alien->vel.y, alien->vel.x);
                xdiff = sqrt(alien->vel.x * alien->vel.x + alien->vel.y * alien->vel.y);
                if (xdiff != 0.0 && alien->vel.z != 0.0) alien->vpnz = atand2pos(alien->vel.z, xdiff);
                NORMALIZE_HEADING(alien->vpn)
                break;
            case 3: {
                alien_data *sub;
                READ_NAME(whoname)
                for (sub = alien->arena->alive_alien; sub; sub = sub->next)
                    if (sub->alive && strmatch(whoname, sub->model->ename)) break;
                if (sub) alien->vpn = sub->vpn;
                break;
            }
            }
            break;
        case 126: {
                float range, height;
                height = dampyloc.z + 3.0f - alien->pos.z;
                range = DISTANCE2(&dampyloc, &alien->pos);
                alien->vpnz = atand2pos(height, range);
            }
            break;
        case 101: {
                float range, height;
                xdiff = dampyloc.x - alien->pos.x;
                ydiff = dampyloc.y - alien->pos.y;
                height = dampyloc.z + 3.0f - alien->pos.z;
                range = DISTANCE2(&dampyloc, &alien->pos);
                if (range > 2) alien->vpn = atand2pos(ydiff, xdiff);
                alien->vpnz = atand2pos(height, range);
                NORMALIZE_HEADING(alien->vpn)
            }
            break;
        case 104: {
                float range, horizontal, dz, accuracy;
                READ_SCALAR(accuracy)
                xdiff = dampyloc.x - alien->pos.x;
                ydiff = dampyloc.y - alien->pos.y;
                dz = dampyloc.z + 3.0f - alien->pos.z;
                horizontal = DISTANCE2(&dampyloc, &alien->pos);
                range = DISTANCE(&dampyloc, &alien->pos) + .1;
                alien->vpn = atand2pos(ydiff, xdiff);
                alien->vpnz = atand2pos(dz, horizontal);
                if (accuracy != 100.0f) {
                    alien->vpn += (rndint(20)-10) * (100.0f-accuracy) / range;
                    alien->vpnz += (rndint(20)-10) * (100.0f-accuracy) / (range*4.0f);
                }
                NORMALIZE_HEADING(alien->vpn)
            }
            break;
        case 61: {
                alien_data *sub;
                Point3D point;
                char *partname;
                int ref, named;
                named = *xcmdptr++;
                if (!named) { ref = *xcmdptr++; }
                else READ_NAME(partname)
                READ_NAME(whoname)
                READ_STATE_TARGET()
                for (en = 0; en < 80; en++)
                    if (strmatch(whoname, enemies[en].ename)) break;
                if (en == 80) {
                    sprintf(diagnostic_buffer, "Bullet %s not found", whoname);
                    debug_error(diagnostic_buffer);
                    break;
                }
                if (!named) point = alien->refs[ref];
                else alien_object_center(alien, partname, &point);
                sub = get_free_alien(arena);
                if (!sub) break;
                sub->model = make_enemy_clone(&enemies[en]);
                if (!sub->model) {
                    sub->model = enemies;
                    break;
                }
                sub->atype = en;
                sub->origin = point;
                sub->pos = sub->origin;
                sub->lastpos = sub->pos;
                sub->arena = arena;
                setup_alien_defaults(sub);
                sub->action = 61;
                sub->flags |= 0x80820;
                sub->vpn = alien->vpn;
                sub->vpnz = alien->vpnz;
                sub->cmdptr = state_ptr;
            }
            break;
        case 165: GET_STATE()
            TEST_STATE(!damp_loc.wmib)
            break;
        case 166: GET_STATE()
            if (damp_loc.wmib) {
                Point3D hit, to, from;
                from.x = alien->pos.x;
                from.y = alien->pos.y;
                from.z = alien->pos.z + 5.0;
                to.x = damp_loc.wmib->pos.x;
                to.y = damp_loc.wmib->pos.y;
                to.z = damp_loc.wmib->pos.z + 5.0;
                if (intersect_bsp(&from, &to, damp_loc.arena->nodes, damp_loc.arena->tris, damp_loc.arena->verts, &hit) ||
                    (!damp_loc.mat_loading && damp_loc.arenashow &&
                     intersect_bsp(&from, &to, damp_loc.arenashow->nodes, damp_loc.arenashow->tris, damp_loc.arenashow->verts, &hit)))
                    ival = 0;
                else ival = 1;
            } else ival = 0;
            TEST_STATE(ival)
            break;
        case 167: {
                float radius;
                READ_SCALAR(radius)
                if (!damp_loc.wmib) break;
                xval = alien->pos.x - damp_loc.wmib->pos.x;
                yval = alien->pos.y - damp_loc.wmib->pos.y;
                zval = xval*xval + yval*yval;
                if (zval > 0.0) {
                    zval = 1 / sqrt(zval);
                    xval *= zval;
                    yval *= zval;
                }
                alien->homein.x = damp_loc.wmib->pos.x + xval*radius;
                alien->homein.y = damp_loc.wmib->pos.y + yval*radius;
                if (radius > 6.0) radius = 6;
                radius *= (rand()-16384) * (1.0/16384);
                alien->homein.x -= yval*radius;
                alien->homein.y += xval*radius;
                alien->homein.z = damp_loc.wmib->pos.z + 2.5 + alien->flooroff;
                alien->action = 78;
                alien->path = NULL;
                move_home_fix(alien);
                STUCK(alien).count = 0;
                STUCK(alien).total = 0;
                STUCK(alien).diff.x = STUCK(alien).diff.y = STUCK(alien).diff.z = 0;
                alien->status &= ~8;
            }
            break;
        case 245: no = *xcmdptr;
            if (!no) {
                no = *xcmdptr++;
                no = *xcmdptr++;
                READ_NAME(whoname)
            } else {
                no = 0;
                READ_NAME(whoname)
            }
            alien_get_buddy(no, whoname, alien);
            break;
        case 246: {
                float heading, dy, dx;
                Point3D point;
                float rate;
                ival = *xcmdptr++;
                READ_SCALAR(rate)
                if (ival & 1) {
                    if (alien->buddy) point = alien->buddy->pos;
                    else break;
                } else break;
                dx = point.x - alien->pos.x;
                dy = point.y - alien->pos.y;
                heading = atand2pos(dy, dx);
                NORMALIZE_HEADING(heading)
                NORMALIZE_HEADING(alien->vpn)
                alien->vpn = TurnToAngle(heading, alien->vpn, rate*g_timing.g_frame_dt);
                if (ival & 128) {
                    float dz = point.z - alien->pos.z + alien->flooroff;
                    dx = sqrt(dx*dx + dy*dy);
                    heading = atand2pos(dz, dx);
                    alien->vpnz = TurnToAngle(heading, alien->vpnz, rate*g_timing.g_frame_dt);
                }
            }
            break;
        case 235: {
                float heading, range, dy, dx;
                Point3D point;
                float side, forward, accuracy, rate;
                READ_SCALAR(rate)
                READ_SCALAR(accuracy)
                READ_SCALAR(forward)
                READ_SCALAR(side)
                sincosd(dampyvpn, &sinta, &costa);
                point.x = dampyloc.x - forward*costa - side*sinta;
                point.y = dampyloc.y - side*costa - forward*sinta;
                dx = point.x - alien->pos.x;
                dy = point.y - alien->pos.y;
                range = DISTANCE2(&point, &alien->pos);
                heading = atand2pos(dy, dx);
                NORMALIZE_HEADING(heading)
                NORMALIZE_HEADING(alien->vpn)
                if (accuracy != 100.0f) {
                    heading += (rndint(20)-10)*(100.0f-accuracy)/(range+1);
                }
                alien->vpn = TurnToAngle(heading, alien->vpn, rate*g_timing.g_frame_dt);
            }
            break;
        case 105: {
                float pitch, heading, range, dz, dy, dx;
                Point3D point;
                float up, side, forward, accuracy, rate;
                READ_SCALAR(rate)
                READ_SCALAR(accuracy)
                READ_SCALAR(forward)
                READ_SCALAR(side)
                READ_SCALAR(up)
                sincosd(dampyvpn, &sinta, &costa);
                point.x = dampyloc.x - forward*costa - side*sinta;
                point.y = dampyloc.y - side*costa - forward*sinta;
                point.z = dampyloc.z + up;
                dx = point.x - alien->pos.x;
                dy = point.y - alien->pos.y;
                dz = point.z - alien->pos.z + alien->flooroff;
                range = DISTANCE2(&point, &alien->pos);
                heading = atand2pos(dy, dx);
                pitch = atand2pos(dz, range);
                if (accuracy != 100.0f) {
                    heading += (rndint(20)-10)*(100.0f-accuracy)/(range+1);
                    pitch += (rndint(20)-10)*(100.0f-accuracy)/(range*4.0f+1);
                }
                NORMALIZE_HEADING(heading)
                alien->vpn = TurnToAngle(heading, alien->vpn, rate*g_timing.g_frame_dt);
                alien->vpnz = TurnToAngle(pitch, alien->vpnz, rate*g_timing.g_frame_dt);
            }
            break;
        case 106: READ_SCALAR(alien->duration)
            break;
        case 107: READ_NAME(alien->ambname)
            if (alien->ambient) {
                SOUND_StopDup(alien->ambient);
                alien->ambient = NULL;
            }
            if (*alien->ambname) {
                ssam *sample = SOUND_Lookup(alien->ambname);
                alien->ambient = SOUND_Start3DDup(&alien->ambient, sample, 0x2000e, &alien->pos,
                                               &alien->pos, NULL, 32767, 1, 50);
            } else alien->ambname = NULL;
            break;
        case 108: GET_STATE()
            if (alien->action == 61) ival = alien->status & 4;
            else {
                BoundBox box;
                ival = 0;
                box = alien->bbox;
                scale_bbox(alien->touchscale, &box);
                if (hit_bbox_bbox(&box, &damp_loc.bbox))
                    if (hit_bbox_albox(&damp_loc.bbox, &box, alien)) ival = 1;
            }
            TEST_STATE(ival)
            break;
        case 109: no = *xcmdptr++;
            hurt_kurt(no, alien->vpn);
            break;
        case 240: no = *xcmdptr++;
            if (no == 1) {
                no = 5;
                if (damp_loc.indestructible > 0) break;
            }
            damp_loc.hurtmeter = no;
            break;
        case 110: destroy_alien_quiet(alien); return;
        case 184: READ_SCALAR(xdiff)
            READ_SCALAR(ydiff)
            READ_SCALAR(zdiff)
            alien->flags |= 32;
            if (xdiff != 0.0 && ydiff != 0.0) damage_area(&alien->pos, xdiff, ydiff, 0, 0, -1, -5);
            zval = (alien->bbox.max.z + alien->bbox.min.z)*.5;
            alien->bbox.max.z = (alien->bbox.max.z-zval)*zdiff + zval;
            alien->bbox.min.z = (alien->bbox.min.z-zval)*zdiff + zval;
            destroy_alien1(alien);
            return;
        case 41: ival = *xcmdptr++;
            if (ival) alien->flags |= 0x100;
            else alien->flags &= ~0x100;
            if (ival == 2) alien->flags |= PLATFORM_LOCK;
            else alien->flags &= ~PLATFORM_LOCK;
            if (!(alien->flags & 0x100) && damp_loc.alienplat == alien) sniper_forceout();
            break;
        case 45: BEGIN_COMPARE()
            dist = DISTANCE(&dampyloc, &alien->pos);
            APPLY_COMPARE(dist)
            break;
        case 191: {
                float delta[3];
                ival = *xcmdptr++;
                BEGIN_COMPARE()
                delta[0] = damp_loc.pos.x - alien->pos.x;
                delta[1] = damp_loc.pos.y - alien->pos.y;
                delta[2] = damp_loc.pos.z - alien->pos.z;
                if (ival & 128) ival ^= 128;
                else delta[ival] = fabs(delta[ival]);
                APPLY_COMPARE(delta[ival])
            }
            break;
        case 188: BEGIN_COMPARE()
            dist = DISTANCE2(&dampyloc, &alien->pos);
            APPLY_COMPARE(dist)
            break;
        case 225: GET_STATE()
            ival = damp_loc.standface ? 1 : 0;
            TEST_STATE(ival)
            break;
        case 96: {
                float maxy, maxx, miny, minx;
                READ_SCALAR(minx)
                READ_SCALAR(miny)
                READ_SCALAR(maxx)
                READ_SCALAR(maxy)
                GET_STATE()
                TEST_STATE(damp_loc.pos.x >= minx && damp_loc.pos.x <= maxx &&
                           damp_loc.pos.y >= miny && damp_loc.pos.y <= maxy)
            }
            break;
        case 103: {
                float maxz, maxy, maxx, minz, miny, minx;
                READ_SCALAR(minx)
                READ_SCALAR(miny)
                READ_SCALAR(minz)
                READ_SCALAR(maxx)
                READ_SCALAR(maxy)
                READ_SCALAR(maxz)
                GET_STATE()
                TEST_STATE(damp_loc.pos.x >= minx && damp_loc.pos.x <= maxx &&
                           damp_loc.pos.y >= miny && damp_loc.pos.y <= maxy &&
                           damp_loc.pos.z >= minz && damp_loc.pos.z <= maxz)
            }
            break;
        case 237: {
                float maxz, maxy, maxx, minz, miny, minx;
                READ_SCALAR(minx)
                READ_SCALAR(miny)
                READ_SCALAR(minz)
                READ_SCALAR(maxx)
                READ_SCALAR(maxy)
                READ_SCALAR(maxz)
                GET_STATE()
                TEST_STATE(alien->pos.x >= minx && alien->pos.x <= maxx &&
                           alien->pos.y >= miny && alien->pos.y <= maxy &&
                           alien->pos.z >= minz && alien->pos.z <= maxz)
            }
            break;
        case 238: operand = *xcmdptr++;
            BEGIN_COMPARE()
            if (operand == 0) xval = alien->pos.x;
            else if (operand == 1) xval = alien->pos.y;
            else xval = alien->pos.z;
            APPLY_COMPARE(xval)
            break;
        case 54: BEGIN_COMPARE()
            if (alien->status & 2) dist = DISTANCE2(&alien->homein, &alien->pos);
            else dist = DISTANCE(&alien->homein, &alien->pos);
            APPLY_COMPARE(dist)
            break;
        case 62: BEGIN_COMPARE()
            RELATIVE_ANGLE(dampyloc)
            if (dist > 180) dist = 360 - dist;
            APPLY_COMPARE(dist)
            break;
        case 234: BEGIN_COMPARE()
            RELATIVE_ANGLE(dampyloc)
            if (dist > 180) dist -= 360;
            APPLY_COMPARE(dist)
            break;
        case 46: GET_STATE()
            find_hide(alien);
            if (alien->action == 43) SET_STATE()
            else ELSE_STATE()
            break;
        case 197: GET_STATE()
            move_hide(alien);
            if (alien->action == 197) SET_STATE()
            else ELSE_STATE()
            break;
        case 221: curmaxid = *xcmdptr++;
            GET_STATE()
            find_jump_set(curmaxid, alien);
            if (alien->action == 221) SET_STATE()
            else ELSE_STATE()
            break;
        case 229: READ_SCALAR(fval)
            GET_STATE()
            find_jump_turngo(alien, fval);
            if (alien->action == 229) SET_STATE()
            else ELSE_STATE()
            break;
        case 49: count = *xcmdptr++;
            GET_STATE()
            no = 0;
            for (no = 0; no < count; no++) {
                alien_data *selected, *sub;
                int maxid = -1;
                for (sub = arena->alive_alien; sub; sub = sub->next) {
                    if (!sub->alive) continue;
                    if (sub->arena != arena) continue;
                    if (sub->commander != alien) continue;
                    if (sub->action != 30) continue;
                    if (ID(sub) > maxid) {
                        maxid = ID(sub);
                        selected = sub;
                    }
                }
                if (maxid >= 0) {
                    selected->commander = NULL;
                    selected->action = 0;
                } else SET_STATE() /* Missing links repeat the branch through the remaining iterations. */
            }
            break;
        case 65: READ_VARIABLE()
            READ_SCALAR(fval)
            vptr = get_var_ptr(alien, vtype, vnum);
            *vptr = fval;
            break;
        case 66: READ_VARIABLE()
            READ_SCALAR(fval)
            vptr = get_var_ptr(alien, vtype, vnum);
            *vptr += fval;
            break;
        case 216: READ_VARIABLE()
            READ_SCALAR(fval)
            vptr = get_var_ptr(alien, vtype, vnum);
            *vptr += fval * g_timing.g_frame_dt;
            break;
        case 182: READ_VARIABLE()
            ival = *xcmdptr++;
            vptr = get_var_ptr(alien, vtype, vnum);
            count = (int)*vptr;
            if (count >= 0 && count < ival) {
                for (curmaxid = 0; curmaxid < count; curmaxid++) /* Replay this offset before advancing. */
                    dptr = command_table + CMD_INT(xcmdptr);
                xcmdptr += 4;
                READ_STATE_TARGET()
                state_cmd = 12;
                SET_STATE()
            } else {
                for (curmaxid = 0; curmaxid < ival; curmaxid++)
                    dptr = command_table + CMD_INT(xcmdptr);
                xcmdptr += 4;
            }
            break;
        case 183: READ_VARIABLE()
            ival = *xcmdptr++;
            vptr = get_var_ptr(alien, vtype, vnum);
            count = (int)*vptr;
            if (count >= 0 && count < ival) {
                SELECT_STATE(count, ival)
                state_cmd = 252;
                SET_STATE()
            } else {
                for (curmaxid = 0; curmaxid < ival; curmaxid++) /* An invalid selection skips one word. */
                    dptr = command_table + CMD_INT(xcmdptr);
                xcmdptr += 4;
            }
            break;
        case 67: READ_VARIABLE()
            BEGIN_COMPARE()
            vptr = get_var_ptr(alien, vtype, vnum);
            APPLY_COMPARE(*vptr)
            break;
        case 68: READ_VARIABLE()
            fptr = get_flag_ptr(alien, vtype);
            *fptr |= 1 << (vnum & 31);
            break;
        case 69: READ_VARIABLE()
            fptr = get_flag_ptr(alien, vtype);
            *fptr &= ~(1 << (vnum & 31));
            break;
        case 70: READ_VARIABLE()
            fptr = get_flag_ptr(alien, vtype);
            *fptr ^= 1 << (vnum & 31);
            break;
        case 71: READ_VARIABLE()
            GET_STATE()
            fptr = get_flag_ptr(alien, vtype);
            TEST_STATE((*fptr & (1 << (vnum & 31))))
            break;
        case 72: READ_VARIABLE()
            GET_STATE()
            fptr = get_flag_ptr(alien, vtype);
            TEST_STATE(!(*fptr & (1 << (vnum & 31))))
            break;
        case 74: alien->gluePart = *xcmdptr++;
            alien->glueRef = *xcmdptr++;
            READ_NAME(whoname)
            {
                alien_data *next, *sub;
                for (sub = arena->alive_alien; sub; sub = next) {
                    next = sub->next;
                    if (!sub->alive) continue;
                    if (sub->arena != arena) continue;
                    sprintf(matchname, "%s_%d", (char *)sub->model, ID(sub));
                    if (strmatch(whoname, matchname)) {
                        alien->gluealien = sub;
                        alien->action = 74;
                        alien->commander = sub;
                    }
                }
            }
            break;
        case 75: alien->action = 0; break;
        case 76: READ_STATE_TARGET()
            if (state_ptr == command_table) state_ptr = NULL;
            alien->death_command = state_ptr;
            break;
        case 77: ival = *xcmdptr++;
            READ_NAME(whoname)
            sprintf(diagnostic_buffer, "%s:%d (%d,%d,%d,%d) \"%s\"", (char *)enemy,
                    ID(alien), (int)alien->pos.x, (int)alien->pos.y, (int)alien->pos.z,
                    (int)alien->vpn, whoname);
            if (!ival) debug_error(diagnostic_buffer);
            break;
        case 78: READ_SCALAR(xval)
            READ_SCALAR(yval)
            READ_SCALAR(zval)
            alien->homein.x = xval;
            alien->homein.y = yval;
            alien->homein.z = zval;
            alien->action = 78;
            alien->path = NULL;
            move_home_fix(alien);
            STUCK(alien).count = 0;
            STUCK(alien).total = 0;
            STUCK(alien).diff.x = STUCK(alien).diff.y = STUCK(alien).diff.z = 0;
            alien->status &= ~8;
            break;
        case 157: {
                alien_data *sub;
                int id;
                READ_NAME(whoname)
                READ_INT(id)
                READ_SCALAR(fval)
                for (sub = alien->arena->alive_alien; sub; sub = sub->next) {
                    if (!sub->alive || !strmatch(whoname, sub->model->ename)) continue;
                    if (id == -1 || ID(sub) == id) break;
                }
                if (!sub) break;
                xdiff = alien->pos.x - sub->pos.x;
                ydiff = alien->pos.y - sub->pos.y;
                zdiff = alien->pos.z - sub->pos.z;
                xval = xdiff*xdiff + ydiff*ydiff + zdiff*zdiff;
                if (xval <= 0) break;
                xval = fval / sqrt(xval);
                xdiff *= xval;
                ydiff *= xval;
                zdiff *= xval;
                alien->vel.x = xdiff;
                alien->vel.y = ydiff;
                alien->vel.z = zdiff;
                alien->path = NULL;
            }
            break;
        case 79: READ_SCALAR(xval)
            READ_SCALAR(yval)
            READ_SCALAR(zval)
            alien->pos.x = xval;
            alien->pos.y = yval;
            alien->pos.z = zval;
            break;
        case 80: READ_SCALAR(xval)
            READ_SCALAR(yval)
            READ_SCALAR(zval)
            sincosd(alien->vpn, &sinta, &costa);
            alien->vel.x += -xval * costa + -yval * sinta;
            alien->vel.y += -yval * costa + -xval * sinta;
            alien->vel.z += zval;
            break;
        case 248: ival = *xcmdptr++;
            READ_SCALAR(xval)
            if (!ival) {
                READ_SCALAR(yval)
                READ_SCALAR(zval)
                sincosd(alien->vpn, &sinta, &costa);
                if (damp_loc.sniper) sniper_forceout();
                if (damp_loc.animpri < 9 && damp_loc.anim != 800) {
                    xval *= g_timing.g_frame_dt;
                    yval *= g_timing.g_frame_dt;
                    damp_loc.anim = 901;
                    damp_loc.animpri = 9;
                    damp_loc.push_x += -xval*costa + -yval*sinta;
                    damp_loc.push_y += -yval*costa + -xval*sinta;
                    damp_loc.zvel += zval;
                    if (damp_loc.firing) {
                        damp_loc.firing = 0;
                        damp_chaingunsound(0);
                    }
                }
            } else {
                float length, dy, dx;
                READ_SCALAR(zval)
                dx = damp_loc.pos.x - alien->pos.x;
                dy = damp_loc.pos.y - alien->pos.y;
                length = sqrt(dx*dx + dy*dy);
                if (length) {
                    length = 1.0 / length;
                    dx *= length;
                    dy *= length;
                } else {
                    dx = 1;
                    dy = 0;
                }
                yval = xval * dy;
                xval *= dx;
                if (damp_loc.sniper) sniper_forceout();
                if (damp_loc.animpri < 9 && damp_loc.anim != 800) {
                    xval *= g_timing.g_frame_dt;
                    yval *= g_timing.g_frame_dt;
                    damp_loc.anim = 901;
                    damp_loc.animpri = 9;
                    damp_loc.push_x += xval;
                    damp_loc.push_y += yval;
                    damp_loc.zvel += zval;
                    if (damp_loc.firing) {
                        damp_loc.firing = 0;
                        damp_chaingunsound(0);
                    }
                }
            }
            break;
        case 189: ival = *xcmdptr++;
            if (ival == 0 || ival == 1) {
                float range, time, t1, t2, limit;
                READ_SCALAR(limit)
                if (!ival) READ_SCALAR(zdiff)
                else zdiff = damp_loc.pos.z;
                zdiff -= alien->pos.z;
                if (zdiff > 0.0) break;
                if (!solve_quadratic(alien->ginertia * -.5, alien->vel.z, -zdiff, &t1, &t2)) break;
                if (t1 > t2) time = t1;
                else time = t2;
                xdiff = damp_loc.pos.x - alien->pos.x;
                ydiff = damp_loc.pos.y - alien->pos.y;
                range = sqrt(xdiff*xdiff + ydiff*ydiff);
                zdiff = alien->ainertia * .5 * time + range/time;
                if (zdiff > limit) zdiff = limit;
                range = zdiff / range;
                xdiff *= range;
                ydiff *= range;
                alien->vel.x = xdiff;
                alien->vel.y = ydiff;
            }
            break;
        case 170: {
                Point3D motion;
                float factor;
                READ_SCALAR(factor)
                sincosd(damp_loc.vpn, &sinta, &costa);
                motion.x = (damp_loc.forward*costa + damp_loc.side*sinta)*30.0f*factor;
                motion.y = (-damp_loc.side*costa + damp_loc.forward*sinta)*30.0f*factor;
                motion.z = damp_loc.zvel*factor;
                alien->vel.x += motion.x;
                alien->vel.y += motion.y;
                alien->vel.z += motion.z;
            }
            break;
        case 187: READ_SCALAR(fval)
            READ_SCALAR(zval)
            zdiff = rndint(360);
            sincosd(zdiff, &xval, &yval);
            fval *= (rand()+16384)*(1.0/32768);
            xval *= fval;
            yval *= fval;
            zval *= (rand()+16384)*(1.0/32768);
            alien->vel.x += xval;
            alien->vel.y += yval;
            alien->vel.z += zval;
            break;
        case 93: READ_SCALAR(fval)
            READ_SCALAR(xval)
            READ_SCALAR(yval)
            READ_SCALAR(zval)
            xdiff = xval - alien->pos.x;
            ydiff = yval - alien->pos.y;
            zdiff = zval - alien->pos.z;
            dist = fabs(xdiff) + fabs(ydiff) + fabs(zdiff);
            if (dist <= 0) break;
            xdiff = xdiff/dist * fval;
            ydiff = ydiff/dist * fval;
            zdiff = zdiff/dist * fval;
            alien->vel.x += xdiff;
            alien->vel.y += ydiff;
            alien->vel.z += zdiff;
            break;
        case 81: curmaxid = *xcmdptr++;
            READ_VALUE(xval)
            if (curmaxid == 1) xval *= g_timing.g_frame_dt;
            sincosd(alien->hitAngle, &sinta, &costa);
            alien->vel.x += xval * costa;
            alien->vel.y += xval * sinta;
            break;
        case 83: no = *xcmdptr;
            if (no == 255) {
                no = *xcmdptr++;
                READ_SCALAR(fval)
                READ_SCALAR(fval2)
                if (fval > alien->scale) {
                    alien->scale *= 1.0 + g_timing.g_frame_dt * fval2;
                    if (alien->scale > fval) alien->scale = fval;
                } else if (fval < alien->scale) {
                    alien->scale *= 1.0 - g_timing.g_frame_dt * 0.5 * fval2;
                    if (alien->scale < fval) alien->scale = fval;
                }
            } else {
                READ_VALUE(alien->scale)
            }
            break;
        case 84: READ_VALUE(alien->flooroff)
            break;
        case 177: READ_VALUE(alien->hitrange)
            break;
        case 169: READ_VALUE(alien->rotation_radius)
            break;
        case 85: ival = *xcmdptr++;
            if (ival) {
                if (!(alien->flags & 64)) {
                    alien->flags |= 64;
                    alien->rotation[0] = alien->rmat[0];
                    alien->rotation[1] = alien->rmat[1];
                    alien->rotation[2] = alien->rmat[2];
                    alien->rotation[3] = alien->rmat[4];
                    alien->rotation[4] = alien->rmat[5];
                    alien->rotation[5] = alien->rmat[6];
                    alien->rotation[6] = alien->rmat[8];
                    alien->rotation[7] = alien->rmat[9];
                    alien->rotation[8] = alien->rmat[10];
                }
            } else alien->flags &= ~64;
            break;
        case 159: {
                Point3D point;
                ival = *xcmdptr++;
                if (!ival) {
                    point.x = alien->pos.x;
                    point.y = alien->pos.y;
                    point.z = alien->pos.z;
                } else if (ival == 1) {
                    Point3D offset;
                    READ_POINT(offset)
                    GenerateBLUPos(alien, &offset, &point);
                } else if (ival == 2) {
                    READ_POINT(point)
                }
                READ_SCALAR(xdiff)
                READ_SCALAR(ydiff)
                READ_SCALAR(zdiff)
                READ_NAME(whoname)
                READ_STATE_TARGET()
                gen_blit_alien(arena, point.x, point.y, point.z, xdiff, ydiff, zdiff, whoname, state_ptr);
            }
            break;
        case 161: {
                alien_data *sub;
                READ_SCALAR(xval)
                READ_SCALAR(yval)
                READ_SCALAR(zval)
                READ_NAME(whoname)
                READ_STATE_TARGET()
                if (strmatch(whoname, "SW_EWJ")) {
                    onoff = find_max_id(whoname, arena) + 1;
                    sub = gen_blit_alien(arena, xval, yval, zval, 6, 6, 6, whoname, state_ptr);
                } else if (strmatch(whoname, "BONEFLC")) {
                    onoff = find_max_id(whoname, arena) + 1;
                    sub = gen_blit_alien(arena, xval, yval, zval, 9, 9, 6, whoname, state_ptr);
                } else {
                    en = find_named_enemy(whoname);
                    if (en < 0) break;
                    onoff = find_max_id(whoname, arena) + 1;
                    sub = gen_alien(arena, xval, yval, zval, onoff, en, state_ptr, 0);
                }
                sub->flags = 0x2008a6; /* The spawn result is unchecked in the original. */
            }
            break;
        case 206: {
                alien_data *sub;
                Point3D point;
                float t, end, step;
                struct PathData *path;
                path = (struct PathData *)(command_table + CMD_INT(xcmdptr));
                xcmdptr += 4;
                READ_SCALAR(step)
                READ_NAME(whoname)
                READ_STATE_TARGET()
                en = find_named_enemy(whoname);
                if (en < 0) break;
                onoff = find_max_id(whoname, arena) + 1;
                end = path->keys[path->nkeys - 1].time;
                for (t = 0; t < end; t += step) {
                    tpath_get_point(path, t, &point);
                    sub = gen_alien(arena, point.x, point.y, point.z, onoff, en, state_ptr, 0);
                    sub->flags = 0x2008a6; /* The PC assumes every path spawn succeeds. */
                    onoff++;
                }
            }
            break;
        case 86: READ_SCALAR(xval)
            READ_SCALAR(yval)
            READ_SCALAR(zval)
            READ_NAME(whoname)
            READ_STATE_TARGET()
            en = find_named_enemy(whoname);
            if (en < 0) break;
            onoff = find_max_id(whoname, arena) + 1;
            gen_alien(arena, xval, yval, zval, onoff, en, state_ptr, 0);
            break;
        case 179: READ_NAME(whoname)
            READ_STATE_TARGET()
            en = find_named_enemy(whoname);
            if (en < 0) break;
            onoff = find_max_id(whoname, arena) + 1;
            alien->buddy = gen_alien(arena, alien->pos.x, alien->pos.y, alien->pos.z, onoff, en, state_ptr, 0);
            if (alien->buddy) alien->buddy->buddy = alien;
            break;
        case 180: ival = *xcmdptr++;
            if (ival) {
                READ_SCALAR(xdiff)
                READ_SCALAR(ydiff)
                READ_SCALAR(zdiff)
            }
            if (!alien->buddy) break;
            alien->pos = alien->buddy->pos;
            if (ival) {
                alien->pos.x += xdiff;
                alien->pos.y += ydiff;
                alien->pos.z += zdiff;
            }
            break;
        case 181: {
                int hp, maximum; /* Only supported display modes set hp and maximum. */
                ival = *xcmdptr++;
                switch (ival) {
                case 0:
                    ival = *xcmdptr++;
                    READ_INT(maximum)
                    hp = maximum - arena->bspvisdamage[(ival - 1) % 16]; /* Group zero precedes the array. */
                    break;
                case 1: {
                    float high, low;
                    ival = *xcmdptr++;
                    READ_SCALAR(low)
                    READ_SCALAR(high)
                    READ_INT(maximum)
                    hp = (high - arena->vars[ival]) / (high - low) * maximum;
                }
                }
                if (damp_loc.firing) {
                    if (hp > maximum) hp = maximum;
                    damp_loc.alienhealth_timer = 1;
                    damp_loc.alienhealth = &arena->control;
                    arena->control.alive = 1;
                    arena->control.hitpts = hp;
                    arena->control.max_hp = maximum;
                    if (arena->control.hitpts <= 0) damp_loc.alienhealth_timer = 0;
                }
            }
            break;
        case 156: {
                int ref;
                ref = *xcmdptr++;
                READ_NAME(whoname)
                READ_STATE_TARGET()
                en = find_named_enemy(whoname);
                if (en < 0) break;
                onoff = find_max_id(whoname, arena) + 1;
                gen_alien(arena, alien->refs[ref].x, alien->refs[ref].y, alien->refs[ref].z, onoff, en, state_ptr, 0);
            }
            break;
        case 230: {
                alien_data *sub;
                int id;
                READ_SCALAR(xval)
                READ_SCALAR(yval)
                READ_SCALAR(zval)
                READ_SCALAR(fval)
                READ_INT(id)
                READ_NAME(whoname)
                READ_STATE_TARGET()
                en = find_named_enemy(whoname);
                if (en < 0) break;
                if (id < 0) id = find_max_id(whoname, arena) + 1;
                sub = gen_alien(arena, xval, yval, zval, id, en, state_ptr, 0);
                if (!sub) break;
                sub->vpn = fval;
            }
            break;
        case 113: READ_SCALAR(xval)
            READ_SCALAR(yval)
            READ_SCALAR(zval)
            READ_NAME(whoname)
            READ_STATE_TARGET()
            en = find_named_enemy(whoname);
            if (en < 0) break;
            onoff = find_max_id(whoname, arena) + 1;
            sincosd(alien->vpn, &sinta, &costa);
            gen_alien(arena, alien->pos.x - xval * costa - yval * sinta,
                      alien->pos.y - yval * costa - xval * sinta,
                      alien->pos.z + zval, onoff, en, state_ptr, 0);
            break;
        case 149: {
                alien_data *sub;
                arena_struct *other;
                char *name;
                int id;
                READ_SCALAR(xval)
                READ_SCALAR(yval)
                READ_SCALAR(zval)
                READ_SCALAR(fval)
                READ_INT(id)
                READ_NAME(whoname)
                READ_NAME(name)
                other = find_arenaname(name);
                READ_STATE_TARGET()
                if (!other) break;
                en = find_named_enemy(whoname);
                if (en < 0) break;
                sub = find_door_alien(arena, other, en, id);
                if (sub) {
                    if (sub->arena != damp_loc.arena && sub->arena != damp_loc.arenashow) {
                        sub->newarena = sub->door.otherArena;
                        change_alien_arena(sub);
                    }
                    break;
                }
                sub = gen_alien(arena, xval, yval, zval, id, en, state_ptr, 1);
                sub->vpn = fval; /* The retail path uses the spawn result unchecked. */
                sub->door.otherArena = other;
                sub->flags = 0x1108000;
                sub->door.hideOpen = sub->door.hideClosed = 0;
                for (id = 0; id < sub->model->numobjs; id++) {
                    if (strmatch(sub->model->objlist[id].oname, "LOCK"))
                        sub->door.hideClosed |= 1 << id;
                    else if (sub->model->objlist[id].oname[0] == 'H' &&
                             sub->model->objlist[id].oname[1] == 'C')
                        sub->door.hideOpen |= 1 << id; /* The signed shift can reach bit 31 on PC. */
                }
            }
            break;
        case 150: READ_OFFSET(dptr)
            anim_resolve(&dptr);
            alien->script = dptr;
            READ_OFFSET(dptr)
            anim_resolve(&dptr);
            alien->command = dptr;
            break;
        case 151: {
                char *names[4];
                int i;
                for (i = 0; i < 4; i++) {
                    READ_NAME(names[i])
                    if (strmatch(names[i], "NONE")) names[i] = NULL;
                }
                alien->commands[1] = names[0];
                alien->commands[3] = names[1];
                alien->commands[0] = names[2];
                alien->commands[2] = names[3];
            }
            break;
        case 152: {
                int mask;
                READ_INT(mask)
                alien->target_flags &= 15;
                alien->target_flags |= mask & ~15;
            }
            break;
        case 153: READ_SCALAR(alien->door.radius)
            break;
        case 88: ival = *xcmdptr++;
            if (ival != 2) {
                alien->action = 88;
                alien->cmdopt = ival;
            } else {
                alien->action = 0;
                alien->speed = 0;
            }
            alien->path = NULL;
            break;
        case 90: {
                matdef *mat;
                int i;
                matdef **list;
                float value;
                READ_NAME(whoname)
                READ_SCALAR(value)
                list = enemy->matlkup;
                for (i = 0; i < enemy->nmats; i++) {
                    mat = *list;
                    if (strmatch(whoname, mat->name)) break;
                    list++;
                }
                if (i == enemy->nmats) break;
                texture_set_frame(mat, 0, value - 1);
            }
            break;
        case 133: {
                matdef *mat;
                int i;
                matdef **list;
                float value;
                int kind;
                READ_NAME(whoname)
                kind = *xcmdptr++;
                READ_SCALAR(value)
                list = alien->arena->matlkup;
                for (i = 0; i < alien->arena->nmats; i++) {
                    mat = *list;
                    if (strmatch(whoname, mat->name)) break;
                    list++;
                }
                if (i == alien->arena->nmats) break;
                if (!kind) value--;
                if (kind == 1) value *= g_timing.g_frame_dt;
                texture_set_frame(mat, kind, value);
            }
            break;
        case 97: ival = *xcmdptr++;
            if (ival) alien->flags &= ~128;
            else {
                alien->flags |= 128;
                alien->tilt = 0;
            }
            break;
        case 142: {
                float strength;
                byte mode, first, last;
                mode = *xcmdptr++;
                READ_NAME(whoname)
                first = *xcmdptr++;
                last = *xcmdptr++;
                READ_SCALAR(strength)
                FAN_Activate(mode, whoname, arena, first, last, strength);
            }
            break;
        case 143: READ_NAME(whoname)
            FAN_Deactivate(whoname, arena);
            break;
        case 144: {
                float speed;
                BoundBox box;
                byte mode, kind;
                READ_NAME(whoname)
                READ_POINT(box.min)
                READ_POINT(box.max)
                mode = *xcmdptr++;
                kind = *xcmdptr++;
                READ_SCALAR(speed)
                FAN_Create(whoname, arena, &box, mode, kind, speed);
            }
            break;
        case 190: ival = *xcmdptr++;
            READ_NAME(whoname)
            FAN_AffectsDamp(arena, whoname, ival);
            break;
        case 145: {
                float duration, value;
                READ_NAME(whoname)
                READ_SCALAR(value)
                READ_SCALAR(duration)
                FAN_SetStrength(whoname, arena, value, duration);
            }
            break;
        case 146: {
                float duration, speed;
                Point3D direction;
                float height;
                byte kind;
                kind = *xcmdptr++;
                READ_NAME(whoname)
                READ_SCALAR(height)
                READ_POINT(direction)
                READ_SCALAR(speed)
                READ_SCALAR(duration)
                FAN_ActivateConveyor(kind, whoname, arena, height, &direction, speed, duration);
            }
            break;
        case 147: READ_NAME(whoname)
            FAN_DeactivateConveyor(whoname, arena);
            break;
        case 148: {
                float duration, value;
                READ_NAME(whoname)
                READ_SCALAR(value)
                READ_SCALAR(duration)
                FAN_SetConveyorSpeed(whoname, arena, value, duration);
            }
            break;
        case 137: {
                float z, y, x;
                curmaxid = *xcmdptr++;
                READ_SCALAR(x)
                READ_SCALAR(y)
                READ_SCALAR(z)
                bsp_shatter(curmaxid, x, y, arena, z);
            }
            break;
        case 138: {
                float z, y, x;
                curmaxid = *xcmdptr++;
                READ_SCALAR(x)
                READ_SCALAR(y)
                READ_SCALAR(z)
                READ_POINT(bsphitpos)
                READ_POINT(bsphitdir)
                bsp_shatter(curmaxid, x, y, arena, z);
            }
            break;
        case 139: {
                float z, y, x;
                bsphitdir.x = bsphitdir.y = bsphitdir.z = 0;
                curmaxid = *xcmdptr++;
                READ_SCALAR(x)
                READ_SCALAR(y)
                READ_SCALAR(z)
                READ_POINT(bsphitpos)
                bsp_shatter(curmaxid, x, y, arena, z);
            }
            break;
        case 140: {
                short texture;
                curmaxid = *xcmdptr++;
                texture = CMD_SHORT(xcmdptr);
                xcmdptr += 2;
                bsp_setcolour(curmaxid, texture, arena);
            }
            break;
        case 172: {
                float size;
                Point3D offset, point;
                ival = *xcmdptr++;
                if (ival == 3) {
                    ival = *xcmdptr++;
                    point = alien->refs[ival];
                } else {
                    READ_POINT(point)
                    if (ival == 1) {
                        point.x += alien->pos.x;
                        point.y += alien->pos.y;
                        point.z += alien->pos.z;
                    } else if (ival == 2) {
                        offset = point;
                        GenerateBLUPos(alien, &offset, &point);
                    }
                }
                READ_SCALAR(size)
                make_explosion(arena, &point, size);
            }
            break;
        case 178: {
                float radius, damage;
                float size;
                Point3D offset, point;
                ival = *xcmdptr++;
                if (ival == 3) {
                    ival = *xcmdptr++;
                    point = alien->refs[ival];
                } else {
                    READ_POINT(point)
                    if (ival == 1) {
                        point.x += alien->pos.x;
                        point.y += alien->pos.y;
                        point.z += alien->pos.z;
                    } else if (ival == 2) {
                        offset = point;
                        GenerateBLUPos(alien, &offset, &point);
                    }
                }
                READ_SCALAR(size)
                READ_SCALAR(damage)
                READ_SCALAR(radius)
                ival = *xcmdptr++;
                make_explosion(arena, &point, size);
                damage_area(&point, damage, radius, 1, 0, ival, -5);
            }
            break;
        case 168: curmaxid = *xcmdptr++;
            ival = *xcmdptr++;
            curmaxid = (curmaxid - 1) % 16;
            arena->bspcolflg[curmaxid] = ival;
            if (ival & 128) {
                bsp_set_vis(curmaxid + 1, 2, arena->ntris, arena->tris);
                arena->bspvisoff2 |= 1 << (curmaxid + 1);
            }
            break;
        case 194: {
                byte first, last, before, after, mode, inverse;
                ival = *xcmdptr++;
                first = *xcmdptr++;
                last = *xcmdptr++;
                before = *xcmdptr++;
                after = *xcmdptr++;
                switch (ival) {
                case 4: inverse = 5; break;
                case 5: inverse = 4; break;
                case 2: inverse = 3; break;
                case 3: inverse = 2; break;
                case 0: inverse = 1; break;
                case 1: default: inverse = 0;
                }
                if (damp_loc.standface) {
                    curmaxid = damp_loc.standface->extra.flags >> 24;
                    if (curmaxid > 0 && first <= curmaxid && last >= curmaxid) {
                        int group;
                        for (group = first; group <= last; group++) {
                            if (group >= curmaxid - before && group <= curmaxid + after)
                                mode = inverse;
                            else
                                mode = ival;
                            switch (mode) {
                            case 4:
                                if (!(damp_loc.arena->bspvisoff1 & (1 << group))) {
                                    bsp_set_vis(group, mode, damp_loc.arena->ntris, damp_loc.arena->tris);
                                    damp_loc.arena->bspvisoff1 |= 1 << group;
                                }
                                break;
                            case 5:
                                if ((damp_loc.arena->bspvisoff1 & (1 << group))) {
                                    bsp_set_vis(group, mode, damp_loc.arena->ntris, damp_loc.arena->tris);
                                    damp_loc.arena->bspvisoff1 &= ~(1 << group);
                                }
                                break;
                            case 2:
                                if (!(damp_loc.arena->bspvisoff2 & (1 << group))) {
                                    bsp_set_vis(group, mode, damp_loc.arena->ntris, damp_loc.arena->tris);
                                    damp_loc.arena->bspvisoff2 |= 1 << group;
                                }
                                break;
                            case 3:
                                if ((damp_loc.arena->bspvisoff2 & (1 << group))) {
                                    bsp_set_vis(group, mode, damp_loc.arena->ntris, damp_loc.arena->tris);
                                    damp_loc.arena->bspvisoff2 &= ~(1 << group);
                                }
                                break;
                            case 0:
                                if (!(damp_loc.arena->bspvisoff2 & (1 << group)) || !(damp_loc.arena->bspvisoff1 & (1 << group))) {
                                    bsp_set_vis(group, mode, damp_loc.arena->ntris, damp_loc.arena->tris);
                                    damp_loc.arena->bspvisoff1 |= 1 << group;
                                    damp_loc.arena->bspvisoff2 |= (1 << group);
                                }
                                break;
                            case 1: default:
                                if ((damp_loc.arena->bspvisoff2 & (1 << group)) | (damp_loc.arena->bspvisoff1 & (1 << group))) {
                                    bsp_set_vis(group, mode, damp_loc.arena->ntris, damp_loc.arena->tris);
                                    damp_loc.arena->bspvisoff1 &= ~(1 << group);
                                    damp_loc.arena->bspvisoff2 &= ~(1 << group);
                                }
                            }
                        }
                    }
                }
                break;
            }
        case 98: curmaxid = *xcmdptr++;
            ival = *xcmdptr++;
            bsp_set_vis(curmaxid, ival, arena->ntris, arena->tris);
            switch (ival) {
            case 4:
                arena->bspvisoff1 |= 1 << curmaxid;
                break;
            case 5:
                arena->bspvisoff1 &= ~(1 << curmaxid);
                break;
            case 2:
                arena->bspvisoff2 |= (1 << curmaxid);
                break;
            case 3:
                arena->bspvisoff2 &= ~(1 << curmaxid);
                break;
            case 0:
                arena->bspvisoff1 |= 1 << curmaxid;
                arena->bspvisoff2 |= 1 << curmaxid;
                break;
            case 1: default:
                arena->bspvisoff1 &= ~(1 << curmaxid);
                arena->bspvisoff2 &= ~(1 << curmaxid);
            }
            break;
        case 162: {
                short damage;
                curmaxid = *xcmdptr++;
                damage = CMD_SHORT(xcmdptr);
                xcmdptr += 2;
                curmaxid = (curmaxid - 1) % 16;
                arena->bspvisdamage[curmaxid] = damage;
            }
            break;
        case 163: {
                float damage;
                curmaxid = *xcmdptr++;
                READ_COMPARE()
                GET_STATE()
                curmaxid = (curmaxid - 1) % 16;
                damage = arena->bspvisdamage[curmaxid];
                APPLY_COMPARE(damage)
            }
            break;
        case 99: {
                int command, flags;
                flags = *xcmdptr++;
                curmaxid = *xcmdptr++;
                READ_INT(command)
                curmaxid = (curmaxid - 1) % 16;
                arena->bspvisflg[curmaxid] = flags;
                arena->bspviscmd[curmaxid] = command;
            }
            break;
        case 100: READ_NAME(whoname)
            show_arenaname(whoname);
            break;
        case 223: READ_NAME(whoname)
            load_arenaname(whoname);
            break;
        case 111: READ_INT(alien->id)
            break;
        case 112: {
                arena_struct *dest;
                float yaw, z, y, x;
                READ_NAME(whoname)
                READ_SCALAR(x)
                READ_SCALAR(y)
                READ_SCALAR(z)
                READ_SCALAR(yaw)
                if (!*whoname) {
                    damp_loc.pos.x = x;
                    damp_loc.pos.y = y;
                    damp_loc.pos.z = z;
                    damp_loc.vpn = yaw;
                    damp_loc.lastloc = damp_loc.pos;
                    trav_damp_collide();
                    screen_flash_white(5, 1);
                } else {
                    dest = get_arena(whoname);
                    if (!dest) {
                        char message[100];
                        sprintf(message, "Teleport %s not found", whoname);
                        debug_error(message);
                        alien->cmdptr = NULL;
                        SCRIPT(alien).depth = 0;
                        TIMERS(alien)[SCRIPT(alien).depth] = 0;
                        return;
                    }
                    damp_loc.teleport.newarena = dest;
                    damp_loc.teleport.x = x;
                    damp_loc.teleport.y = y;
                    damp_loc.teleport.z = z;
                    damp_loc.teleport.vpn = yaw;
                }
            }
            break;
        case 173: {
                arena_struct *dest;
                float yaw, z, y, x;
                READ_NAME(whoname)
                if (!*whoname) {
                    READ_NAME(whoname)
                    READ_SCALAR(x)
                    READ_SCALAR(y)
                    READ_SCALAR(z)
                    READ_SCALAR(yaw)
                    dest = get_arena(whoname);
                    if (!dest) {
                        char message[100];
                        sprintf(message, "Teleport %s not found", whoname);
                        debug_error(message);
                        alien->cmdptr = NULL;
                        SCRIPT(alien).depth = 0;
                        TIMERS(alien)[SCRIPT(alien).depth] = 0;
                        return;
                    }
                    damp_loc.teleport.newarena = dest;
                    damp_loc.teleport.x = damp_loc.pos.x + x;
                    damp_loc.teleport.y = damp_loc.pos.y + y;
                    damp_loc.teleport.z = damp_loc.pos.z + z;
                    damp_loc.teleport.vpn = damp_loc.vpn + yaw;
                } else {
                    dest = get_arena(whoname);
                    if (!dest) {
                        char message[100];
                        sprintf(message, "Teleport %s not found", whoname);
                        debug_error(message);
                        alien->cmdptr = NULL;
                        SCRIPT(alien).depth = 0;
                        TIMERS(alien)[SCRIPT(alien).depth] = 0;
                        return;
                    }
                    damp_loc.teleport.newarena = dest;
                    damp_loc.teleport.x = damp_loc.pos.x;
                    damp_loc.teleport.y = damp_loc.pos.y;
                    damp_loc.teleport.z = damp_loc.pos.z;
                    damp_loc.teleport.vpn = damp_loc.vpn;
                }
            }
            break;
        case 114: GET_STATE()
            TEST_STATE(damp_loc.alienplat == alien)
            break;
        case 176: GET_STATE()
            TEST_STATE(alien->flags & 0x40000)
            break;
        case 171: GET_STATE()
            TEST_STATE(damp_loc.controlalien == alien)
            break;
        case 115: {
                float b, a;
                READ_SCALAR(a)
                READ_SCALAR(b)
                GET_STATE()
                TEST_STATE(alien_wall_ad(alien, a, b))
            }
            break;
        case 116: READ_INT(operand)
            alien->flags |= operand;
            break;
        case 117: READ_INT(operand)
            alien->flags &= ~operand;
            break;
        case 119: {
                alien_data *sub;
                int total;
                READ_NAME(whoname)
                BEGIN_COMPARE()
                total = 0;
                for (sub = arena->alive_alien; sub; sub = sub->next)
                    if (sub->alive && strmatch(whoname, sub->model->ename) && sub->hitpts > 0) total++;
                APPLY_COMPARE(total)
            }
            break;
        case 120: READ_SCALAR(alien->vpnz)
            break;
        case 121: {
                Point3D hit, to, from;
                float depth;
                READ_SCALAR(depth)
                GET_STATE()
                from = alien->pos;
                to = from;
                to.z -= depth;
                TEST_STATE(intersect_bsp(&from, &to, arena->nodes, arena->tris, arena->verts, &hit))
            }
            break;
        case 122: {
                float delta, angle, step;
                READ_SCALAR(step)
                READ_SCALAR(angle)
                delta = angle - alien->vpnz;
                while (delta < 0) delta += 360;
                while (delta > 360) delta -= 360;
                if (delta > 180) delta -= 360;
                step *= g_timing.g_frame_dt;
                if (delta > 0) {
                    if (step > delta) step = delta;
                    alien->vpnz += step;
                } else if (delta < 0) {
                    if (step > -delta) step = -delta;
                    alien->vpnz -= step;
                }
            }
            break;
        case 123: GET_STATE()
            TEST_STATE(alien->arena != damp_loc.arena)
            break;
        case 127: COMPARE_STATE(alien->hitpts)
            break;
        case 241: COMPARE_STATE(player.health)
            break;
        case 160: BEGIN_COMPARE()
            ang = alien->vpn;
            if (ang >= 360) ang = ang - (int)(ang * (1.0f / 360.0f)) * 360.0;
            else if (ang < 0) ang = ang + (int)((360.0f - ang) * (1.0f / 360.0f)) * 360.0;
            APPLY_COMPARE(ang)
            break;
        case 239: READ_POINT(alien->limitbox.min)
            READ_POINT(alien->limitbox.max)
            break;
        case 236: READ_SCALAR(xval)
            READ_SCALAR(yval)
            READ_SCALAR(zval)
            GET_STATE()
            TEST_STATE(!alien_floor_blu(alien, xval, yval, zval))
            break;
        case 192: {
                Point3D *normal;
                float limit;
                READ_SCALAR(xval)
                READ_SCALAR(yval)
                READ_SCALAR(zval)
                READ_SCALAR(limit)
                GET_STATE()
                normal = alien_floor_blu(alien, xval, yval, zval);
                TEST_STATE(!normal || limit > fabs(normal->z))
            }
            break;
        case 232: ival = *xcmdptr++;
            GET_STATE()
            TEST_STATE(ival == GAME_STATE.effects_detail)
            break;
        case 228: no = *xcmdptr;
            if (!no) {
                no = *xcmdptr++;
                no = *xcmdptr++;
                if (!no) alien->buddy = NULL;
            } else {
                alien_data *second, *first;
                READ_NAME(whoname)
                for (first = arena->alive_alien; first; first = first->next) {
                    if (!first->alive) continue;
                    if (!strmatch(whoname, first->model->ename)) continue;
                    if (first->buddy) continue;
                    for (second = first->next; second; second = second->next) {
                        if (!strmatch(whoname, second->model->ename)) continue;
                        if (second->buddy) continue;
                        dist = DISTANCESQ(&first->pos, &second->pos);
                        if (dist < 10000) {
                            first->buddy = second;
                            second->buddy = first;
                            break;
                        }
                    }
                }
            }
            break;
        case 227: {
                float delta, other, angle;
                alien_data *buddy;
                byte *move, *close;
                READ_OFFSET(close)
                READ_OFFSET(move)
                buddy = alien->buddy;
                if (!buddy) break;
                angle = atand2pos(alien->pos.y - dampyloc.y, alien->pos.x - dampyloc.x);
                other = atand2pos(buddy->pos.y - dampyloc.y, buddy->pos.x - dampyloc.x);
                delta = other - angle;
                if (delta > 180) delta -= 360;
                if (delta < -180) delta += 360;
                if (fabs(delta) > 120.0) break;
                if (fabs(delta) < 45.0) {
                    if (damp_visible(alien, 32, 10) && alien_floor_blu(alien, -42, 0, 0) &&
                        !alien_wall_ad(alien, 0, 42)) {
                        state_ptr = close;
                        ENTER_STATE(state_ptr)
                        break;
                    }
                }
                if (delta > 0) angle += 60;
                else angle -= 60;
                dist = 20;
                sincosd(angle, &sinta, &costa);
                alien->homein.x = alien->pos.x + dist * costa;
                alien->homein.y = alien->pos.y + dist * sinta;
                alien->homein.z = dampyloc.z + alien->flooroff;
                alien->action = 43;
                alien->path = NULL;
                move_home_fix(alien);
                STUCK(alien).count = 0;
                STUCK(alien).total = 0;
                STUCK(alien).diff.x = STUCK(alien).diff.y = STUCK(alien).diff.z = 0;
                alien->status &= ~8;
                state_ptr = move;
                ENTER_STATE(state_ptr)
            }
            break;
        case 158: {
                int hit;
                byte *state;
                int flags;
                unsigned short damage;
                curmaxid = *xcmdptr++;
                damage = CMD_USHORT(xcmdptr);
                xcmdptr += 2;
                READ_INT(flags)
                if (flags & 2) READ_OFFSET(state)
                hit = Alien_CheckTouchDamage(alien, curmaxid, damage, flags);
                if (!alien->hitpts) return;
                if (hit && (flags & 2)) {
                    state_ptr = state;
                    ENTER_STATE(state_ptr)
                }
            }
            break;
        case 210: READ_VALUE(alien->touchscale)
            break;
        case 226: READ_POINT(alien->origin)
            READ_SCALAR(alien->pendulum.speed)
            READ_SCALAR(alien->pendulum.accel)
            alien->pendulum.targetYaw = alien->vpn;
            alien->flags |= 0x400000;
            alien->pendulum.length = alien->origin.z - alien->pos.z;
            break;
        case 224: ival = *xcmdptr++;
            if (ival) {
                struct hotspot_struct *hot;
                int left;
                float speed, yaw;
                READ_SCALAR(yaw)
                READ_SCALAR(speed)
                for (left = damp_loc.arena->nhot, hot = damp_loc.arena->hotlist; left > 0; left--, hot++) {
                    if (hot->type == 9) {
                        if (damp_loc.pos.x < hot->area.min.x || damp_loc.pos.x > hot->area.max.x ||
                            damp_loc.pos.y < hot->area.min.y || damp_loc.pos.y > hot->area.max.y ||
                            damp_loc.pos.z < hot->area.min.z || damp_loc.pos.z > hot->area.max.z) continue;
                        damp_loc.wind_zone = 1;
                        if (damp_loc.sliding || STAND_PLANE) {
                            sliding_init();
                            damp_loc.vpn = yaw;
                            sincosd(damp_loc.vpn, &sinta, &costa);
                            update_slide_speed(costa * speed, sinta * speed);
                        } else damp_loc.zvel -= g_timing.g_frame_dt * 128.0;
                        break;
                    }
                }
            } else {
                damp_loc.sliding = 0;
                damp_loc.animpri = 0;
            }
            break;
        case 222: COMPARE_STATE(opcount)
            break;
        case 220: {
                float z, y, x;
                READ_SCALAR(x)
                READ_SCALAR(y)
                READ_SCALAR(z)
                alien_target_place(alien, x, y, z);
            }
            break;
        case 219: {
                float b, a;
                READ_SCALAR(a)
                READ_SCALAR(b)
                GET_STATE()
                ival = alien_target_fire(alien, a, b);
                TEST_STATE(ival)
            }
            break;
        case 217: {
                int amount, kind;
                kind = *xcmdptr++;
                READ_INT(amount)
                if (kind == 1) damp_loc.stats.numheadkills += amount;
            }
            break;
        case 215: READ_VALUE(fval)
            no = (int)fval;
            if (damp_loc.flashlut < no) damp_loc.flashlut = no;
            break;
        case 213: BEGIN_COMPARE()
            if (!alien->buddy) dist = 0;
            else {
                dist = DISTANCE(&alien->buddy->pos, &alien->pos);
                if (dist <= 1.0) dist = 1;
            }
            APPLY_COMPARE(dist)
            break;
        case 214: BEGIN_COMPARE()
            if (!alien->buddy) dist = 0;
            else {
                RELATIVE_ANGLE(alien->buddy->pos)
                if (dist > 180) dist -= 360;
            }
            APPLY_COMPARE(dist)
            break;
        case 211: alien->vel.x = alien->vel.y = alien->vel.z = 0; break;
        case 209: GET_STATE()
            TEST_STATE(damp_loc.alienplat == alien && damp_loc.firing && damp_loc.pos.z <= damp_loc.collis.alplatheight)
            break;
        case 208: READ_NAME(whoname)
            GET_STATE()
            curmaxid = ALIEN_FindPartN(alien, whoname);
            if (curmaxid >= 0 && (alien->objhideflags & (1 << curmaxid))) {
                SET_STATE()
                alien->hitPart = 0;
            } else ELSE_STATE()
            break;
        case 207: {
                float angle, rate;
                READ_SCALAR(rate)
                READ_SCALAR(angle)
                no = *xcmdptr;
                if (no == 255) no = *xcmdptr++;
                else GET_STATE()
                alien->vpn = TurnToAngle(angle, alien->vpn, rate * g_timing.g_frame_dt);
                if (no != 255) TEST_STATE(alien->vpn == angle)
                if (alien->vpn < 0.0) {
                    while (alien->vpn < 0) alien->vpn += 360.0;
                } else {
                    while (alien->vpn >= 360.0) alien->vpn -= 360.0;
                }
            }
            break;
        case 205: alien->hitFlags = *xcmdptr++;
            break;
        case 204: bounce_alien(alien);
            break;
        case 203: no = *xcmdptr++;
            if (no == 1) READ_SCALAR(fval)
            else fval = 0;
            angle_to_me_alien(alien, no, fval);
            break;
        case 202: GAME_STATE.backdraw = *(signed char *)xcmdptr++;
            break;
        case 247: ival = *xcmdptr++;
            READ_NAME(whoname)
            READ_SCALAR(xval)
            GenerateMessage(whoname, ival, xval);
            break;
        case 200: {
                float length, dz, dy, dx, step;
                READ_SCALAR(step)
                READ_SCALAR(xval)
                READ_SCALAR(yval)
                READ_SCALAR(zval)
                GET_STATE()
                dx = xval - alien->pos.x;
                dy = yval - alien->pos.y;
                dz = zval - alien->pos.z;
                if (alien->flags & 2) length = fabs(dx) + fabs(dy);
                else length = fabs(dx) + fabs(dy) + fabs(dz);
                if (length <= 0.1) length = 0.1;
                step *= g_timing.g_frame_dt;
                if (dx > 0) {
                    alien->push.x = step * dx / length;
                    if (alien->push.x > dx) alien->push.x = dx;
                    alien->push.x /= g_timing.g_frame_dt;
                } else if (dx < 0) {
                    alien->push.x = step * dx / length;
                    if (alien->push.x < dx) alien->push.x = dx;
                    alien->push.x /= g_timing.g_frame_dt;
                }
                if (dy > 0) {
                    alien->push.y = step * dy / length;
                    if (alien->push.y > dy) alien->push.y = dy;
                    alien->push.y /= g_timing.g_frame_dt;
                } else if (dy < 0) {
                    alien->push.y = step * dy / length;
                    if (alien->push.y < dy) alien->push.y = dy;
                    alien->push.y /= g_timing.g_frame_dt;
                }
                if (!(alien->flags & 2)) {
                    if (dz > 0) {
                        alien->push.z = step * dz / length;
                        if (alien->push.z > dz) alien->push.z = dz;
                        alien->push.z /= g_timing.g_frame_dt;
                    } else if (dz < 0) {
                        alien->push.z = step * dz / length;
                        if (alien->push.z < dz) alien->push.z = dz;
                        alien->push.z /= g_timing.g_frame_dt;
                    }
                }
                TEST_STATE(length < 0.5)
            }
            break;
        case 199: READ_VALUE(alien->pathleftoff)
            break;
        case 196: READ_VALUE(damp_loc.arena->normalzang)
            return; /* The pitch opcode returns from the interpreter. */
        case 242: ival = *xcmdptr++;
            if (ival) {
                alien->linecolour = 1;
                alien->lineflags = 255;
                READ_POINT(alien->line[0][0])
                READ_POINT(alien->line[0][1])
                READ_POINT(alien->line[1][0])
                READ_POINT(alien->line[1][1])
            } else alien->lineflags = 0;
            break;
        case 243: curmaxid = *xcmdptr++;
            dist = CMD_USHORT(xcmdptr);
            xcmdptr += 2;
            GET_STATE()
            TEST_STATE(damp_visible_loc(&alien->refs[curmaxid], dist))
            break;
        case 7: case 30: case 141:
        default: {
            char mess[100];
            sprintf(mess, "%s %s Unknown command opcode %d %lx", (char *)arena, (char *)alien->model, op, (unsigned long)(xcmdptr-command_table));
            debug_error(mess);
            STOP_SCRIPT(alien)
        }
        }
    }
    alien->hitPart = 0;
}

#undef TIMER_STATE
#undef WEIGHTED_STATE
#undef RANDOM_STATE
#undef SELECT_STATE
#undef READ_STATE_TARGET
#undef NORMALIZE_HEADING
#undef READ_VARIABLE
#undef READ_INT
#undef READ_POINT
#undef RELATIVE_ANGLE
#undef COMPARE_STATE
#undef BEGIN_COMPARE
#undef READ_NAME
#undef APPLY_COMPARE
#undef READ_COMPARE
#undef READ_SCALAR
#undef TEST_STATE
#undef ELSE_STATE
#undef SET_STATE
#undef PUSH_STATE
#undef ENTER_STATE
#undef STATE_ERROR
#undef GET_STATE
#undef READ_OFFSET
#undef READ_VALUE
#undef STOP_SCRIPT

int alien_cyl_bsp_coll(Point3D *start, Point3D *end, Point3D *cyl, Point3D *finalpos,
                       int slides, BspNode *root, Triangle *tris, Point3D *verts, float hitvalue)
{
    return intersect_bsp(start, end, root, tris, verts, finalpos) ? 1 : 0;
}

#define GOAL(a) a->homein
#define WAY(a) a->homein2
#define DIRECT(a) (WAY(a).x == GOAL(a).x && WAY(a).y == GOAL(a).y && WAY(a).z == GOAL(a).z)
#define COLLIDES(p,q) alien_cyl_bsp_coll(&(p), &(q), &cyl, &hit, 0, arena->nodes, arena->tris, arena->verts, 0)
#define CLEAR_DIFF(a) STUCK(a).diff.x = STUCK(a).diff.y = STUCK(a).diff.z = 0


void move_home_fix(alien_data *a)
{
    Point3D start, end, mid, hit, cyl;
    float dx, dy, angle, dist, s, c, offset, side;
    arena_struct *arena;

    WAY(a) = GOAL(a);
    start = a->pos;
    end = GOAL(a);
    start.z += 8;
    end.z += 8;
    arena = a->arena;
    cyl.x = (a->bbox.max.x - a->bbox.min.x) * .25;
    cyl.y = (a->bbox.max.y - a->bbox.min.y) * .25;
    cyl.z = fabs(a->bbox.max.z - a->pos.z) * .5;
    if (!COLLIDES(start, end)) return;
    dx = end.x - start.x;
    dy = end.y - start.y;
    angle = atand2pos(dy, dx);
    dist = DISTANCE(&start, &end);
    sincosd(angle, &s, &c);
    for (offset = .1; offset <= 1.2; offset += .1) {
        for (side = -1; side <= 1; side += 2) {
            mid.x = offset * side * s * dist + (start.x + end.x) * .5f;
            mid.y = (start.y + end.y) * .5f + offset * side * c * dist;
            mid.z = (start.z + end.z) * .5f;
            if (!COLLIDES(start, mid) && !COLLIDES(mid, end)) {
                WAY(a) = mid;
                return;
            }
        }
    }
}


void move_home_stuck_fix(alien_data *a)
{
    Point3D start, end, mid, hit, cyl;
    float dx, dy, angle, dist, s, c, offset;
    arena_struct *arena;
    int direct, pass, side;

    direct = DIRECT(a);
    if (!direct) {
        WAY(a) = GOAL(a);
        STUCK(a).total = 0;
        CLEAR_DIFF(a);
        a->status &= ~8;
        return;
    }
    start = a->pos;
    end = GOAL(a);
    start.z += 8;
    end.z += 8;
    arena = a->arena;
    cyl.x = (a->bbox.max.x - a->bbox.min.x) * .25;
    cyl.y = (a->bbox.max.y - a->bbox.min.y) * .25;
    cyl.z = fabs(a->bbox.max.z - a->pos.z) * .5;
    dx = end.x - start.x;
    dy = end.y - start.y;
    angle = atand2pos(dy, dx);
    dist = DISTANCE(&start, &end);
    sincosd(angle, &s, &c);
    /* The original steps by two, so the pass == 1 path is unreachable. Preserve the loop step. */
    for (pass = 0; pass < 3; pass += 2) {
        for (offset = .1; offset <= 2.0; offset += .3) {
            for (side = -1; side <= 1; side += 2) {
                if (pass == 0) {
                    mid.x = side * offset * s * dist + (start.x * .25 + end.x * .75);
                    mid.y = start.y * .25 + end.y * .75 + side * offset * c * dist;
                    mid.z = start.z * .25 + end.z * .75;
                } else if (pass == 1) {
                    mid.x = side * offset * s * dist + (start.x * .75 + end.x * .25);
                    mid.y = start.y * .75 + end.y * .25 + side * offset * c * dist;
                    mid.z = start.z * .75 + end.z * .25;
                } else {
                    mid.x = side * offset * s * dist + start.x;
                    mid.y = side * offset * c * dist + start.y;
                    mid.z = start.z;
                }
                if (!COLLIDES(start, mid) && !COLLIDES(mid, end)) {
                    WAY(a) = mid;
                    return;
                }
            }
        }
    }
}

void thome_turn2(alien_data *a, Point3D *home, float *angle);
#define PUSH(a) STUCK(a).push
#define STOP_HOME(a) { \
    a->action = 0; a->speed = 0; \
    STUCK(a).count = 0; STUCK(a).total = 0; CLEAR_DIFF(a); (a)->status &= ~8; \
}

#define HOME_SPEED(a,angle,limit) \
    limit = a->maxspeed; \
    if (fabs(angle) > 80.0) limit *= .5; \
    if (a->speed < limit) { \
        a->speed += a->accel * SECONDS; \
        if (a->speed > limit) a->speed = limit; \
    } else if (a->speed > limit) { \
        a->speed -= a->decel * SECONDS; \
        if (a->speed < limit) a->speed = limit; \
    }

#define CHECK_STUCK(a,frames) \
    if (((a)->status & 1) && a->speed > 2) { \
        if (STUCK(a).total > frames) { \
            if (fabs(STUCK(a).diff.x) + fabs(STUCK(a).diff.y) + fabs(STUCK(a).diff.z) < a->speed * .5) \
                (a)->status |= 8; \
            else { STUCK(a).total = 0; CLEAR_DIFF(a); } \
        } else { \
            STUCK(a).diff.x += a->pos.x - a->lastpos.x; \
            STUCK(a).diff.y += a->pos.y - a->lastpos.y; \
            STUCK(a).diff.z += a->pos.z - a->lastpos.z; \
            STUCK(a).total += TICKS; \
        } \
    } else { STUCK(a).count = 0; STUCK(a).total = 0; CLEAR_DIFF(a); }

#define CORRECT_AXIS(a,axis,step) \
    if (a->pos.axis + PUSH(a).axis * SECONDS > WAY(a).axis + step * SECONDS) PUSH(a).axis -= step; \
    else if (a->pos.axis + PUSH(a).axis * SECONDS < WAY(a).axis - step * SECONDS) PUSH(a).axis += step


void homeinxy(alien_data *a)
{
    float s, c, angle, limit, step;
    int direct = DIRECT(a);
    if (fabs(WAY(a).x - a->pos.x) + fabs(WAY(a).y - a->pos.y) < 5.0) {
        if (direct) {
            STOP_HOME(a);
            return;
        }
        WAY(a) = GOAL(a);
    }
    thome_turn2(a, &WAY(a), &angle);
    HOME_SPEED(a, angle, limit);
    sincosd(a->vpn, &s, &c);
    if (a->action == 43) {
        if (a->status & 1) {
            a->status |= 8;
            STUCK(a).total = 30;
        } else {
            STUCK(a).count = 0;
            STUCK(a).total = 0;
            CLEAR_DIFF(a);
        }
    } else if (a->action == 197) {
        CHECK_STUCK(a, 8);
    } else {
        CHECK_STUCK(a, 15);
    }
    PUSH(a).x += a->speed * c;
    PUSH(a).y += a->speed * s;
    step = a->speed * .01;
    CORRECT_AXIS(a, x, step);
    CORRECT_AXIS(a, y, step);
}

#define CLAMP_DELTA(step,delta) \
    if (delta > 0 && step > delta) step = delta; \
    if (delta < 0 && step < delta) step = delta


void homeinxyz(alien_data *a)
{
    float s, c, height, dist, vertical, limit, step, angle;
    int direct = DIRECT(a);
    if (!(a->flags & 0x10000) &&
        fabs(WAY(a).x - a->pos.x) + fabs(WAY(a).y - a->pos.y) > 3.0)
        thome_turn2(a, &WAY(a), &angle);
    else angle = 0;
    HOME_SPEED(a, angle, limit);
    if (a->flags & 0x10000) {
        float dx, dy, dz, x, y, z;
        dx = WAY(a).x - a->pos.x;
        dy = WAY(a).y - a->pos.y;
        dz = WAY(a).z - a->pos.z;
        dist = fabs(dx) + fabs(dy) + fabs(dz);
        if (dist < 1) {
            if (direct) {
                a->pos = WAY(a);
                STOP_HOME(a);
                return;
            }
            WAY(a) = GOAL(a);
        }
        x = a->speed * SECONDS * dx / dist;
        y = a->speed * SECONDS * dy / dist;
        z = a->speed * SECONDS * dz / dist;
        CLAMP_DELTA(x, dx);
        CLAMP_DELTA(y, dy);
        CLAMP_DELTA(z, dz);
        PUSH(a).x += x / SECONDS;
        PUSH(a).y += y / SECONDS;
        PUSH(a).z += z / SECONDS;
    } else {
        sincosd(a->vpn, &s, &c);
        dist = DISTANCE2(&WAY(a), &a->pos);
        height = fabs(WAY(a).z - a->pos.z);
        if (dist + height > 0) vertical = height / (dist + height);
        else vertical = 0;
        s *= 1 - vertical;
        c *= 1 - vertical;
        if (WAY(a).z < a->pos.z) vertical = -vertical;
        CHECK_STUCK(a, 15);
        PUSH(a).x += a->speed * c;
        PUSH(a).y += a->speed * s;
        PUSH(a).z += a->speed * vertical;
        dist = DISTANCE2(&WAY(a), &a->pos);
        height = fabs(WAY(a).z - a->pos.z);
        if (dist < 4 && height < 3) {
            if (direct) STOP_HOME(a)
            else WAY(a) = GOAL(a);
        }
        step = a->speed * .01;
        CORRECT_AXIS(a, x, step);
        CORRECT_AXIS(a, y, step);
        CORRECT_AXIS(a, z, step);
    }
}

float dampyvpn;
Point3D dampyloc;
alien_data scratch_object;

void thome_turn(alien_data *a, Point3D *home);
void thome_weak(alien_data *a, Point3D *home);
void make_xform_deg_xzs(float angx, float angz, float scale, float tx, float ty, float tz, float *mat);
int hit_vec_bbox_2(Point3D *p1, Point3D *p2, BoundBox *box, Point3D *inter, Point3D *slide);

#define DURATION(a) ((a)->duration)
#define ELAPSED(a) ((a)->elapsed)
#define LIMIT_MOVE(v,step) if (v > step) v = step; else if (v < -step) v = -step


void toper_alien(alien_data *a)
{
    float dx;
    Point3D *ref;
    float dz, c, cz, sz, step, dy, s, limit;
    float matrix[12];
    Point3D from, to, point;
    int i;
    alien_data *other, *part;
    arena_struct *arena;
    int lost;
    /* The positive countdown can cross zero. The action switch below has no timeout-expiry dispatch. */
    if (!a->commander && a->timeout > 0) a->timeout -= TICKS;
    switch (a->action) {
    case 1:
        if (a->commander) {
            sincosd(a->commander->vpn, &s, &c);
            GOAL(a).x = a->commander->pos.x - WAY(a).y*c + WAY(a).x*s;
            GOAL(a).y = a->commander->pos.y - WAY(a).y*s - WAY(a).x*c;
            GOAL(a).z = a->commander->pos.z + WAY(a).z;
            dx = GOAL(a).x - a->pos.x;
            dy = GOAL(a).y - a->pos.y;
            dz = GOAL(a).z - a->pos.z;
            if (dx*dx + dy*dy + dz*dz < (a->maxspeed*SECONDS) * (a->maxspeed*SECONDS)) {
                a->pos = GOAL(a);
                if (a->vpn < a->commander->vpn) {
                    a->vpn += SECONDS*180;
                    if (a->vpn > a->commander->vpn) a->vpn = a->commander->vpn;
                } else if (a->vpn > a->commander->vpn) {
                    a->vpn -= SECONDS*180;
                    if (a->vpn < a->commander->vpn) a->vpn = a->commander->vpn;
                }
                break;
            }
            thome_turn(a, &GOAL(a));
            sincosd(a->vpn, &s, &c);
            PUSH(a).x += a->maxspeed * c;
            PUSH(a).y += a->maxspeed * s;
            if (GOAL(a).z - g_timing.dt_ticks >= a->pos.z)
                PUSH(a).z += g_timing.dt_ticks;
            else if (GOAL(a).z + g_timing.dt_ticks <= a->pos.z)
                PUSH(a).z -= g_timing.dt_ticks;
            else PUSH(a).z = GOAL(a).z - a->pos.z;
        } else a->action = 0;
        break;
    case 6:
        point = dampyloc;
        point.z += 8;
        thome_weak(a, &point);
        break;
    case 15:
        if (damp_loc.arena != a->arena) break;
        if (!(damp_loc.gametimer & 31))
            SOUND_Start3DDup(NULL, traverse_sounds.alarm_sample, 0x1000e, &a->pos, NULL, NULL, 32767, 1, 50);
        damp_loc.alerting = 10;
        break;
    case 30:
        lost = !a->commander || !a->commander->alive;
        for (i = 0; i < ID(a) && !lost; i++) {
            for (other = a->arena->alive_alien; other; other = other->next)
                if (other->alive && other->commander == a->commander && ID(other) == i) break;
            if (!other) lost = 1;
        }
        if (lost) {
            a->commander = NULL;
            a->action = 0;
            break;
        }
        if (a->id == 0) {
            other = a->commander;
            ref = &other->model->refs[0];
            for (i = 0; ; i++) {
                for (part = a->arena->alive_alien; part; part = part->next)
                    if (part->alive && part->commander == a->commander && ID(part) == i) break;
                if (!part) break;
                part->vpn = a->commander->vpn + i*90;
                part->last_vpn = part->vpn;
                make_xform_deg_xzs(other->tilt, other->vpn, other->scale, 0, 0, 0, matrix);
                transformPoint(matrix, ref, &from);
                make_xform_deg_xzs(part->tilt, part->vpn, part->scale, 0, 0, 0, matrix);
                transformPoint(matrix, &part->model->refs[0], &to);
                point.x = other->pos.x + from.x - to.x;
                point.y = other->pos.y + from.y - to.y;
                point.z = other->pos.z + from.z - to.z;
                part->pos = point;
                other = part;
                ref = &other->model->refs[1];
            }
        }
        break;
    case 43:
    case 78:
    case 197: {
        float old = a->vpn;
        if (a->flags & 2) homeinxy(a);
        else homeinxyz(a);
        if (a->action && (a->status & 8) && fabs(a->vpn - old) < 3.0) {
            STUCK(a).count++;
            if (a->action == 197) {
                a->action = 0;
                a->speed = 0;
            } else if (STUCK(a).count > 2) {
                if (a->action == 78) {
                    step = a->speed * SECONDS;
                    dx = WAY(a).x - a->pos.x;
                    dy = WAY(a).y - a->pos.y;
                    dz = WAY(a).z - a->pos.z;
                    LIMIT_MOVE(dx, step);
                    LIMIT_MOVE(dy, step);
                    LIMIT_MOVE(dz, step);
                    a->pos.x += dx;
                    a->pos.y += dy;
                    a->pos.z += dz;
                } else {
                    a->action = 0;
                    a->speed = 0;
                }
            } else {
                move_home_stuck_fix(a);
                STUCK(a).count++;
            }
        }
        break;
    }
    case 61: {
        Point3D old, hit;
        BoundBox box;
        sincosd(a->vpn, &s, &c);
        sincosd(a->vpnz, &sz, &cz);
        old = a->pos;
        a->pos.x += a->speed * SECONDS * c * cz;
        a->pos.y += a->speed * SECONDS * s * cz;
        a->pos.z += a->speed * SECONDS * sz;
        DURATION(a) -= SECONDS;
        if (DURATION(a) <= 0) {
            destroy_alien1(a);
            break;
        }
        arena = a->arena;
        if (intersect_bsp(&a->pos, &old, arena->nodes, arena->tris, arena->verts, &hit)) {
            a->pos = hit;
            destroy_alien1(a);
            break;
        }
        box = damp_loc.bbox;
        box.min.x += -1;
        box.max.x += 1;
        box.min.y += -1;
        box.max.y += 1;
        if (hit_vec_bbox_2(&a->pos, &old, &box, &hit, NULL)) {
            a->status |= 4;
            a->pos = hit;
        } else a->status &= ~4;
        break;
    }
    case 74:
        other = a->gluealien;
        if (!other || !other->alive || !other->hitpts) {
            a->action = 0;
            break;
        }
        to = a->refs[a->gluePart];
        from = other->refs[a->glueRef];
        point.x = from.x + a->pos.x - to.x;
        point.y = from.y + a->pos.y - to.y;
        point.z = from.z + a->pos.z - to.z;
        a->pos = point;
        a->vpn = other->vpn;
        a->vpnz = other->vpnz;
        break;
    case 88:
        if (a->cmdopt) limit = a->maxspeed;
        else limit = 0;
        if (a->speed < limit) {
            a->speed += a->accel * SECONDS;
            if (a->speed > limit) a->speed = limit;
        } else if (a->speed > limit) {
            a->speed -= a->decel * SECONDS;
            if (a->speed < limit) a->speed = limit;
        }
        if (a->flags & 2) {
            sincosd(a->vpn, &s, &c);
            PUSH(a).x += a->speed * c;
            PUSH(a).y += a->speed * s;
        } else {
            sincosd(a->vpn, &s, &c);
            sincosd(a->vpnz, &sz, &cz);
            PUSH(a).x += a->speed * c * cz;
            PUSH(a).y += a->speed * s * cz;
            PUSH(a).z += a->speed * sz;
        }
        if (!a->cmdopt && a->speed == limit) a->action = 0;
        else if (fabs(PUSH(a).x) + fabs(PUSH(a).y) + fabs(PUSH(a).z) > 1 &&
                 fabs(a->pos.x - a->lastpos.x) +
                 fabs(a->pos.y - a->lastpos.y) +
                 fabs(a->pos.z - a->lastpos.z) < .2) STUCK(a).count++;
        else STUCK(a).count = 0;
        break;
    case 229:
        ELAPSED(a) += SECONDS;
        if (ELAPSED(a) < DURATION(a)*.5) break;
        if (a->standface) {
            a->action = 0;
            a->vel.x = a->vel.y = a->vel.z = 0;
        }
    }
}

byte *ALIEN_BlowPartOffNoBlood(alien_data *me, byte *p, int explode)
{
    int n, i;
    if (GAME_STATE.effects_detail) return ALIEN_BlowPartOff(me, p, explode);
    n = *p;
    p++;
    for (i = 0; i < n; i++) p += *p + 1;
    return p;
}

void CHUNK_SetupTempDebris(chunk *me, alien_data *src, Object *obj, Point3D *off);
Object *ALIEN_FindPart(alien_data *me, char *name);


static byte *ALIEN_BlowPartOff(alien_data *me, byte *p, int explode)
{
    Object *obj, *debris;
    int index, n, centered = 0, i, j, nv = 0, nt = 0;
    Point3D center;
    char *name;
    byte *start;

    n = *p;
    p++;
    start = p;
    for (i = 0; i < n; i++) {
        name = (char *)p + 1;
        p += *p + 1;
        index = ALIEN_FindPartN(me, name);
        if (index == -1) continue;
        obj = &me->model->objlist[index];
        me->objhideflags |= 1U << index;
        ((unsigned long *)(me->lines + 12))[0] |= 1U << index;
        if (!centered) {
            centered = 1;
            for (j = 0; j < obj->nverts; j++) {
                if (!j) {
                    center.x = obj->verts[0].x;
                    center.y = obj->verts[0].y;
                    center.z = obj->verts[0].z;
                } else {
                    center.x += obj->verts[j].x;
                    center.y += obj->verts[j].y;
                    center.z += obj->verts[j].z;
                }
            }
            center.x /= obj->nverts;
            center.y /= obj->nverts;
            center.z /= obj->nverts;
        }
        nv += obj->nverts;
        nt += obj->ntris;
    }
    p = start;
    /* The PC reserves a triangle-sized slot per vertex and triangle. */
    debris = MemAllocMsg(sizeof(Object) + nv*sizeof(Triangle) + nt*sizeof(Triangle),
                         "BLOWOFF", SOURCE, 6033);
    if (debris) {
        debris->nverts = nv;
        debris->ntris = nt;
        strcpy(debris->oname, "BLOWOFF");
        debris->pivot.x = debris->pivot.y = debris->pivot.z = 0;
        debris->verts = (Point3D *)(debris + 1);
        debris->tris = (Triangle *)(debris->verts + nv);
        debris->tfvertbase = NULL;
    }
    nv = nt = 0;
    for (i = 0; i < n; i++) {
        name = (char *)p + 1;
        p += *p + 1;
        obj = ALIEN_FindPart(me, name);
        if (!obj) continue;
        if (debris) {
            Point3D *dst = debris->verts + nv;
            Point3D *src = obj->verts;
            for (j = 0; j < obj->nverts; j++) {
                dst->x = src->x - center.x;
                dst->y = src->y - center.y;
                (dst++)->z = (src++)->z - center.z;
            }
            for (j = 0; j < obj->ntris; j++) {
                debris->tris[nt].t1 = obj->tris[j].t1 + nv;
                debris->tris[nt].t2 = obj->tris[j].t2 + nv;
                debris->tris[nt].t3 = obj->tris[j].t3 + nv;
                debris->tris[nt].matindx = obj->tris[j].matindx;
                debris->tris[nt].tx1 = obj->tris[j].tx1;
                debris->tris[nt].tx2 = obj->tris[j].tx2;
                debris->tris[nt].tx3 = obj->tris[j].tx3;
                debris->tris[nt++].extra.flags = obj->tris[j].extra.flags;
            }
            nv += obj->nverts;
        }
    }
    if (debris) {
        chunk *ch = CHUNK_GetNewChunk((chunk *)&me->arena->chunk, 30);
        if (ch) {
            CHUNK_SetupTempDebris(ch, me, debris, &center);
            if (explode) ch->flags |= 8;
        } else mem_free(debris, SOURCE, 6094);
    }
    return p;
}

void clear_commanders(alien_data *alien);


void run_state(int offset, arena_struct *arena, int type)
{
    memset(&scratch_object, 0, sizeof(alien_data)); /* A wall event clears the command and wait state. */
    scratch_object.hitpts = 10;
    scratch_object.maxspeed = 50;
    scratch_object.accel = 10;
    scratch_object.decel = 15;
    scratch_object.framespd = 30;
    scratch_object.ainertia = 64;
    scratch_object.ginertia = 32;
    scratch_object.scale = 1;
    scratch_object.rmat[0] = scratch_object.rmat[5] =
        scratch_object.rmat[10] = 1;
    scratch_object.pathspd = 1;
    scratch_object.model = enemies;
    scratch_object.arena = arena;
    scratch_object.hitType = type;
    scratch_object.cmdptr = command_table + offset;
    tcmd_alien(&scratch_object);
    clear_commanders(&scratch_object);
}


int find_named_enemy(char *name)
{
    int i;
    for (i = 0; i < 80; i++)
        if (strmatch(name, enemies[i].ename)) return i;
    {
        char message[80];
        sprintf(message, "ENEMY name %s not found", name);
        debug_error(message);
    }
    return -1;
}

int find_max_id(char *name, arena_struct *arena)
{
    int max = -1;
    alien_data *a;
    for (a = arena->alive_alien; a; a = a->next)
        if (a->alive && strmatch(name, a->model->ename) && ID(a) > max)
            max = ID(a);
    return max;
}

alien_data *find_door_alien(arena_struct *first, arena_struct *second, int type, int id)
{
    alien_data *a;
    for (a = first->alive_alien; a; a = a->next)
        if (a->alive && a->atype == type &&
            ((a->arena == first && a->door.otherArena == second) ||
             (a->door.otherArena == first && a->arena == second))) return a;
    for (a = second->alive_alien; a; a = a->next)
        if (a->alive && a->atype == type &&
            ((a->arena == first && a->door.otherArena == second) ||
             (a->door.otherArena == first && a->arena == second))) return a;
    return NULL;
}

badguy *make_blit_enemy_clone(char *txname, float dx, float dy, float dz);


alien_data *gen_blit_alien(arena_struct *arena, float x, float y, float z,
                           float dx, float dy, float dz, char *txname, byte *state)
{
    alien_data *a = get_free_alien(arena);
    if (!a) return NULL;
    a->model = make_blit_enemy_clone(txname, dx, dy, dz);
    if (!a->model) {
        debug_error("Cannot create enemy");
        a->model = enemies;
        return a;
    }
    a->atype = 0xffff;
    a->origin.x = x;
    a->origin.y = y;
    a->origin.z = z;
    a->pos = a->origin;
    a->lastpos = a->origin;
    a->arena = arena;
    setup_alien_defaults(a);
    a->timeout = 7;
    a->id = -1;
    a->cmdptr = state;
    a->blit.width = dx;
    a->blit.reserved_scale = dy;
    a->blit.height = dz;
    strcpy(a->blit.name, txname);
    return a;
}

alien_data *gen_alien(arena_struct *arena, float x, float y, float z,
                      int id, int en, byte *state, int door)
{
    alien_data *a = get_free_alien(arena);
    if (!a) return NULL;
    a->model = make_enemy_clone(&enemies[en]);
    if (!a->model) {
        a->model = enemies;
        return a;
    }
    a->atype = en;
    a->origin.x = x;
    a->origin.y = y;
    a->origin.z = z;
    a->pos = a->origin;
    a->lastpos = a->origin;
    a->arena = arena;
    a->id = id;
    if (door) {
        a->door.open = NULL;
        a->door.close = NULL;
        a->door.radius = 20;
        /* One store initializes flags, visibility and delay. */
        *(int *)&a->door.flags = 8;
        a->door.opening = a->door.closing = a->door.opened = a->door.closed = NULL;
    }
    setup_alien_defaults(a);
    a->timeout = 7;
    a->cmdptr = state;
    return a;
}

void hurt_damp(int, Point3D *);

int Alien_CheckTouchDamage(alien_data *me, byte type, int damage, int flags)
{
    int i, hit = 0;
    Object *obj;
    alien_data *a, *next;
    BoundBox box = me->bbox;
    scale_bbox(me->touchscale, &box);
    if (type & 1) {
        if (hit_bbox_bbox(&box, &damp_loc.bbox)) {
            obj = me->model->objlist;
            for (i = 0; i < me->model->numobjs; i++, obj++) {
                if (me->objhideflags & (1U << i)) continue;
                if (hit_bbox_bbox(&damp_loc.bbox, &obj->tf_bbox)) {
                    hurt_damp(damage, &me->pos);
                    hit = 1;
                }
            }
        }
    }
    if (type & 2) {
        for (a = me->arena->alive_alien; a; a = next) {
            next = a->next;
            if (!a->alive) continue;
            if (a->flags & 0x820) continue;
            if (a == me) continue;
            if (hit_bbox_bbox(&box, &a->bbox)) {
                hit = 1;
                a->hitPart = -3;
                a->hitType = -4;
                a->hitAngle = me->vpn;
                a->hitPitch = me->vpnz;
                if (a->hitpts < 65000) a->hitpts -= damage;
                if (a->hitpts <= 0) destroy_alien1(a);
            }
        }
    }
    if (hit && (flags & 1)) {
        me->hitpts = 0;
        destroy_alien1(me);
    }
    return hit;
}

extern int hole_width, hole_height;
extern byte *hole_bitmap;
void blit_transparent_pixels(BLITPASS *);
void blit_scaled_to_buffer(const BLIT *, int, int, int, byte *);
float edge_intersection_parameter(float *, float *, float *, float *, int, int);

/* Project the contact point onto the hit triangle and stamp the texture. */
void special_130(alien_data *a)
{
    Point3D point;
    LocalHit local;
    TexUV uv, edge;
    float *v1, *v2, *v3;
    matdef *mat;
    Triangle *tri;
    Object *obj;
    float t, u, inverse;
    int i, j;

    if ((byte)a->lost_part <= 0) return;
    inverse = 1 / (a->scale * a->scale);
    point.x = a->contact.x - a->rmat[3];
    point.y = a->contact.y - a->rmat[7];
    point.z = a->contact.z - a->rmat[11];
    local.delta.x = (point.x*a->rmat[0] + point.y*a->rmat[4] + point.z*a->rmat[8]) * inverse;
    local.delta.y = (point.x*a->rmat[1] + point.y*a->rmat[5] + point.z*a->rmat[9]) * inverse;
    local.delta.z = (point.x*a->rmat[2] + point.y*a->rmat[6] + point.z*a->rmat[10]) * inverse;
    obj = &a->model->objlist[(byte)a->lost_part - 1];
    tri = &obj->tris[a->hitCount];
    if (tri->matindx < 0) return;
    mat = a->model->matlkup[tri->matindx];
    if (!mat) return;
    if (mat->opts & 2) return;
    v1 = &obj->verts[tri->t1].x;
    v2 = &obj->verts[tri->t2].x;
    v3 = &obj->verts[tri->t3].x;
    point = local.delta;
    local.delta.x -= v1[0];
    local.delta.y -= v1[1];
    local.delta.z -= v1[2];
    if (fabs(local.delta.x) < fabs(local.delta.y)) {
        if (fabs(local.delta.x) < fabs(local.delta.z)) {
            i = 1;
            j = 2;
        } else {
            i = 0;
            j = 1;
        }
    } else {
        if (fabs(local.delta.y) < fabs(local.delta.z)) {
            i = 0;
            j = 2;
        } else {
            i = 0;
            j = 1;
        }
    }
    t = edge_intersection_parameter(v2, v3, v1, &point.x, i, j);
    if (t == 0.0) {
        uv = tri->tx1;
    } else {
        if (local.offset[j] > local.offset[i]) {
            u = v2[j] + (v3[j] - v2[j])*t;
            u = local.offset[j] / (u - v1[j]);
        } else {
            u = v2[i] + (v3[i] - v2[i])*t;
            u = local.offset[i] / (u - v1[i]);
        }
        edge.u = tri->tx2.u + (tri->tx3.u - tri->tx2.u)*t;
        edge.v = tri->tx2.v + (tri->tx3.v - tri->tx2.v)*t;
        uv.u = tri->tx1.u + (edge.u - tri->tx1.u)*u;
        uv.v = tri->tx1.v + (edge.v - tri->tx1.v)*u;
    }
    {
        BLIT stamp;
        stamp.x = (int)uv.u & mat->mmask.xmask;
        stamp.y = (int)uv.v & (mat->mmask2.ymask >> mat->pow2);
        stamp.scale_x = stamp.scale_y = 256;
        stamp.image_width = hole_width;
        stamp.image_height = hole_height;
        stamp.image = hole_bitmap;
        stamp.draw = blit_transparent_pixels;
        blit_scaled_to_buffer(&stamp, mat->xsize, mat->ysize, mat->xsize, mat->bitmap);
    }
    release_texture(mat);
    create_texture(mat);
}

/* Parameter along the first edge at the intersection in axes i,j. */
float edge_intersection_parameter(float *a, float *b, float *c, float *d, int i, int j)
{
    float first[3], second[3], t;
    first[i] = b[i] - a[i];
    first[j] = b[j] - a[j];
    second[i] = d[i] - c[i];
    second[j] = d[j] - c[j];
    t = second[i]*first[j] - second[j]*first[i];
    if (t == 0.0) return -1;
    t = ((a[i] - c[i])*second[j] - (a[j] - c[j])*second[i]) / t;
    return t;
}


int solve_quadratic(float a, float b, float c, float *answer1, float *answer2)
{
    float d = b*b - 4*a*c;
    if (d < 0) return 0;
    d = sqrt(d);
    if (answer1) *answer1 = (d - b) / (a*2);
    if (answer2) *answer2 = (-b - d) / (a*2);
    return 1;
}

void GenerateBLUPos(alien_data *a, Point3D *blu, Point3D *pos)
{
    float s, c;
    sincosd(a->vpn, &s, &c);
    pos->x = a->pos.x + -blu->x*c + -blu->y*s; /* The equal cross-term signs make the axes nonorthogonal. */
    pos->y = a->pos.y + -blu->y*c + -blu->x*s;
    pos->z = a->pos.z + blu->z;
}
