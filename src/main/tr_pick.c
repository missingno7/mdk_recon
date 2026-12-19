/* Inferred path: main/tr_pick.c. */
#include <string.h>
#include "pickup.h"
/* Former views of the actor record that tr_pick.c used before the record got typed members. Nothing uses them,
 * but without these declarations Watcom 11 compiles DAMP_SelectPickup_ differently in a few builds out of a hundred:
 * the compiler reads stale heap memory there (D42, research/q11) and declarations shift its allocations. In a shared
 * header they change tcmd_alien_ instead, so they live here. */
#pragma pack(1)
typedef struct {
    Point3D pos, origin, vel;
    float speed, maxspeed, accel, decel, ainertia, ginertia;
    float vpn, last_vpn, tilt, scale, flooroff;
} AlienMotion;
typedef struct {
    float tform[12], rmat[12], frameno, framespd;
    short iframeno;
} AlienTransform;
#pragma pack()
#pragma pack(1)
typedef struct { unsigned short atype; byte alive, target_kind; } AlienKind;
typedef struct { int minsx, minsy, maxsx, maxsy; float minz, maxz; } ScreenBounds;
typedef struct { Point3D lastpos, moved; BoundBox bbox; } AlienContact;
typedef struct { Point3D *cowTarget; float cowTime; int pickupType; } PickupState;
#pragma pack()
#include "stats.h"

#include "tr_sounds.h"
#include "control_data.h"

extern struct AlienAnim *holodamp_inflate_anim;
#include "fields.h"

#define PICKUP_COLLECTED_FLAGS 0x41000

void binfile_get_abb(char *, byte **);
void draw_anim(int, int, void *);
void draw_number(int n, int cx, int y);
void draw_box_shadow(int, int, int, int, int);
int hit_vec_bbox_ugly(Point3D *p1, Point3D *p2, BoundBox *box);
void destroy_alien_quiet(alien_data *alien);
alien_data *get_free_alien(arena_struct *arena);
badguy *make_enemy_clone(badguy *enemy);
void setup_alien_defaults(alien_data *alien);
float DISTANCE(Point3D *a, Point3D *b);
struct BspNode *intersect_bsp(Point3D *, Point3D *, struct BspNode *,
                              Triangle *, Point3D *, Point3D *);
alien_data *gen_alien(arena_struct *, float, float, float, int, int, byte *, int);

static void DAMP_SelectPickup(int, int);
void DAMP_LosePickup(int no);
void GiveDampPowerup(int poweruptype);
static void CreateCowDrop(void);

/* The selector wraps backward through -1 on PC. */
#define SELECTED_AMMO (*(signed char *)&player.bullets_selected)
#define NUM_PICKUPS 9
#define NUM_POWERUPS 12
#define PICKUP_TIME 60
#define MAX_PICKUPS 5

enum PickupType { DUMMY = 1, INTER, TWIST, THUMP, BOMB, GATT, KEY, SEAL, SBONE };
enum powerupenum {
    POWERUP_HOME, POWERUP_EXPL, POWERUP_EXPLHOME, POWERUP_GREN,
    POWERUP_BONES, POWERUP_HEALTH10, POWERUP_HEALTH50, POWERUP_HEALTH100,
    POWERUP_HEALTH150, POWERUP_HEALTH01, POWERUP_EWJCOW, POWERUP_NOTAPPEARINGINTHISGAME
};
enum { SINGLE = 1, HOME_COUNT = 8, GRENADE_COUNT = 3 };
typedef char *PickupName;
#define SLOT_X(i) (32 + 48 * (i))
#define SLOT_Y 328

