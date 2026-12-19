# Rendering: from the world to pixels (MDKD3D)

Scope: `src/main/` drawbsp.c, draw_tri.c, draw_effect.c, draw_scan.c, sprite_draw.c, gfx_*.c, fade.c, gf_text.c, hud.c, picture_frame.c,
ddraw.c, winvideo.c; `src/share/` drawobj.c, blit_scale.c, setupob.c, float_raster_wrap.c, window.c, xform3d.c; `src/d3d/`; the raster
units of `src/asm/`; `inasm.h`, `inasm_pc.h`. Player members have the names of `build/k/inc/traverse.h` (`damp_loc.sniper`, `shakesize`,
`flashlut`, `hurtlut`, `indestructible`). "Inferred" marks a conclusion that no single line states.

## 1. What the subsystem is

The primary oracle is the Direct3D build. Every 3D polygon ends in a Direct3D 3 execute buffer; every 2D element (sprites, text, HUD,
pictures) is written by the CPU into the locked 16-bit render target through a 256-entry remap table. The display is 640x480x16; the
game view is the 600x360 rectangle at (`video_left`, `video_top`) = (20, 60) (winvideo.c:5). One traversal frame (`traversal_action`,
traverse.c:2985) calls, in this order:

| Step | Function | File:line |
|---|---|---|
| camera and view rectangle | `calc_camera` | traverse.c:136, 241-247 |
| select the projection | `xform_set_scr(scope_view ? 1 : 0)` | traverse.c:3054, xform3d.c:44 |
| once, or once per eye in stereo | `draw_view(eye, back, front)` | traverse.c:3081-3085, 3207 |
| - sky by DirectDraw `Blt` | `sky_draw` | gfxtback.c:121 |
| - `BeginScene`; per arena: lock batch, project, build objects, BSP walk, execute | `begin_scene`, `draw_arena`, `draw_bsp` | traverse.c:440, drawbsp.c:409 |
| - flash overlay quad (material -1037), `EndScene` | in `draw_view` | traverse.c:3223-3238 |
| - 2D: pickups, scope overlay, health bar, HUD, messages | `draw_pickups`, `draw_sniper_overlay`, `draw_status` | traverse.c:3240-3247, 3279 |
| flash colour for the next frame, palette flush | `set_palette_effect`, `flush_palette` | traverse.c:3135-3148 |
| present | `end_frame`, or `move_video_view` while the view shakes | traverse.c:3150-3156 |

Menus: `start_frame` (clear the view), drawing, `end_frame`, `finish_frame` (frame wait). Cut scenes: `muse_action` (muse5.c:358), same
order.

## 2. The render paths and where they split

1. **Direct3D execute buffers.** `draw_tri` (draw_tri.c:117) clips and calls `d3d_submit_triangle` or `d3d_submit_fan` (draw_tri.c:138,
   185-188); `draw_line_3d` and `draw_effect` call `d3d_submit_line`. These calls are the split: projection, clipping, BSP order and
   polygon sort before them are renderer-independent; after them is `src/d3d/`.
2. **CPU 2D into the 16-bit target.** `lockFrame` (ddraw.c:224) returns the address of view pixel (0,0) and the pitch in bytes; callers
   halve the pitch and store `palette_remap[index]`. A scene must not be open while the surface is locked: 2D inside a scene is
   bracketed by `suspend_scene`/`resume_scene` (d3d_init.c:166-179), which execute the pending batch and `EndScene`, later `BeginScene`
   and relock the batch.
3. **Leftover 8-bit software path.** `alloc_screen` (gfx_rle.c:18) still allocates `screen`, 600 x 362 bytes with a guard row of `'s'`
   above and `'e'` below, but nothing converts `screen` to the display (no reader in `src/`; inferred). Code that only writes `screen`
   has no visible effect: `screen_plot`, `gfx_line_fade`, `rle_blit_indexed`, `rle_blit_flipped`, `rle_blit_indexed_flipped`, and the
   assembly `raster_float`, `raster_line`, `raster_line_lut`, `pixel_remap`, `clip600`, `combine_bytes`. Only `raster_float` has a
   caller, `raster_triangle_clipped` (float_raster_wrap.c:7), which has none (config/uncalled_reviews.json D54: called twice in the 1996
   DOS demo). `tri_is_floor` (drawbsp.c:30) and `draw_tri_materials` (draw_tri.c:135) are written for that rasteriser, never read.

