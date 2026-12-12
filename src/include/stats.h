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

extern struct ExecuteBuffer stats_buffer;
extern alien_data aliens[400], *free_alien;
extern badguy enemies[80];
extern int enemies_created, enemies_killed, headshots, fire_ticks, on_target_ticks;
extern int rounds_fired, hits;
extern int controls[31];

void texture_mode(int flags);
void clear_messages(void);
void load_material_file(char *, Allocate);
void release_materials(void);
void setup_one_ob(char *, int, badguy *);
void alloc_enemy(badguy *);
void free_enemy(badguy *);

void fade_start(float, byte *, int, int, int);
void set_palette(byte *, int);
void save_progress(int);
void begin_buffer(struct ExecuteBuffer *);
void end_buffer(struct ExecuteBuffer *);

int stats_rundebrief(void);
int stats_runmap(void);
int stats_runinterior(void);
int stats_runstats(void);
void stats_draw_heads(void);
void draw_stats_item(int, float, int, int);
void draw_heads_item(int, float, int, int);
int stats_print_teletype(char *, int, int, char);
void stats_teletype_print(char *, char *, int, int, int);

#endif