/* The PICKUPS resource starts with byte offsets indexed by pickup ID. */
static byte *base_pickups = 0;
static PickupName immediate_pickups[NUM_POWERUPS] = {
    "SW_HOME", "SW_SGREN", "SW_HGREN", "SW_LGREN", "SW_BONES", "SW_H25",
    "SW_H50", "SW_H100", "SW_H150", "SW_H01", "SW_EWJ", "BONEFLC"
};
static int powerupnumbers[NUM_POWERUPS] = {
    HOME_COUNT, GRENADE_COUNT, GRENADE_COUNT, 8, 1, 1, 1, 1, 1, 1, 0, 0
};
static int pickupnumberseasy[NUM_PICKUPS] = {SINGLE, SINGLE, SINGLE, SINGLE, 5, 400, 1, 1, 1};
static int pickupnumbersnormal[NUM_PICKUPS] = {SINGLE, SINGLE, SINGLE, SINGLE, 3, 200, 1, 1, 1};
static int pickupnumbershard[NUM_PICKUPS] = {SINGLE, SINGLE, SINGLE, SINGLE, 1, 100, 1, 1, 1};
static PickupName item_types[NUM_PICKUPS] = {
    "SW_DUMMY", "SW_INTER", "SW_TWIST", "SW_THUMP", "SW_HBOMB",
    "SW_GATT", "SW_KEY", "SW_SEAL", "SW_SBONE"
};
static int pickupid[NUM_PICKUPS] = {DUMMY, INTER, TWIST, THUMP, BOMB, GATT, KEY, SEAL, SBONE};

void ReadNPickups(void)
{
}

void DAMP_HandlePickups(void)
{
    int type, count, loc, slot_x;
    alien_data *alien, *nalien;
    badguy *enemy;
    BoundBox bbox;
    int *pickupnumbers;
    Pickup *pkup;
    int i;

    if (FIELD(skill) == 0) pickupnumbers = pickupnumberseasy;
    else if (FIELD(skill) == 1) pickupnumbers = pickupnumbersnormal;
    else pickupnumbers = pickupnumbershard;

    for (alien = damp_loc.arena->alive_alien; alien; alien = nalien) {
        nalien = alien->next;
        if (!alien->alive || !(alien->flags & 0x200000) || (alien->flags & 0x40010))
            continue;

        enemy = alien->model;
        bbox = alien->bbox;
        bbox.min.x--;
        bbox.max.x++;
        bbox.min.y--;
        bbox.max.y++;
        bbox.min.z -= 5;
        bbox.max.z++;
        if (!hit_vec_bbox_ugly(&damp_loc.lastloc, &damp_loc.pos, &bbox))
            continue;

        type = 0;
        for (i = 0; i < NUM_PICKUPS; i++) {
            if (strmatch(enemy->ename, item_types[i])) {
                type = pickupid[i];
                break;
            }
        }
        /* The original ends this frame's scan on an unrecognized model. Preserve the early exit. */
        if (!type) {
            for (count = 0; count < NUM_POWERUPS; count++) {
                if (strmatch(enemy->ename, immediate_pickups[count])) {
                    GiveDampPowerup(count);
                    alien->flags |= PICKUP_COLLECTED_FLAGS;
                    alien->pickup.ticks = 30;
                    alien->origin = alien->pos;
                    if (alien->pickup.chute) {
                        destroy_alien_quiet(alien->pickup.chute);
                        alien->pickup.chute = 0;
                    }
                    break;
                }
            }
            return;
        }
        /* Only these two items stack. GATT stores its count in bullets[0]. */
        if (type == BOMB || type == GATT) {
            for (loc = 0; loc < player.npickups; loc++) {
                if (player.pickups[loc].type == type) {
                    if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.pickup_sound, 1);
                    if (type != GATT) {
                        /* In DANT_2 the original awards one bomb regardless of the stored quantity.
                         * Preserve the arena override. */
                        if (strmatch(damp_loc.arena->name, "DANT_2"))
                            player.pickups[loc].number++;
                        else
                            player.pickups[loc].number += pickupnumbers[BOMB - 1];
                    } else player.bullets[0] += pickupnumbers[GATT - 1];
                    GenerateMessage(enemy->ename, 1, 2.0f);
                    alien->origin = alien->pos;
                    alien->flags |= PICKUP_COLLECTED_FLAGS;
                    alien->pickup.ticks = 30;
                    if (alien->pickup.chute) {
                        destroy_alien_quiet(alien->pickup.chute);
                        alien->pickup.chute = 0;
                    }
                    player.pickupsvisible = PICKUP_TIME;
                    if (type != GATT) player.activepickup = loc;
                    return;
                }
            }
        }
        if (player.npickups >= MAX_PICKUPS) continue;
        if (FIELD(game_state) == ModeTraversal) {
            if (type == INTER) SOUND_SpotEffectOne(traverse_sounds.wmib_sound, 1);
            else SOUND_SpotEffectOne(traverse_sounds.pickup_sound, 1);
        }
        GenerateMessage(enemy->ename, 1, 2.0f);
        player.pickupsvisible = PICKUP_TIME;
        alien->origin = alien->pos;
        alien->flags |= PICKUP_COLLECTED_FLAGS;
        alien->pickup.ticks = 30;
        if (alien->pickup.chute) {
            destroy_alien_quiet(alien->pickup.chute);
            alien->pickup.chute = 0;
        }
        loc = player.npickups++;
        pkup = &player.pickups[loc];
        if (type != GATT || loc == 0) player.activepickup = loc;
        pkup->altype = 0;
        pkup->xpos = (alien->minsx + alien->maxsx) / 2;
        pkup->ypos = (alien->minsy + alien->maxsy) / 2;
        /* Fly from the object centre to the inventory slot. */
        slot_x = SLOT_X(loc);
        pkup->ixpos = slot_x;
        pkup->xvel = (pkup->ixpos - pkup->xpos) * 2;
        pkup->iypos = SLOT_Y;
        pkup->yvel = (pkup->iypos - pkup->ypos) * 2;
        pkup->type = type;
        if (type == BOMB) {
            if (strmatch(damp_loc.arena->name, "DANT_2"))
                pkup->number = 1;
            else pkup->number = pickupnumbers[BOMB - 1];
        } else pkup->number = 1;
        if (type == GATT) player.bullets[0] += pickupnumbers[GATT - 1];
        return;
    }
}

