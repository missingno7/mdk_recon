#include <stddef.h>
#include "world.h"
#include "bsp.h"
#include "disk.h"
#include "player.h"
#include "tr_bull.h"

extern int num_arenas;
extern byte *command_table;
extern Triangle floorFace;
extern Plane3D floorPlane;

extern int bulletIndex(bullet_move_fn);
extern bullet_move_fn bullet_index_to_fn(int);

/* Tags are little-endian four-character codes. */
#define TAG(a,b,c,d) ((unsigned)(a) | ((b)<<8) | ((c)<<16) | ((d)<<24))
#define PK_DEMO TAG('D','E','M','O')
#define PK_DEND TAG('D','E','N','D')
#define PK_KEYS TAG('K','E','Y','S')
#define PK_RATE TAG('R','A','T','E')
#define PK_SAVE TAG('S','A','V','E')
#define PK_SEND TAG('S','E','N','D')
#define PK_GAME TAG('G','A','M','E')
#define PK_THMB TAG('T','H','M','B')
#define PK_MORE TAG('M','O','R','E')
#define PK_PLAY TAG('P','L','A','Y')
#define PK_DAMP TAG('D','A','M','P')
#define PK_CAME TAG('C','A','M','E')
#define PK_AREN TAG('A','R','E','N')
#define PK_ALIE TAG('A','L','I','E')
#define PK_FAND TAG('F','A','N','D')
#define PK_BULL TAG('B','U','L','L')

typedef struct {
    int version;
    float ticks, duration, last_time_left;
    int scope, loop, blink, sky;
    union { alien_data *target; int target_id; };
    int event;
    Point3D position;
} More;

/* Offsets in the original PC packets, independent
 * of the widths of pointers, handles and callbacks in the running game.
 * Unused, transient addresses are written as zero. Alien IDs become
 * pointers only after all the arenas and their lists have been read. */
typedef struct {
    byte *bytes;
    int reading;
    int valid;
} SaveRecord;

static void put32(byte *p, uint32_t v)
{
    p[0] = (byte)v;
    p[1] = (byte)(v >> 8);
    p[2] = (byte)(v >> 16);
    p[3] = (byte)(v >> 24);
}

static void record_words(SaveRecord *r, int offset, void *memory, int count)
{
    byte *p = memory;
    for (int i = 0; i < count; ++i, offset += 4, p += 4) {
        uint32_t word;
        if (r->reading) {
            word = mdk_u32le(r->bytes + offset);
            memcpy(p, &word, 4);
        } else {
            memcpy(&word, p, 4);
            put32(r->bytes + offset, word);
        }
    }
}

static void record_shorts(SaveRecord *r, int offset, void *memory, int count)
{
    byte *p = memory;
    for (int i = 0; i < count; ++i, offset += 2, p += 2) {
        uint16_t word;
        if (r->reading) {
            word = mdk_u16le(r->bytes + offset);
            memcpy(p, &word, 2);
        } else {
            memcpy(&word, p, 2);
            r->bytes[offset] = (byte)word;
            r->bytes[offset + 1] = (byte)(word >> 8);
        }
    }
}

static void record_bytes(SaveRecord *r, int offset, void *memory, int count)
{
    if (r->reading) memcpy(memory, r->bytes + offset, count);
    else memcpy(r->bytes + offset, memory, count);
}

static arena_struct *read_arena(SaveRecord *r, int offset)
{
    uint32_t value = mdk_u32le(r->bytes + offset);
    if (value == UINT32_MAX) return NULL;
    if (value % 1126 || value / 1126 >= (unsigned)num_arenas) {
        r->valid = 0;
        return NULL;
    }
    return &arena_list.g_arenas[value / 1126];
}

static void write_arena(SaveRecord *r, int offset, const arena_struct *arena)
{
    uint32_t value = UINT32_MAX;
    for (int i = 0; i < num_arenas; ++i)
        if (arena == &arena_list.g_arenas[i]) {
            value = i * 1126u;
            break;
        }
    put32(r->bytes + offset, value);
}