One option moves a 2D element onto path 1: with `renderer_options & 0x10000` ("Kurt is a: Texture") `draw_damp_anim` (sprite_draw.c:103)
decodes the player sprite and shadow into a byte buffer, uploads the used rectangle as a texture (at least 128x128) and submits a
screen-aligned quad at depth `sprite_depth`; otherwise it suspends the scene and calls `draw_anim`.

## 3. Units and conventions

| Item | Convention | Evidence |
|---|---|---|
| World | z is up, right-handed (inferred from `test_up = {0,0,-1}` and the cross products) | optd3d.c:42, 403-405 |
| Angles | degrees (`sincosd`, `sind`) | traverse.c:172 |
| Matrices | 3x4 row-major floats, implicit last row (0,0,0,1) | xform3d.c:58, inasm.h:65 |
| View space (`orth_mat`) | x right, y **down** the screen, z depth; frustum `abs(x) <= z`, `abs(y) <= z` | traverse.c:219-230 |
| `Point3D2D` | `x, y, z` view space; `sx, sy` view pixels; `clipflags` | projected.h:7 |
| Clip flags | 1 `y > z`, 2 `y < -z`, 4 `x > z`, 8 `x < -z`, 16 `z < 0.05` (the near plane) | xform3d.c:221-236 |
| Field of view | `VIEW.width` = frustum width at z = 1: 2.4 normally, 1.0 and less in the scope | traverse.c:212-218, 242 |
| Screen | (0,0) = top left of the view; Direct3D vertices and `lockFrame` add the video offset | d3d_execute.c:394, ddraw.c:241 |
| Pixels | 8-bit indices in all game data; RGB565 or RGB555 on the surface; index 0 transparent in sprites, fonts, masked textures | ddraw.c:170-178, gfx_rle.c:33 |
| Fixed point | 16.16 scaling steps; a `BLIT` scale is x/256 | blit_scale.c:21-29 |
| Time | tick = 1/30 s (`g_frame_ticks`, `g_frame_dt_ticks`); `g_frame_dt` in seconds | traverse.c:3112, drawbsp.c:651 |
| Texture coordinates | texels; scaled by 1/width, 1/height at submission | d3d_execute.c:400, 436-440 |

`Triangle.extra.flags` (geometry.h:14): 1 floor; 0x10 not drawn; 0x20 second visibility bit; 0x800000 draw edges, of which 0x100000
t1-t2, 0x200000 t2-t3, 0x400000 t1-t3; top byte = visibility group 1..255 (drawbsp.c:27-53, 425-465). `BspObject.flags`: 1 one entry of
the polygon sort; 2 line (endpoints in `bbox.min`, `bbox.max`); 4 line that may be split at a plane (never set in `src/`); 8 goes into
the player's list (drawbsp.c:65, 177-187; traverse.c:467-536).

## 4. Projection

`project_point(mat, p, out)` (xform3d.c:217) multiplies by the 3x4 matrix (`inasm_MAT_vecmult34`), sets the clip flags and, unless z is
exactly 0, calls the function pointer `projection`; for `z < 0.05` it first zeroes `sx`, `sy`. `xform_pt3D2D` (xform3d.c:243) projects a
vertex made by clipping. `x/z`, `y/z` in [-1, 1] map to:

| `xform_set_scr` | Function (Mac name) | Rectangle in the view | `sx`; `sy` |
|---|---|---|---|
| 0 | `project_divide` (`xform_normal_scr`) | 600x360 at (0,0) | `(x+z)/z*299.95+0.05`; `(y+z)/z*180.4+0.05` |
| 1 | `project_center` (`xform_sniper_scr`) | 384x280 at (108,80) | factors 191.95, 139.95 |
| 2, 3, 4 | `project_left/_middle/_right` (`xform_bullet1..3_scr`) | 140x70 at (72,10), (228,0), (384,10) | 69.95, 34.95 |

`calc_camera` builds `orth_mat` from up vector, view plane normal and eye, scaled by `1/(width/2)` in x and `1/(width*360/600/2)` in y
(280/384 in the scope), which puts the frustum sides at `x = +-z`, `y = +-z` (traverse.c:212-230); `norm_mat` is the same basis without
that scale. In the scope `VIEW.size` = 384x280, `VIEW.topleft` = (107,79), `VIEW.centre` = (299,219) (traverse.c:242-243).

