#ifndef MDK_SAVEGAME_H
#define MDK_SAVEGAME_H

#include "mdk.h"

/* Clock delay for the picture between demos. */
#define DEMO_PICTURE_CLOCK_UNITS 2000

/* Full-save mode encoding. */
#define SAVE_STATE_FULL 1000
#define SAVE_FULL_BIAS 1000

/* Screenshot crop and sampling stride for save previews. */
#define THUMB_LEFT 44
#define THUMB_STRIDE 8

#pragma pack(1)
typedef struct { byte palette[768], image[45][64]; } Thumbnail;
#pragma pack()

int SAVE_DemoPlayback(char *);
int SAVE_ReadGameData(void);
int loadGame(char *);
int probeSave(char *);
int previewSave(char *, Thumbnail *, int *, int *, int *, int *);

#endif