static void *read_script(SaveRecord *r, int offset)
{
    uint32_t value = mdk_u32le(r->bytes + offset);
    if (value == UINT32_MAX) return NULL;
    if (value >= (unsigned)arena_list.command_size) {
        r->valid = 0;
        return NULL;
    }
    return command_table + value;
}

static void write_script(SaveRecord *r, int offset, const void *ptr)
{
    uintptr_t delta = (uintptr_t)ptr - (uintptr_t)command_table;
    put32(r->bytes + offset, delta < (unsigned)arena_list.command_size ? (uint32_t)delta : UINT32_MAX);
}

#define ARENA(off, field) do { \
    if (r->reading) (field) = read_arena(r, off); \
    else write_arena(r, off, field); \
} while (0)
#define SCRIPT(off, field) do { \
    if (r->reading) (field) = read_script(r, off); \
    else write_script(r, off, field); \
} while (0)
#define ID(off, field) do { \
    if (r->reading) field##_id = disk_int(r->bytes + (off)); \
    else put32(r->bytes + (off), (field) ? (field)->saveId : 0); \
} while (0)
#define WORDS(off, base, field, count) record_words(r, off, (byte *)(base) + field, count)
#define SHORTS(off, base, field, count) record_shorts(r, off, (byte *)(base) + field, count)
#define BYTES(off, base, field, count) record_bytes(r, off, (byte *)(base) + field, count)

