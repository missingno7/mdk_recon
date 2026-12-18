/* Inferred path main/password.c from the TU map. No retail source path in this range. */
#include <string.h>
#include <ctype.h>
#include "player.h"
#include "mdkstate.h"
#include "archive.h"
#include "flic.h"
#include "motion.h"
#include "traverse.h"
#include "control.h"

#include "world.h"

extern int ledge_state;
extern int *g_dti;
extern int cheat_mask, code_pending;
extern int detail_toggle, eventState, view_reset;
extern int option_a;
extern int hole_width, hole_height, hole_pixels;
extern unsigned char *hole_bitmap;

void force_teleport(arena_struct *arena, float x, float y, float z, float vpn);
char *key_history(void);
void clear_history(void);
void GiveDampPowerup(int poweruptype);
void GiveDampPickup(int pickuptype);
void GiveDampPowerupS(char *ptype);
void ENDLEV_Init(Point3D *cpos);

/* DTI offset 0x14 selects a count followed by six-word marker records. */
static void teleport_to_marker(int marker)
{
    int *p = (int *)((char *)g_dti + g_dti[5]);
    int count = *p++;
    int i, id;
    float y;
    int arena;
    float z, x, angle;

    for (i = 0; i < count; i++) {
        id = *p++;
        arena = *p++;
        x = *(float *)p++;
        y = *(float *)p++;
        z = *(float *)p++;
        angle = *(float *)p++;
        if (id == marker) break;
    }
    if (i == count) return;
    ledge_state = 0;
    damp_loc.platform_object = 0;
    force_teleport(&arena_list.g_arenas[arena], x, y, z, angle);
}

#define CODE(s) strmatch(code + 32 - strlen(s), s)

