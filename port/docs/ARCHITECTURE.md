# Native build architecture

CMake consumes the same C files as the matching reconstruction. It lists 87 paths under `../src` explicitly.
The reconstruction owns game rules, mode transitions, AI, scripts, physics, collision, camera, animation,
CPU scene preparation, sorting, clipping and submission order. Keep algorithms, expressions, execution
order, names and data relationships in those units. A change to shared source must independently pass
the historical check. Native tests exercise behaviour and cannot establish a historical byte match.

## Build and call graph

| Target | Responsibility |
|---|---|
| `mdk-core` | Read-only data resolver, byte, BNI and picture readers. No SDL dependency. |
| `mdk-game` | Shared C plus native loaders, save packets, storage, assembly replacements, file access and movie decoding. Calls the backend by the original function names. |
| `mdk-platform` | SDL3 window, event handling, keyboard, mouse, gamepad, sample mixer, timing, surfaces and rendering. |
| `mdk` | Parses launcher options, selects data and working directories, starts the game and returns the game or capture error. |

`app/main.c` resolves paths before changing directory. The native `mdk_game_main` joins remaining
arguments into the PC command line and calls the shared `WinMain` in `src/main/main.c`. It still owns
initialization, the event loop and cleanup. The program links the real backend. Test doubles used for
isolated game tests live only in the test executable.

## Data ownership

Of 95 separately named fields, 94 have plain extern declarations in `src/include/fields.h`.
The remaining name, `pointer_x`, also names the entire mouse record. Only `optperf.c` declares it
as an integer. The native include order selects `port/include/fields.h` first.
CMake includes it before the shared C units so the owning records are complete before any
short name becomes a macro. Each record has one storage definition. For example, the native expansion of `game_state = 1` writes
`GAME_STATE.game_state`, and `zoom` reads `camera.state.width`.

CMake defines `MDK_UNIT_<filename>` for each shared unit. Where names collide with local variables
or members, the native header enables them only in the appropriate units. When a file needs both
spellings, `FIELD(name)` identifies a separate PC symbol. The PC macro returns the name unchanged.
The native macro selects the member without changing other occurrences of the same token.
The [scope notes](DECISIONS.md) list these exceptions. The native linker needs no field symbols.

PC file offsets and actor IDs are 32-bit. Native pointers widen only after decoding the corresponding
record. The BSP loader allocates nodes, triangles and points together. The arena frees them separately
from its overlay. The CMI loader places vertices and triangles after the object list in one allocation,
so `free_enemy` still owns one block. Save packets retain PC strides and fix up references after all
actor lists exist. The remaining packed scalar overlays assume little-endian x86-64 and 32-bit `long`.

## Rendering and timing

Both renderers implement the same Windows and DirectX calls. The original renderer queues affine
geometry in an SDL software renderer backed by the 640 by 480 RGB565 surface used by the video lock.
It flushes before CPU access and presents a streaming texture in a letterboxed window.

The enhanced renderer creates an SDL OpenGL window and a core context. Failure during setup tears
down that window and retries the original path. `gl_scene.c` batches adjacent compatible triangles
in submission order. In `Point3D2D`, the first three floats are camera x, y and z. Projection writes
`sx` and `sy` separately. At the submission boundary these fields correspond to `Vertex.position[2]`
for camera depth and `Vertex.x` and `Vertex.y` for screen position. The last word, `Vertex.z`,
overlaps the clip flags. The shader multiplies normalized screen coordinates by camera z and sets
clip w to z. This gives perspective-correct UV and colour interpolation with a 0.05 near plane.

`gl.c` sizes an offscreen framebuffer to the largest 4:3 area in the drawable times the render
scale. The scissor follows the 600 by 360 view at the current video offset, including shake.
Presentation resolves MSAA at the target size before scaling into the window. Captures read the
back buffer before swap and reverse its rows. CPU-only frames go straight to the letterboxed
viewport. Texture slots own both SDL images and GL images. Palette changes evict both copies.
The GL upload uses the full indexed source when requested. It propagates neighbouring RGB into
transparent texels before generating mipmaps and discards filtered samples with alpha below 0.5.

### CPU drawing between 3D calls

Enhanced mode keeps the SDL software scene running so pixel reads, box shading and save thumbnails
still see the game's frame. The first GPU draw takes the current CPU image as its background.
On the first subsequent pixel access the platform flushes SDL, moves every pixel to a neighbouring
RGB565 value outside the current palette and snapshots that surface. Sprites and text write palette
colours, so each of their writes differs from the snapshot even when it repeats the scene's colour.
Before more geometry or presentation, it draws the queued triangles and composites the pixels
that changed. Unchanged pixels have transparent black in this premultiplied overlay. Multiple
locks can share one snapshot until the next draw. Unchanged pixels get their value back. Known
complete repaints discard the previous scene. A non-palette write (box shading) that lands exactly on
the marked value still reads as untouched. The view's edge pixels in the background copy the pixels
just outside, so linear scaling draws no line around the 3D view.
Set `MDK_RENDER_STATS=1` to time snapshot, comparison and CPU image submission per presented
3D frame. This excludes the software rasterizer and GPU execution time.

Tunnel surfaces and the movie decoder use in-memory buffers. Audio mixing uses an SDL stream.
Completion callbacks run on the game thread. The launcher reads its `name=value` settings from
`settings.cfg` before processing switches. The game's own `MDK.CFG` is a separate file, because the
game rewrites it whole.

Interactive timing uses SDL ticks. With `--frames`, each time query advances a simulated millisecond,
vertical sync is off and the event pump requests a normal quit on the final iteration. This exercises
the original frame counter, timer and mode transitions. The screenshot hook captures the presented
image before mode cleanup can clear it. Use bounded runs to check progression through the game. Use interactive runs to measure performance.

## Verification

The default tests cover portable game helpers and packet fields, archive and picture readers, and
the backend with SDL dummy drivers. With a game data directory they also exercise installed resources,
level 7 BSP and CMI geometry, 316 FLC frames and 3,128 MVE frames. The headless CMake test checks
the program exit, frame counter, intro flag and two distinct 640 by 480 BMPs. These are smoke checks.
The new game test sends SDL key events to select New Game and advance the briefing. It checks the
briefing, freefall and traversal modes through frame 2,200. The playback test exercises the first
60 frames of the MVE with the real movie surfaces and PCM ring using the dummy drivers. Visual parity,
audio quality, save interoperability and full gameplay require separate comparisons.

For desktop comparisons, run `test_play` from the build's disposable `play` directory. It
truncates the local `MDK.CFG`. Set `mdk_cfg=MDK.CFG` and `MDK_USER_DIR` to that directory,
use an absolute game data path and leave the dummy video driver unset. For example,
`../test_play.exe DATA --frames 2200 --screenshot level.bmp --window 1920x1440` captures the
first level. Use `--advance --frames 2550` for the close wall. This holds Up from frame 1700
and Fire from frame 1870. The test accepts video options as `--name value` with underscores.