static void record_alien(SaveRecord *r, alien_data *a)
{
    if (r->reading) memset(a, 0, sizeof *a);
    WORDS(4, a, offsetof(alien_data, type), 2);
    WORDS(16, a, offsetof(alien_data, motion), 20);
    ARENA(96, a->arena);
    WORDS(100, a, offsetof(alien_data, bounds), 6);
    WORDS(124, a, offsetof(alien_data, saveId), 26);
    SHORTS(228, a, offsetof(alien_data, iframeno), 2);
    WORDS(232, a, offsetof(alien_data, pathspd), 1);
    SCRIPT(236, a->path);
    WORDS(240, a, offsetof(alien_data, pathState), 6);
    SCRIPT(264, a->cmdptr);
    SCRIPT(268, a->ordercmdptr);
    SCRIPT(272, a->death_command);
    SCRIPT(276, a->anim);
    SHORTS(280, a, offsetof(alien_data, animpause), 1);
    BYTES(282, a, offsetof(alien_data, rank), 2);
    SHORTS(284, a, offsetof(alien_data, timeout), 1);
    BYTES(286, a, offsetof(alien_data, action), 2);
    WORDS(288, a, offsetof(alien_data, homein), 6);
    ID(312, a->commander);
    WORDS(316, a, offsetof(alien_data, vpnz), 1);
    SCRIPT(320, a->soundno);
    SHORTS(324, a, offsetof(alien_data, soundfr), 2);
    WORDS(328, a, offsetof(alien_data, flags), 2);
    SCRIPT(336, a->hitsound);
    SCRIPT(340, a->diesound);
    SCRIPT(348, a->ambname);
    WORDS(384, a, offsetof(alien_data, collision), 39);
    BYTES(540, a, offsetof(alien_data, lost_part), 4);
    WORDS(544, a, offsetof(alien_data, hitCount), 4);
    SCRIPT(560, a->pauseloc);
    WORDS(564, a, offsetof(alien_data, vars), 6);
    for (int i = 0; i < 4; ++i) {
        SCRIPT(588 + 4*i, a->gosubsr[i]);
        SCRIPT(604 + 4*i, a->gosubsl[i]);
    }
    SHORTS(620, a, offsetof(alien_data, timers), 5);
    BYTES(630, a, offsetof(alien_data, gluePart), 2);
    ID(632, a->gluealien);
    WORDS(636, a, offsetof(alien_data, limits), 9);
    BYTES(672, a, offsetof(alien_data, movement), 2);
    SHORTS(674, a, offsetof(alien_data, max_hp), 1);
    WORDS(676, a, offsetof(alien_data, moreLimits), 3);
    if (r->reading) {
        if (mdk_u32le(r->bytes + 688)) a->standface = &floorFace;
        if (mdk_u32le(r->bytes + 692)) a->standplane = &floorPlane;
    } else {
        put32(r->bytes + 688, a->standface != NULL);
        put32(r->bytes + 692, a->standplane != NULL);
    }
    ID(696, a->buddy);
    ARENA(700, a->newarena);
    WORDS(704, a, offsetof(alien_data, lines), 4);
    BYTES(720, a, offsetof(alien_data, linecolour), 2);
    WORDS(722, a, offsetof(alien_data, line), 12);
    if (a->flags & 0x100000) {
        ARENA(770, a->door.otherArena);
        SCRIPT(774, a->door.open);
        SCRIPT(778, a->door.close);
        WORDS(782, a, offsetof(alien_data, door.radius), 1);
        BYTES(786, a, offsetof(alien_data, door.flags), 2);
        SHORTS(788, a, offsetof(alien_data, door.delay), 1);
        for (int i = 0; i < 4; ++i) SCRIPT(790 + 4*i, a->commands[i]);
        WORDS(806, a, offsetof(alien_data, door.hideClosed), 2);
    } else if (a->flags & 0x2000) {
        SCRIPT(770, a->context);
        WORDS(774, a, offsetof(alien_data, part_count), 1);
        WORDS(778, a, offsetof(alien_data, command_value), 1);
        SHORTS(782, a, offsetof(alien_data, part_hp), 16);
    } else if (a->flags & 0x200000) {
        WORDS(770, a, offsetof(alien_data, pickup.stage), 4);
        ID(786, a->pickup.chute);
        BYTES(790, a, offsetof(alien_data, pickup.tail), 24);
    } else if (a->flags & 0x40000000u) {
        /* A cow follows the player's position or a live actor's position.
         * The PC wrote the address itself. Use the existing save IDs here. */
        if (r->reading) {
            a->cow.target_id = disk_int(r->bytes + 770);
        } else {
            int id = 0;
            for (int i = 0; i < num_arenas && !id; ++i)
                for (alien_data *t = arena_list.g_arenas[i].alive_alien; t; t = t->next)
                    if (&t->pos == a->cow.target) {
                        id = t->saveId;
                        break;
                    }
            put32(r->bytes + 770, id);
        }
        WORDS(774, a, offsetof(alien_data, cow.delay), 1);
    } else {
        /* Remaining inline variants are rotation, scalar and sprite data. */
        BYTES(770, a, offsetof(alien_data, context), 44);
    }
}

static void record_damp(SaveRecord *r, Damp *d)
{
    if (r->reading) memset(d, 0, sizeof *d);
    WORDS(0, d, offsetof(Damp, pos), 19);
    ARENA(76, d->player_arena);
    WORDS(80, d, offsetof(Damp, cursor), 5);
    ID(100, d->attachment);
    WORDS(104, d, offsetof(Damp, view), 16);
    ARENA(168, d->arenashow);
    WORDS(172, d, offsetof(Damp, camera), 12);
    ID(220, d->focus);
    WORDS(224, d, offsetof(Damp, movement), 13);
    WORDS(284, d, offsetof(Damp, song_volume), 1);
    WORDS(296, d, offsetof(Damp, previous_song_volume), 3);
    ARENA(308, d->g_current_arena);
    WORDS(312, d, offsetof(Damp, active), 11);
    ARENA(356, d->oldarena);
    ARENA(360, d->oldarenashow);
    WORDS(364, d, offsetof(Damp, song_loading), 1);
    ARENA(368, d->song_overlay);
    BYTES(372, d, offsetof(Damp, music), 24);
    WORDS(396, d, offsetof(Damp, vars), 14);
    ID(452, d->platform_object);
    WORDS(456, d, offsetof(Damp, palettes), 3);
    WORDS(532, d, offsetof(Damp, collision), 15);
    if (r->reading) {
        if (mdk_u32le(r->bytes + 592)) d->on_floor = &floorFace;
        if (mdk_u32le(r->bytes + 596)) d->standplane = &floorPlane;
    } else {
        put32(r->bytes + 592, d->on_floor != NULL);
        put32(r->bytes + 596, d->standplane != NULL);
    }
    WORDS(600, d, offsetof(Damp, activepowerup), 2);
    ID(608, d->decoy);
    ID(612, d->interesting_bomb);
    WORDS(616, d, offsetof(Damp, count), 1);
    ID(620, d->touched_objects);
    ID(624, d->mount);
    WORDS(628, d, offsetof(Damp, inventory), 14);
    WORDS(688, d, offsetof(Damp, used_codes), 2);
    ID(696, d->health_bar_object);
    WORDS(700, d, offsetof(Damp, delay), 1);
    ARENA(704, d->teleport);
    WORDS(708, d, offsetof(Damp, teleport_pos), 4);
}

