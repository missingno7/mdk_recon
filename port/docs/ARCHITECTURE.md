# Native build architecture

CMake consumes the same C files as the matching reconstruction. It lists 87 paths under `../src` explicitly.
Nine drawing units carry guarded native calls. See the [conditional inventory](DECISIONS.md#conditional-inventory).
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

3D material slots own an image for the active renderer. Changes to the material palette
evict those images.
The GL upload uses the full indexed source when requested. It propagates neighbouring RGB into
transparent texels before generating mipmaps and discards filtered samples with alpha below 0.5.

### Page and view placement

`platform/layout.c` fits two rectangles into the same target. `page_placement` centres the
640 by 480 page at 4:3. `view_placement` centres the 600 by 360 camera area at 5:3. Both
use (320, 240) as the logical centre. The target covers the drawable times `render_scale`
in fill mode. With `view=original` it covers just the fitted page and the projection stays
at identity. The software renderer keeps its SDL logical presentation.

The game supplies view-local positions. Both 3D and 2D submission add the current video
offset to get page pixels. `gl.c` selects the placement before reserving vertices. The
vertex shader scales and translates the page projection before multiplying by camera depth.
For a page pixel (x, y), the view maps (x − 20, y − 60) from its top left. The difference
between the current offset and (20, 60) therefore moves the picture and HUD together.
`placed_rect` maps the same edges into GL coordinates for the scissor and save crop.
New views clear to black. The menu mouse uses the inverse page mapping in SDL window units,
including on high-density displays.

`gameplay_view` uses the game mode and the current frame's scene history. Traversal and
the tunnel use the view from scene start through the final overlay. During active freefall
the CPU landscape starts the view before the city sprite and the first mesh. Freefall's
intro clock is separate and its globe, city and model all stay on the page. A menu submode
always selects the page, even for its 3D tests. Other page draws include loading, briefing,
statistics and pause. A placement change flushes the preceding batch. A repaint or present
resets scene history. No command needs a sprite ID or a caller address to choose a placement.

Pause draws its page over the frozen frame without clearing. For it the backend keeps a GPU
copy of the last resolved gameplay view and draws it in the view placement under each page.
A full repaint (the abort and options menus clear the screen) releases the copy, so those
menus show black as in the original. The copy survives resizing and is released on return to
play. Presentation
resolves MSAA at target size before the final blit. Captures read the drawable before swap
and reverse its rows. CPU-only pictures and movies go straight to the page viewport.

### Ordered 2D drawing

The calls declared in `include/native2d.h` return false without a GL context. This includes
the original renderer, dummy video and GL startup failure. In enhanced mode they hand the
primitive to `platform/draw2d.c` before the shared code can lock or plot. The text hooks run
after font setup and rejoin the common highlight code. The profile graph keeps its timer reset.

`gl_scene.c` reserves triangle vertices in the same list for both kinds of draw. Each 2D quad
identifies its image and source rectangle in texels. `place` adds the current view offset to
floating-point positions. The current placement applies to all vertices in a batch.
The view scissor clips sprites. Scaled blits also intersect the camera rectangle and
adjust their source coordinates. Only contiguous draws with matching shader mode, texture,
depth and blending state can merge. 2D bypasses depth and preserves the 3D depth buffer.
A sprite between two meshes stays between them, even across a flush.

The image cache holds up to 512 entries. It keys on source address, dimensions and format.
Every lookup checks the current encoded bytes or visible rows against an owned copy. A stream
walk finds the current extent before comparison so shorter data at a recycled address is safe.
Decoding into R8 happens on a miss. Three R8 atlases hold the fixed, small and large fonts.
Each requested glyph has its own content check and transparent gutter. Replacement flushes
queued references before deleting the old texture. Closing the context discards all cache state.

Palette writes update an 8-bit-per-channel table with the same brightness rules as the PC
remap. A change flushes older draws before updating the 256 by 1 RGB8 texture on unit 1.
Sprites and glyphs survive palette changes. The shader looks up each neighbour before mixing
premultiplied colours. A keyed texel contributes zero RGB and zero alpha. Opaque pictures
can use entry zero, and the sniper scan stores skip coverage separately from literal indices.
Sharp bilinear limits each transition to about one output pixel using the source-coordinate
derivatives. Linear and nearest sampling are available through `ui_filter`.

### CPU layers and reads

Only the original renderer creates an SDL software scene. Enhanced mode retains the RGB565
surface for movie and bitmap presentation, freefall intro backgrounds and landscape, wrapped
sky rows, tunnel blits, scope backing and clears. The first draw uploads the CPU background
if it has been touched. Sky, landscape, tunnel and scope backing follow the gameplay projection.
Linear filtering extends the last landscape or sky texel across the scissor. The scope
backing can occupy the margins beyond it. A CPU access
between draws still snapshots and marks the frame outside the palette. The next draw or
presentation flushes queued commands and blends only changed pixels. In fill mode a frame
lock keeps the snapshot open across the profiler's interleaved glyphs and bar writes. Converted calls never
request that access. `MDK_RENDER_STATS=1` reports these overlays and CPU time spent preparing
and submitting CPU layers per presented 3D scene. It excludes GPU execution and ordinary
drawing commands.

The offscreen image survives swap. A save request flushes pending draws, resolves MSAA if
needed, crops the central 512 by 360 of the last view, flips it and scales it to 64 by 45
by framebuffer blit. The port reads those samples in RGB565 for the existing save-palette
search. The target records the crop at draw time because the game enters the save menu
before requesting the image. The original path and CPU-only frames retain the surface reader.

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
For layout checks, `--sniper`, `--abort` or `--pause` sends Space, Escape or P at frame 2100.
Capture at 2250, 2130 or 2101 respectively. `--timeout` sets the town timer to one tick at
2100 to exercise the game's own shake and message together at 2109.