void DAMP_SniperPickupControls(void)
{
    int dir;

    if (control.item1) SELECTED_AMMO = 0;
    else if (control.item2) {
        if (player.bullets[1]) SELECTED_AMMO = 1;
    } else if (control.item3) {
        if (player.bullets[2]) SELECTED_AMMO = 2;
    } else if (control.item4) {
        if (player.bullets[3]) SELECTED_AMMO = 3;
    } else if (control.item5) {
        if (player.bullets[4]) SELECTED_AMMO = 4;
    } else if (control.item6) {
        if (player.bullets[5]) SELECTED_AMMO = 5;
    } else {
        if (control.itemnext) dir = 1;
        else if (control.itemprev) dir = -1;
        else return;
        for (;;) {
            SELECTED_AMMO += dir;
            if (SELECTED_AMMO < 0) SELECTED_AMMO = 5;
            if (SELECTED_AMMO > 5) SELECTED_AMMO = 0;
            if (!SELECTED_AMMO || player.bullets[SELECTED_AMMO] > 0) break;
        }
    }
}

void DAMP_PickupControls(void)
{
    if (!player.npickups) return;
    if (control.itemnext) DAMP_SelectPickup(1, 0);
    if (control.itemprev) DAMP_SelectPickup(-1, 0);
    if (control.item1) DAMP_SelectPickup(0, 1);
    if (control.item2) DAMP_SelectPickup(1, 1);
    if (control.item3) DAMP_SelectPickup(2, 1);
    if (control.item4) DAMP_SelectPickup(3, 1);
    if (control.item5) DAMP_SelectPickup(4, 1);
    if (control.item6) DAMP_SelectPickup(5, 1);
    if (control.item7) DAMP_SelectPickup(6, 1);
    if (control.item8) DAMP_SelectPickup(7, 1);
    if (control.item9) DAMP_SelectPickup(8, 1);
    if (control.item0) DAMP_SelectPickup(9, 1);
}

static void DAMP_SelectPickup(int n, int mode)
{
    player.pickupsvisible = PICKUP_TIME;
    if (!mode) {
        if (player.npickups == 1) return;
        do {
            player.activepickup += n;
            if (player.activepickup >= 0) {
                if (player.activepickup >= player.npickups) player.activepickup = 0;
            } else player.activepickup = player.npickups - 1;
        } while (player.pickups[player.activepickup].type == GATT);
    } else if (n < player.npickups && player.pickups[n].type != GATT)
        player.activepickup = n;
}

