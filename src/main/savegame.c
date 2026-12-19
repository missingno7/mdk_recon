/* Save stream, packet serialization and demo playback. */
#define LEVEL_DATA_AS_RECORD
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "mdkmem.h"
#include "menu.h"
#include "video.h"
#include "mdkfile.h"
#include "savegame.h"
#pragma pack(1)
extern FILE *saveFile;
long saveSize;
unsigned char *saveBuffer;
int saveFill, simpleSave;
unsigned checksum;
typedef struct { unsigned char key, step; } SaveHeader;
SaveHeader cipher;
#pragma pack()
enum { HEADER_SIZE = 8, FLUSH_SIZE = 128, BUFFER_SIZE = 512 };
#include "game.h"
unsigned relativeOffset(unsigned address, unsigned base)
{
    if (address < base)
        return (unsigned)-1;
    return address - base;
}
unsigned CREATE_PTR(unsigned offset, unsigned base)
{
    if (offset != (unsigned)-1)
        return offset + base;
    return 0;
}

/* PC memory images in packets. Opaque ranges are fields not used by this TU. */
#include "player.h"
#include "traverse.h"
#pragma pack(1)
typedef struct { unsigned tag; int size; } Packet;
typedef struct { int state, level, reserved, health, deaths, air_strike; } Game;




































































































































typedef struct {
    int version;
    float ticks, duration, last_time_left;
    int scope, loop, blink, sky;
    alien_data *target;
    int event;
    Point3D position;
} More;
#pragma pack()
/* Reserve two words for length and checksum. */

int SAVE_WriteOpen(const char *name)
{
    cipher.key = cipher.step = 0;
    saveFile = fopen(name, "wb");
    if (!saveFile)
        return 0;

    saveBuffer = MemAllocMsg(BUFFER_SIZE, "sb", SOURCE, __LINE__);
    saveSize = checksum = saveFill = 0;
    fwrite(&saveSize, 1, sizeof(saveSize), saveFile);
    fwrite(&checksum, 1, sizeof(checksum), saveFile);
    return 1;
}
/* The checksum sums stored payload bytes after the stream transformation. It excludes the outer header. */
void putByte(int value)
{
    if (cipher.key || cipher.step) {
        value ^= cipher.key;
        cipher.key += cipher.step;
    }
    checksum += value;
    saveBuffer[saveFill++] = value;
    if (saveFill >= FLUSH_SIZE) {
        fwrite(saveBuffer, 1, saveFill, saveFile);
        saveFill = 0;
    }
}

void SAVE_WriteData(int count, const unsigned char *p)
{
    while (count-- > 0)
        putByte(*p++);
}














void SAVE_WriteClose(void)
{
    if (saveFill)
        fwrite(saveBuffer, 1, saveFill, saveFile);

    saveSize = ftell(saveFile);
    fseek(saveFile, 0, SEEK_SET);
    fwrite(&saveSize, 1, sizeof(saveSize), saveFile);
    fwrite(&checksum, 1, sizeof(checksum), saveFile);
    fclose(saveFile);
    saveFile = NULL;

    mem_free(saveBuffer, SOURCE, __LINE__);
}

int checkSave(void)
{
    unsigned char block[256];
    int remaining, count, i;
    unsigned sum;
    cipher.key = cipher.step = 0;

    fread(&saveSize, 1, sizeof(saveSize), saveFile);
    fread(&checksum, 1, sizeof(checksum), saveFile);
    fseek(saveFile, 0, SEEK_END);
    remaining = ftell(saveFile);
    if (remaining != saveSize) {
        fclose(saveFile);
        saveFile = NULL;
        return 0;
    }

    fseek(saveFile, HEADER_SIZE, SEEK_SET);
    remaining -= HEADER_SIZE;
    sum = 0;
    while (remaining > 0) {
        count = remaining;
        if (count > 256)
            count = 256;
        fread(block, 1, count, saveFile);
        for (i = 0; i < count; ++i)
            sum += block[i];
        remaining -= count;
    }
    if (sum != checksum) {
        fclose(saveFile);
        saveFile = NULL;
        return 0;
    }
    fseek(saveFile, HEADER_SIZE, SEEK_SET);
    return 1;
}

