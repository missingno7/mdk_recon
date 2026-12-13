#ifndef MDK_STATS_H
#define MDK_STATS_H

#include "3d_snd2.h"
#include "materials.h"
#include "mdkfile.h"
#include "mdkmem.h"
#include "menu.h"
#include "player.h"
#include "traverse.h"

#include "camera.h"
#include "motion.h"
#include "xform3d.h"
#include "drawtri.h"
#include "gf_text.h"
#include "mdkstate.h"
#include "archive.h"


extern alien_data aliens[400], *free_alien;
extern badguy enemies[80];
extern int enemies_created, enemies_killed, headshots, fire_ticks, on_target_ticks;
extern int rounds_fired, hits;
#include "control_data.h"

void setup_material_textures(int flags);
void FlushMessageQueue(void);
void load_mats_level_mem(char *, Allocate);
void free_mats(void);
void setup_one_ob(char *, int, badguy *);
void alloc_enemy(badguy *enemy);
void free_enemy(badguy *enemy);

void gfx_setfade(float, byte *, byte, byte, byte);
void set_palette(byte *, int);
void optsave_init(int simple);



int stats_rundebrief(void);
int stats_runmap(void);
int stats_runinterior(void);
int stats_runstats(void);
void stats_draw_heads(void);
void draw_stats_item(int i, float posfrac, int skip, int speed);
void draw_heads_item(int i, float posfrac, int skip, int speed);
int stats_print_teletype(char *string, int nchars, int starty, char cursor);
void stats_teletype_print(char *line, char *lenline, int x, int y, int centre);

#endif
