#ifndef MDK_GF_TEXT_H
#define MDK_GF_TEXT_H

#include "menu.h"

extern int accept_key, up_key, down_key, left_key, right_key;
int large_width(char *);
void large_scaled(int, int, int, char *, float);
void center_scaled(int, int, char *, float);
void gf_text_bigleft(int, int, int, char *);
char *lookup_string(char *);

#endif