static void tmove_pickup(Pickup *pickup)
{
    if (!pickup->type) return;
    if (pickup->xpos == pickup->ixpos && pickup->ypos == pickup->iypos) return;
    pickup->xpos += pickup->xvel * g_timing.g_frame_dt;
    pickup->ypos += pickup->yvel * g_timing.g_frame_dt;
    if (pickup->xvel > 0 && pickup->xpos > pickup->ixpos) pickup->xpos = pickup->ixpos;
    if (pickup->xvel < 0 && pickup->xpos < pickup->ixpos) pickup->xpos = pickup->ixpos;
    if (pickup->yvel > 0 && pickup->ypos > pickup->iypos) pickup->ypos = pickup->iypos;
    if (pickup->yvel < 0 && pickup->ypos < pickup->iypos) pickup->ypos = pickup->iypos;
}

void draw_pickups(void)
{
    int ix, iy, i;
    if (!player.npickups) return;
    if (damp_loc.sniper && damp_loc.snipergo)
        /* The original reloads visibility before applying the draw-time countdown. */
        player.pickupsvisible = 0;
    else {
        player.pickupsvisible = PICKUP_TIME;
        if (player.pickups[player.activepickup].type != GATT) {
            ix = SLOT_X(player.activepickup) - 24;
            draw_box_shadow(0, ix + 1, 305, ix + 46, 350);
            gf_rect(1, ix, 304, ix + 47, 351);
        }
    }
    for (i = 0; i < player.npickups; i++) {
        tmove_pickup(&player.pickups[i]);
        if (player.pickupsvisible) {
            ix = player.pickups[i].xpos;
            iy = player.pickups[i].ypos;
            /* The pickup resource begins with 32-bit icon offsets from base_pickups. */
            draw_anim(ix, iy, base_pickups + ((int *)base_pickups)[player.pickups[i].type]);
            if (player.pickups[i].type == GATT) player.pickups[i].number = player.bullets[0];
            if (player.pickups[i].number > 1) {
                if (player.pickups[i].number > 999) draw_number(999, ix, iy - 12);
                else draw_number(player.pickups[i].number, ix, iy - 12);
            }
        }
    }
    player.pickupsvisible -= g_timing.ticks;
    if (player.pickupsvisible < 0) player.pickupsvisible = 0;
}

void activate_pickup(void)
{
    Pickup *me;
    alien_data *alien;
    float costa, sinta;
    int i, en;
    if (!player.npickups) return;
    me = &player.pickups[player.activepickup];
    en = -1;
    for (i = 0; i < NUM_PICKUPS; i++) {
        if (pickupid[i] == me->type) {
            en = find_named_enemy(item_types[i]);
            break;
        }
    }
    if (en <= 0) return;
    alien = get_free_alien(damp_loc.arena);
    if (!alien) {
        debug_error("Cannot create a thrown pickup");
        return;
    }
    alien->model = make_enemy_clone(&enemies[en]);
    if (!alien->model) alien->model = enemies;
    alien->atype = en;
    alien->pos.x = alien->origin.x = damp_loc.pos.x;
    alien->pos.y = alien->origin.y = damp_loc.pos.y;
    alien->pos.z = alien->origin.z = damp_loc.pos.z + 4.0;
    alien->lastpos = alien->pos;
    alien->arena = damp_loc.arena;
    setup_alien_defaults(alien);
    alien->pickup.ticks = 150;
    alien->ainertia = 0;
    alien->scale = 0.1f;
    alien->flags |= 0x818a6;
    alien->pickup.kind = me->type;
    sincosd(damp_loc.vpn, &sinta, &costa);
    alien->vpn = damp_loc.vpn;
    alien->vel.x = costa * 25.0;
    alien->vel.y = sinta * 25.0;
    if (damp_loc.anim != 701) alien->vel.z = 15;
    else alien->vel.z = 0;
    if (me->type == BOMB) {
        alien->vel.x *= 3.0;
        alien->vel.y *= 3.0;
    } else if (me->type == DUMMY) {
        alien->framespd = 0;
        alien->animpause = -1;
        alien->iframeno = -1;
        alien->frameno = 0;
        alien->anim = holodamp_inflate_anim;
    } else if (me->type == SEAL) alien->pickup.ticks = 750;
    else if (me->type == SBONE) alien->pickup.ticks = 750;
    setup_alien_draw(alien);
    player.pickupsvisible = PICKUP_TIME;
    if (--me->number == 0) DAMP_LosePickup(player.activepickup);
}