int openSave(const char *name)
{
    saveFile = fopen(name, "rb");
    if (!saveFile)
        return 0;
    return checkSave();
}

int openDemoSave(char *name)
{
    saveFile = mdk_fopen_cd(name, "rb");
    if (!saveFile)
        return 0;
    return checkSave();
}

int getByte(void)
{
    int value = fgetc(saveFile); /* Trust checkSave to verify the complete payload. */
    if (cipher.key || cipher.step) {
        value ^= cipher.key;
        cipher.key += cipher.step;
    }
    return value;
}

void getBuffer(int count, unsigned char *p)
{
    while (count-- > 0)
        *p++ = getByte();
}

__inline void skipBuffer(int count)
{
    while (count-- > 0)
        getByte();
}

__inline void closeSave(void)
{
    if (saveFile) {
        fclose(saveFile);
        saveFile = NULL;
    }
}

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

#define CHECK_SIZE(type, bytes) typedef char check_##type[(sizeof(type) == bytes) ? 1 : -1]
CHECK_SIZE(arena_struct, 1126);
CHECK_SIZE(alien_data, 814);
CHECK_SIZE(Fan, 72);
CHECK_SIZE(Bullet, 252);
CHECK_SIZE(Player, 239);
CHECK_SIZE(Damp, 724);
CHECK_SIZE(Camera, 212);
CHECK_SIZE(More, 52);

Demo demo = { 0 };
int quietSave = 0;
Packet packetTable[32] = {
    { PK_DEMO, 0 }, { PK_DEND, 0 }, { PK_KEYS, sizeof(demo.data) }, { PK_RATE, 4 },
    { PK_SAVE, 2 }, { PK_SEND, 0 }, { PK_GAME, sizeof(Game) }, { PK_THMB, sizeof(Thumbnail) },
    { PK_MORE, sizeof(More) }, { PK_PLAY, sizeof(Player) }, { PK_DAMP, sizeof(Damp) },
    { PK_CAME, sizeof(CameraView) }, /* Legacy camera prefix, before the three scale floats. */
    { PK_AREN, sizeof(arena_struct) }, { PK_ALIE, sizeof(alien_data) },
    { PK_FAND, sizeof(Fan) }, { PK_BULL, sizeof(Bullet) }
};
extern int num_arenas;
#include "fields.h"
extern int eventState;

extern Point3D eventPosition;
extern alien_data *alternate_target;
#pragma pack(1)
#include "world.h"
#pragma pack()
extern byte *command_table;
extern badguy enemies[];
extern Bullet bullets[3];



#include "bsp.h"
Triangle floorFace = { 0, 1, 2, -1 };
Plane3D floorPlane = { 0, 0, 1, 0 };
FILE *saveFile = NULL;

extern alien_data *get_free_alien(arena_struct *arena);
extern Fan *FAN_GetNewFan(arena_struct *arena);
extern unsigned bulletIndex(unsigned), bullet_index_to_fn(unsigned);
extern void bullet_fix_enemy(Bullet *);
extern void force_load_arena(arena_struct *), show_arena(arena_struct *);
extern void zap_framerate(Timing *);

void SAVE_WritePacket(unsigned, const void *);
int readSizedPacket(unsigned, void *, int *);
int SAVE_ReadPacket(unsigned, void *);
Packet *SAVE_GetPacket(unsigned);
void SAVE_StopDemoPlayback(void);
alien_data *findAlien(int);
/* PC pointer slots are 32-bit. Offsets and numeric IDs encode null differently. */
#define ENCODE_PTR(type, p, base) ((type)relativeOffset((unsigned)(p), (unsigned)(base)))
#define DECODE_PTR(type, p, base) ((type)CREATE_PTR((unsigned)(p), (unsigned)(base)))
#define STORE_ID(p) ((p) = (alien_data *)((p) ? (p)->saveId : 0))
#define LOAD_ID(p) ((p) = findAlien((int)(p)))
#define STORE_ARENA(p) ((p) = ENCODE_PTR(arena_struct *, p, ARENAS))
#define LOAD_ARENA(p) ((p) = DECODE_PTR(arena_struct *, p, ARENAS))
#define STORE_SCRIPT(p) ((p) = ENCODE_PTR(void *, p, command_table))
#define LOAD_SCRIPT(p) ((p) = DECODE_PTR(void *, p, command_table))

