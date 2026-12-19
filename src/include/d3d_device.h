#ifndef MDK_D3D_DEVICE_H
#define MDK_D3D_DEVICE_H

#include "win_api.h"

#include "ddraw_types.h"
typedef struct {
    DWORD data1;
    unsigned short data2, data3;
    unsigned char data4[8];
} GUID;



typedef struct {
    DWORD size, miscCaps, rasterCaps, zCompareCaps;
    DWORD srcBlendCaps, destBlendCaps, alphaCompareCaps, shadeCaps;
    DWORD textureCaps, textureFilterCaps, textureBlendCaps, textureAddressCaps;
    DWORD stippleWidth, stippleHeight;
} PrimitiveCaps;

/* DX3 device descriptor through dwMaxVertexCount, before the DX5 tail. */
typedef struct {
    DWORD size, flags, colorModel, deviceCaps;
    DWORD transformSize, transformCaps;
    int clipping;
    DWORD lightingSize, lightingCaps, lightingModel, lightCount;
    PrimitiveCaps line, triangle;
    DWORD renderDepth, zBufferDepth, maxBufferSize, maxVertexCount;
} DeviceDesc;

#include "execute_types.h"

typedef struct {
    DWORD size, x, y, width, height;
    float scaleX, scaleY, maxX, maxY, minZ, maxZ;
} ViewportDesc;

typedef struct {
    float r, g, b, a;
} D3DColor;

typedef struct {
    DWORD size;
    D3DColor diffuse, ambient, specular, emissive;
    float power;
    DWORD texture, rampSize;
} MaterialDesc;

typedef struct Direct3D Direct3D;
typedef struct D3DDevice D3DDevice;
typedef struct D3DViewport D3DViewport;
typedef struct D3DMaterial D3DMaterial;
typedef struct D3DExecuteBuffer D3DExecuteBuffer;
typedef struct DirectDraw DirectDraw;
typedef struct DirectDrawSurface DirectDrawSurface;
typedef HRESULT (WINAPI *EnumTexturesCallback)(SurfaceDesc *, void *);
typedef HRESULT (WINAPI *EnumDevicesCallback)(GUID *, char *, char *,
                                              DeviceDesc *, DeviceDesc *, void *);

struct DirectDraw {
    const struct {
        HRESULT (WINAPI *QueryInterface)(DirectDraw *, const GUID *, void **);
    } *lpVtbl;
};
struct DirectDrawSurface {
    const struct {
        HRESULT (WINAPI *QueryInterface)(DirectDrawSurface *, const GUID *, void **);
    } *lpVtbl;
};
struct Direct3D {
    const struct {
        HRESULT (WINAPI *QueryInterface)(Direct3D *, const GUID *, void **);
        DWORD (WINAPI *AddRef)(Direct3D *);
        DWORD (WINAPI *Release)(Direct3D *);
        HRESULT (WINAPI *Initialize)(Direct3D *, const GUID *);
        HRESULT (WINAPI *EnumDevices)(Direct3D *, EnumDevicesCallback, void *);
        HRESULT (WINAPI *CreateLight)(Direct3D *, void **, void *);
        HRESULT (WINAPI *CreateMaterial)(Direct3D *, D3DMaterial **, void *);
        HRESULT (WINAPI *CreateViewport)(Direct3D *, D3DViewport **, void *);
    } *lpVtbl;
};
struct D3DDevice {
    const struct {
        HRESULT (WINAPI *QueryInterface)(D3DDevice *, const GUID *, void **);
        DWORD (WINAPI *AddRef)(D3DDevice *);
        DWORD (WINAPI *Release)(D3DDevice *);
        HRESULT (WINAPI *Initialize)(D3DDevice *, Direct3D *, GUID *, DeviceDesc *);
        HRESULT (WINAPI *GetCaps)(D3DDevice *, DeviceDesc *, DeviceDesc *);
        HRESULT (WINAPI *SwapTextureHandles)(D3DDevice *, void *, void *);
        HRESULT (WINAPI *CreateExecuteBuffer)(D3DDevice *, ExecuteBufferDesc *,
                                               D3DExecuteBuffer **, void *);
        HRESULT (WINAPI *GetStats)(D3DDevice *, void *);
        HRESULT (WINAPI *Execute)(D3DDevice *, D3DExecuteBuffer *, D3DViewport *, DWORD);
        HRESULT (WINAPI *AddViewport)(D3DDevice *, D3DViewport *);
        HRESULT (WINAPI *DeleteViewport)(D3DDevice *, D3DViewport *);
        HRESULT (WINAPI *NextViewport)(D3DDevice *, D3DViewport *, D3DViewport **, DWORD);
        HRESULT (WINAPI *Pick)(D3DDevice *, D3DExecuteBuffer *, D3DViewport *, DWORD, void *);
        HRESULT (WINAPI *GetPickRecords)(D3DDevice *, DWORD *, void *);
        HRESULT (WINAPI *EnumTextureFormats)(D3DDevice *, EnumTexturesCallback, void *);
        HRESULT (WINAPI *CreateMatrix)(D3DDevice *, DWORD *);
        HRESULT (WINAPI *SetMatrix)(D3DDevice *, DWORD, const void *);
        HRESULT (WINAPI *GetMatrix)(D3DDevice *, DWORD, void *);
        HRESULT (WINAPI *DeleteMatrix)(D3DDevice *, DWORD);
        HRESULT (WINAPI *BeginScene)(D3DDevice *);
        HRESULT (WINAPI *EndScene)(D3DDevice *);
    } *lpVtbl;
};
struct D3DViewport {
    const struct {
        HRESULT (WINAPI *QueryInterface)(D3DViewport *, const GUID *, void **);
        DWORD (WINAPI *AddRef)(D3DViewport *);
        DWORD (WINAPI *Release)(D3DViewport *);
        HRESULT (WINAPI *Initialize)(D3DViewport *, Direct3D *);
        HRESULT (WINAPI *GetViewport)(D3DViewport *, ViewportDesc *);
        HRESULT (WINAPI *SetViewport)(D3DViewport *, ViewportDesc *);
    } *lpVtbl;
};
struct D3DMaterial {
    const struct {
        HRESULT (WINAPI *QueryInterface)(D3DMaterial *, const GUID *, void **);
        DWORD (WINAPI *AddRef)(D3DMaterial *);
        DWORD (WINAPI *Release)(D3DMaterial *);
        HRESULT (WINAPI *Initialize)(D3DMaterial *, Direct3D *);
        HRESULT (WINAPI *SetMaterial)(D3DMaterial *, MaterialDesc *);
        HRESULT (WINAPI *GetMaterial)(D3DMaterial *, MaterialDesc *);
        HRESULT (WINAPI *GetHandle)(D3DMaterial *, D3DDevice *, DWORD *);
    } *lpVtbl;
};
struct D3DExecuteBuffer {
    const struct {
        HRESULT (WINAPI *QueryInterface)(D3DExecuteBuffer *, const GUID *, void **);
        DWORD (WINAPI *AddRef)(D3DExecuteBuffer *);
        DWORD (WINAPI *Release)(D3DExecuteBuffer *);
    } *lpVtbl;
};