static inline void record_packet(SaveRecord *r, unsigned tag, void *data, int size)
{
    switch (tag) {
    case PK_MORE: {
        More *m = data;
        WORDS(0, m, offsetof(More, version), 8);
        ID(32, m->target);
        WORDS(36, m, offsetof(More, event), 4);
        break;
    }
    case PK_PLAY: {
        Player *p = data;
        WORDS(0, p, offsetof(Player, health), 49);
        BYTES(196, p, offsetof(Player, bullets_loaded), 3);
        WORDS(199, p, offsetof(Player, load_time), 10);
        break;
    }
    case PK_DAMP: record_damp(r, data); break;
    case PK_ALIE: record_alien(r, data); break;
    case PK_AREN: {
        arena_struct *a = data;
        if (r->reading) memset(a, 0, sizeof *a);
        BYTES(0, a, offsetof(arena_struct, name), 12);
        WORDS(12, a, offsetof(arena_struct, nverts), 4);
        WORDS(56, a, offsetof(arena_struct, nhot), 1);
        WORDS(68, a, offsetof(arena_struct, flags), 6);
        BYTES(108, a, offsetof(arena_struct, bspcolflg), 32);
        WORDS(140, a, offsetof(arena_struct, bspviscmd), 35);
        r->bytes += 280;
        record_alien(r, &a->control);
        r->bytes -= 280;
        WORDS(1094, a, offsetof(arena_struct, bounds), 6);
        WORDS(1122, a, offsetof(arena_struct, normalzang), 1);
        break;
    }
    case PK_FAND: {
        Fan *f = data;
        if (r->reading) f->next = NULL;
        ARENA(4, f->arena);
        SCRIPT(8, f->script);
        WORDS(12, f, offsetof(Fan, state), 15);
        break;
    }
    case PK_BULL: {
        Bullet *b = data;
        if (r->reading) memset(b, 0, sizeof *b);
        WORDS(0, b, offsetof(Bullet, state), 6);
        ARENA(24, b->arena);
        WORDS(32, b, offsetof(Bullet, pos), 45);
        if (r->reading) b->moveme = bullet_index_to_fn(disk_int(r->bytes + 212));
        else put32(r->bytes + 212, bulletIndex(b->moveme));
        ID(216, b->owner);
        if (r->reading) b->has_part = mdk_u32le(r->bytes + 220) != 0;
        else put32(r->bytes + 220, b->part != NULL);
        if (b->moveme == BulletMoveGrenadePath) {
            SCRIPT(224, b->mortar_path);
        } else {
            WORDS(224, b, offsetof(Bullet, partIndex), 1);
        }
        WORDS(228, b, offsetof(Bullet, extra), 6);
        break;
    }
    case PK_GAME: case PK_CAME: case PK_RATE: case PK_KEYS:
        record_words(r, 0, data, size / 4);
        break;
    default:
        if (size) record_bytes(r, 0, data, size);
        break;
    }
}

#undef ARENA
#undef SCRIPT
#undef ID
#undef WORDS
#undef SHORTS
#undef BYTES