void storeAlien(alien_data *a)
{
    int i;
    a->model = NULL;
    STORE_ARENA(a->arena);
    STORE_SCRIPT(a->path);
    STORE_SCRIPT(a->cmdptr);
    STORE_SCRIPT(a->ordercmdptr);
    STORE_SCRIPT(a->death_command);
    STORE_SCRIPT(a->anim);
    STORE_ID(a->commander);
    STORE_SCRIPT(a->soundno);
    STORE_SCRIPT(a->hitsound);
    STORE_SCRIPT(a->diesound);
    a->ambient = NULL;
    STORE_SCRIPT(a->ambname);
    STORE_SCRIPT(a->pauseloc);
    for (i = 0; i < 4; i++)
        STORE_SCRIPT(a->gosubsr[i]);
    for (i = 0; i < 4; i++)
        STORE_SCRIPT(a->gosubsl[i]);
    STORE_ID(a->gluealien);
    STORE_ID(a->buddy);
    STORE_ARENA(a->newarena);
    if (a->flags & 0x200000)
        STORE_ID(a->target);
    if (a->flags & 0x100000) {
        a->context = ENCODE_PTR(void *, a->context, ARENAS);
        STORE_SCRIPT(a->script);
        STORE_SCRIPT(a->command);
        STORE_SCRIPT(a->commands[0]);
        STORE_SCRIPT(a->commands[1]);
        STORE_SCRIPT(a->commands[2]);
        STORE_SCRIPT(a->commands[3]);
    }
    if (a->flags & 0x2000)
        STORE_SCRIPT(a->context);
}

void SAVE_WriteTravData(void)
{
    int i, id, list_count;
    arena_struct *arena;
    alien_data *a;
    Fan *fan;
    arena_struct saved;
    alien_data alien;
    Damp copy;
    Bullet bullet, *shot;
    Fan f;
    More more;

    id = 1;
    for (i = 0; i < num_arenas; i++) {
        arena = &ARENAS[i];
        a = &arena->control;
        a->saveId = id++;
        for (a = arena->alive_alien; a; a = a->next)
            a->saveId = id++;
    }
    more.version = LEVEL_DATA.command_size;
    more.ticks = town_ticks;
    more.duration = town_duration;
    more.last_time_left = last_time_left;
    more.scope = scope_view;
    more.loop = FIELD(frame_count);
    more.blink = FIELD(blink_counter);
    more.sky = FIELD(sky_mode);
    more.target = alternate_target;
    more.event = eventState;
    more.position = eventPosition;
    STORE_ID(more.target);
    SAVE_WritePacket(PK_MORE, &more);
    SAVE_WritePacket(PK_PLAY, &player);

    copy = damp_loc;
    STORE_ARENA(copy.arena);
    STORE_ID(copy.collis.alplat);
    STORE_ARENA(copy.arenashow);
    STORE_ID(copy.lockalien);
    copy.song_a = NULL;
    copy.song_b = NULL;
    copy.previous_song_a = NULL;
    copy.previous_song_b = NULL;
    STORE_ARENA(copy.current_arena);
    STORE_ARENA(copy.oldarena);
    STORE_ARENA(copy.oldarenashow);
    STORE_ARENA(copy.song_overlay);
    STORE_ID(copy.alienplat);
    for (i = 0; i < 16; i++)
        copy.ovsounds[i] = NULL;
    STORE_ID(copy.decoy);
    STORE_ID(copy.wmib);
    STORE_ID(copy.aliencoll);
    STORE_ID(copy.controlalien);
    copy.debris_list = NULL;
    STORE_ID(copy.alienhealth);
    STORE_ARENA(copy.teleport.newarena);
    SAVE_WritePacket(PK_DAMP, &copy);
    SAVE_WritePacket(PK_CAME, &camera);
    for (i = 0; i < num_arenas; i++) {
        arena = &ARENAS[i];
        saved = *arena;
        /* Reuse the two geometry counts for the lists following AREN. */
        list_count = 0;
        for (a = arena->alive_alien; a; a = a->next)
            list_count++;
        saved.nverts = list_count;
        list_count = 0;
        for (fan = arena->fans; fan; fan = fan->next)
            list_count++;
        saved.ntris = list_count;
        storeAlien(&saved.control);
        SAVE_WritePacket(PK_AREN, &saved);
        for (a = arena->alive_alien; a; a = a->next) {
            alien = *a;
            storeAlien(&alien);
            SAVE_WritePacket(PK_ALIE, &alien);
        }
        for (fan = arena->fans; fan; fan = fan->next) {
            f = *fan;
            STORE_ARENA(f.arena);
            STORE_SCRIPT(f.script);
            SAVE_WritePacket(PK_FAND, &f);
        }
    }
    for (i = 0; i < 3; i++) {
        shot = &bullets[i];
        bullet = *shot;
        STORE_ARENA(bullet.arena);
        bullet.transient = NULL;
        bullet.kind = bulletIndex(bullet.kind);
        STORE_ID(bullet.owner);
        SAVE_WritePacket(PK_BULL, &bullet);
    }
}

