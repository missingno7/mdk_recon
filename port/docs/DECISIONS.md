# Native port decisions

## Shared game

The native and historical targets compile the same 87 game units directly from `src/`. Of these, 47
are unchanged and 40 have shared adaptations. The historical target keeps its own backend, assembler,
file loaders, movie wrappers and save implementation. Native code uses the original call sites and
takes over the parts that depend on the machine, pointer layout or persistent record format.
The original material loader already steps through fixed-width fields and allocates with `sizeof`,
so the native build uses it directly. [The inventory](PROVENANCE.md) names every unit.

## Field declarations

Putting all 94 declarations in the old `mdk.h` changed data placement or code generation in 17
historical units. Shared `fields.h` now owns the declarations. Game loop declarations moved to
`game.h`, timing to `mdktime.h` and the command table to `level.h`. The movie code gets the game
interface without the field declarations. Keeping the separate command table declaration in
`tr_alien.c` produced two versions of `arena_aliens`. Including `level.h` there restored the match.
A stability check then produced the same object on all 120 runs.

Eight files use `FIELD` at 66 sites where both spellings occur. The other uses remain ordinary C.

| Unit | Sites | Names |
|---|---:|---|
| `fan.c` | 1 | `g_frame_dt` |
| `muse5.c` | 1 | `cutscene` |
| `optload.c` | 2 | `game_state`, `menu_mode` |
| `stream.c` | 3 | `drawscreen`, `skill` |
| `timer.c` | 2 | `drawscreen`, `timer_mode` |
| `tr_alien.c` | 11 | `g_frame_dt`, `g_frame_dt_ticks`, `exit_alarm_ticks` |
| `tr_bull.c` | 1 | `g_frame_ticks` |
| `traverse.c` | 45 | `scope_scale_x`, `scope_scale_y`, `scope_view`, `stereo`, `drawscreen`, `draw_flags`, `g_current_arena`, `health_bar_object`, `health_bar_seconds` |

The PC save unit keeps both spellings of `last_time_left` because native serialization already has its
own unit. In `tr_bull.c` the bullet camera references the standalone `g_frame_ticks` symbol.
Three movement reads reference `g_timing.g_frame_ticks`. Using the short name for all four kept
the function bytes but changed the object fixup targets. In `share/drawobj.c` changing either
spelling of `tri_is_floor` lost functions. The short name is
undefined just for `DRAW_objects_nosort` and restored by including `fields.h` again.

* The PC `game_state` declaration is signed. The record stores an unsigned byte and the defined
  modes are all nonnegative. Native reads and writes use the record. `loading_extra` clears
  `loading.pict`, so the native assignment clears the whole pointer. `function_keys` starts
  at item 3 in the input array.
* `password.c` reads the sixth 32-bit word of the DTI header, then adds a byte offset. Its local
  declaration was `int *`. The owner stores a byte pointer. The native field macro casts it to
  an integer pointer for this reader.
* The PC `materials` symbol denotes both the record and, in `traverse.c`, its first pointer.
  Declaring the whole record in the latter lost `draw_arena` even with a reduced header. The native
  access selects `materials.active_textures`.

The shared timer includes the fractional remainder. The game mode has its one-byte PC representation.
Using short enums globally would also change the SDL ABI. GCC uses unsigned plain char for code
including game headers, and signed wrapping and relaxed alias analysis for the game. Size checks for
PC records still run for four-byte pointers. The diagnostic source lines and original line endings
are preserved.

## Conditional inventory

The first table lists the 12 `MDK_NATIVE` sites and one declaration guard in `src/`.
Locations refer to this port revision.