## 5. Clipping

`draw_tri` returns when `drawscreen` is 0 or all vertices share a clip flag; an unclipped triangle is submitted at once. Otherwise:
Sutherland-Hodgman between two buffers of 10 vertices, near plane first (a new vertex at z = 0.05 gets new side flags or is projected),
then left, right, top, bottom. A pass runs only if a vertex still has that flag; a new vertex on an x plane is tested against the y
planes only, on a y plane not at all. Texture coordinates are interpolated in view space. Fewer than 3 vertices or a remaining flag
drops the polygon. `draw_line_3d` (draw_tri.c:198) and `draw_effect` (draw_effect.c:13) clip a segment in the same plane order, always
moving the outside endpoint; `draw_effect` blends its two palette indices by the clipped fractions. Direct3D never clips
(`D3DEXECUTE_UNCLIPPED`).

## 6. BSP order, object placement, polygon sort

`draw_bsp` (drawbsp.c:409) stores its arguments in file statics, inserts the end-of-level polygons, places the frame's objects, then
walks the tree. No depth buffer exists (Z test and write off, d3d_execute.c:73-74); order is everything.

- `draw_bsp_node` (drawbsp.c:92) evaluates the plane at the eye. With `reverse_bsp_order` non-zero the walk is back to front: far child,
  far-side object list, the node's triangles facing the eye (`same*` if the eye is in front, `opp*` behind), near-side object list, near
  child. The variable is an initialised 1 at 00490c80 with this one reference and no writer (config/symbols.json; no definition in
  `src/`), so the front-to-back branch is dead (inferred: the order of the software span renderer). Lists are emptied after drawing.
- `draw_trilist` (drawbsp.c:17) draws world triangles from vertices projected once per arena (traverse.c:453), skips flag 0x10 and adds
  edge lines.
- `BSP_PlaceObjects` (drawbsp.c:163) pushes each `BspObject` down the tree by the plane distance of its box centre against the box
  radius. A straddling box follows its centre if the farthest corner is on that side too; an alien with `partflags` is split in two
  objects by the side of each part's box (`bsp_split_aliens`; at most 191 objects); otherwise the eye's side decides when the centre is
  nearer the plane than the far corner. Flag 8 objects join the list that received the player (`dampobjlist`).
- `BSP_PutObjectAtNode` (drawbsp.c:383) keeps a list sorted by descending `avgz` unless the polygon sort is on.
- `DrawObjects` (drawbsp.c:58): with `interobject_polysort` (default 1, main.c:83) all objects of one list feed one sort list.
  `DRAW_CreatePolyList` (drawobj.c:271) projects each part, culls back faces (screen-space cross product, or the view-space normal when
  a vertex is behind the near plane) and appends a `sorttri` with a depth key; flag 1 objects append one record that calls their draw
  function. `DRAW_SortAndDrawPolyList` sorts (`qsort`) and draws far to near, switching `materials.active_textures` per record. Without
  the option each object draws itself; `DRAW_objects` (drawobj.c:151) sorts one model's triangles in the same arrays from index 0, so it
  must not run while a list is open (callers test the option: tr_alien.c:341, chunks.c:1101).
- Depth key: sort type 0 = sum of the three z, 1 = maximum, 2 = minimum; 8000 is added so the float is positive and its bits order like
  an integer (`compare`, drawobj.c:108). The player's list uses type 1, all others 0.
- Vertex space: `tfverts[4096]` is a stack allocator (`DRAW_GetVertexSpace`/`ReleaseVertexSpace`) with 8 save levels; the sort list
  holds 4096 records (drawobj.c:9, 34-47).

`bsp_set_vis`, `bsp_setcolour`, `bsp_reset_visibility`, `BSP_RegisterHit` hide, show and recolour triangle groups; `bsp_shatter` bisects
a group's triangles into debris.

## 7. Materials, textures, palette

A triangle's `matindx` selects the material in `d3d_set_material` (d3d_execute.c:202):

