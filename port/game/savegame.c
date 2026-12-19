/* Save stream, packet serialization and demo playback. */
#include "state.h"
#include "game.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "mdkmem.h"
#include "menu.h"
#include "video.h"
#include "mdkfile.h"
#include "savegame.h"
#include "save_records.h"
#include "native2d.h"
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

#pragma pack(1)
typedef struct { unsigned tag; int size; } Packet;
typedef struct { int state, level, reserved, health, deaths, air_strike; } Game;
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
    byte header[8];
    put32(header, saveSize);
    put32(header + 4, checksum);
    fwrite(header, 1, sizeof header, saveFile);
    return 1;
}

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
    byte header[8];
    put32(header, saveSize);
    put32(header + 4, checksum);
    fwrite(header, 1, sizeof header, saveFile);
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

    byte header[8];
    if (fread(header, 1, sizeof header, saveFile) != sizeof header) {
        fclose(saveFile);
        saveFile = NULL;
        return 0;
    }
    saveSize = disk_int(header);
    checksum = mdk_u32le(header + 4);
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
    int value = fgetc(saveFile);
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

static inline void skipBuffer(int count)
{
    while (count-- > 0)
        getByte();
}

static inline void closeSave(void)
{
    if (saveFile) {
        fclose(saveFile);
        saveFile = NULL;
    }
}

Demo demo = { 0 };
int quietSave = 0;
Packet packetTable[32] = {
    { PK_DEMO, 0 }, { PK_DEND, 0 }, { PK_KEYS, 20 }, { PK_RATE, 4 },
    { PK_SAVE, 2 }, { PK_SEND, 0 }, { PK_GAME, sizeof(Game) }, { PK_THMB, sizeof(Thumbnail) },
    { PK_MORE, 52 }, { PK_PLAY, 239 }, { PK_DAMP, 724 },
    { PK_CAME, 200 }, /* Legacy camera prefix, before the three scale floats. */
    { PK_AREN, 1126 }, { PK_ALIE, 814 },
    { PK_FAND, 72 }, { PK_BULL, 252 }
};

extern int eventState;

extern Point3D eventPosition;
extern alien_data *alternate_target;
extern badguy enemies[];
extern Bullet bullets[3];

Triangle floorFace = { 0, 1, 2, -1 };
Plane3D floorPlane = { 0, 0, 1, 0 };
FILE *saveFile = NULL;

extern alien_data *get_free_alien(arena_struct *arena);
extern Fan *FAN_GetNewFan(arena_struct *arena);
extern void bullet_fix_enemy(Bullet *);
extern void force_load_arena(arena_struct *), show_arena(arena_struct *);
extern void zap_framerate(Timing *);

void SAVE_WritePacket(unsigned, const void *);
int readSizedPacket(unsigned, void *, int *);
int SAVE_ReadPacket(unsigned, void *);
Packet *SAVE_GetPacket(unsigned);
void SAVE_StopDemoPlayback(void);
alien_data *findAlien(int);

#define LOAD_ID(field) ((field) = findAlien(field##_id))

void SAVE_WriteTravData(void)
{
    int i, id, n;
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
        arena = &arena_list.g_arenas[i];
        a = &arena->control;
        a->saveId = id++;
        for (a = arena->alive_alien; a; a = a->next)
            a->saveId = id++;
    }
    more.version = arena_list.command_size;
    more.ticks = GAME_STATE.town_ticks;
    more.duration = GAME_STATE.town_duration;
    more.last_time_left = GAME_STATE.last_time_left;
    more.scope = GAME_STATE.scope_view;
    more.loop = GAME_STATE.frame_count;
    more.blink = GAME_STATE.blink_counter;
    more.sky = GAME_STATE.backdraw;
    more.target = alternate_target;
    more.event = eventState;
    more.position = eventPosition;
    SAVE_WritePacket(PK_MORE, &more);
    SAVE_WritePacket(PK_PLAY, &player);

    copy = damp_loc;
    copy.song_a = NULL;
    copy.song_b = NULL;
    copy.previous_song_a = NULL;
    copy.previous_song_b = NULL;
    for (i = 0; i < 16; i++)
        copy.overlay_sounds[i] = NULL;
    copy.debris = NULL;
    SAVE_WritePacket(PK_DAMP, &copy);
    SAVE_WritePacket(PK_CAME, &camera);
    for (i = 0; i < num_arenas; i++) {
        arena = &arena_list.g_arenas[i];
        saved = *arena;
        /* Reuse the two geometry counts for the lists following AREN. */
        n = 0;
        for (a = arena->alive_alien; a; a = a->next)
            n++;
        saved.nverts = n;
        n = 0;
        for (fan = arena->fans; fan; fan = fan->next)
            n++;
        saved.ntris = n;
        SAVE_WritePacket(PK_AREN, &saved);
        for (a = arena->alive_alien; a; a = a->next) {
            alien = *a;
            SAVE_WritePacket(PK_ALIE, &alien);
        }
        for (fan = arena->fans; fan; fan = fan->next) {
            f = *fan;
            SAVE_WritePacket(PK_FAND, &f);
        }
    }
    for (i = 0; i < 3; i++) {
        shot = &bullets[i];
        bullet = *shot;
        bullet.transient = NULL;
        SAVE_WritePacket(PK_BULL, &bullet);
    }
}

