#ifndef MDK_D3D_EXECUTE_H
#define MDK_D3D_EXECUTE_H

#include "drawtri.h"
#include "materials.h"

/* Direct3D execute-buffer ABI. Only the methods used here need signatures. */
typedef struct ExecuteBuffer ExecuteBuffer;
typedef struct ExecuteDevice ExecuteDevice;
typedef struct ExecuteViewport ExecuteViewport;

#include "execute_types.h"

typedef struct {
    unsigned long size, vertex_offset, vertex_count;
    unsigned long instruction_offset, instruction_length, hvertex_offset;
    unsigned long status_flags, status;
    long extent[4];
} ExecuteData;

typedef struct {
    void (__stdcall *query_interface)(void), (__stdcall *add_ref)(void);
    void (__stdcall *release)(void), (__stdcall *initialize)(void);
    long (__stdcall *lock)(ExecuteBuffer *, ExecuteBufferDesc *);
    long (__stdcall *unlock)(ExecuteBuffer *);
    long (__stdcall *set_execute_data)(ExecuteBuffer *, ExecuteData *);
} ExecuteBufferMethods;

typedef struct {
    void (__stdcall *query_interface)(void), (__stdcall *add_ref)(void);
    void (__stdcall *release)(void), (__stdcall *initialize)(void);
    void (__stdcall *get_caps)(void), (__stdcall *swap_texture_handles)(void);
    void (__stdcall *create_execute_buffer)(void), (__stdcall *get_stats)(void);
    long (__stdcall *execute)(ExecuteDevice *, ExecuteBuffer *, ExecuteViewport *, unsigned long);
} ExecuteDeviceMethods;

struct ExecuteBuffer { ExecuteBufferMethods *methods; };
struct ExecuteDevice { ExecuteDeviceMethods *methods; };

#pragma pack(1)
typedef struct {
    float x, y, z, rhw;
    unsigned long diffuse, specular;
    float u, v;
} ExecuteVertex;

typedef struct {
    byte opcode, size;
    unsigned short count;
} ExecuteInstruction;

typedef struct {
    unsigned long flags;
    unsigned short start, dest;
    unsigned long count, reserved;
} ExecuteProcessVertices;

typedef struct { unsigned short v1, v2, v3, flags; } ExecuteTriangle;
typedef struct { unsigned short v1, v2; } ExecuteLine;

/* The command index occupies a DWORD. The original assigns its low byte. */
typedef struct {
    byte state;
    byte state_high[3];
    unsigned long value;
} ExecuteState;

struct Batch {
    ExecuteBuffer *buffer;
    ExecuteBufferDesc desc;
    ExecuteVertex *next_vertex, *vertices;
    byte *instructions, *next_instruction;
    ExecuteInstruction *triangles, *lines, *points;
    ExecuteProcessVertices *process_vertices;
    int vertex_count, line_count, point_count, locked;
};

typedef struct Texture Texture;
typedef struct {
    Texture *next, *prev;
} TextureLink;
struct Texture {
    TextureLink link;
    byte unknown_08[8];
    unsigned flags;
    byte unknown_14[12];
    float scale_u, scale_v;
    byte unknown_28[108];
    unsigned long handle;
    byte unknown_98[12];
    unsigned int last_frame;
};

typedef struct { byte b, g, r, a; } RenderColor;
#pragma pack()

enum {
    OP_LINE = 2, OP_TRIANGLE = 3, OP_LIGHT_STATE = 7, OP_RENDER_STATE = 8,
    OP_PROCESS_VERTICES = 9, OP_EXIT = 11
};
enum {
    RS_TEXTURE_HANDLE = 1, RS_ANTIALIAS = 2, RS_TEXTURE_ADDRESS = 3,
    RS_TEXTURE_PERSPECTIVE = 4, RS_Z_ENABLE = 7, RS_FILL_MODE = 8,
    RS_SHADE_MODE = 9, RS_LINE_PATTERN = 10, RS_Z_WRITE = 14,
    RS_TEXTURE_MAG = 17, RS_TEXTURE_MIN = 18, RS_SRC_BLEND = 19,
    RS_DEST_BLEND = 20, RS_TEXTURE_BLEND = 21, RS_CULL_MODE = 22,
    RS_DITHER = 26, RS_ALPHA_BLEND = 27, RS_SPECULAR = 29,
    RS_SUBPIXEL = 31, RS_SUBPIXEL_X = 32, RS_STIPPLED_ALPHA = 33,
    RS_STIPPLE = 39
};
enum {
    TEXTURE_WRAP = 1, TEXTURE_CLAMP = 3,
    FILL_SOLID = 3, SHADE_FLAT = 1, SHADE_GOURAUD = 2,
    FILTER_NEAREST = 1, FILTER_LINEAR = 2,
    BLEND_SRC_ALPHA = 5, BLEND_INV_SRC_ALPHA = 6,
    TEXTURE_MODULATE = 2, TEXTURE_MODULATE_ALPHA = 4,
    CULL_NONE = 1, LIGHT_MATERIAL = 1,
    PROCESS_COPY = 2, EXECUTE_UNCLIPPED = 2,
    TRIANGLE_START = 0, TRIANGLE_ODD = 0x1f
};
enum {
    MATERIAL_GLASS_FIRST = -1024, MATERIAL_GLASS_LAST = -1027,
    MATERIAL_SKIP = -1028, MATERIAL_TINT_FIRST = -1029,
    MATERIAL_BACKDROP_FIRST = -1010, MATERIAL_BACKDROP_LAST = -990
};
enum {
    STATE_TEXTURE = 1, STATE_ALPHA = 2, STATE_KEEP_SHADE = 4,
    STATE_GOURAUD = 8, STATE_MODULATE_ALPHA = 16
};
enum { OPTION_FILTER = 1, OPTION_GOURAUD = 2, OPTION_TEXTURE_ALPHA = 4,
       OPTION_STIPPLE = 16, OPTION_SUBPIXEL = 64 };

#endif
