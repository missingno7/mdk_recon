#ifndef MDK_MDKSTATE_H
#define MDK_MDKSTATE_H

/* Shared PC display and game state. */
#include "state.h"
extern int game_paused;
extern unsigned char *gameInitialized; /* Resource directory pointer, also tested as a flag. */
void GenerateMessage(char *messid, int messagetype, float time);

#endif