#pragma pack(1)
/* The device view aliases the renderer's Batch layout. The header pointer slots represent triangle,
 * line, point and process-vertices instructions in that order. */
typedef struct {
    D3DExecuteBuffer *buffer;
    ExecuteBufferDesc lock;
    void *nextVertex, *vertices;
    void *instructions, *nextInstruction;
    void *stateHeader, *triangleHeader, *auxiliaryHeader, *lineHeader;
    int vertexCount, triangleCount, lineCount, locked;
} ExecuteBatch;

typedef char CheckSurfaceDesc[(sizeof(void *) != 4 || (sizeof(SurfaceDesc) == 108)) ? 1 : -1];
typedef char CheckDeviceDesc[(sizeof(void *) != 4 || (sizeof(DeviceDesc) == 172)) ? 1 : -1];
typedef char CheckMaterialDesc[(sizeof(void *) != 4 || (sizeof(MaterialDesc) == 80)) ? 1 : -1];
typedef char CheckViewportDesc[(sizeof(void *) != 4 || (sizeof(ViewportDesc) == 44)) ? 1 : -1];
typedef char CheckExecuteBufferDesc[(sizeof(void *) != 4 || (sizeof(ExecuteBufferDesc) == 20)) ? 1 : -1];
typedef char CheckExecuteBatch[(sizeof(void *) != 4 || (sizeof(ExecuteBatch) == 72)) ? 1 : -1];

typedef struct {
    GUID *guid;
    GUID guidValue;
    char *description, *name;
    DeviceDesc hardware, software;
} EnumeratedDevice;
#pragma pack()

typedef char CheckEnumeratedDevice[(sizeof(void *) != 4 || (sizeof(EnumeratedDevice) == 372)) ? 1 : -1];

enum {
    ENUM_CONTINUE = 1,
    SURFACE_HEIGHT = 0x2, SURFACE_RESERVED_0400 = 0x400, SURFACE_PIXEL_FORMAT = 0x1000,
    PIXEL_ALPHA = 0x1, PIXEL_PALETTE8 = 0x20, PIXEL_RGB = 0x40,
    FORMAT_PALETTE8 = 1, FORMAT_RGB565 = 2, FORMAT_RGB555 = 4,
    FORMAT_ARGB1555 = 8, FORMAT_ARGB4444 = 16,
    TEXTURE_POW2 = 2, TEXTURE_TRANSPARENCY = 8, TEXTURE_SQUARE = 0x20,
    BLEND_MODULATE_ALPHA = 8,
    OPT_BILINEAR = 1, OPT_SMOOTH_STREAM = 2, OPT_TEXTURE_ALPHA = 4,
    OPT_STIPPLED_ALPHA = 0x10, OPT_BLENDED_ALPHA = 0x20, OPT_SUBPIXEL = 0x40,
    OPT_SCREEN_FADES = 0x20000
};

extern int scene_count, force_hel;
extern Direct3D *direct3d;
extern D3DDevice *d3d_device;
extern EnumeratedDevice *selected_device;
extern DWORD texture_formats, renderer_options, device_caps;

extern ExecuteBatch main_batch;
extern ExecuteBatch *suspended_batch;
extern int is_software_device, max_batch_vertices, execute_buffer_bytes;

int create_device(void);
int release_device(void);
const char *d3d_error_string(unsigned long);

#define BEGIN_SCENE() do {                            \
    ++scene_count;                                   \
    d3d_device->lpVtbl->BeginScene(d3d_device);       \
} while (0)
#define END_SCENE() d3d_device->lpVtbl->EndScene(d3d_device)

#endif
