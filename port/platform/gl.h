#ifndef MDK_GL_H
#define MDK_GL_H

#include "render.h"

extern bool gl_enabled;
extern int gl_max_anisotropy;
bool gl_supports_samples(int count);
bool gl_apply_video(VideoOptions previous);
SDL_Window *gl_open(const char *title, SDL_WindowFlags flags);
void gl_close(void);
void gl_cpu_access(Uint16 *pixels);
void gl_frame_lock(bool locked);
void gl_repaint(bool entire_page);
void gl_compose(void);
void gl_present(void);
SDL_Surface *gl_capture(void);
void gl_begin_scene(void);
void gl_triangle(const SDL_Vertex triangle[3], const float depth[3], unsigned texture,
                 bool sky, bool blend, bool projected);
void gl_line(const struct Vertex *a, const struct Vertex *b, SDL_FColor ca, SDL_FColor cb, bool edge);

unsigned gl_upload(const TextureSlot *slot, const Uint32 palette[256], SDL_Surface *scaled);
void gl_release(unsigned texture);
unsigned texture_gl_image(TextureSlot *slot);

#endif