void check_passwords(void)
{
    char *keys = key_history();
    /* password_shift appends a terminator to the 32-byte history. */
    char code[33];
    if (!keys) return;
    password_shift(32, keys - 32, code);
    if (CODE("bemsdyoujuzxj")) {
        GAME_STATE.view_codes = !GAME_STATE.view_codes;
        code_pending = 0;
        clear_history();
    } else if (CODE("hccefqhprjb")) {
        GAME_STATE.detail_codes = !GAME_STATE.detail_codes;
        code_pending = 0;
        clear_history();
    } else if (CODE("nqyexzxffdv")) {
        GAME_STATE.extra_codes = !GAME_STATE.extra_codes;
        code_pending = 0;
        clear_history();
    } else if (CODE("ityflvbg")) {
        GAME_STATE.cheat_mode = !GAME_STATE.cheat_mode;
        code_pending = 0;
        cheat_mask = GAME_STATE.cheat_mode ? -1 : 0;
        clear_history();
    } else if (CODE("punvcsdhhxjerwh")) {
        GAME_STATE.level_select = !GAME_STATE.level_select;
        code_pending = 0;
        clear_history();
    } else if (CODE("wrxzalaexnurxw")) {
        GAME_STATE.pickup_codes = !GAME_STATE.pickup_codes;
        code_pending = 0;
        clear_history();
    }

    /* The digit shortcut reads the original keys. All CODE tests use the encoded copy. */
    if (GAME_STATE.level_select && keys[-2] == 't' && isdigit(keys[-1])) {
        int n = keys[-1] - '0';
        clear_history();
        teleport_to_marker(n);
    } else if (CODE("pxxyhccixyiisjn")) {
        finish_init(0);
        clear_history();
    } else if (CODE("mrtyjprdh")) {
        cheat_mask ^= 4;
        clear_history();
    } else if (CODE("tjycwh")) {
        if (!(damp_loc.used_codes & 1)) {
            GiveDampPowerup(7);
            damp_loc.used_codes |= 1;
        }
        clear_history();
    } else if (CODE("kisldtnnexeq")) {
        if (!(damp_loc.used_codes & 2)) {
            GiveDampPickup(6);
            damp_loc.used_codes |= 2;
        }
        clear_history();
    } else if (CODE("ocyntptynkb")) {
        if (!(damp_loc.used_codes & 4)) {
            GiveDampPickup(3);
            damp_loc.used_codes |= 4;
        }
        clear_history();
    } else if (CODE("qqgcrukfnqweq")) {
        if (!(damp_loc.used_codes & 8)) {
            GiveDampPickup(1);
            damp_loc.used_codes |= 8;
        }
        clear_history();
    } else if (CODE("wsidqymcye")) {
        if (!(damp_loc.used_codes & 16)) {
            GiveDampPowerupS("SW_LGREN");
            damp_loc.used_codes |= 16;
        }
        clear_history();
    } else if (CODE("kqbvtgoomfmyeuv")) {
        if (!(damp_loc.used_codes & 32)) {
            GiveDampPowerupS("SW_SGREN");
            GiveDampPowerupS("SW_HGREN");
            damp_loc.used_codes |= 32;
        }
        clear_history();
    } else if (CODE("ocomhfmyeuv")) {
        if (GAME_STATE.level_index == 2 && damp_loc.player_arena == arena_list.g_arenas) teleport_to_marker(5);
        clear_history();
    } else if (CODE("vgvhpsmatfrbg")) {
        if (GAME_STATE.level_index == 3 && damp_loc.player_arena == arena_list.g_arenas) teleport_to_marker(5);
        clear_history();
    } else if (CODE("iucozglemtjzfcv")) {
        if (GAME_STATE.level_index == 5 && damp_loc.player_arena == arena_list.g_arenas) teleport_to_marker(5);
        clear_history();
    } else if (CODE("jxqhouymmwevdv")) {
        if (GAME_STATE.level_index == 1 && damp_loc.player_arena == arena_list.g_arenas) teleport_to_marker(5);
        clear_history();
    } else if (CODE("pjavrxakrysv")) {
        if (GAME_STATE.level_index == 0 && damp_loc.player_arena == arena_list.g_arenas) teleport_to_marker(5);
        clear_history();
    } else if (CODE("bsaooqwelxw")) {
        if (GAME_STATE.level_index == 4 && damp_loc.player_arena == arena_list.g_arenas) teleport_to_marker(5);
        clear_history();
    } else if (CODE("cosw")) {
        GAME_STATE.quit_game = 1;
        clear_history();
    } else if (CODE("izvo")) {
        player.health = 0;
        clear_history();
    }

    /* Short pickup codes are independent of the single-use flags above. */
    if (GAME_STATE.pickup_codes) {
        if (CODE("uep")) {
            GiveDampPickup(1);
            clear_history();
        } else if (CODE("nwl")) {
            GiveDampPickup(2);
            clear_history();
        } else if (CODE("een")) {
            GiveDampPickup(7);
            clear_history();
        } else if (CODE("krx")) {
            GiveDampPickup(4);
            clear_history();
        } else if (CODE("kgl")) {
            GiveDampPickup(3);
            clear_history();
        } else if (CODE("ksl")) {
            GiveDampPickup(3);
            clear_history();
        } else if (CODE("ylr")) {
            GiveDampPickup(5);
            clear_history();
        } else if (CODE("syq")) {
            GiveDampPowerupS("SW_BONES");
            clear_history();
        } else if (CODE("xkw")) {
            GiveDampPickup(6);
            clear_history();
        } else if (CODE("yyp")) {
            GiveDampPowerupS("SW_HOME");
            clear_history();
        } else if (CODE("jqu")) {
            GiveDampPowerupS("SW_SGREN");
            clear_history();
        } else if (CODE("yqu")) {
            GiveDampPowerupS("SW_HGREN");
            clear_history();
        } else if (CODE("cqu")) {
            GiveDampPowerupS("SW_LGREN");
            clear_history();
        } else if (CODE("jod")) {
            int i;
            for (i = 0; i < 5; i++) GiveDampPickup(8);
            clear_history();
        } else if (CODE("vxg")) {
            damp_loc.enemies = 0;
            ENDLEV_Init(&damp_loc.pos);
        } else if (CODE("cqjgjakkkmiwh")) {
            GAME_STATE.effects_detail = !GAME_STATE.effects_detail;
            clear_history();
            binfile_get_bmsz(GAME_STATE.effects_detail ? "BHOLE" : "BHOLE2", &hole_width,
                        &hole_height, &hole_pixels, &hole_bitmap);
        } else if (CODE("mtyunicabxwnjcog")) {
            GAME_STATE.no_die = !GAME_STATE.no_die;
            if (GAME_STATE.no_die) GenerateMessage("NODIE", 3, 2.0);
            clear_history();
        }
    }

    if (GAME_STATE.detail_codes && CODE("lchsyamqxrzxj")) {
        detail_toggle = !detail_toggle;
        clear_history();
    }
    if (GAME_STATE.view_codes && CODE("ddfksxkjtzoz")) {
        eventState = !eventState;
        if (eventState) {
            damp_loc.view_active = 1;
            view_reset = 0;
        } else {
            view_reset = 0;
            damp_loc.view_active = 0;
        }
    }
    if (GAME_STATE.cheat_mode) {
        if (CODE("vasqyyz")) {
            option_a = !option_a;
            clear_history();
        } else if (CODE("gvrmyjryyg")) {
            GAME_STATE.interobject_polysort = !GAME_STATE.interobject_polysort;
            clear_history();
        } else if (CODE("pzaeyjryyg")) {
            GAME_STATE.bsp_split_aliens = !GAME_STATE.bsp_split_aliens;
            clear_history();
        }
    }
}
