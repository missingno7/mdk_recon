/* Inferred path main/readcfg.c from the TU map. No retail source path in this range. */
#include "archive.h"
#include "config.h"
#include "win_types.h"
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#pragma pack(1)
typedef struct {
    int left, right, up, down, jump, side, fire, sniper, turbo, sturbo;
    int lookup, lookdown, zoomin, zoomout;
    int item[10];
    int itemnext, itemprev, itemuse, sidel, sider;
} KeyMapping;

typedef struct {
    char cddata[128], hddata[128];
    int hduse, soundidx, soundid, soundirq, sounddma, soundport;
    int soundfx, soundmusic, joyon;
    int joyminx, joycenx, joymaxx, joyminy, joyceny, joymaxy;
    int joyminz, joycenz, joymaxz, joytype;
    char joywaxesmap[7], joydaxesmap[7], joywbuttmap[5], joydbuttmap[5];
    int joywbuttons[12], joydbuttons[12];
    char mousewbuttmap[5], mousedbuttmap[5];
    int mousewbuttons[4], mousedbuttons[4];
    char mousewaxesmap[4], mousedaxesmap[4];
    float mousewxscale, mousewyscale, mousewzscale;
    float mousedxscale, mousedyscale, mousedzscale;
    KeyMapping key;
    int mouseon;
    float mouseyreversed;
    int skill, brightness, forcepcorrect, modified;
    int d3doptions, s3don, s3ddoppler, s3dfalloff;
} ConfigStruct;

typedef struct {
    char *name;
    unsigned char type;
    void *value;
} ConfigKey;
#pragma pack()

enum { DECIMAL, REAL, BOOLEAN, STRING, HEX };

/* The PC label for the whole configuration names its first member. */
#define config (*(ConfigStruct *)(void *)cddata)
extern int renderer_options, max_texture_size;

char *config_path;
char config_source;