void SAVE_GameData(void)
{
    Game game;
    if (!simpleSave)
        game.state = (SAVE_FULL_BIAS + ModeTraversal);
    else if (GAME_STATE.game_state != 6)
        game.state = 3;
    else
        game.state = 6;
    /* The PC writer emits the reserved word with its stack contents intact. */
    game.level = GAME_STATE.level_index;
    game.deaths = player.deaths;
    game.air_strike = player.air_strike;
    if (player.health > 100 || !simpleSave)
        game.health = player.health;
    else
        game.health = 100;
    SAVE_WritePacket(PK_GAME, &game);
    if (!simpleSave)
        SAVE_WriteTravData();
}

void do_create_alien(alien_data *a)
{
    int i;
    a->model = NULL;
    LOAD_ARENA(a->arena);
    LOAD_SCRIPT(a->path);
    LOAD_SCRIPT(a->cmdptr);
    LOAD_SCRIPT(a->ordercmdptr);
    LOAD_SCRIPT(a->death_command);
    LOAD_SCRIPT(a->anim);
    LOAD_ID(a->commander);
    LOAD_SCRIPT(a->soundno);
    LOAD_SCRIPT(a->hitsound);
    LOAD_SCRIPT(a->diesound);
    a->ambient = NULL;
    LOAD_SCRIPT(a->ambname);
    for (i = 0; i < 8; i++)
        a->wounds[i] = NULL;
    LOAD_SCRIPT(a->pauseloc);
    for (i = 0; i < 4; i++)
        LOAD_SCRIPT(a->gosubsr[i]);
    for (i = 0; i < 4; i++)
        LOAD_SCRIPT(a->gosubsl[i]);
    LOAD_ID(a->gluealien);
    if (a->standface) a->standface = &floorFace;
    if (a->standplane) a->standplane = &floorPlane;
    LOAD_ID(a->buddy);
    LOAD_ARENA(a->newarena);
    if (a->flags & 0x200000)
        LOAD_ID(a->target);
    if (a->flags & 0x100000) {
        a->context = DECODE_PTR(void *, a->context, ARENAS);
        LOAD_SCRIPT(a->script);
        LOAD_SCRIPT(a->command);
        LOAD_SCRIPT(a->commands[0]);
        LOAD_SCRIPT(a->commands[1]);
        LOAD_SCRIPT(a->commands[2]);
        LOAD_SCRIPT(a->commands[3]);
    }
    if (a->flags & 0x2000)
        LOAD_SCRIPT(a->context);
}
/* Restores the level state that a saved game holds. */
int SAVE_ReadTravData(void)
{
    int size, count, k, j, i;
    Fan *cursor, *fan, *nextFan;
    Bullet *shot;
    alien_data *next, *a;
    arena_struct *arena;
    arena_struct saved;
    alien_data alien;
    Damp copy;
    char message[100];
    Fan f;
    More more;

    if (!SAVE_ReadPacket(PK_MORE, &more))
        return 0;
    if (!SAVE_ReadPacket(PK_PLAY, &player))
        return 0;
    MDK_SetupLevel(level_index);
    traversal_init(2);
    if (more.version != LEVEL_DATA.command_size) {
        show_error("Mismatch Version on Save File");
        return 0;
    }
    town_ticks = more.ticks;
    town_duration = more.duration;
    last_time_left = more.duration; /* Restore time left from duration despite the separate saved field. */
    scope_view = more.scope;
    FIELD(frame_count) = more.loop;
    FIELD(blink_counter) = more.blink;
    FIELD(sky_mode) = more.sky;
    alternate_target = more.target;
    eventState = more.event;
    eventPosition = more.position;
    if (!SAVE_ReadPacket(PK_DAMP, &copy))
        return 0;
    size = sizeof(camera);
    if (!readSizedPacket(PK_CAME, &camera, &size))
        return 0;
    if (size != sizeof(camera)) {
        if (size == sizeof(CameraView))
            camera.scale[0] = camera.scale[1] = camera.scale[2] = 1.0f;
        else { /* The original diagnostic prints a literal d and continues. */
            sprintf(message, "SAVE CORRUPT: CAMERA size want %d, found d", 200, size);
            show_error(message);
        }
    }
    damp_loc = copy;
    for (i = 0; i < num_arenas; i++) {
        arena = &ARENAS[i];
        if (!SAVE_ReadPacket(PK_AREN, &saved))
            return 0;
        arena->flags = saved.flags;
        for (j = 0; j < 4; j++)
            arena->vars[j] = saved.vars[j];
        arena->varflags = saved.varflags;
        memcpy(arena->bspcolflg, saved.bspcolflg, sizeof(saved.bspcolflg));
        memcpy(arena->bspvisflg, saved.bspvisflg, sizeof(saved.bspvisflg));
        memcpy(arena->bspviscmd, saved.bspviscmd, sizeof(saved.bspviscmd));
        memcpy(arena->bspvisdamage, saved.bspvisdamage, sizeof(saved.bspvisdamage));
        arena->bspvisoff1 = saved.bspvisoff1;
        arena->bspvisoff2 = saved.bspvisoff2;
        arena->bspvisoff3 = saved.bspvisoff3;
        arena->control = saved.control;
        arena->normalzang = saved.normalzang;
        count = saved.nverts;
        for (j = 0; j < count; j++) {
            if (!get_free_alien(&ARENAS[i])) {
                debug_error("Error creating aliens from save file");
                return 0;
            }
        }
        for (a = arena->alive_alien; a; a = a->next) {
            if (!SAVE_ReadPacket(PK_ALIE, &alien))
                return 0;
            next = a->next;
            *a = alien;
            a->next = next;
        }
        count = saved.ntris;
        for (j = 0; j < count; j++) {
            if (!FAN_GetNewFan(&ARENAS[i])) {
                debug_error("Error creating fans from save file");
                return 0;
            }
        }
        for (fan = arena->fans; fan; fan = fan->next) {
            if (!SAVE_ReadPacket(PK_FAND, &f))
                return 0;
            nextFan = fan->next;
            *fan = f;
            fan->next = nextFan;
        }
    }
    for (i = 0; i < 3; i++)
        if (!SAVE_ReadPacket(PK_BULL, &bullets[i]))
            return 0;

    LOAD_ID(alternate_target);
    LOAD_ARENA(damp_loc.arena);
    LOAD_ID(damp_loc.collis.alplat);
    LOAD_ARENA(damp_loc.arenashow);
    LOAD_ID(damp_loc.lockalien);
    damp_loc.song_a = NULL;
    damp_loc.song_b = NULL;
    damp_loc.previous_song_a = NULL;
    damp_loc.previous_song_b = NULL;
    LOAD_ARENA(damp_loc.current_arena);
    LOAD_ARENA(damp_loc.oldarena);
    LOAD_ARENA(damp_loc.oldarenashow);
    LOAD_ARENA(damp_loc.song_overlay);
    LOAD_ID(damp_loc.alienplat);
    for (i = 0; i < 16; i++)
        damp_loc.ovsounds[i] = NULL;
    if (damp_loc.standface) damp_loc.standface = &floorFace;
    if (damp_loc.standplane) damp_loc.standplane = &floorPlane;
    LOAD_ID(damp_loc.decoy);
    LOAD_ID(damp_loc.wmib);
    LOAD_ID(damp_loc.aliencoll);
    LOAD_ID(damp_loc.controlalien);
    damp_loc.debris_list = NULL;
    LOAD_ID(damp_loc.alienhealth);
    LOAD_ARENA(damp_loc.teleport.newarena);

    for (k = 0; k < num_arenas; k++) {
        arena = &ARENAS[k];
        do_create_alien(&arena->control);
        arena->control.model = enemies;
        for (a = arena->alive_alien; a; a = a->next)
            do_create_alien(a);
        for (cursor = arena->fans; cursor; cursor = cursor->next) {
            LOAD_ARENA(cursor->arena);
            LOAD_SCRIPT(cursor->script);
        }
    }
    for (j = 0; j < 3; j++) {
        shot = &bullets[j];
        LOAD_ARENA(shot->arena);
        shot->transient = NULL;
        shot->kind = bullet_index_to_fn(shot->kind);
        LOAD_ID(shot->owner);
        if (shot->active && shot->part && shot->owner)
            shot->part = &shot->owner->model->objlist[shot->partIndex];
        bullet_fix_enemy(shot);
    }
    arena = damp_loc.current_arena;
    damp_loc.current_arena = NULL;
    damp_loc.song_overlay = NULL;
    damp_loc.song_loading = 0;
    damp_loc.corr_loading = 0;
    damp_loc.mat_loading = 0;
    force_load_arena(arena);
    show_arena(damp_loc.arena);
    if (damp_loc.arenashow)
        show_arena(damp_loc.arenashow);
    traversal_resume();
    return 1;
}

