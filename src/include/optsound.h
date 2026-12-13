#ifndef MDK_OPTSOUND_H
#define MDK_OPTSOUND_H
#include "menu.h"
#include "3d_snd2.h"

void SOUND_NewVolume(void);
void sound_load_base0_cd(char *name);
void sound_unload_free_base0(void);
void options_text_bigleft(int active, int x, int y, char *text);
char *lookup_or_default(char *, char *);

#endif