| Site under `src/` | Native behaviour |
|---|---|
| `main/chunks.c:1200` | Skip the overlapping copy of a streamer buffer onto itself |
| `main/fan.c:35` | Supply the missing string argument to both fan diagnostics |
| `main/finish.c:80` | Use the native movie frame callback |
| `main/finish.c:431` | Use the SDL event loop and movie surfaces |
| `main/main.c:461` | Omit the Watcom math error hook |
| `main/optmenu.c:14` | Select “Video” for row 8 at line 206. The historical expansion remains “Direct3D”. Five blank lines hold the conditional so the diagnostic lines stay at 77 and 107. |
| `main/optperf.c:19` | `MDK_MOUSE_H` suppresses the integer declaration when the whole mouse record is visible |
| `main/optsave.c:105` | Use memmove to slide characters within the same save name |
| `main/soundset.c:358` | Free the expanded corridor BSP |
| `main/timer.c:179` | Sequence the profiling column increment after selecting the current column |
| `main/traverse.c:408` | Select the active texture pointer in the material record |
| `main/traverse.c:911` | Release the prior arena's decoded BSP when switching overlays |
| `main/traverse.c:3313` | Release the resident BSP at traversal cleanup |

The native 2D layer adds 17 `MDK_NATIVE` calls at the top of the shared drawing primitives. Each
hands the primitive's own arguments to the port and returns when the enhanced renderer drew it. The
original renderer declines, so the CPU code runs unchanged. The three text routines jump to their shared
highlight code through a label that is also guarded. In `options.c` the call takes the place of three
of six consecutive blank lines, so later line numbers stay the same. The historical build sees none of
these lines, and the changed units were republished through the ledger with every function STRICT.
The profiler bar (`profile_display`) stays on the CPU and reaches the screen through the fallback layer.

| Shared definition | Native call and role |
|---|---|
| `main/gfx_rle.c:37` | `native2d_rle` for `rle_blit` |
| `main/gfx_rle.c:287` | `native2d_rle` for `rle_blit_indexed`, reverse X |
| `main/gfx_rle.c:296` | `native2d_rle` for `rle_blit_flipped`, reverse Y |
| `main/gfx_rle.c:460` | `native2d_rle` for `rle_blit_indexed_flipped`, reverse both |
| `main/gf_text.c:96` | `native2d_char` for `gf_char` |
| `main/gf_text.c:181` | `native2d_text` for `gf_text_bigleft` |
| `main/gf_text.c:261` | `native2d_text` for `gf_text_smallleft` |
| `main/gf_text.c:334` | `native2d_text` for `gf_text_bigleft_zoom` |
| `main/gfx_rect.c:8` | `native2d_rect` for `gf_rect` |
| `main/gfx_rect.c:33` | `native2d_rect` for `gf_fillrect` |
| `main/gfx_rect.c:53` | `native2d_disabled` for `draw_disabled_box` |
| `main/gfx_rect.c:60` | `native2d_picture` for `gf_copyrect` (linked as `draw_picture`) |
| `main/gfx_span.c:7` | `native2d_line` for `gfx_line_fade` |
| `main/draw_scan.c:4` | `native2d_scan` for `draw_scan` |
| `main/hud.c:229` | `native2d_hud` for `draw_blit_m` |
| `main/options.c:454` | `native2d_intro` for `unrle_pic` |
| `share/blit_scale.c:10` | `native2d_scaled` for `blit_scaled_to_frame` |

## Integration findings

* `optperf.c` needs `win_types.h` for the PC compiler's 16-byte `_BSS` alignment (D47).
  Dropping the include reduced alignment to four bytes and invalidated nine D39 consumers in
  `optmouse.c` and `optperf.c`. The separate integer declaration of `pointer_x` also matters.
  Compiling the member expression changed `optperf_diagnostics` by six bytes. The native header
  takes the address of the record before mapping the two short coordinate names to its members.
  This preserves both PC spellings without allocating a second mouse record.
* A fixed 2,048-byte radar allocation corrupted the next heap block in freefall. One Object,
  25 points and 46 triangles fit those bytes exactly on PC. Sizing the same three parts with
  `sizeof` also handles native pointer widths.
* The freefall declaration of `hit_vec_bbox_2` passed an integer zero for its fifth argument.
  A missile hit exposed the stale upper half of the pointer on x64. Matching the definition corrected
  the call. A GCC link-time type check exposed additional disagreements in actor damage, collision,
  BSP, freefall and fade declarations. The final type check reports no cross-unit mismatches.
* A capture taken only at shutdown lost the image when freefall cleanup cleared the screen.
  Bounded captures now use the presented frame. The launcher gives the shared config reader a
  local `MDK.CFG` before it can fall back to a machine-wide file.