| `matindx` | Meaning |
|---|---|
| `>= 0` | `materials.active_textures[matindx]` (a `matdef`); without a texture: flat, palette index 1 |
| `-1 .. -255` | flat colour, palette index `-matindx` |
| `-990 .. -1010` | sky bitmap in screen space: `u = backdrop_origin_x + sx`, `v = (matindx+1045)*8 - backdrop_origin_y + sy` |
| `-1024 .. -1027` | blended glass colour 0..3 of the level (`glass_rgba_or_stream_alpha.diffuse[0..3]`, bytes B,G,R,A) |
| `-1028` | not drawn |
| `<= -1029` | blended colour `diffuse[-1029 - matindx]`; -1037 is entry 8, the flash overlay |

`matdef` (geometry.h:17): `xsize`, `ysize`, `bitmap` (8-bit, stride `xsize`), `opts` (bit 0: index 0 transparent; bits 16+: animation
frames), `texture` (its `TextureSlot`). `materials.active_textures` is the current index table, switched per arena, model and sort
record; `setup_one_ob` (setupob.c:13) builds a model's table from material names.

`TextureSlot` (render_texture.h:83): 512 slots, each on one of three doubly linked lists whose heads are dummy slots (texture.c:17,
259-273):

| State | List | Enter | Leave |
|---|---|---|---|
| free | `texture_free_list` | `init_texture_pool`, `free_texture_slot` | `alloc_texture_slot` |
| waiting (described, no surface) | `texture_waiting_list` | `prepare_texture` via `create_texture`; `evict_texture` | first use |
| resident (surface and handle) | `texture_resident`, oldest first | `load_texture_surface` | `evict_texture`, `free_texture_slot` |

On first use `d3d_set_material` calls `load_texture_surface` (texture.c:406): system-memory surface in the chosen format, convert the
bitmap, video-memory surface (`TEXTURE | VIDEOMEMORY | ALLOCONLOAD`), palette (8-bit format) or source colour key (masked without
texture alpha), `IDirect3DTexture::Load`, `GetHandle`. If a step fails, or free video memory did not change while option bit 8 is clear,
the oldest resident texture is evicted and the load retried, at most 8 times, never evicting one stamped with the current `scene_count`.
Later uses move the slot to the tail and stamp it (d3d_execute.c:222-235). Format priority (texture.c:363-378): masked with texture
alpha: ARGB1555, else ARGB4444; then 8-bit palettised, RGB565, RGB555, ARGB1555. Size limit `max_texture_size` (64..512 from option bits
30-31), rounded down to a power of two if the device asks for power of two or square; larger bitmaps are point-sampled (16.16 step). In
16-bit formats a non-zero index that converts to 0 becomes 1, so only index 0 matches the colour key (texture.c:561-564).

Palettes: `texture_palette` (`set_palette`, texture.c:197) feeds textures and sky; `palette_rgb` and the 16-bit `palette_remap`
(`write_palette`, `store_palette`, `set_palette_range`, palette.c) feed all 2D drawing. `pack_color` is `pack_rgb565` or `pack_rgb555`
by the green mask of the primary surface (ddraw.c:170-178). `brightness` adds `brightness*16` per channel, clamped (palette.c:75-95).
Entries 0..63 are fixed, 64..255 belong to the level (fade.c:10-14). After a palette change `refresh_colors` evicts all resident
textures and `refresh_display` rebuilds the sky surfaces. `texture_set_frame` (picture_frame.c:8) patches an animated bitmap and
recreates its slot.

## 8. The execute buffer

One buffer, `main_batch`: 65,536 bytes or the device's `dwMaxBufferSize` (d3d_device.c:158-173). `begin_batch` (d3d_execute.c:106) locks
and zeroes it: offset 0 holds up to `max_batch_vertices` = 1024 `D3DTLVERTEX` (32 bytes: `sx, sy, sz, rhw, color, specular, tu, tv`);
the instruction stream starts at offset 32,768.

| Instruction (opcode) | Record | Use |
|---|---|---|
| `PROCESSVERTICES` (9) | 16 bytes: `COPY`, start 0, count | once, before the first vertex; count grows with every vertex |
| `STATERENDER` (8), `STATELIGHT` (7) | 8 bytes `{state, value}` | only changes; cache in `execute_render_state`, `execute_texture_handle` |
| `TRIANGLE` (3) | 8 bytes `{v1, v2, v3, flags}` | consecutive triangles extend the open header; a fan is n-2 records, flags 0 then 0x1f |
| `LINE` (2) | 4 bytes `{v1, v2}` | one header per line |
| `EXIT` (11) | none | appended by `end_batch` |

