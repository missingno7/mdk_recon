#ifndef MDK_GF_TEXT_H
#define MDK_GF_TEXT_H

#include "menu.h"

extern int accept_key, up_key, down_key, left_key, right_key;
int gf_text_bigwidth(char *s);
void gf_text_bigleft_zoom(int highlight, int left, int y, char *text, float zoom);
void gf_text_bigcen_zoom(int highlight, int y, char *text, float zoom);
void gf_text_bigleft(int highlight, int left, int y, char *text);
char *lookup_string(char *);

#endif
