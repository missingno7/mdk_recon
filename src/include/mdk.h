#ifndef MDK_MDK_H
#define MDK_MDK_H

typedef unsigned char byte;
#define SOURCE "..\\mdksrc\\" __FILE__
#define SAVE_TAG(a, b, c, d) ((a) | ((b) << 8) | ((c) << 16) | ((d) << 24))

void debug_error(const char *);
void QuitGame(int);
void show_error(const char *);
char *gf_text_find(const char *);
int strmatch(const char *, const char *);
int rndint(int);

/* Some units use both a separate symbol and a member with the same spelling. */
#define FIELD(name) name
#include <fields.h>

#include "mdktime.h"

#endif