An empty `TRIANGLE` header is inserted before a triangle or line header that would start on an 8-byte boundary, so triangle records are
8-byte aligned (`ALIGN_TRIANGLES`, d3d_execute.c:365). When fewer than n vertices are free the batch is executed and reopened
(`ENSURE_SPACE`). `end_batch`: `EXIT`, unlock, `SetExecuteData`, `Execute`. Vertex: `sx, sy` = view pixel + video offset; `sz` = view z
(unused); `rhw` = 1/z for textured triangles, colour-interpolated primitives and lines, else 1; `color` = white with a texture, else the
material colour. State bits: 1 texture, 2 alpha, 4 sky, 8 Gouraud, 16 modulate-alpha. `d3d_reset_batch` (d3d_execute.c:55) sends the
base state: flat, no Z, no culling, perspective, filter by option, `SRCALPHA`/`INVSRCALPHA`, the white material. Viewport 640x480.

`renderer_options` (saved in the configuration) and `device_caps` share their bits; the menu (optd3d.c:33-37, 101-106) names them: 1
bilinear filtering, 2 smooth-shaded stream, 4 masked textures by texture alpha (else colour key), 8 texture error detection "Direct3D"
(clear = "Direct3D + Shiny", the video-memory check of section 7), 0x10 stippled alpha, 0x20 blended alpha, 0x40 sub-pixel, 0x10000 Kurt
as texture, 0x20000 screen fades, bits 30-31 texture size. `enumerate_devices` (d3d_init.c:62) prefers a hardware device (16-bit depth,
perspective textures); with only a software device the game stops: "No hardware acceleration found" (main.c:421).

## 9. Transparency and the light tables

Transparency here is alpha: glass and tint colours carry RGBA; masked textures use texture alpha or a colour key; the device blends, or
stipples at half brightness (d3d_execute.c:242-245, 314-333). `light_luts` (256-byte index tables from `COL_GenerateTransparencyLUT`: 4
glass tables per level, 53 in freefall, 384 in the stream) belong to the 8-bit path: here only the uncalled `raster_line_lut` and the
port's `native2d_disabled` read them. `draw_box_shadow` (d3d_overlay.c:6) adds a glass colour to a 16-bit rectangle instead.

## 10. 2D drawing

- **RLE sprites** (`RleSprite`, gfx_rle.h:10): `u16 width, height; s16 hotspot_x, hotspot_y;` then runs. `00..7f`: n+1 literal indices;
  `80..fd`: n-0x7c copies of the next byte; `fe`: end of row; `ff`: end. Index 0 is skipped. `rle_blit` (gfx_rle.c:37) has four loops:
  rows above, left clip, right clip, unclipped. `draw_anim` subtracts the hotspot. `rle_bounds` and `rle_blit_to_texture` serve the
  textured player sprite.
- **Scaled images** (`BLIT`, blit.h:18): centre, scale/256, source, row callback. `blit_scaled_to_frame` (blit_scale.c:10) clips to
  `VIEW.topleft`/`VIEW.size`, splits the 16.16 steps into integer and 32-bit fraction (the callbacks use ADD/ADC), copies
  `palette_remap` into the pass and calls `blit->draw`. `blit_scaled_to_buffer` is the 8-bit version that stamps into a texture bitmap.
- **Scope**: `present_indexed_frame(scope_main)` (winvideo.c:82) writes the 640x480 picture SNIPERS1 into both buffers once; each frame
  the 3D view is the 384x280 window and `draw_scan(scope_overlay)` draws SNIPERS2 over it: 16-bit commands, `< 0x8000`: n groups of four
  indices; `0xffnn`: n = 1..3 single indices, 0 ends; else skip `cmd & 0xfff` pixels; rows wrap at 600 (scan_words.asm).
