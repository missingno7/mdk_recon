#ifndef MDK_MDK_H
#define MDK_MDK_H

typedef unsigned char byte;
#define SOURCE "..\\mdksrc\\" __FILE__

void debug_error(const char *);
void QuitGame(int);
void show_error(const char *);
char *gf_text_find(const char *);
int strmatch(char *, char *);
int rndint(int);

/* Some units use both a separate symbol and a member with the same spelling. */
#define FIELD(name) name
#include <fields.h>

#include "mdktime.h"

#endif
