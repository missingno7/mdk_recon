#ifndef MDK_GL_API_H
#define MDK_GL_API_H

/* Keep windows.h out of the game's private Win32 declarations. */
#if defined(_WIN32) && !defined(APIENTRY)
#define APIENTRY __stdcall
#endif
#define SDL_OPENGL_1_FUNCTION_TYPEDEFS
#include <SDL3/SDL_opengl.h>

#define GL_FUNCTIONS(X) \
    X(GetString, PFNGLGETSTRINGPROC) \
    X(GetFloatv, PFNGLGETFLOATVPROC) \
    X(GetIntegerv, PFNGLGETINTEGERVPROC) \
    X(GetError, PFNGLGETERRORPROC) \
    X(Enable, PFNGLENABLEPROC) \
    X(Disable, PFNGLDISABLEPROC) \
    X(DepthFunc, PFNGLDEPTHFUNCPROC) \
    X(DepthMask, PFNGLDEPTHMASKPROC) \
    X(BlendFunc, PFNGLBLENDFUNCPROC) \
    X(ClearColor, PFNGLCLEARCOLORPROC) \
    X(Clear, PFNGLCLEARPROC) \
    X(Viewport, PFNGLVIEWPORTPROC) \
    X(Scissor, PFNGLSCISSORPROC) \
    X(GenTextures, PFNGLGENTEXTURESPROC) \
    X(DeleteTextures, PFNGLDELETETEXTURESPROC) \
    X(ActiveTexture, PFNGLACTIVETEXTUREPROC) \
    X(PixelStorei, PFNGLPIXELSTOREIPROC) \
    X(BindTexture, PFNGLBINDTEXTUREPROC) \
    X(TexParameteri, PFNGLTEXPARAMETERIPROC) \
    X(TexParameterf, PFNGLTEXPARAMETERFPROC) \
    X(TexImage2D, PFNGLTEXIMAGE2DPROC) \
    X(CopyTexImage2D, PFNGLCOPYTEXIMAGE2DPROC) \
    X(TexSubImage2D, PFNGLTEXSUBIMAGE2DPROC) \
    X(GenerateMipmap, PFNGLGENERATEMIPMAPPROC) \
    X(ReadPixels, PFNGLREADPIXELSPROC) \
    X(GenFramebuffers, PFNGLGENFRAMEBUFFERSPROC) \
    X(DeleteFramebuffers, PFNGLDELETEFRAMEBUFFERSPROC) \
    X(BindFramebuffer, PFNGLBINDFRAMEBUFFERPROC) \
    X(CheckFramebufferStatus, PFNGLCHECKFRAMEBUFFERSTATUSPROC) \
    X(BlitFramebuffer, PFNGLBLITFRAMEBUFFERPROC) \
    X(GenRenderbuffers, PFNGLGENRENDERBUFFERSPROC) \
    X(DeleteRenderbuffers, PFNGLDELETERENDERBUFFERSPROC) \
    X(BindRenderbuffer, PFNGLBINDRENDERBUFFERPROC) \
    X(GetRenderbufferParameteriv, PFNGLGETRENDERBUFFERPARAMETERIVPROC) \
    X(RenderbufferStorageMultisample, PFNGLRENDERBUFFERSTORAGEMULTISAMPLEPROC) \
    X(FramebufferRenderbuffer, PFNGLFRAMEBUFFERRENDERBUFFERPROC) \
    X(CreateShader, PFNGLCREATESHADERPROC) \
    X(ShaderSource, PFNGLSHADERSOURCEPROC) \
    X(CompileShader, PFNGLCOMPILESHADERPROC) \
    X(GetShaderiv, PFNGLGETSHADERIVPROC) \
    X(GetShaderInfoLog, PFNGLGETSHADERINFOLOGPROC) \
    X(DeleteShader, PFNGLDELETESHADERPROC) \
    X(CreateProgram, PFNGLCREATEPROGRAMPROC) \
    X(AttachShader, PFNGLATTACHSHADERPROC) \
    X(LinkProgram, PFNGLLINKPROGRAMPROC) \
    X(GetProgramiv, PFNGLGETPROGRAMIVPROC) \
    X(GetProgramInfoLog, PFNGLGETPROGRAMINFOLOGPROC) \
    X(UseProgram, PFNGLUSEPROGRAMPROC) \
    X(GetUniformLocation, PFNGLGETUNIFORMLOCATIONPROC) \
    X(Uniform1i, PFNGLUNIFORM1IPROC) \
    X(Uniform4f, PFNGLUNIFORM4FPROC) \
    X(GenVertexArrays, PFNGLGENVERTEXARRAYSPROC) \
    X(BindVertexArray, PFNGLBINDVERTEXARRAYPROC) \
    X(GenBuffers, PFNGLGENBUFFERSPROC) \
    X(BindBuffer, PFNGLBINDBUFFERPROC) \
    X(BufferData, PFNGLBUFFERDATAPROC) \
    X(EnableVertexAttribArray, PFNGLENABLEVERTEXATTRIBARRAYPROC) \
    X(VertexAttribPointer, PFNGLVERTEXATTRIBPOINTERPROC) \
    X(DrawArrays, PFNGLDRAWARRAYSPROC)

typedef struct {
#define FIELD_GL(name, type) type name;
    GL_FUNCTIONS(FIELD_GL)
#undef FIELD_GL
} GLFunctions;

extern GLFunctions gl;
bool gl_scene_init(void);
void gl_update_ui_filter(void);
void gl_flush(void);
void gl_projection(float sx, float sy, float dx, float dy);
void gl_prepare_draw(bool scene);

/* The first three modes are also used by the scene and CPU layer shaders. */
enum DrawMode { FLAT, MATERIAL, CPU_IMAGE, INDEXED, MONO, PALETTE_COLOR, TINT };
void gl_draw_screen(GLuint texture, enum DrawMode kind);
void gl_quad(enum DrawMode mode, GLuint texture, SDL_FRect rect, SDL_FRect source, SDL_FColor color);
void gl_fade_line(int shade1, int shade2, int x1, int y1, int x2, int y2);
void draw2d_reset(void);
void draw2d_palette(int start, int count, const byte *rgb, bool brighten);

#endif
