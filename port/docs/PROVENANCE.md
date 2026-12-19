# Source inventory

The baseline for the shared source is mdk_recon `99f596d`. The native work draws on
mdk_definitive `main` (`d0093d7`), `lane/core` (`156a543`, based on mdk_recon `5f0df89`)
and `lane/platform` (`27f16c7`). The separate core branch was used to identify and port individual
changes. This build has no source or runtime dependency on that checkout.

## Game library

Shared means the C file is unchanged from the baseline. Adapted files still compile directly from
`src/` and retain their accepted Watcom functions. Replaced names the PC unit or role served by
a native file. New identifies additional code. Paths beginning with `src/` are repository relative.
Other paths are relative to `port/`. The game logic, decoded formats, their equivalents and test
expectations fall under part 1 of [the upstream notice](../LICENSE). New platform and launcher
infrastructure falls under part 2.

| Unit | Class | Role or change |
|---|---|---|
| `src/share/allocenm.c` | shared | Original unit |
| `src/share/blit_scale.c` | adapted | Camera clip limits |
| `src/share/cyl_coll.c` | adapted | Typed plane normals for the dot product |
| `src/share/derivs.c` | shared | Original unit |
| `src/share/drawobj.c` | adapted | Scope the short floor flag around the direct member write |
| `src/share/findhit.c` | shared | Original unit |
| `src/share/flic.c` | shared | Original unit |
| `src/share/float_raster_wrap.c` | shared | Original unit |
| `src/share/gifread.c` | shared | Original unit |
| `src/share/gifwrite.c` | adapted | C17 external inline definitions |
| `src/share/loadmats.c` | shared | Original unit |
| `src/share/ray_test.c` | shared | Original unit |
| `src/share/readbin.c` | shared | Original unit |
| `src/share/xform3d.c` | shared | Original unit |
| `src/main/3d_sound.c` | adapted | PC sound layout check |
| `src/main/abortcon.c` | adapted | Key names from the shared key record |
| `src/main/bni.c` | shared | Original unit |
| `src/main/chunks.c` | adapted | Floor and camera fields, omit self-copy on native |
| `src/main/col_lut.c` | shared | Original unit |
| `src/main/control.c` | adapted | Give the freefall input handler the actor argument supplied by its caller |
| `src/main/debug.c` | shared | Original unit |
| `src/main/demo.c` | adapted | Game mode declarations |
| `src/main/draw_effect.c` | shared | Original unit |
| `src/main/draw_scan.c` | shared | Original unit |
| `src/main/draw_tri.c` | shared | Original unit |
| `src/main/drawbsp.c` | adapted | Camera and floor flags |
| `src/main/endlev.c` | adapted | Arena and movement fields, pointer-sized address arithmetic |
| `src/main/error.c` | shared | Original unit |
| `src/main/fade.c` | shared | Original unit |
| `src/main/fall_3d.c` | adapted | Shared state, named trail counter, typed collision output and sized radar allocation |
| `src/main/fan.c` | adapted | Timing field, PC layout check and missing-name diagnostic |
| `src/main/finish.c` | adapted | Const palette input and isolated Windows movie presentation |
| `src/main/gf_text.c` | shared | Original unit |
| `src/main/gfx_fade.c` | shared | Original unit |
| `src/main/gfx_rect.c` | shared | Original unit |
| `src/main/gfx_rle.c` | shared | Original unit |
| `src/main/gfx_span.c` | shared | Original unit |
| `src/main/hud.c` | shared | Original unit |
| `src/main/input.c` | adapted | Input header ordering preserves PC data placement |
| `src/main/interbsp.c` | shared | Original unit |
| `src/main/intro.c` | adapted | Game mode field |
| `src/main/keys.c` | adapted | Demo field and key-bit diagnostic widths |
| `src/main/loading.c` | shared | Original unit |
| `src/main/loadmto.c` | shared | Original unit |
| `src/main/main.c` | adapted | Isolate the Watcom math error hook |
| `src/main/mdkinit.c` | adapted | Use the loading record |
| `src/main/mem.c` | adapted | Pointer-sized diagnostic values |
| `src/main/memblock.c` | adapted | Format memory totals as bounded byte counts |
| `src/main/message.c` | shared | Original unit |
| `src/main/muse5.c` | adapted | Camera and player state, scope and glass fields |
| `src/main/optdispl.c` | shared | Original unit |
| `src/main/opthelp.c` | shared | Original unit |
| `src/main/options.c` | adapted | Function key range, game state and fade component types |
| `src/main/optjoy.c` | shared | Original unit |
| `src/main/optkey.c` | shared | Original unit |
| `src/main/optload.c` | adapted | Game and menu modes |
| `src/main/optmenu.c` | adapted | Native Video label on row 8 |
| `src/main/optmouse.c` | shared | Original unit |
| `src/main/optperf.c` | adapted | Game and timer fields, separate mouse coordinate names and PC data alignment |
| `src/main/optsave.c` | adapted | Safe deletion within the save name |
| `src/main/optsound.c` | shared | Original unit |
| `src/main/optutil.c` | adapted | Include sound declarations at first use |
| `src/main/password.c` | adapted | DTI word offsets and ledge state |
| `src/main/password_shift.c` | shared | Original unit |
| `src/main/pause.c` | shared | Original unit |
| `src/main/perfchec.c` | shared | Original unit |
| `src/main/picture_frame.c` | shared | Original unit |
| `src/main/processor.c` | shared | Original unit |
| `src/main/readcfg.c` | shared | Original unit |
| `src/main/setup_stub.c` | shared | Original unit |
| `src/main/soundset.c` | adapted | Sound lookup inputs and corridor BSP lifetime |
| `src/main/sprite_draw.c` | shared | Original unit |
| `src/main/state_scale.c` | shared | Original unit |
| `src/main/stats.c` | adapted | Model data type, menu key access |
| `src/main/stream.c` | adapted | Game state, camera, typed model and video declarations |
| `src/main/streamer.c` | shared | Original unit |
| `src/main/strikean.c` | shared | Original unit |
| `src/main/strmatch.c` | shared | Original unit |
| `src/main/timer.c` | adapted | Shared timing including the fractional remainder, sequenced profile drawing |
| `src/main/tr_alcmd.c` | adapted | Shared command table, actor target, contact and script state, typed damage and colour arguments |
| `src/main/tr_alien.c` | adapted | Shared command table, timing and actor declarations |
| `src/main/tr_alops.c` | adapted | Pickup and rotation members |
| `src/main/tr_bull.c` | adapted | Separate and aggregate tick references, projectile paths, typed motion functions and BSP hit result |
| `src/main/tr_damp.c` | adapted | Player, input, video and timer fields |
| `src/main/tr_pick.c` | adapted | Separate pickup scalar values and native references |
| `src/main/traverse.c` | adapted | Arena, player and actor fields, active textures and BSP lifetime |
| `src/main/trig.c` | shared | Original unit |
| `game/entry.c` | new / replaced | Calls the shared WinMain, replaces main/cdcheck.c with an installed-data check |
| `game/find.c` | new | DOS wildcard directory searches via dirent |
| `game/inasm.c` | replaced | C math, conversion, CPU and pixel helpers for the three inasm headers |
| `game/pixels.c` | replaced | asm/masked_pixel, pixel_lookup, scan_words, scale_words and raster_float |
| `game/loadbsp.c` | replaced | share/loadbsp.c, expand fixed-stride geometry and PVS offsets |
| `game/setupob.c` | replaced | share/setupob.c, expand native CMI object geometry and references |
| `game/mdkfopen.c` | replaced | main/mdkfopen.c, installed read-only files, user saves and progress |
| `game/savegame.c` | replaced | main/savegame.c, PC packet serialization and deferred actor IDs |
| `game/storage.c` | replaced | Aggregate definitions and initializers corresponding to the playable build's st1 through st4 |
| `game/movie/mve_context.c` | replaced | movie/mve_context.c, chunk input and native callbacks |
| `game/movie/mve_player.c` | replaced | movie/mve_player.c, opcode operands, surfaces, sound and clock |
| `game/movie/mve_setup.c` | replaced | movie/mve_setup.c, native callbacks and memory setup |
| `game/movie/mve_decode.c` | replaced | Movie assembly, packed 8-bit video, palette and DPCM decoding |
| `game/movie/mve_storage.c` | new | Decoder globals and lookup tables |