- **Pictures, boxes**: `showBitmap` (600x360 indexed), `gf_copyrect` (linked as `draw_picture`), `gf_rect`, `gf_fillrect`.
- **Text** (gf_text.c): `gameInitialized` is the file MISC\MDKFONT.FTI: `int count`, then 12-byte entries `char name[8]; int offset`,
  for fonts (`F8`, `FONTSML`, `FONTBIG`) and every string (`gf_text_find`; `gf_text_findok` returns NULL silently). `F8`: 8 bytes per
  character, MSB left (`gf_char`). The others: 256 `int` offsets (0 = advance 4 or 6), glyph = `s8 above, below; u8 width;` then
  `width*(above+below+1)` indices; `y` is the baseline. A highlighted item gets two rectangles in colours 1 and 2 that swap every 8
  ticks.
- **HUD** (hud.c): 21 bitmaps by name. `draw_hud` blits the dial `SC_STAT` at the lower right with the health number; as town time runs
  out `draw_updatetimer` copies the swept sector of `SC_BSTAT` into the `SC_STAT` bitmap in memory. The number is drawn only on odd
  frames while `damp_loc.indestructible > 0` and blinks at health 20 or less. In the scope (`sniper && snipergo > 1`): zoom percent
  `((1-width)/0.975)^2`, a gauge following it at 3 pixels per tick, weapon picture, ammunition dots. `draw_blit_m` does not clip.

## 11. Palette effects and fades

`damp_loc.flashlut` (white) and `hurtlut` (red) count down by 4 per tick (traverse.c:3167-3174). On a change `set_palette_effect(white,
red)` (palette.c:319) stores RGBA in `palette_effect`: white with alpha `white`, or red 255, green = blue = `white*256/(white+red)`,
alpha `white+red` (max 255); `draw_view` draws it as a blended full-view quad when option 0x20000 is on. `gfx_setfade`, `gfx_makefade`,
`gfx_makecrossfade` mix palettes with an 8-bit weight; `gfx_fadeout`, `fade_through_white`, `screen_flash_white`, `flash_palette_color`
step the palette through `write_palette`. The DirectDraw palette object exists only on a palettised desktop (palette.c:34), so in 16-bit
mode a palette write changes only what is drawn afterwards: these loops wait but do not fade the picture (inferred).
`strike_fade_in/out` are empty.

## 12. Presentation

`init_window` (window.c:201): window class, 640x480 popup, `init_direct_draw`, `init_direct_draw_palette`, `init_d3d`.
`init_direct_draw` (ddraw.c:81) takes the last enumerated driver that has a GUID and hardware (an add-on 3D card), else the primary;
sets exclusive full screen 640x480x16; creates a primary surface with one back buffer (`FLIP | COMPLEX | 3DDEVICE | VIDEOMEMORY`) or,
failing that, a single surface. `render_target` is the back buffer or the primary surface; the Direct3D device is queried from it. The
command line `debug` gives a normal window, no mode change, no back buffer (window.c:203, ddraw.c:116-141).

`end_frame` (winvideo.c:70) restores a lost surface, flips (`DDFLIP_WAIT`) and resets the video offset to (20, 60). Because buffers
alternate, persistent content is written twice: `clearVideo` and `present_indexed_frame` draw, flip, draw again. Shake
(`damp_loc.shakesize`): the next offset is random within x 1..39, y 1..119; `move_video_view` (winvideo.c:17) blacks the strips the
previous frame leaves uncovered, flips, and stores the new offset and the one this buffer had two frames ago (`shake_lx`, `shake_ly`);
in the scope the camera shakes instead. Scope states (`damp_loc.snipergo`): 0 off; 1 entered: draw the scope picture, set `scope_view`,
go to 2; next frame 3 (traverse.c:2998-3012).

## 13. Assembly and inline routines

