#ifndef MDK_WINDOW_H
#define MDK_WINDOW_H

#include "win32_abi.h"

extern HWND game_window;
int WINAPI init_window(HINSTANCE, HINSTANCE, char *, int);
void close_window(void);
void init_direct_input(HINSTANCE, HWND);
void shutdown_direct_input(void);

#endif
