/* Inferred path: share/window.c. */
/* CreateFontA result from init_direct_draw. Inferred here because the font
   follows the two handles even when the palette is in another part of BSS. */
void *text_font;
#include "window.h"
HINSTANCE game_instance;
HWND game_window;

#include "mdk.h"

/* Window-message mouse state read by sample_mouse. The fourth word, between the deltas and
   the handles in five Windows builds, has no reader; its name and role are placeholders. */
int cursor_dx, cursor_dy;
static int cursor_wheel;

#include "control.h"
#include "platform_input.h"
#include <string.h>

#define KEY_EXTENDED_BIT 0x1000000
#define IDI_APPLICATION 0x7f00

enum {
    WM_DESTROY = 0x02, WM_ACTIVATE = 0x06, WM_SETFOCUS = 0x07,
    WM_KILLFOCUS = 0x08, WM_PAINT = 0x0f, WM_ERASEBKGND = 0x14,
    WM_ACTIVATEAPP = 0x1c, WM_SETCURSOR = 0x20, WM_KEYDOWN = 0x100,
    WM_KEYUP = 0x101, WM_SYSKEYDOWN = 0x104, WM_SYSKEYUP = 0x105,
    WM_SYSCOMMAND = 0x112, WM_MOUSEMOVE = 0x200, WM_LBUTTONDOWN = 0x201,
    WM_LBUTTONUP = 0x202, WM_RBUTTONDOWN = 0x204, WM_RBUTTONUP = 0x205,
    PM_REMOVE = 1, GRAY_BRUSH = 4, WINDOW_WIDTH = 640, WINDOW_HEIGHT = 480,
    CURSOR_X = 320, CURSOR_Y = 200
};
#define WS_POPUP_VISIBLE 0x90000000UL
#define WS_SYSMENU 0x80000UL
#define WS_EX_TOPMOST 8UL
#define WS_EX_APPWINDOW 0x40000UL

int window_active = 0;
int force_software = 0;
int di_keyboard_acquired = 0;
int di_mouse_acquired = 0;
int cursor_buttons;

char window_class[4] = "MDK";
char window_title[4] = "MDK";
extern int init_direct_draw(void);
extern int init_direct_draw_palette(void);
extern int init_d3d(void);
extern void shutdown_dd(void);
extern void shutdown_d3d(void);
extern void clearVideo(void);

void hide_window_cursor(void)
{
    int count;
    do {
        count = ShowCursor(0);
    } while (count >= 0);
    if (count != -1)
        ShowCursor(1);
    if (GetCursor())
        SetCursor(0);
}

/* Reconstructed WM_DESTROY handler. The register saves suggest a message parameter pair. */
__inline void quit_window(WPARAM wparam, LPARAM lparam)
{
    PostQuitMessage(0);
    GAME_STATE.quit_game = 1;
}

void center_window_cursor(void)
{
    SetCursorPos(CURSOR_X, CURSOR_Y);
}