void DAMP_LosePickup(int no)
{
    int i;
    for (i = no + 1; i < player.npickups; i++) {
        player.pickups[i].ixpos -= 48;
        player.pickups[i].xvel = (player.pickups[i].ixpos - player.pickups[i].xpos) * 2;
        memcpy(&player.pickups[i - 1], &player.pickups[i], sizeof(Pickup));
    }
    player.npickups--;
    if (player.activepickup == player.npickups && player.npickups)
        player.activepickup--;
    if (player.npickups > 1 && player.pickups[player.activepickup].type == GATT) {
        if (player.activepickup) player.activepickup--;
        else player.activepickup++;
    }
}

void read_pickup_anims(void)
{
    binfile_get_abb("PICKUPS", &base_pickups);
}

void free_pickup_anims(void)
{
}


void GiveDampPickup(int pickuptype)
{
    Pickup *pkup;
    char *name;
    int i, *pickupnumbers;
    if (FIELD(skill) == 0) pickupnumbers = pickupnumberseasy;
    else if (FIELD(skill) == 1) pickupnumbers = pickupnumbersnormal;
    else pickupnumbers = pickupnumbershard;

    name = 0;
    for (i = 0; i < NUM_PICKUPS; i++) {
        if (pickuptype == pickupid[i]) {
            char *item = item_types[i];
            name = item;
            break;
        }
    }
    if (name == NULL) return;
    if (pickuptype == BOMB || pickuptype == GATT) {
        for (i = 0; i < player.npickups; i++) {
            if (pickuptype == player.pickups[i].type) {
                if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.pickup_sound, 1);
                if (pickuptype == BOMB)
                    player.pickups[i].number += pickupnumbers[BOMB - 1];
                else player.bullets[0] += pickupnumbers[GATT - 1];
                GenerateMessage(name, 1, 2.0f);
                player.pickupsvisible = PICKUP_TIME;
                if (pickuptype != GATT) player.activepickup = i;
                return;
            }
        }
    }
    if (player.npickups == MAX_PICKUPS) return;
    if (FIELD(game_state) == ModeTraversal) {
        if (pickuptype == INTER) SOUND_SpotEffectOne(traverse_sounds.wmib_sound, 1);
        else SOUND_SpotEffectOne(traverse_sounds.pickup_sound, 1);
    }
    pkup = &player.pickups[player.npickups];
    GenerateMessage(name, 1, 2.0f);
    pkup->altype = 0;
    pkup->xpos = pkup->ixpos = SLOT_X(player.npickups);
    pkup->ypos = pkup->iypos = SLOT_Y;
    pkup->xvel = 0;
    pkup->yvel = 0;
    pkup->type = pickuptype;
    if (pickuptype == BOMB) pkup->number = pickupnumbers[BOMB - 1];
    else pkup->number = 1;
    player.npickups++;
    player.pickupsvisible = PICKUP_TIME;
    if (pickuptype == GATT) player.bullets[0] += pickupnumbers[GATT - 1];
    if (pickuptype != GATT || player.npickups == 1)
        player.activepickup = player.npickups - 1;
}