#define KEY(name, type, field) { name, type, &config.field }
ConfigKey configuration_keys[] = {
    KEY("cddata", STRING, cddata),
    KEY("hddata", STRING, hddata),
    KEY("hduse", DECIMAL, hduse),
    KEY("SoundIDX", DECIMAL, soundidx),
    KEY("SoundID", HEX, soundid),
    KEY("SoundIRQ", DECIMAL, soundirq),
    KEY("SoundDMA", DECIMAL, sounddma),
    KEY("SoundPort", HEX, soundport),
    KEY("SoundFX", DECIMAL, soundfx),
    KEY("SoundMusic", DECIMAL, soundmusic),
    KEY("JoyOn", BOOLEAN, joyon),
    KEY("JoyMinX", DECIMAL, joyminx),
    KEY("JoyCenX", DECIMAL, joycenx),
    KEY("JoyMaxX", DECIMAL, joymaxx),
    KEY("JoyMinY", DECIMAL, joyminy),
    KEY("JoyCenY", DECIMAL, joyceny),
    KEY("JoyMaxY", DECIMAL, joymaxy),
    KEY("JoyMinZ", DECIMAL, joyminz),
    KEY("JoyCenZ", DECIMAL, joycenz),
    KEY("JoyMaxZ", DECIMAL, joymaxz),
    KEY("JoyType", DECIMAL, joytype),
    KEY("JoyWAxesMap", STRING, joywaxesmap),
    KEY("JoyDAxesMap", STRING, joydaxesmap),
    KEY("JoyWButtMap", STRING, joywbuttmap),
    KEY("JoyDButtMap", STRING, joydbuttmap),
    KEY("JoyWButtMapA", DECIMAL, joywbuttons[0]),
    KEY("JoyWButtMapB", DECIMAL, joywbuttons[1]),
    KEY("JoyWButtMapC", DECIMAL, joywbuttons[2]),
    KEY("JoyWButtMapD", DECIMAL, joywbuttons[3]),
    KEY("JoyWButtMapE", DECIMAL, joywbuttons[4]),
    KEY("JoyWButtMapF", DECIMAL, joywbuttons[5]),
    KEY("JoyWButtMapG", DECIMAL, joywbuttons[6]),
    KEY("JoyWButtMapH", DECIMAL, joywbuttons[7]),
    KEY("JoyWButtMapI", DECIMAL, joywbuttons[8]),
    KEY("JoyWButtMapJ", DECIMAL, joywbuttons[9]),
    KEY("JoyWButtMapK", DECIMAL, joywbuttons[10]),
    KEY("JoyWButtMapL", DECIMAL, joywbuttons[11]),
    KEY("JoyDButtMapA", DECIMAL, joydbuttons[0]),
    KEY("JoyDButtMapB", DECIMAL, joydbuttons[1]),
    KEY("JoyDButtMapC", DECIMAL, joydbuttons[2]),
    KEY("JoyDButtMapD", DECIMAL, joydbuttons[3]),
    KEY("JoyDButtMapE", DECIMAL, joydbuttons[4]),
    KEY("JoyDButtMapF", DECIMAL, joydbuttons[5]),
    KEY("JoyDButtMapG", DECIMAL, joydbuttons[6]),
    KEY("JoyDButtMapH", DECIMAL, joydbuttons[7]),
    KEY("JoyDButtMapI", DECIMAL, joydbuttons[8]),
    KEY("JoyDButtMapJ", DECIMAL, joydbuttons[9]),
    KEY("JoyDButtMapK", DECIMAL, joydbuttons[10]),
    KEY("JoyDButtMapL", DECIMAL, joydbuttons[11]),
    KEY("MouseWAxesMap", STRING, mousewaxesmap),
    KEY("MouseDAxesMap", STRING, mousedaxesmap),
    KEY("MouseWButtMap", STRING, mousewbuttmap),
    KEY("MouseDButtMap", STRING, mousedbuttmap),
    KEY("MouseWButtMapA", DECIMAL, mousewbuttons[0]),
    KEY("MouseWButtMapB", DECIMAL, mousewbuttons[1]),
    KEY("MouseWButtMapC", DECIMAL, mousewbuttons[2]),
    KEY("MouseWButtMapD", DECIMAL, mousewbuttons[3]),
    KEY("MouseDButtMapA", DECIMAL, mousedbuttons[0]),
    KEY("MouseDButtMapB", DECIMAL, mousedbuttons[1]),
    KEY("MouseDButtMapC", DECIMAL, mousedbuttons[2]),
    KEY("MouseDButtMapD", DECIMAL, mousedbuttons[3]),
    KEY("MouseWXScale", REAL, mousewxscale),
    KEY("MouseWYScale", REAL, mousewyscale),
    KEY("MouseWZScale", REAL, mousewzscale),
    KEY("MouseDXScale", REAL, mousedxscale),
    KEY("MouseDYScale", REAL, mousedyscale),
    KEY("MouseDZScale", REAL, mousedzscale),
    KEY("MouseOn", BOOLEAN, mouseon),
    KEY("MouseYReversed", REAL, mouseyreversed),
    KEY("KeyLeft", DECIMAL, key.left),
    KEY("KeyRight", DECIMAL, key.right),
    KEY("KeyUp", DECIMAL, key.up),
    KEY("KeyDown", DECIMAL, key.down),
    KEY("KeyJump", DECIMAL, key.jump),
    KEY("KeySide", DECIMAL, key.side),
    KEY("KeyFire", DECIMAL, key.fire),
    KEY("KeySniper", DECIMAL, key.sniper),
    KEY("KeyTurbo", DECIMAL, key.turbo),
    KEY("KeySturbo", DECIMAL, key.sturbo),
    KEY("KeyLookUp", DECIMAL, key.lookup),
    KEY("KeyLookDown", DECIMAL, key.lookdown),
    KEY("KeyZoomIn", DECIMAL, key.zoomin),
    KEY("KeyZoomOut", DECIMAL, key.zoomout),
    KEY("KeyItemNext", DECIMAL, key.itemnext),
    KEY("KeyItemPrev", DECIMAL, key.itemprev),
    KEY("KeyItemUse", DECIMAL, key.itemuse),
    KEY("KeySideL", DECIMAL, key.sidel),
    KEY("KeySideR", DECIMAL, key.sider),
    KEY("Skill", DECIMAL, skill),
    KEY("Brightness", DECIMAL, brightness),
    KEY("ForcePCorrect", BOOLEAN, forcepcorrect),
    KEY("D3DOptions", DECIMAL, d3doptions),
    KEY("S3DOn", BOOLEAN, s3don),
    KEY("S3DDoppler", DECIMAL, s3ddoppler),
    KEY("S3DFallOff", DECIMAL, s3dfalloff),
};

ConfigStruct defaults = {
    "", "", 2, -1, -1, -1, -1, -1, 70, 100, 0,
    0, 400, 800, 0, 400, 800, 0, 400, 800, 0,
    "AB", "AB", "KABJ", "KABJ",
    {0x104, 1, 2, 0x200}, {0x104, 1, 2, 0x200},
    "ACB", "ACB", {1, 4, 2, 0}, {1, 4, 2, 0}, "ABG", "ABG",
    16, 16, 50, 16, 16, 50,
    {105, 106, 103, 108, 56, 45, 29, 57, 42, 58, 30, 44, 30, 44,
     {2, 3, 4, 5, 6, 7, 8, 9, 10, 11}, 27, 26, 28, 51, 52},
    1, 0, 1, 0, 0, 0, 0, 0, 0, 0
};

