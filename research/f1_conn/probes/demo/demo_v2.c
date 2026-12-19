#pragma pack(1)
typedef struct { int id, param; float lo, hi, edge, z; } hotspot;
typedef struct arena { char pad[0x46]; int nhot; hotspot *hotlist; char pad2[0x72-0x4e]; } arena_struct;
extern arena_struct *g_e2108, *g_e2172, *g_e22e4;
extern float g_e20c0, g_e20c4, g_e20c8;
void f_426b4(arena_struct *);
#define X g_e20c0
#define Y g_e20c4
#define Z g_e20c8
#define ENTER { g_e2172 = g_e2108; g_e2108 = &g_e22e4[hot->id]; f_426b4(g_e2108); }
void check_connect(void)
{
    hotspot *hot;
    int nhot;

    for (nhot = g_e2108->nhot, hot = g_e2108->hotlist; nhot > 0; nhot--, hot++) {
        if (hot->param == 0) {
            if (hot->z - 5 > Z) continue;
            if (hot->z + 25 < Z) continue;
            if (Y < hot->lo) continue;
            if (Y > hot->hi) continue;
            if (X < hot->edge) ENTER
        } else if (hot->param == 1) {
            if (hot->z - 5 > Z) continue;
            if (hot->z + 25 < Z) continue;
            if (Y < hot->lo) continue;
            if (Y > hot->hi) continue;
            if (X > hot->edge) ENTER
        } else if (hot->param == 2) {
            if (hot->z - 5 > Z) continue;
            if (hot->z + 25 < Z) continue;
            if (X < hot->lo) continue;
            if (X > hot->hi) continue;
            if (Y < hot->edge) ENTER
        } else {
            if (hot->z - 5 > Z) continue;
            if (hot->z + 25 < Z) continue;
            if (X < hot->lo) continue;
            if (X > hot->hi) continue;
            if (Y > hot->edge) ENTER
        }
    }
}
