#ifndef MDK_WIN_API_H
#define MDK_WIN_API_H

/* Minimal Win32 declarations. Watcom windows.h includes pragma bodies. */
typedef unsigned long DWORD;
typedef void *HWND;
typedef struct { long x, y; } POINT;
typedef struct { long left, top, right, bottom; } RECT;
typedef struct {
    HWND hwnd;
    unsigned message, wParam;
    long lParam;
    DWORD time;
    POINT pt;
} MSG;
#define WINAPI __stdcall
#define WINIMPORT __declspec(dllimport)
#define DRIVE_CDROM 5
WINIMPORT DWORD WINAPI GetLogicalDrives(void);
WINIMPORT unsigned WINAPI GetDriveTypeA(const char *);
WINIMPORT int WINAPI GetVolumeInformationA(const char *, char *, DWORD,
    DWORD *, DWORD *, DWORD *, char *, DWORD);
WINIMPORT int WINAPI ClientToScreen(HWND, POINT *);
WINIMPORT int WINAPI OffsetRect(RECT *, int, int);
WINIMPORT int WINAPI PeekMessageA(MSG *, HWND, unsigned, unsigned, unsigned);
WINIMPORT int WINAPI GetMessageA(MSG *, HWND, unsigned, unsigned);
WINIMPORT void WINAPI PostQuitMessage(int);
WINIMPORT int WINAPI TranslateMessage(const MSG *);
WINIMPORT long WINAPI DispatchMessageA(const MSG *);

#endif
