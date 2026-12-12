#ifndef MDK_OPTSOUND_H
#define MDK_OPTSOUND_H
#include "menu.h"
#include "3d_snd2.h"

void SOUND_NewVolume(void);
void load_misc_sounds(char *);
void free_misc_sounds(void);
void menu_label(int, int, int, char *);
char *lookup_or_default(char *, char *);

#endif