int SAVE_ReadGameData(void)
{
    Game game;
    if (!SAVE_ReadPacket(PK_GAME, &game))
        return 0;
    simpleSave = game.state < SAVE_FULL_BIAS; /* Validation follows the live-state update. */
    if (simpleSave)
        GAME_STATE.game_state = game.state;
    else
        GAME_STATE.game_state = game.state - SAVE_FULL_BIAS;
    GAME_STATE.level_index = game.level;
    player.health = game.health;
    player.deaths = game.deaths;
    player.air_strike = game.air_strike;
    if (game.level >= 6 || game.level < 0 || game.health > 150 || game.health <= 0)
        return 0;
    if (!simpleSave)
        return SAVE_ReadTravData();
    return 1;
}

void SAVE_WritePacket(unsigned tag, const void *data)
{
    Packet *p = SAVE_GetPacket(tag);
    if (!p)
        return;
    SAVE_WriteData(sizeof(Packet), (const byte *)p);
    if (p->size)
        SAVE_WriteData(p->size, data);
}

#define CHARS(x) ((byte *)&(x))[0], ((byte *)&(x))[1], ((byte *)&(x))[2], ((byte *)&(x))[3]

int readSizedPacket(unsigned tag, void *data, int *size)
{
    char message[256];
    Packet got;
    Packet *p;
    int limit;

    p = SAVE_GetPacket(tag);
    if (!p) {
        if (quietSave)
            return 0;
        sprintf(message, "SAVE CORRUPT: packet %d not found", tag);
        show_error(message);
        return 0;
    }
    limit = *size;
    getBuffer(sizeof(got), (byte *)&got);
    *size = got.size;
    if (got.tag != p->tag || got.size > limit) {
        if (!quietSave && got.tag != PK_DEND) {
            sprintf(message, "SAVE CORRUPT: want %c%c%c%c:%d, found %c%c%c%c:%d",
                    CHARS(tag), p->size, CHARS(got.tag), got.size);
            show_error(message);
        }
        return 0;
    }
    if (got.size)
        getBuffer(got.size, data);
    return 1;
}