* With MinGW-w64 GCC 12.2 and SDL 3.4.16, the data run reaches the introductory logo at frame 60,
  the front menu at frame 360 and, with synthetic SDL key input, traversal by frame 2,200.
  The historical rebuild against the accepted ledger reported 110 STRICT C units and no losses.
  The check used an absolute checkout root so the compiler could resolve includes from its scratch
  directory. The native build has no dependency on that check.

## Historical object checks

Function equality alone missed the `_BSS` alignment and fixup changes above. Comparing segment
records, symbols and fixups against the `99f596d` export gave 108 identical objects, including
`optperf.c`, `optmouse.c`, `tr_bull.c` and `drawobj.c`. Two units required separate checks.

* `setupob.c` differed across paths. Its records were identical when both versions were built
  at the same scratch path. Both `setupob.c` and `drawobj.c` had a single object hash across
  120 builds each in the checkout. Moving `drawobj.c` to a separate scratch tree can also change
  its generated code.
* `tr_alcmd.c` was nondeterministic. A pair of local builds differed only in debug segments.
  The comparison across checkout paths also differed in code, publics and fixups. All accepted
  functions passed STRICT in the checkout and the stability check found no function changes
  across 120 builds.

A read-only D39 replay retained all 272 consumers. It reproduced every record apart from updated
source hashes, including five `optmouse.c` consumers at four-byte alignment and four `optperf.c`
consumers at 16-byte alignment.

## Enhanced renderer

OpenGL 3.3 core provides programmable interpolation, texture sampling and multisample framebuffers
with only a C compiler, CMake and SDL3 at build time. SDL loads the entry points and the driver
compiles the embedded GLSL. SDL_GPU would require a separate shader compiler or shipped binaries
for the supported backends. The port retains the SDL software path for the original look and
machines without a suitable context.

Depth testing defaults to off. The game already sorts draws. In a scripted first-level freefall
at frame 870, enabling depth exposed parts of the player through an explosion. The zoomed scope
and a view across DANT_1 and CDANT_1 agreed in the two modes. Those checks cannot establish that
all coplanar details or overlapping arenas are safe with a shared depth buffer.

With depth enabled, each new scene clears depth and uses LEQUAL without reordering geometry.
Resuming after a sprite keeps the scene's depth. Glass, stream colours and lines never
write depth. The screen-mapped sky tests at the far plane without writing. Direct billboard
quads, the palette flash, constant-depth spans and menu test overlays bypass depth.
Single-colour lines also draw in order because the BSP outlines lost segments against
their own faces in the sniper view.
Projected models, including freefall explosions, use camera depth.

### Native 2D

Primitive calls keep the source image, placement and draw order available to the backend.
A single RLE path covers the player, muzzle flashes, target markers, pickups and menu pointer.
Enhanced mode disables the PC sprite texture switch, which would rebuild a screen-sized
texture for every sprite. The original renderer keeps its PC setting.

R8 images and a separate RGB8 palette let the backend reuse decoded data through fades.
An exact byte comparison catches both a newly loaded bank at the same address and the HUD
timer changing in place. Palette updates and cache eviction respect already queued commands.
A blended tint uses the demo banner LUT's generating colour and weight before palette
quantization. The PC banner function itself is empty. The pickup highlight instead uses
saturating addition, matching the channel order in the PC box loop.

### Fitting one view throughout the game

The camera and the primitive clip cover 600 by 360 at rest, starting at (20, 60) on a
640 by 480 page. The camera aspect is therefore 5:3. Fitting this rectangle preserves
the field of view and the proportions of the art. Widening the frustum and changing
visibility are separate work. `view=original` retains the previous projection and target.

The first fill implementation switched between page and view based on game mode, menu
state, scene history and the freefall clock. This enlarged the picture partway through
New Game. Measurements of the 640 by 480 output show why the same view works throughout.
These are nonblack bounds in page pixels, with the right and bottom edges excluded.

| Screen | Top left | End |
|---|---|---|
| Logo held at frame 60 | 20, 60 | 620, 420 |
| Front menu at 360 | 20, 64 | 620, 420 |
| Briefing at 378 | 20, 60 | 556, 420 |
| Fading briefing at 399 | 27, 60 | 553, 420 |
| Freefall intro at 510 | 20, 60 | 620, 420 |
| Loading with level picture and first bar | 30, 85 | 611, 371 |
| Loading with a second progress bar | 30, 293 | 611, 411 |