LRESULT __stdcall window_proc(HWND window, UINT message, WPARAM wparam, LPARAM lparam)
{
    PAINTSTRUCT paint;
    int key;

    switch (message) {
    case WM_DESTROY:
        quit_window(wparam, lparam);
        break;
    case WM_ACTIVATE:
        break;
    case WM_SETFOCUS:
        window_active = 1;
        break;
    case WM_KILLFOCUS:
        window_active = 0;
        break;
    case WM_PAINT:
        BeginPaint(window, &paint);
        EndPaint(window, &paint);
        return 1;
    case WM_SETCURSOR:
        SetCursor(0);
        return 1;
    case WM_ERASEBKGND:
        return 1;
    case WM_ACTIVATEAPP:
        window_active = wparam;
        break;
    case WM_KEYDOWN:
    case WM_SYSKEYDOWN:
        if (!di_keyboard || !di_keyboard_acquired) {
            key = (lparam >> 16) & 255;
            update_scan_code(1, key, (lparam & KEY_EXTENDED_BIT) ? 1 : 0);
        }
        break;
    case WM_KEYUP:
    case WM_SYSKEYUP:
        if (!di_keyboard || !di_keyboard_acquired) {
            key = (lparam >> 16) & 255;
            update_scan_code(0, key, (lparam & 0x1000000) ? 1 : 0);
        }
        break;
    case WM_SYSCOMMAND:
        break;
    case WM_MOUSEMOVE:
        if (!di_mouse || !di_mouse_acquired) {
            unsigned short x = (unsigned short)lparam;
            unsigned short y;
            cursor_dx += x - CURSOR_X;
            y = ((DWORD)lparam >> 16) & 0xffff;
            cursor_dy += y - CURSOR_Y;
            SetCursorPos(CURSOR_X, CURSOR_Y);
            cursor_buttons = wparam;
        }
        break;
    case WM_LBUTTONDOWN:
    case WM_LBUTTONUP:
    case WM_RBUTTONDOWN:
    case WM_RBUTTONUP:
        if (!di_mouse || !di_mouse_acquired) {
            cursor_dx += (unsigned short)lparam - CURSOR_X;
            cursor_dy += (unsigned short)(((DWORD)lparam >> 16) & 0xffff) - CURSOR_Y;
            SetCursorPos(CURSOR_X, CURSOR_Y);
            cursor_buttons = wparam;
        }
        break;
    default:
        return DefWindowProcA(window, message, wparam, lparam);
    }
    return 0;
}

void pumpEvents(void)
{
    MSG msg;
    int count = 0;

    while (PeekMessageA(&msg, 0, 0, 0, PM_REMOVE)) {
        TranslateMessage(&msg);
        ++count;
        DispatchMessageA(&msg);
        if (count > 16)
            break;
    }
    hide_window_cursor();
}

int init_instance(HINSTANCE instance, int show)
{
    HWND window;

    game_instance = instance;
    if (force_software) {
        window = CreateWindowExA(WS_EX_APPWINDOW, window_class, window_title,
                                 WS_POPUP_VISIBLE | WS_SYSMENU,
                                 0, 0, WINDOW_WIDTH, WINDOW_HEIGHT, 0, 0, instance, 0);
    } else {
        window = CreateWindowExA(WS_EX_TOPMOST, window_class, window_title, WS_POPUP_VISIBLE,
                                 0, 0, WINDOW_WIDTH, WINDOW_HEIGHT, 0, 0, instance, 0);
    }
    if (!window)
        return 0;
    UpdateWindow(window);
    SetFocus(window);
    hide_window_cursor();
    game_window = window;
    return 1;
}

int init_application(HINSTANCE instance)
{
    WNDCLASSA wc;
    memset(&wc, 0, sizeof(wc));
    wc.hInstance = instance;
    wc.lpszClassName = window_class;
    wc.lpszMenuName = 0;
    wc.lpfnWndProc = window_proc;
    wc.style = 0;
    wc.hIcon = LoadIconA(instance, (const char *)IDI_APPLICATION);
    wc.hCursor = 0;
    /* Both stores to this member flank LoadIconA in the PC code. */
    wc.lpszMenuName = 0;
    wc.hbrBackground = GetStockObject(GRAY_BRUSH);
    return RegisterClassA(&wc);
}

int __stdcall init_window(HINSTANCE instance, HINSTANCE previous, char *command, int show)
{
    force_software = strnicmp(command, "debug", 5) == 0;
    if (!init_application(instance)) {
        debug_error("init_application failed");
        return 0;
    }
    if (!init_instance(instance, show)) {
        debug_error("init_instance failed");
        return 0;
    }
    if (!init_direct_draw()) {
        debug_error("init_dd failed");
        return 0;
    }
    if (!init_direct_draw_palette()) {
        debug_error("init_palette failed");
        return 0;
    }
    if (!init_d3d()) {
        debug_error("D3D Init failed");
        return 0;
    }
    clearVideo();
    SetCursorPos(CURSOR_X, CURSOR_Y);
    return 1;
}

void close_window(void)
{
    shutdown_d3d();
    shutdown_dd();
    ShowCursor(1);
}