void GiveDampPowerup(int poweruptype)
{
    int count;
    switch (poweruptype) {
    case POWERUP_BONES:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.bone_sound, 1);
        /* fall through */
    case POWERUP_HOME:
    case POWERUP_EXPL:
    case POWERUP_EXPLHOME:
    case POWERUP_GREN:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.pickup_sound, 1);
        count = powerupnumbers[poweruptype];
        if (FIELD(skill) == 2 && count > 1) count /= 2;
        player.bullets[poweruptype + 1] += count;
        SELECTED_AMMO = poweruptype + 1;
        break;
    case POWERUP_HEALTH01:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.health_sound, 1);
        if (player.health < 100) {
            player.health++;
            if (player.health > 100) player.health = 100;
        }
        break;
    /* The original SW_H25 award adds ten health. Preserve the award despite the resource name. */
    case POWERUP_HEALTH10:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.health_sound, 1);
        if (player.health < 100) {
            player.health += 10;
            if (player.health > 100) player.health = 100;
        }
        break;
    case POWERUP_HEALTH50:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.health_sound, 1);
        if (player.health < 100) {
            player.health += 50;
            if (player.health > 100) player.health = 100;
        }
        break;
    case POWERUP_HEALTH100:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.health_sound, 1);
        if (player.health < 100) player.health = 100;
        break;
    case POWERUP_EWJCOW:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.pickup_sound, 1);
        CreateCowDrop();
        break;
    case POWERUP_NOTAPPEARINGINTHISGAME:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.bone_sound, 1);
        break;
    case POWERUP_HEALTH150:
        if (FIELD(game_state) == ModeTraversal) SOUND_SpotEffectOne(traverse_sounds.health_sound, 1);
        if (player.health < 150) player.health = 150;
        break;
    }
    if (poweruptype != POWERUP_HEALTH01 && poweruptype != POWERUP_NOTAPPEARINGINTHISGAME)
        GenerateMessage(immediate_pickups[poweruptype], 1, 2.0f);
}

void GiveDampPowerupS(char *ptype)
{
    int poweruptype;
    for (poweruptype = 0; poweruptype < NUM_POWERUPS; poweruptype++) {
        if (strmatch(ptype, immediate_pickups[poweruptype])) {
            GiveDampPowerup(poweruptype);
            return;
        }
    }
    for (poweruptype = 0; poweruptype < NUM_PICKUPS; poweruptype++) {
        if (strmatch(ptype, item_types[poweruptype])) {
            GiveDampPickup(pickupid[poweruptype]);
            return;
        }
    }
}

static void CreateCowDrop(void)
{
    alien_data *alien, *bestalien, *subalien;
    float dist, ang, rating, bestrating;
    Point3D pos1, pos2, hitpos;
    int en;

    bestalien = 0;
    bestrating = 999999;
    for (alien = damp_loc.arena->alive_alien; alien; alien = alien->next) {
        if (!alien->alive || (alien->flags & 0x30) || alien->hitpts >= 65000)
            continue;
        dist = DISTANCE(&alien->pos, &damp_loc.pos);
        if (dist > 600) continue;
        ang = damp_loc.vpn - atand2pos(alien->pos.y - damp_loc.pos.y,
                                       alien->pos.x - damp_loc.pos.x);
        if (ang >= 360)
            ang = ang - 360.0 * (int)(ang * (1.0f / 360));
        else if (ang < 0)
            ang = ang + 360.0 * (int)((360 - ang) * (1.0f / 360));
        if (ang > 180) ang = 360 - ang;
        if (ang < 30) rating = dist;
        else if (ang < 50) rating = dist + 400;
        else rating = dist + 1000;
        if (rating > bestrating) continue;

        /* Check overhead clearance and reject an already targeted alien. */
        pos1 = alien->pos;
        pos1.z += 5;
        pos2 = pos1;
        pos2.z += 100;
        if (intersect_bsp(&pos1, &pos2, alien->arena->nodes, alien->arena->tris,
                          alien->arena->verts, &hitpos)) continue;
        for (subalien = damp_loc.arena->alive_alien; subalien; subalien = subalien->next) {
            if (!subalien->alive) continue;
            if (!(subalien->flags & 0x40000000)) continue;
            if (subalien->cow.target == &alien->pos) break;
        }
        if (subalien) continue;
        bestrating = rating;
        bestalien = alien;
    }
    /* With no eligible target the drop follows the player. */
    if (!bestalien) pos1 = damp_loc.pos;
    else pos1 = bestalien->pos;
    pos1.z += 100;
    SOUND_SpotEffectOne(traverse_sounds.cow_sound, 1);
    en = find_named_enemy("SW_HCOW");
    if (en < 0) return;
    alien = gen_alien(damp_loc.arena, pos1.x, pos1.y, pos1.z, 0, en, 0, 0);
    alien->flags = 0x40000806;
    alien->hitpts = 65000;
    alien->vel.z = -alien->ginertia;
    if (!bestalien) alien->cow.target = &damp_loc.pos;
    else alien->cow.target = &bestalien->pos;
    alien->cow.delay = 0.5f;
}
