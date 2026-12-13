#ifndef MDK_SAVEGAME_H
#define MDK_SAVEGAME_H

#include "mdk.h"

#pragma pack(1)
typedef struct { byte palette[768], image[45][64]; } Thumbnail;
#pragma pack()

int SAVE_DemoPlayback(char *);
int SAVE_ReadGameData(void);
int loadGame(char *);
int probeSave(char *);
int previewSave(char *, Thumbnail *, int *, int *, int *, int *);

#endif