int SAVE_ReadPacket(unsigned tag, void *data)
{
    char message[256];
    Packet got;
    Packet *p;

    p = SAVE_GetPacket(tag);
    if (!p) {
        if (!quietSave) {
            sprintf(message, "SAVE CORRUPT: packet %d not found", tag);
            show_error(message);
        }
        return 0;
    }
    getBuffer(sizeof(got), (byte *)&got);
    if (got.tag != p->tag || got.size != p->size) {
        if (!quietSave && got.tag != PK_DEND) {
            sprintf(message, "SAVE CORRUPT: want %c%c%c%c:%d, found %c%c%c%c:%d",
                    CHARS(tag), p->size, CHARS(got.tag), got.size);
            show_error(message);
        }
        return 0;
    }
    if (p->size)
        getBuffer(p->size, data);
    return 1;
}

int skipPacket(unsigned tag)
{
    char message[256];
    Packet got;
    Packet *p;

    p = SAVE_GetPacket(tag);
    if (!p) {
        if (quietSave)
            return 0;
        sprintf(message, "SAVE CORRUPT: packet %d not found", tag);
        show_error(message);
        return 0;
    }
    getBuffer(sizeof(got), (byte *)&got);
    if (got.tag != p->tag || got.size != p->size) {
        if (!quietSave && got.tag != PK_DEND) {
            sprintf(message, "SAVE CORRUPT: want %c%c%c%c:%d, found %c%c%c%c:%d",
                    CHARS(tag), p->size, CHARS(got.tag), got.size);
            show_error(message);
        }
        return 0;
    }
    if (p->size)
        skipBuffer(p->size);
    return 1;
}

