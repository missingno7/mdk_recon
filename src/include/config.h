#ifndef MDK_CONFIG_H
#define MDK_CONFIG_H

/* Copied from defaults as one 682-byte block. configuration_keys addresses its members. */
#pragma pack(1)
typedef struct {
    int left, right, up, down, jump, side, fire, sniper, turbo, sturbo;
    int lookup, lookdown, zoomin, zoomout;
    int number[10];
    int itemnext, itemprev, itemuse, sidel, sider;
} KeyBindings;

typedef struct {
    char cddata[128], hddata[128];
    int hduse, soundidx, soundid, soundirq, sounddma, soundport;
    int soundfx, soundmusic, joyon;
    int joyminx, joycenx, joymaxx, joyminy, joyceny, joymaxy;
    int joyminz, joycenz, joymaxz, joytype;
    char joywaxesmap[7], joydaxesmap[7], joywbuttmap[5], joydbuttmap[5];
    /* input_read_axes scans 16 masks starting at JoyWButtMapA, crossing into JoyD. */
    union {
        struct { int joywbuttons[12], joydbuttons[12]; };
        int joybuttons[24];
    };
    char mousewbuttmap[5], mousedbuttmap[5];
    int mousewbuttons[4], mousedbuttons[4];
    char mousewaxesmap[4], mousedaxesmap[4];
    float mousewxscale[3];
    float mousedxscale, mousedyscale, mousedzscale;
    KeyBindings key;
    int mouseon;
    /* The REAL parser stores a float. The input and options code test and toggle the word. */
    union { float reverse_scale; int mouseyreversed; };
    int skill, brightness, forcepcorrect, modified;
    int d3doptions, s3don, s3ddoppler, s3dfalloff;
} ConfigStruct;

#pragma pack()

/* The PC catalog names the base after the first path. */
extern ConfigStruct cddata;
#define config cddata
extern int exclusive_buttons[];

#endif
