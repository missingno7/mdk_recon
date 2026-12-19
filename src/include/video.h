#ifndef MDK_VIDEO_H
#define MDK_VIDEO_H

/* Screen and palette functions of the renderer. The files that use them were compiled with the Windows types. */
#include "mdk.h"

extern unsigned short palette_remap[256];
#include "win_types.h"

/* View dimensions and origin in the video page. */
#define VIEW_WIDTH_PIXELS 600
#define VIEW_HEIGHT_PIXELS 360
#define VIEW_LEFT 20
#define VIEW_TOP 60

void lockFrame(unsigned short **, int *);
void unlockFrame(void);
void clearVideo(void);
void read_palette(byte *);
void write_palette(int, int, byte *);
void showBitmap(byte *);
void set_palette(byte *, int);
void refresh_colors(void);
void refresh_display(void);
void expand_video_pixels(unsigned short *, const byte *, unsigned);
void move_video_view(long left, long top, long previous_left, long previous_top);

/* Flash overlay material and renderer option. */
#define MATERIAL_FLASH_OVERLAY (-1037)
#define SCREEN_FADES_OPTION 0x20000

#endif