Packet *SAVE_GetPacket(unsigned tag)
{
    int i;
    char message[256];
    for (i = 0; i < 32; i++)
        if (packetTable[i].tag == tag)
            return &packetTable[i];
    sprintf(message, "SAVE CORRUPT: packet %d (%c%c%c%c) does not exist", tag, CHARS(tag));
    show_error(message);
    return NULL;
}

int SAVE_DemoPlayback(char *fn)
{
    char path[256], message[256];
    if (demo.playing || demo.recording)
        return 0;
    demo.recorded_units120 = demo.playback_units120 = 0;
    sprintf(path, "demo/%s", fn);
    if (!openDemoSave(path)) {
        sprintf(message, "Cannot open demo file %s", path);
        show_error(message);
        return 0;
    }
    demo.playing = 1;
    zap_framerate(&g_timing);
    if (!SAVE_ReadPacket(PK_DEMO, NULL) || !SAVE_ReadPacket(PK_KEYS, demo.data) ||
        !SAVE_ReadPacket(PK_RATE, &g_timing.units120)) {
        sprintf(message, "SAVE CORRUPT: demo file %s does not have the correct header", path);
        show_error(message);
        SAVE_StopDemoPlayback();
        return 0;
    }
    srand(12345);
    return 1;
}

void SAVE_StopDemoPlayback(void)
{
    if (demo.playing) {
        SAVE_WriteClose(); /* Playback uses the writer's cleanup. */
        demo.playing = 0;
    }
}

