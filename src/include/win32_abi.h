#ifndef MDK_WIN32_H
#define MDK_WIN32_H

/* Win32 ABI declarations used by these translation units. */
#include "win_api.h"
typedef long LONG;
typedef unsigned int UINT;
typedef unsigned int WPARAM;
typedef long LPARAM;
typedef long LRESULT;
typedef int BOOL;
typedef void *HINSTANCE;
typedef void *HICON;
typedef void *HCURSOR;
typedef void *HBRUSH;
typedef void *HDC;
typedef void *HGDIOBJ;
typedef void *HMENU;
typedef unsigned short ATOM;

typedef struct {
    DWORD Data1;
    unsigned short Data2, Data3;
    unsigned char Data4[8];
} GUID;



typedef struct {
    HDC hdc;
    BOOL fErase;
    RECT rcPaint;
    BOOL fRestore, fIncUpdate;
    unsigned char rgbReserved[32];
} PAINTSTRUCT;

typedef LRESULT (__stdcall *WNDPROC)(HWND, UINT, WPARAM, LPARAM);

typedef struct {
    UINT style;
    WNDPROC lpfnWndProc;
    int cbClsExtra, cbWndExtra;
    HINSTANCE hInstance;
    HICON hIcon;
    HCURSOR hCursor;
    HBRUSH hbrBackground;
    const char *lpszMenuName, *lpszClassName;
} WNDCLASSA;


WINIMPORT HDC __stdcall BeginPaint(HWND, PAINTSTRUCT *);
WINIMPORT BOOL __stdcall EndPaint(HWND, const PAINTSTRUCT *);
WINIMPORT LRESULT __stdcall DefWindowProcA(HWND, UINT, WPARAM, LPARAM);
WINIMPORT HWND __stdcall CreateWindowExA(DWORD, const char *, const char *, DWORD,
                                        int, int, int, int, HWND, HMENU, HINSTANCE, void *);
WINIMPORT BOOL __stdcall UpdateWindow(HWND);
WINIMPORT HWND __stdcall SetFocus(HWND);
WINIMPORT HCURSOR __stdcall SetCursor(HCURSOR);
WINIMPORT HCURSOR __stdcall GetCursor(void);
WINIMPORT int __stdcall ShowCursor(BOOL);
WINIMPORT BOOL __stdcall SetCursorPos(int, int);
WINIMPORT HICON __stdcall LoadIconA(HINSTANCE, const char *);
WINIMPORT HGDIOBJ __stdcall GetStockObject(int);
WINIMPORT ATOM __stdcall RegisterClassA(const WNDCLASSA *);

#endif