The historical files behind five replacements also changed. `src/d3d/palette.c`,
`src/main/ddraw.c` and `src/main/winvideo.c` use the common field declarations.
`src/main/savegame.c` includes the mode and field declarations and checks PC layout on
four-byte pointers. `src/share/setupob.c` includes the level declarations for the model loader.

## Header changes

| Headers | Role |
|---|---|
| `src/include/address.h`, `fields.h` | PC address types and 94 field declarations grouped by record |
| `src/include/mdk.h`, `control.h`, `control_types.h`, `gf_text.h`, `optd3d_types.h`, `tr_bull.h`, `tr_damp.h` | Scope fields and keep original PC access types |
| `src/include/camera.h`, `d3d_device.h`, `endlev.h`, `fall_3d.h`, `stream_render.h` | Limit PC layout assertions to 32-bit pointer builds |
| `src/include/game.h`, `level.h`, `src/movie/mve_internal.h` | Game loop, command table and movie dependencies |
| `src/include/glass.h`, `namedfile.h`, `stats.h`, `gfx_rle.h`, `video.h` | Shared declarations, includes and const input |
| `src/include/state.h`, `mdktime.h`, `traverse.h` | Mode byte, timer remainder and actor overlays |
| `include/address.h`, `fields.h`, `mdkfile.h` | Native address width, aggregate members and file services |
| `include/inasm.h`, `inasm_pc.h`, `inasm_cpu.h`, `landscape.h` | C interfaces for the native arithmetic and raster code |
| `include/disk.h`, `game/save_records.h`, `game/movie/mve_internal.h`, `game/movie/mve_player.h` | Native record, save and movie interfaces |
| `include/game_main.h` | Launcher entry |