void captureThumbnail(Thumbnail *thumb)
{
    unsigned short *pixels;
    int pitch, x, y, i, best, colour;
    byte *dest = &thumb->image[0][0];
    lockFrame(&pixels, &pitch);
    pitch >>= 1;
    pixels += THUMB_LEFT;
    read_palette(thumb->palette);
    for (y = 0; y < 45; y++) {
        for (x = 0; x < 64; x++) {
            colour = pixels[x * THUMB_STRIDE];
            best = 0;
            for (i = 0; i < 256; i++)
                if (abs(palette_remap[i] - colour) < abs(palette_remap[best] - colour))
                    best = i;
            *dest++ = best;
        }
        pixels += pitch * 8;
    }
    unlockFrame();
}
extern void report_error(char *);
int SAVE_RecordGame(char *name, Thumbnail *thumb, int simple)
{
    char message[256];
    SaveHeader header;
    simpleSave = simple;
    if (SAVE_WriteOpen(name)) {
        header.key = rand();
        header.step = rand();
        SAVE_WritePacket(PK_SAVE, &header);
        cipher = header;
        if (GAME_STATE.game_state == 3) SAVE_WritePacket(PK_THMB, thumb); else SAVE_WritePacket(PK_THMB, thumb);
        SAVE_GameData();
        SAVE_WritePacket(PK_SEND, NULL);
        SAVE_WriteClose();
        cipher.key = cipher.step = 0;
        srand(12345);
        return 1;
    }
    {
        const char *format = gf_text_find("SV_FAIL");
        sprintf(message, format, name);
    }
    report_error(message);
    return 0;
}

int SAVE_LoadSavedGame(char *name)
{
    char message[256];
    SaveHeader header;
    simpleSave = 1;
    if (!openSave(name)) {
        sprintf(message, "Cannot load game %s", name);
        show_error(message);
        return 0;
    }
    if (!SAVE_ReadPacket(PK_SAVE, &header)) {
        sprintf(message, "SAVE CORRUPT: %s has incorrect header", name);
        show_error(message);
        closeSave();
        return 0;
    }
    cipher = header;
    MDK_SetupGame();
    srand(12345);
    if (!skipPacket(PK_THMB)) {
        closeSave();
        return 0;
    }
    if (!SAVE_ReadGameData()) {
        closeSave();
        return 0;
    }
    closeSave();
    if (simpleSave) {
        if (GAME_STATE.game_state == 3) {
            MDK_SetupLevel(GAME_STATE.level_index);
            traversal_init(0);
            return 1;
        }
        if (GAME_STATE.game_state == 6) {
            stats_init(1);
            return 1;
        }
        if (GAME_STATE.game_state != 7) {
            options_init(0);
            return 0;
        }
    }
    return 1;
}

int previewSave(char *name, Thumbnail *thumb, int *level, int *health, int *deaths, int *state)
{
    Game game;
    SaveHeader header;
    quietSave = 1;
    if (!openSave(name)) {
        quietSave = 0;
        return 0;
    }
    if (!SAVE_ReadPacket(PK_SAVE, &header)) {
        closeSave();
        quietSave = 0;
        return 0;
    }
    cipher = header;
    srand(12345);
    if (!SAVE_ReadPacket(PK_THMB, thumb)) {
        closeSave();
        quietSave = 0;
        return 0;
    }
    if (!SAVE_ReadPacket(PK_GAME, &game)) {
        closeSave();
        quietSave = 0;
        return 0;
    }
    if (level) *level = game.level;
    if (health) *health = game.health;
    if (deaths) *deaths = game.deaths;
    if (state) *state = game.state;
    closeSave();
    quietSave = 0;
    return 1;
}

int probeSave(char *name)
{
    quietSave = 1; /* Both original probe exits leave quietSave enabled. */
    if (!openSave(name))
        return 0;
    closeSave();
    return 1;
}

alien_data *findAlien(int id)
{
    int i;
    arena_struct *arena;
    alien_data *a;
    for (i = 0; i < num_arenas; i++) {
        arena = &ARENAS[i];
        a = &arena->control;
        if (id == a->saveId)
            return a;
        for (a = arena->alive_alien; a; a = a->next)
            if (id == a->saveId)
                return a;
    }
    return NULL;
}
