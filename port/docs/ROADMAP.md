# Modernization roadmap

The port should behave like a modern native port. That means rendering that does not depend on resolution or aspect,
widescreen, settings changed in the game's own menus, and rendering at the display's rate with interpolation. Each
of these is reached by changing the architecture, one phase at a time. None is reached by a workaround on top of the 1997
frame. The game logic stays in the shared units of `src/`. Each phase ships tested and is the base of the next.

## Principles

- **The game describes, the backend draws.** The game produces a description of the frame: 3D geometry,
  and 2D primitives with their source image and position in the 640 by 480 screen space. Only the backend makes
  pixels, at any size. A description keeps the identity of what it draws (which sprite, which glyph, which
  frame), never the pixels it would produce, so later phases can place it differently or blend between frames.
- **Hooks sit at the lowest drawing primitives.** A shared unit gains at most an `MDK_NATIVE` call at the
  top of a primitive. Every site keeps the historical function STRICT, keeps the line count where the unit
  passes `__LINE__`, and is listed in the [conditional inventory](DECISIONS.md#conditional-inventory).
- **The original renderer stays the 1997 CPU path,** pixel-identical. Enhanced features never change it.
- **No per-screen special cases and no stretching.** Widescreen comes from the camera and from layout
  anchors, not from scaling a 4:3 picture.

## Starting point (272c61a, before phase 1)

The enhanced renderer draws the 3D scene on the GPU at native resolution. Everything 2D (sprites, HUD, text, boxes,
menus, the freefall landscape, movies) is still written into the 640 by 480 CPU frame. A snapshot and
comparison find those writes and lay them over the scene. The software rasterizer keeps drawing a second copy of the
scene for CPU reads.

## Phase 1: native 2D layer (done)

In enhanced mode the 2D primitives become ordered GPU commands in the same stream as the 3D draws:

- RLE sprite blits, including the flipped variants and shadow runs (Kurt, effects);
- glyphs and the text routines of `gf_text.c`;
- `gf_rect`, `gf_fillrect`, `gf_copyrect`, the HUD blits, `blit_scaled_to_frame`, the disabled-box and
  box-shadow shading, faded lines and full-screen pictures.

Sources are cached as indexed textures and looked up through a palette texture, so palette fades and flashes need
no reupload. 2D is filtered for its scale (`ui_filter`, sharp bilinear by default), so it is sharp at any
resolution. Movies, the freefall landscape and the intro backgrounds remain whole-frame CPU images drawn as
layers. The comparison compositor remains only as the fallback for the debug profiler bar and anything not yet
converted. Saves take their thumbnail from the GPU frame, so enhanced mode no longer runs the software rasterizer.

Original's own D3D sprite mode (`renderer_options & 0x10000`, `damp_sprite_draw_d3d`) uploads a full
640 by 480 texture for each sprite. The primitive hook covers Kurt and every other sprite with one mechanism, so
the port does not use that mode.

## Phase 2: layout independent of resolution

Done so far: MDK draws its whole presentation (menus, movies, briefings, loading, play) in the 600 by 360
area at (20, 60), so `view=fill` fits that area at 5:3 to the window for every screen, full height on 16:9 and
wider (`port/platform/layout.c`, `view=fill|original`). Only the sniper scope's decorative rim extends past it.


- Every 2D command carries an anchor: inside the 3D view, a screen edge or corner (HUD), the centred 4:3 page
  (menus, briefings) or the full screen (backgrounds, movies). At 4:3 every anchor maps to today's position.
- A UI scale option and a 2D filter option (sharp bilinear, linear, nearest).
- The freefall landscape: measure, then decide between a GPU version of `FALL3D_RenderLandscape` and its
  current 640 by 480 image.

## Phase 3: widescreen (Hor+)

- The view width becomes a parameter of the camera setup, the frustum clip and BSP culling in shared code, at
  `MDK_NATIVE` sites. A wider screen sees more to the sides at the same vertical field of view.
- The HUD follows its edge anchors, while menus and full-screen pictures stay a centred 4:3 page with bars.
  Movies are pillarboxed. The sniper scope keeps its own aspect.

## Phase 4: in-game settings

- The options menu replaces the PC choices that mean nothing here (Direct3D device, detail and performance
  switches that the port ignores) with a display page drawn by the game's own menu code. The page covers
  window or fullscreen, resolution, VSync, render scale, MSAA, filtering, UI scale, widescreen and a frame limit.
- Changes apply live and are written to `settings.cfg`, the single store. Command-line switches still
  override them for one run.

## Phase 5: display-rate rendering with interpolation

The game measures time in 1/120 s and steps logic in 30 Hz ticks: `g_frame_ticks` is at least 1 and at most 4,
and the frame pacer waits 34 ms (`TIMER_do_framerate`, `TIMER_fillout_framerate` in `src/main/timer.c`).
So the game uses a variable time step between 7.5 and 30 frames per second. Logic advances once per displayed frame,
scaled by whole ticks (60 uses), by the smoothed `g_frame_dt` (207 uses) or by `g_frame_dt_ticks` (59 uses).

Simply unlocking the frame rate was considered and rejected. Letting a frame carry zero ticks is a small timer
change, but much logic would still run at the wrong speed:

- Code that steps in whole ticks would still move at 30 Hz, for example Kurt's moves and animations in
  `for (i = 0; i < TICKS; i++)` loops, while code scaled by `g_frame_dt` would move every frame. The two would
  judder against each other.
- Some code advances once per frame with no time at all. Examples are the follow camera and the arena's view
  filters (`pos = last_pos * 0.8 + pos * 0.2` in `muse5.c`, `* 0.85` in `traverse.c`), the aliens' turn
  filter, about 34 per-frame counters (`DAMP_AIR.falling`, `damp_loc.gametimer`, `target_ticks`) and about 10
  per-frame random events. At 144 Hz the camera would follow more tightly, counters would run fast and random
  events would happen more often.
- Fixing all of that would mean dozens of changes to the behaviour of the shared logic. Each would change the
  game's feel and break recorded demos, which store the rate of each frame.

Instead:

- Logic runs at a fixed 30 Hz, the best case the original reaches, so the game behaves as at its design rate.
  Rendering runs at the display's rate.
- The view belongs to the presentation and runs at the display's rate. It is computed again for every
  displayed frame from the latest input, not blended from ticks:
  - Mouse turning today changes Kurt's facing `DAMP_MOVE.vpn` and the view pitch `VIEW.vpn_zang` in
    `tr_damp.c`, scaled by the frame time. The port applies those mouse deltas every displayed frame. At each
    tick the logic takes the angles that were shown instead of the tick's own mouse delta (an `MDK_NATIVE`
    site), so shots go exactly where the player aimed.
  - The sniper and bomber views are driven entirely by input, so they are fully display-rate.
  - The follow camera places itself from Kurt's blended position and the current angles. Its smoothing
    (`muse5.c`) is evaluated per elapsed time with the same response as at 30 Hz. Its wall clearance runs
    again as a read-only probe.
  - Kurt's sprite direction follows the current facing.