## SDL3 backend

Each platform replacement comes from lane/platform unless listed as new here. Reconstructed
palette, overlay, option and material logic retains the part 1 provenance of its original.
New SDL device code is covered by part 2. See [backend notes](../platform/PORTING.md).

| Unit | Class | Source or role |
|---|---|---|
| `platform/d3d_device.c` | replaced | src/d3d/d3d_device.c |
| `platform/d3d_execute.c` | replaced | src/d3d/d3d_execute.c |
| `platform/d3d_init.c` | replaced | src/d3d/d3d_init.c |
| `platform/d3d_overlay.c` | replaced | src/d3d/d3d_overlay.c |
| `platform/ddraw.c` | replaced | src/main/ddraw.c |
| `include/native2d.h` | new | Interface of the native calls in the shared drawing units |
| `platform/draw2d.c` | new | Indexed image cache, font atlases and ordered drawing from the shared primitive formats |
| `platform/gl.c`, `gl_scene.c`, `gl.h`, `gl_api.h` | new | OpenGL context, CPU layers, readback and programmable scene rendering |
| `platform/gfxtback.c` | replaced | src/d3d/gfxtback.c |
| `platform/movie.c` | new | Ending movie surfaces and event loop |
| `platform/movie_audio.c` | new | Movie PCM buffering through SDL |
| `platform/optd3d.c` | replaced | src/d3d/optd3d.c |
| `platform/optvideo.c` | new | Video menu and live application of settings |
| `platform/palette.c` | replaced | src/d3d/palette.c |
| `platform/platform.c` | new | SDL lifetime, renderer and user paths |
| `platform/settings.c` | new | Profile reader and atomic per-option updates |
| `platform/surfaces.c` | new | Tunnel surfaces and wrapped blits |
| `platform/texture.c` | replaced | src/d3d/texture.c |
| `platform/window.c` | replaced | src/share/window.c |
| `platform/wininput.c` | replaced | src/share/wininput.c |
| `platform/winkeys.c` | replaced | src/share/winkeys.c |
| `platform/winsound.c` | replaced | src/share/winsound.c |
| `platform/wintime.c` | replaced | src/share/wintime.c |
| `platform/winvideo.c` | replaced | src/main/winvideo.c |

## Launcher, readers and tests

| Unit | Class | Source or role |
|---|---|---|
| `app/main.c` | adapted | Stage 0 options and data discovery, native launch and profile paths |
| `core/files.c`, `files.h`, `bytes.h` | new | Stage 0 read-only data and byte helpers |
| `core/bni.c`, `bni.h` | adapted | Stage 0 archive reader derived from main/bni.c and share/readbin.c for tests |
| `core/picture.c`, `picture.h` | adapted | Stage 0 image reader derived from main/options.c and main/winvideo.c for tests |
| `tests/test_core.c` | new | Stage 0 file and archive checks |
| `tests/test_game.c` | adapted | Core lane game helpers, packet and real file checks |
| `tests/test_play.c` | new | Select New Game via SDL events and check three modes |
| `tests/test_movie.c` | new | Check actual movie presentation and audio startup through SDL |
| `platform/tests/movie_audio.c` | new | Looping PCM buffer tests |
| `tests/headless.cmake` | new | Launch and image checks against the real program |
| `platform/tests/backend.c` | adapted | SDL window, input, sound and installed menu image tests |
| `platform/tests/options.c` | adapted | Video options |
| `platform/tests/settings.c` | new | Windowless profile and override tests |
| `platform/tests/render.c` | adapted | Palette, textures and draw submission |

CMake, platform interface headers and documentation are infrastructure. SDL3 is an external
dependency ([third-party notice](../THIRD_PARTY.md)). [MDK_SDL.md](MDK_SDL.md) records the stage 0
comparison with mdk-sdl. No implementation was imported from that project.

## Floating point

The game's float arithmetic is the reconstruction's C compiled by GCC with the default IEEE semantics (SSE, no
`-ffast-math`, no `-Ofast`). Two known differences from the original executable, both in the last bits only:
- The original used the x87 unit with its own precision control (the game sets 64-bit significands and truncation
  for its integer conversions, inasm_pc.h), so intermediate results could carry more precision than SSE doubles.
- D61: the original tr_damp.c was compiled with Watcom `-on`, which turned `oldx /= DT; oldy /= DT;` in
  DAMP_ControlSnowBoard into one reciprocal and two multiplications. The port divides twice, as the source (and the
  Mac and PS1 builds) say. The results can differ in the last bit of the snowboard's planar speed.
Neither is expected to change gameplay; bit-identical float results are not a goal of the port. Do not enable global
fast-math optimizations to imitate `-on`: they would change far more than this one expression.