#define KEY_COUNT ((int)(sizeof(configuration_keys) / sizeof(ConfigKey)))
#define VALUE configuration_keys[i].value
#define NAME configuration_keys[i].name
#define DEFAULT_VALUE ((char *)&defaults + ((char *)VALUE - (char *)&config))

void default_keys(void)
{
    config.key = defaults.key;
}

void read_config(void)
{
    FILE *fp;
    char line[256];
    char *p, *name, *value;
    int i;

    config = defaults;
    config.d3doptions = renderer_options;
    config_source = 0;
    fp = NULL;
    config_path = getenv("mdk_cfg");
    if (config_path) {
        fp = fopen(config_path, "rt");
        config_source = 1;
    }
    if (!fp) {
        fp = fopen("C:\\MDK.CFG", "rt");
        config_source = 2;
    }
    if (!fp) {
        fp = OpenDirect("MDK.CFG", "rt");
        config_source = 3;
    }
    if (!fp)
        return;

    while ((p = fgets(line, sizeof(line), fp)) != NULL) {
        while (isspace(*p))
            ++p;
        if (!isalpha(*p))
            continue;

        name = p;
        if (*p) {
            do {
                if (!isspace(*p) && *p != '=')
                    ++p;
                else
                    break;
            } while (*p);
        }
        if (!*p)
            continue;
        /* The PC parser checks '-' here even though the name scan stops at '='. */
        if (*p == '-') {
            *p++ = 0;
        } else {
            *p++ = 0;
            while (isspace(*p))
                ++p;
            if (*p != '=')
                continue;
            ++p;
        }
        while (isspace(*p))
            ++p;
        if (!*p)
            continue;

        value = p;
        /* Both token scans have their own NUL guard. */
        if (*p) {
            do {
                if (*p != ';' && *p != '\n')
                    ++p;
                else
                    break;
            } while (*p);
        }
        *p = 0;
        p = value + strlen(value) - 1;
        while (p >= value && isspace(*p))
            *p-- = 0;

        for (i = 0; i < KEY_COUNT; ++i) {
            if (strmatchul(name, NAME)) {
                switch (configuration_keys[i].type) {
                case DECIMAL:
                case HEX:
                    *(int *)VALUE = strtol(value, NULL, 0);
                    break;
                case STRING:
                    strcpy(VALUE, value);
                    break;
                case REAL:
                    *(float *)VALUE = (float)strtod(value, NULL);
                    break;
                case BOOLEAN:
                    *(int *)VALUE = toupper(*value) == 'T' ? 1 : 0;
                    break;
                }
            }
        }
    }
    if (!config.hduse)
        config.hduse = 6;
    renderer_options = config.d3doptions;
    switch ((renderer_options >> 30) & 3) {
    case 0: max_texture_size = 64; break;
    case 1: max_texture_size = 128; break;
    case 2: max_texture_size = 256; break;
    case 3: max_texture_size = 512; break;
    }
    fclose(fp);
}

void write_config(void)
{
    FILE *fp = NULL;
    int i;
    if (config_path)
        fp = fopen(config_path, "wt");
    if (!fp && config_source == 2)
        fp = fopen("C:\\MDK.CFG", "wt");
    if (!fp)
        fp = fopen("MDK.CFG", "wt");
    if (!fp)
        return;
    fprintf(fp, "; MDK Configuration file automatically generated by MDK\n\n");
    config.d3doptions = renderer_options;
    for (i = 0; i < KEY_COUNT; ++i) {
        switch (configuration_keys[i].type) {
        case STRING:
            if (VALUE == config.cddata || VALUE == config.hddata)
                goto write_string;
            if (strmatchul(VALUE, DEFAULT_VALUE))
                break;
write_string:
            fprintf(fp, "%s = %s\n", NAME, (char *)VALUE);
            break;
        case DECIMAL:
            if (VALUE == &config.hduse)
                goto write_integer;
            if (*(int *)VALUE == *(int *)DEFAULT_VALUE)
                break;
write_integer:
            fprintf(fp, "%s = %d\n", NAME, *(int *)VALUE);
            break;
        case HEX:
            if (*(int *)VALUE != *(int *)DEFAULT_VALUE)
                fprintf(fp, "%s = 0x%X\n", NAME, *(int *)VALUE);
            break;
        case REAL:
            if (*(float *)VALUE != *(float *)DEFAULT_VALUE)
                fprintf(fp, "%s = %g\n", NAME, *(float *)VALUE);
            break;
        case BOOLEAN:
            if (*(int *)VALUE != *(int *)DEFAULT_VALUE) {
                if (*(int *)VALUE)
                    fprintf(fp, "%s = TRUE\n", NAME);
                else
                    fprintf(fp, "%s = FALSE\n", NAME);
            }
            break;
        }
    }
    fclose(fp);
}