- The world is blended between the last two ticks: Kurt's position, enemies, projectiles and effects. Each tick
  keeps the state before projection (object transforms, animation frames), and teleports, arena changes and
  camera cuts snap. Sprite animation frames stay at 30 Hz. World positions are up to one tick (33 ms) behind,
  as in other fixed-tick engines. Turning and aiming have no such delay.
- Drawing must not change game state, because it runs several times per tick from a camera the logic never
  set. Before this phase starts, check what drawing writes: visibility and arena selection, seen flags,
  sound listener, anything the draw code updates.
- This extends phase 1's description to 3D before projection. It is the largest change and needs its own
  design pass once phases 1 to 3 are in.

## Phase 6: modern controls

What the original already allows through its own menus and `MDK.CFG`:

- Every key action can be rebound, including forward, back, both strafes, jump, fire, sniper, turbo, look up
  and down, zoom and items (`optkey.c`). The four mouse buttons map to actions (`MouseWButtMap*`). WASD with
  Space for jump is therefore only a set of default bindings.
- The mouse axes map to turn, move or strafe (`MouseWAxesMap`, `control.c`).

What needs code (port side, plus `MDK_NATIVE` sites where the shared logic reads input):

- **Direct mouse aim.** In traversal the mouse acts like a joystick. Its motion sets a turn speed, which is
  limited (`LIMIT_MOUSE`), accelerated and decays with inertia. In sniper mode the turn is scaled by frame
  time. Modern aim turns by a fixed angle per mouse count, with no acceleration, inertia or frame-rate
  dependence. This is the same work as phase 5's display-rate view, so the two are designed together.
- **Free vertical look in traversal.** The original only lets Kurt look up or down while standing still, as an
  animation that springs back (`DAMP_HandleLooking`). Mouse pitch for the follow camera while moving is a new
  camera feature, not a port fix. It would be an option, off by default.
- **Modern defaults and devices:**
  - a modern control preset;
  - mouse wheel for zoom and items;
  - sensitivity and invert-Y settings in the phase 4 page;
  - SDL gamepads with analog sticks and a standard button layout.

## Order

Phase 1 is the base of everything. Phase 2 needs phase 1, and phase 3 needs phase 2. Phase 4 can start after
phase 2, so the new page renders sharp. Phase 5 needs phase 1 and benefits from phase 3's camera work.

mdk-sdl, a separate GPL C++ rewrite read only for orientation, reaches the same targets: Hor+ cameras, 2D
screens on a centred 4:3 page and blending between ticks above 60 Hz. It owns its whole game code. Here the same
results have to come through the shared reconstruction, so its methods do not carry over.