| Routine | Kind | Computes | Caller |
|---|---|---|---|
| `inasm_MAT_vecmult34`, `_nt` | inline, inasm.h | 3x4 matrix times point, with or without translation | projection, models |
| `inasm_MAT_planedist`, `_dot`, `_cross` | inline | plane distance, dot and cross product | BSP placement, test camera |
| `inasm_fistp` | inline | float to int, round to nearest | outside this area |
| `inasm_remap_row` | inline, inasm_pc.h | a row 8 to 16 bit from the right, two pixels a step (even count) | `present_indexed_frame` |
| `inasm_remap_frame`, `inasm_remap_pixels` | inline | 360 rows of 600 pixels; n pixels | `showBitmap`; `expand_video_pixels` |
| `inasm_fnstcw`, `_fldcw`, `_fp_truncate` | inline | x87 control word | outside this area |
| `blit_skull_row`, `pixel_lookup_opaque` | pixel_lookup.asm | a whole scaled blit to 16 bit through `BLITPASS.palette`, masked; opaque | skull, planet, city; none |
| `blit_transparent_pixels` | masked_pixel.asm | scaled masked blit, 8 bit to 8 bit | tr_alcmd.c:3861 |
| `draw_scan_pixels` | scan_words.asm | the scope overlay stream of section 10 | `draw_scan` |
| `scale_words`, `combine_bytes` | scale_words.asm | freefall ground, 360 rows in three runs with two palettes; table combine of two byte images | fall_3d.c:2407; none |
| `raster_float` | raster_float.asm | flat triangle spans into `screen`: float + bias to int, 16.16 edges, `rep stosd` | `raster_triangle_clipped` (uncalled) |
| `pixel_remap` | pixel_remap.asm | the same spans, each pixel replaced through a 256-byte table | none |
| `raster_line`, `raster_line_lut` | raster_line.asm | a line into `screen`, plain or through `light_luts[lut]` | none |
| `clip600` | clip600.asm | RLE sprite into `screen` with clipping | none |

## 14. Native build (`MDK_NATIVE`)

`rle_blit` and its three variants, `gf_rect`, `gf_fillrect`, `gf_copyrect`, `draw_disabled_box`, `gf_char`, three text routines,
`draw_blit_m`, `draw_scan`, `blit_scaled_to_frame`, `gfx_line_fade` start with `if (native2d_...()) return;`. The hook returns 0 without
an OpenGL context; then the original code runs on the port's RGB565 surface. `src/d3d/`, ddraw.c, assembly: replaced in `port/`.

## 15. Original behaviour that looks unintended (it must stay: the bytes are the original's)

1. `create_device` stores `dwMaxVertexCount` in `execute_buffer_bytes`, not `max_batch_vertices`: buffer size = vertex limit (d3d_device.c:162).
2. `d3d_submit_line` tests `batch->lines`, which nothing sets: one `LINE` header per line, dead `else` (d3d_execute.c:624-630).
3. `project_divide` uses 180.4 where 179.95 fits 360 rows: `sy` reaches 360.85 (xform3d.c:10; the scope has 139.95).
4. Scope: `VIEW.topleft` (107,79), `VIEW.centre` (299,219) are one pixel off projection and `scope_origin` (108,80) (traverse.c:64, 243).
5. `constrain_texture_size` repeats its first comparison: a texture wider than high never becomes square (texture.c:80-86).
6. `start_frame`, `clear_frame_color` pass a 24-bit RGB value as fill colour of a 16-bit surface (winvideo.c:149, 161).
7. `draw_box_shadow` assumes RGB565 also on RGB555 and adds the glass blue byte to red, the red byte to blue (d3d_overlay.c:24-30).
8. `lockFrame` does not count nesting; a failed `Lock` leaves the outputs unset (ddraw.c:226-244). `draw_video_rows` never unlocks.
9. `gf_rect` draws two rows when `top == bottom` (gfx_rect.c:21-29).
10. `bsp_shatter` boxes with `else if`: a coordinate that only decreases never sets the maximum, left at -1e10 (drawbsp.c:568-579).
11. `DRAW_bsp_line` ignores the line colour stored in the object and uses palette indices 17 and 37 (drawobj.c:359).
12. `load_texture_surface` leaks the palette of a failed attempt on retry (texture.c:461, 499-505).
13. `test_color`: `(128 - intensity) * 2` is negative for the upper half and wraps in the byte (optd3d.c:451).
14. The third glass table is weighted by the colour's green byte, the others by alpha (traverse.c:2649).
15. Both `SetCooperativeLevel` errors read "SetCoop1 failed"; a "Comic Sans MS" font is created and never used (ddraw.c:122, 195, 202).
16. No bounds: sky wider than 1920 (gfxtback.c:62), over 26 explosion frames (texture.c:115), mirrored sprites over 256 (gfx_rle.c:219).

## 16. Not determined

- The meaning of triangle flag 0x20 (set and cleared here, read outside this area).
- Why the sky materials -990..-1010 step by 8 rows: the formula is in the code, the purpose is not in this area.
- The historical names of `src/d3d/`, ddraw.c, winvideo.c and the assembly units: no PS1 or Mac counterpart, all ours.