void SAVE_GameData(void)
{
    Game game = {0};
    if (!simpleSave)
        game.state = 1003;
    else if (GAME_STATE.game_state != 6)
        game.state = 3;
    else
        game.state = 6;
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
    LOAD_ID(a->commander);
    LOAD_ID(a->gluealien);
    LOAD_ID(a->buddy);
    if ((a->flags & 0x200000) && !(a->flags & 0x102000))
        LOAD_ID(a->pickup.chute);
    else if ((a->flags & 0x40000000u) && !(a->flags & 0x102000)) {
        alien_data *target = findAlien(a->cow.target_id);
        a->cow.target = target ? &target->pos : &damp_loc.pos;
    }
}

/* Restores the level state that a saved game holds. */
int SAVE_ReadTravData(void)
{
    int size, count, k, j, i;
    Fan *fan, *nextFan;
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
    MDK_SetupLevel(GAME_STATE.level_index);
    traversal_init(2);
    if (more.version != arena_list.command_size) {
        show_error("Mismatch Version on Save File");
        return 0;
    }
    GAME_STATE.town_ticks = more.ticks;
    GAME_STATE.town_duration = more.duration;
    GAME_STATE.last_time_left = more.duration;
    GAME_STATE.scope_view = more.scope;
    GAME_STATE.frame_count = more.loop;
    GAME_STATE.blink_counter = more.blink;
    GAME_STATE.backdraw = more.sky;
    eventState = more.event;
    eventPosition = more.position;
    if (!SAVE_ReadPacket(PK_DAMP, &copy))
        return 0;
    size = sizeof(camera);
    if (!readSizedPacket(PK_CAME, &camera, &size))
        return 0;
    if (size != sizeof(camera)) {
        if (size == 200)
            camera.scale[0] = camera.scale[1] = camera.scale[2] = 1.0f;
        else {
            sprintf(message, "SAVE CORRUPT: CAMERA size want %d, found %d", 200, size);
            show_error(message);
        }
    }
    damp_loc = copy;
    for (i = 0; i < num_arenas; i++) {
        arena = &arena_list.g_arenas[i];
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
            if (!get_free_alien(&arena_list.g_arenas[i])) {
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
            if (!FAN_GetNewFan(&arena_list.g_arenas[i])) {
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

    alternate_target = findAlien(more.target_id);
    LOAD_ID(damp_loc.attachment);
    LOAD_ID(damp_loc.focus);
    damp_loc.song_a = NULL;
    damp_loc.song_b = NULL;
    damp_loc.previous_song_a = NULL;
    damp_loc.previous_song_b = NULL;
    LOAD_ID(damp_loc.platform_object);
    for (i = 0; i < 16; i++)
        damp_loc.overlay_sounds[i] = NULL;
    if (damp_loc.on_floor) damp_loc.on_floor = &floorFace;
    if (damp_loc.standplane) damp_loc.standplane = &floorPlane;
    LOAD_ID(damp_loc.decoy);
    LOAD_ID(damp_loc.interesting_bomb);
    LOAD_ID(damp_loc.touched_objects);
    LOAD_ID(damp_loc.mount);
    damp_loc.debris = NULL;
    LOAD_ID(damp_loc.health_bar_object);

    for (k = 0; k < num_arenas; k++) {
        arena = &arena_list.g_arenas[k];
        do_create_alien(&arena->control);
        arena->control.model = enemies;
        for (a = arena->alive_alien; a; a = a->next)
            do_create_alien(a);
    }
    for (j = 0; j < 3; j++) {
        shot = &bullets[j];
        shot->transient = NULL;
        LOAD_ID(shot->owner);
        int has_part = shot->has_part;
        shot->part = NULL;
        if (shot->active && has_part && shot->owner && shot->owner->model &&
            shot->moveme != BulletMoveGrenadePath && shot->partIndex >= 0 &&
            shot->partIndex < shot->owner->model->numobjs)
            shot->part = &shot->owner->model->objlist[shot->partIndex];
        bullet_fix_enemy(shot);
    }
    arena = damp_loc.g_current_arena;
    damp_loc.g_current_arena = NULL;
    damp_loc.song_overlay = NULL;
    damp_loc.song_loading = 0;
    damp_loc.corr_loading = 0;
    damp_loc.mat_loading = 0;
    force_load_arena(arena);
    show_arena(damp_loc.player_arena);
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
    simpleSave = game.state < 1000;
    if (simpleSave)
        GAME_STATE.game_state = game.state;
    else
        GAME_STATE.game_state = game.state - 1000;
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
    byte bytes[sizeof(Thumbnail)] = {0};
    SaveRecord r = {bytes, 0, 1};
    byte header[8];
    put32(header, tag);
    put32(header + 4, p->size);
    SAVE_WriteData(8, header);
    record_packet(&r, tag, (void *)data, p->size);
    SAVE_WriteData(p->size, bytes);
}

static Packet read_packet_header(void)
{
    byte header[8];
    getBuffer(8, header);
    return (Packet){mdk_u32le(header), disk_int(header + 4)};
}

static int read_record(unsigned tag, void *data, int size)
{
    byte bytes[sizeof(Thumbnail)];
    SaveRecord r = {bytes, 1, 1};
    if (size < 0 || (size_t)size > sizeof bytes) return 0;
    getBuffer(size, bytes);
    if (feof(saveFile) || ferror(saveFile)) return 0;
    record_packet(&r, tag, data, size);
    return r.valid;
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
    got = read_packet_header();
    *size = got.size;
    if (got.tag != p->tag || got.size > limit) {
        if (!quietSave && got.tag != PK_DEND) {
            sprintf(message, "SAVE CORRUPT: want %c%c%c%c:%d, found %c%c%c%c:%d",
                    CHARS(tag), p->size, CHARS(got.tag), got.size);
            show_error(message);
        }
        return 0;
    }
    return read_record(tag, data, got.size);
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
    got = read_packet_header();
    if (got.tag != p->tag || got.size != p->size) {
        if (!quietSave && got.tag != PK_DEND) {
            sprintf(message, "SAVE CORRUPT: want %c%c%c%c:%d, found %c%c%c%c:%d",
                    CHARS(tag), p->size, CHARS(got.tag), got.size);
            show_error(message);
        }
        return 0;
    }
    return read_record(tag, data, p->size);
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
    got = read_packet_header();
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
    demo.demototalframes = demo.playbacktotalframes = 0;
    sprintf(path, "demo/%s", fn);
    if (!openDemoSave(path)) {
        sprintf(message, "Cannot open demo file %s", path);
        show_error(message);
        return 0;
    }
    demo.playing = 1;
    zap_framerate(&g_timing);
    if (!SAVE_ReadPacket(PK_DEMO, NULL) || !SAVE_ReadPacket(PK_KEYS, demo.data) ||
        !SAVE_ReadPacket(PK_RATE, &g_timing.rate)) {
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
        SAVE_WriteClose();
        demo.playing = 0;
    }
}

void captureThumbnail(Thumbnail *thumb)
{
    unsigned short *pixels;
    int pitch, x, y, i, best, colour;
    byte *dest = &thumb->image[0][0];
    unsigned short samples[45 * 64];
    int gpu = native2d_thumbnail(samples);
    if (gpu) {
        pixels = samples;
        pitch = 64;
    } else {
        lockFrame(&pixels, &pitch);
        pitch = (pitch >> 1) * 8;
        pixels += 44;
    }
    read_palette(thumb->palette);
    for (y = 0; y < 45; y++) {
        for (x = 0; x < 64; x++) {
            colour = pixels[gpu ? x : x * 8];
            best = 0;
            for (i = 0; i < 256; i++)
                if (abs(palette_remap[i] - colour) < abs(palette_remap[best] - colour))
                    best = i;
            *dest++ = best;
        }
        pixels += pitch;
    }
    if (!gpu)
        unlockFrame();
}
extern void report_error(char *);
/* UNRESOLVED: unexplained game state comparison */ int SAVE_RecordGame(char *name, Thumbnail *thumb, int simple)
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
    quietSave = 1;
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
        arena = &arena_list.g_arenas[i];
        a = &arena->control;
        if (id == a->saveId)
            return a;
        for (a = arena->alive_alien; a; a = a->next)
            if (id == a->saveId)
                return a;
    }
    return NULL;
}
