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

The platform implements the original Windows and DirectX call boundary. CPU blits, the SDL software
renderer and the video lock share a 640 by 480 RGB565 framebuffer. Geometry is submitted in game
order with affine UVs. The renderer flushes before CPU access. A streaming texture presents the result
to a resizable, letterboxed window. Tunnel surfaces and the movie decoder use in-memory buffers.
Audio mixing uses an SDL stream. Completion callbacks run on the game thread.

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
