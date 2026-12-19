#ifndef MDK_PLATFORM_INPUT_H
#define MDK_PLATFORM_INPUT_H

#include "window.h"

/* DirectInput 3 interfaces. Order through SetCooperativeLevel follows dinput.h. */
typedef struct DirectInput DirectInput;
typedef struct DirectInputDevice DirectInputDevice;
typedef struct DataFormat DataFormat;
typedef struct {
    DWORD size, header_size, object, how;
} PropertyHeader;
typedef struct {
    PropertyHeader header;
    DWORD value;
} PropertyDword;
typedef struct {
    DWORD offset, data, time, sequence;
} DeviceEvent;

typedef struct {
    LONG (__stdcall *QueryInterface)(DirectInput *, const GUID *, void **);
    DWORD (__stdcall *AddRef)(DirectInput *);
    DWORD (__stdcall *Release)(DirectInput *);
    LONG (__stdcall *CreateDevice)(DirectInput *, const GUID *, DirectInputDevice **, void *);
} DirectInputMethods;

typedef struct {
    LONG (__stdcall *QueryInterface)(DirectInputDevice *, const GUID *, void **);
    DWORD (__stdcall *AddRef)(DirectInputDevice *);
    DWORD (__stdcall *Release)(DirectInputDevice *);
    LONG (__stdcall *GetCapabilities)(DirectInputDevice *, void *);
    LONG (__stdcall *EnumObjects)(DirectInputDevice *, void *, void *, DWORD);
    LONG (__stdcall *GetProperty)(DirectInputDevice *, const GUID *, PropertyHeader *);
    LONG (__stdcall *SetProperty)(DirectInputDevice *, const GUID *, const PropertyHeader *);
    LONG (__stdcall *Acquire)(DirectInputDevice *);
    LONG (__stdcall *Unacquire)(DirectInputDevice *);
    LONG (__stdcall *GetDeviceState)(DirectInputDevice *, DWORD, void *);
    LONG (__stdcall *GetDeviceData)(DirectInputDevice *, DWORD, DeviceEvent *, DWORD *, DWORD);
    LONG (__stdcall *SetDataFormat)(DirectInputDevice *, const DataFormat *);
    LONG (__stdcall *SetEventNotification)(DirectInputDevice *, void *);
    LONG (__stdcall *SetCooperativeLevel)(DirectInputDevice *, HWND, DWORD);
} DirectInputDeviceMethods;

struct DirectInput { const DirectInputMethods *vt; };
struct DirectInputDevice { const DirectInputDeviceMethods *vt; };

#define INPUT_LOST ((LONG)0x8007001eUL)
#define INPUT_NOT_ACQUIRED ((LONG)0x8007000cUL)

extern DirectInputDevice *di_mouse, *di_keyboard;
extern int di_keyboard_acquired, di_mouse_acquired;
extern int force_software;
extern int cursor_buttons, cursor_dx, cursor_dy;

void update_scan_code(int, int, int);

#endif