The GOG data confirms the common drawing area. `MDK12`, `SHINY`, `PIE` and `MDKEND`
are all 600 by 360 FLCs presented through `showBitmap` at (20, 60). The alternative
publisher sequence uses `SHINY` and `PIE` when the archive has a `PLAYMATE` entry.
All 3,128 decoded frames of `MDKBZK.MVE` supply 432 by 320 pixels at (104, 80).
The movie keeps this inset. Enlarging it independently would change its scale.

`INTRO1A` expands to 216,000 pixels in 600-pixel rows. `MDKOPT`, all eight `MDKS`
GIFs, `L1_INTRM`, the five level maps, freefall's `SPACE` and the tunnel's `BG` all
cover 600 by 360. The six 200 by 200 loading pictures start at (220, 85) on the page
or (370, 163) in the load menu. A saved thumbnail starts at (438, 163) and measures
64 by 45. Menus drawn from text and primitives use the same local coordinates.
The fill projection therefore stays fixed even for blank frames, CPU-only pictures,
palette fades and the transition from the intro globe to a live landscape.

The page margins in ordinary play are black. Messages, the demo banner, health and item
counters, bomber sights, debug text and the profiler are all view-relative. The landing
and end-of-level effects also draw through the view. The arena cinematics have no separate
caption strip. The original sprite clip already cuts off sprites crossing a camera edge.
The scope is the exception in the CPU image. `SNIPERS1` paints a continuous 640 by 480
surround. Its live windows, scan mask, ammunition, range and reticle are in the 600 by 360
area. The backing follows the view without the primitive scissor. The window can cut off
outer decoration where there is no margin. Keeping the full rim at that scale would
require a larger drawable. The 4:3 option preserves it all.

The abort and options routines clear the page on entry and redraw from a clear every
frame. They have a black background. Pause alone draws its blinking label incrementally
over a frozen copy at full brightness. Keeping the copy independent of the target prevents a
resize during pause from exposing only the CPU sky. The CPU profiler writes its bar
after issuing glyphs inside a frame lock. In fill mode its comparison waits for unlock
so the first label cannot consume the snapshot early.

## Linux (0.1.2)

The shared source spelled 32-bit integers as `long`, which is 64 bits on Linux and other LP64 systems.
Records read from the game files (alien animation offsets, hide flags, script offsets, key words) then had
the wrong size. The shared game code now spells them `int`. Watcom C has 32-bit `int` and `long`, and all
120 reconstructed objects stay byte-identical (decision D66 of the reconstruction). The Win32 API
declarations keep `long`. Print calls whose original format says `%lu` or `%ld` cast their arguments to
`long`, so the format strings stay those of the original.

`posix_abi.h`, included first on other systems, gives the Win32 calling conventions an empty meaning,
declares the Watcom/Microsoft `stricmp` spellings and replaces `rand()`. The game scales `rand()` as a
15-bit value (`rndint` is `(rand() * limit) >> 15`); glibc returns 31 bits, which ran indexes past their
arrays. `core/posix.c` uses the Microsoft C runtime's generator, so both systems draw the same sequence.
The six-level soak produces bit-identical screenshots on Windows (MinGW GCC 12) and Linux (GCC 11 and 15).

## Remaining limits

The tested ABIs are little-endian Windows x64 (32-bit `long`) and Linux x86-64 (64-bit `long`). The arithmetic uses native floating point, and the CPU
compatibility routines report a family 6 processor without hardware probes. The original renderer
uses affine texture interpolation. Full-game fidelity, timing against the original, other host toolchains
and a complete playthrough remain open.

Save packets preserve PC sizes, including the 1,126-byte arena stride. Actor links use IDs,
including the cow target in the old pointer slot. Unmapped script addresses save as null.
The packet tests do not establish full save interchange. The movie decoder targets MDK's packed
8-bit path and DPCM. Other Interplay video modes and legacy banked VGA operations are outside
this build. Dummy driver tests exercise playback and buffer position but cannot check audible
quality or synchronization over the whole film.
