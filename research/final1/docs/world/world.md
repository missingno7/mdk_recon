# World: levels, arenas, BSP, collision, camera and the traversal frame

Unqualified line numbers refer to `src/main/traverse.c`. Player fields follow `Damp` in `src/include/traverse.h:237-323`. Sizes and packed layouts refer to the 32-bit build.

## 1. What the subsystem does, entry points

"Traversal" is the on-foot game mode (`GAME_STATE.game_state == ModeTraversal`, value 3). `main.c:163-172` drives it:

| Function | Caller | Purpose |
|---|---|---|
| `traversal_init(flags)` 2621 | `main.c` after freefall, stats or the last save; `savegame.c:633` with 2 | reset, load the level, show the first arena. `flags & 1`: fade out first. `flags & 2`: do not show the start arena (the save game does it) |
| `traversal_action()` 2985 | `main.c:169`, once per frame | the whole frame: timers, player, aliens, arena change, camera, draw, timing |
| `traversal_resume()` 2672 | menus on return | repaint the sniper scope frame |
| `traversal_finit()` 3958 | `main.c:172`, abort, load, demo | free everything of the level |

Script commands and other units enter through `show_arena`, `show_arenaname`, `load_arenaname`, `find_arenaname`, `get_arena`, `force_load_arena`, `wait_for_load`, `force_teleport`, `check_connect`, `create_ricochet`, `FAN_*`, `intersect_bsp`, `intersect_floor_bsp`, `cyl_bsp_coll`, `find_hit`.

## 2. Units and conventions

**World space.** Right-handed, z up (inferred from the basis below). A heading (`vpn` of the player, an alien, a bullet) is in degrees, counter-clockwise seen from above, 0 = +x: forward is `(cos vpn, sin vpn, 0)` (`tfire_gun` 1857-1859; `atand2pos(dy, dx)` in `trig.c:8` returns 0..360). With the camera level and the player facing +x, screen right is -y (derived from `u = vup x vpn`, traverse.c:221). The gameplay angle interface uses degrees. Conversion to and from radians occurs in `trig.c` (`sincosd`, `sind`, `cos_deg`, `asin_deg`, `atand2pos`). Sizes for scale: the player box is 2.5 x 2.5 x 4.25 units (3019-3026), the gun fires from z+5, the camera sits 8 units behind and 4.5 above the feet (`pivot_distance`, `pivot_height`, 2011-2012), the chain gun reaches 150 units.

**Matrices.** `float[12]`, 3 rows of 4, row-major, implicit last row (0,0,0,1): `out.x = m[0]x + m[1]y + m[2]z + m[3]`, translation in `m[3], m[7], m[11]` (`matmult`, xform3d.c:59; `inasm_MAT_vecmult34`).

`matmult(a,b,c)` gives c = a·b (b applied first). `float[9]` is a 3x3 rotation (`matmult3x3`, `make_rform_deg_xy`). Builders, all in degrees: `make_xform_deg` = s·Rx·Ry·Rz and it also multiplies the translation by s; `make_xform_deg_xyzs` = Rz(angz)·Ry(-angy)·Rx(angx)·s, translation not scaled; `make_xform_deg_xz[s]` = Rz·Rx[·s]; `make_rform_deg_xy` = Rx·Ry.

**Camera record** (`Camera camera`, `VIEW` = `camera.state`, camera.h:6, player.h:25-33; PS1 `cameracam`): `vrp` is the camera position (not a look-at point). `vpn` is the unit view-plane normal and points from the scene back to the camera. `vup` is the up vector. `vpn_ang` = 90 - player heading. `vpn_zang` is the camera pitch in degrees, positive = camera above, looking down. `vup_ang + vup_off` is the roll. `width` is the width of the view window at distance 1 (2.4 normally, so the horizontal field is 2·atan(1.2); scope zoom has an upper stop at 1.0 in tr_damp.c:1097-1103).

`orth_mat[3][4]` maps world to view space already divided by the half window: row 0 = right/(width/2), row 1 = down/(height/2), row 2 = forward (depth); column 3 = -row·vrp. A point is inside the view when |x| <= z and |y| <= z. `norm_mat[3][4]` is the same basis unscaled, rows right, down, and `vpn` itself (backward); the sound code gets it as the listener (`SOUND_Process`, 3121) and `set_eye` uses row 0. `camera.scale[3]` holds the three row factors; scale[2] is -1 (1 in bird's-eye view).

**Screen.** 600 x 360 view, y down. `project_point(mat, p, out)` (xform3d.c:217) writes view x,y,z, `clipflags` (1 below, 2 above, 4 right, 8 left, 16 nearer than 0.05) and screen `sx,sy` through the function pointer `projection`. `xform_set_scr(mode)` selects it: 0 full view (`sx = (x+z)/z·299.95 + .05`, `sy = (y+z)/z·180.4 + .05`), 1 scope window 384 x 280 at (108,80), 2/3/4 the three bullet-camera windows 140 x 70 at (72,10), (228,0), (384,10).

**Time.** One tick is 1/30 s. `g_timing` (mdktime.h; PS1 `frate` of type `FRAMERATE`) is filled by `timer_frame()` at the end of each frame (section 9): `g_frame_ticks` whole ticks of this frame (1..4, for integer countdowns), `g_frame_dt_ticks` smoothed ticks per frame (1.0 at 30 fps, scales per-tick speeds), `g_frame_dt` the same in seconds, `rate` quarter ticks, `scale` unsmoothed ticks, `remainder` the quarter ticks carried over. `damp_loc.gametimer` counts frames, not ticks. `GAME_STATE.town_ticks` is the level countdown in ticks (81000/54000/36000 by skill = 45/30/20 minutes, 2078-2082).

**Colour.** 8-bit palette. `traversal_init` copies entries 64-255 of the level's base palette into `menu_palette` (2644); each arena overlay brings `damp_loc.palette_count` colours that replace entries from index 64 (867-868). `light_luts` is 8 tables of 256 bytes: 0-3 map a pixel to its blend with glass colour i (`COL_GenerateTransparencyLUT`, weight/256), 4-7 are the "bones" tints of the sniper effect (`CreateBonesEffectLuts`, 4317).

## 3. Data and ownership

| Object | Where | Lifetime |
|---|---|---|
| `arena_struct *arena_list` (PS1 name) and the four words after it, seen as `LEVEL_DATA` (`struct LevelData`: `scope_main`, `g_base_palette`, `g_dti`, `command_size`) | level_data.h | set in `traversal_load` |
| `arena_list[num_arenas]`, 0x466 bytes each (50-52) | level memory block (`memblock_level`) | level; released by `memblock_reset_level` |
| DTI, CMI, base MTI, base sounds | level memory block | level |
| overlay buffer (`mto_arena_buffer()`): textures, palette, sounds and BSP of ONE main arena | `load_overlay_alloc` (2638) | until another main arena is loaded |
| corridor geometry | `corridor_overlay_load/free` (soundset.c) | while linked to the current main arena |
| `aliens[400]` + `free_alien`, `fans[32]` + `free_fan`, `bullets[3]`, `enemies[80]` (models), `streamers[64]` + `firstfreestreamer` | static pools with free lists, rebuilt at 2177-2186 and 2634 | level |
| `damp_loc` (the player, 724 bytes), `camera` | statics, cleared by `traversal_setdefaults` 1995 | level |
| colour octree nodes (1352) | game memory block, `COL_Init` | program |

`arena_struct` (traverse.h): `name[10]`; `nverts/ntris/nnodes/nmats` and `verts/tris/nodes/matnames/pvs` point into the overlay buffer (NULL = geometry not resident); `matlkup` (material pointers, built by `fix_mat_lookup`); `tfvertbase` projected vertices of the current frame; `nhot/hotlist` hot spots (point into the DTI); `palette`; `flags`: 1 = main arena with its own overlay in the MTO, 2 = has its own music, 4 = its aliens have been created (`arena_aliens`, 1644); both 1 and 2 are set for every arena whose name does not start with c/C (2173), so "corridor" means flags & 1 == 0.

`vars/varflags` script variables; `chunk` list head of particles and debris; `alive_alien` list of its aliens; `bspcolflg/bspvisflg/bspviscmd/bspvisdamage[16]` and `bspvisoff1..3` per triangle group (section 6); `control` an `alien_data` embedded in the arena that runs the arena's own script (2223-2228) and is borrowed as a record for the part health bar (1818-1822); `bbox` and `control.pos` its centre (`calc_arena_bbox` 757, computed once: the test is min.x == max.x); `fans`; `normalzang` the camera pitch the arena asks for.

Player members this area owns: `arena` (the arena the player is in), `arenashow` (the one neighbour that is loaded) and `arenashowon` (it is also drawn and simulated), `current_arena` (the main arena whose overlay is in the buffer), `oldarena/oldarenashow` (last frame's pair), `mat_loading/corr_loading/song_loading`, `song_overlay`, `lastloc` (position at the previous `calc_camera`), `teleport`.

## 4. Level files as `traversal_load` reads them (2063)

N = `level_order[level_index]`, T = `GAME_STATE.travname`. The DTI and CMI loaders read a 4-byte size and return the body that follows (readbin.c:492).

| File | Call | Content used here |
|---|---|---|
| `MISC\LOAD_N.LBB` | `read_bin_lbm_cd` | loading picture and palette |
| `T\LEVELN\LEVELNS.MTI` | `load_mats_levelx_mem` | materials of the whole level |
| `T\TRAVSPRT.BNI` | `binfile_init_level`, then by name | SNIPERS1/2 (scope frame, scan overlay), SNIPERGA, BOMBTARG, CROSS, H150_I/R, SW_THUMP, SW_DUM_M/I, SW_INTER, SW_NUKE, X_STRIKB, BHOLE or BHOLE2, SKULL |
| `T\LEVELN\LEVELN.CMI` | `read_bin_file_levelx_mem_size` | `command_table`: scripts, object table (`setup_all_ob` fills `enemies[80]`), arena scripts, arena music names |
| `T\TRAVERSE.sni`, `LEVELNs.sni`, `LEVELNo.sni` | `trav_init_sounds` 1940 | common, level and overlay sound banks; 34 fixed samples looked up by name |
| `T\LEVELN\LEVELN.DTI` | `read_bin_file_levelx_mem` | below |
| `T\LEVELN\LEVELNO.MTO` | `load_overlay_init`, later `load_overlay(arena name)` | one overlay per main arena |

**DTI.** Word i of the body is the offset of section i from the body start (`DTI_SECTION(i)`, 2060). The traversal loader does not consult words 0-3.
- Section 4, level: int start arena, float x,y,z, float heading; ints sky top colour, bottom colour, horizon row, offset, wrap width, height, secondary top, secondary bottom; then four glass colours as ints r,g,b,alpha (stored as bytes b,g,r,a).
- Section 5: read by `password.c:33` only.
- Section 6, arenas: int count, then per arena 16 bytes: `char name[8]`, int offset (from the body) of its hot-spot block, float `normalzang`. A hot-spot block is int `nhot` and `nhot` records of 36 bytes (`hotspot_struct`: type, id, param, box min, box max).
- Section 7, palette: int colours per arena palette, then the base palette as RGB triples; entry 0 is forced to black (2113).
- Section 8: sky pixels.

After the arena table `traversal_load` resolves names: a model called `<name>D` becomes the debris model of `<name>` (2189-2194); generators (type 2) and pickups (type 4) carry a model name in the 12 bytes of the box max and get the model index (2196-2221); `fix_connect` pairs the portals (section 5).

**Overlay of a main arena** (`OverlayDirectory`, 818): ints `sound_offset`, `palette_offset`, `world_offset`, one unused, then the texture block (`arena_register_textures`). Sounds: at `sound_offset + 4` three counts, 12-byte directory entries, then 24-byte `SoundEntry` records; at most 16 samples (1386).

**World block** (`arena_parse_world`, loadbsp.c:5; Mac `load_bsp_mem`): int nmats, nmats names of 10 bytes padded to 4; int nnodes, `BspNode[ ]` of 44 bytes; int ntris, `Triangle[ ]` of 36 bytes; int nverts, `Point3D[ ]`; int PVS length, PVS bytes. The loader patches the two PVS offsets of every node into pointers in place, so a block must be parsed once (`finished_material_load` tests `!arena->verts`). Nothing reads the PVS afterwards. The port replaces this unit (`port/game/loadbsp.c`) because its records are not the file's size, and frees the expanded copy (traverse.c:911, 3313).

## 5. Arenas, loading and connections

Traversal selects two slots, `damp_loc.arena` and `damp_loc.arenashow`. A hidden neighbour still gets chunk and fan processing after material loading (3055-3073). Alien movement and geometry require `arenashowon` for the neighbour (3033, 3252-3253). Arenas leaving the pair retain suspended alien lists (`deactivate_arena`, 1491 and 3181-3186).

**Loading state machine.** Three flags, advanced one step per frame in this priority (3014-3016), or to completion by `wait_for_load`, `show_arena`, `force_load_arena`, `force_teleport`:
1. `mat_loading`: `force_material_load` 888 picks `arena`, else `arenashow`, if it is a main arena and not `current_arena`; it frees the old overlay's materials, sounds and overlaid models, clears `verts/palette` of the old one, starts `load_overlay`. `continue_material_load` 1355 reads a chunk per call (`mto_load_arena_chunk`); when done it sets the palette, registers textures and sounds and sets `corr_loading`.
2. `corr_loading`: `continue_corr_load` 1434 does one thing per call: free a resident corridor that no type-6 hot spot of `current_arena` names; else load a named corridor that is missing; else `finished_material_load` and clear the flag. For the arenas MEAT_3, MEAT_4 and MEAT_8 `continue_skicorr_load` 1395 chooses corridors by the 7th character of their name against a zone derived from the player's y (limits 4000, 7664, 18100).
3. `song_loading`: `force_song_load` 716 / `continue_song_load` 743; `play_arena_song` 662 cross-fades (`run_timers` 621).

`finished_material_load` 836 parses the world block if needed, resets triangle visibility, computes the box, rebuilds material lookups, applies the palette, regenerates the glass tables and resumes the aliens of both arenas.

**Showing.** `show_arena(a)` 1622: make `a` the neighbour (unless it is the player's arena), `activate_arena`, wait for all loading, `arenashowon = 1`, create the aliens once. `load_arenaname` and hot-spot type 3 do the same without waiting and with `arenashowon = 0`. `clear_arenashow` drops the neighbour. `activate_arena` 1506 also moves door aliens (flag 0x100000) of neighbouring arenas into the activated one.

**Hot spots** (`hotspot_struct.type`; no names in the code):

| Type | Meaning | Fields |
|---|---|---|
| 0 | disabled (set by `fix_connect` on an error) | |
| 1 | show box: `show_arena(&arena_list[id])`, id -1 = hide the neighbour (`check_hot` 2749) | box, x and y only |
| 2 | alien generator | position; model name in max, after load `id` = model<<16 \| instance |
| 3 | load box: load the neighbour, do not show it | box, x and y only |
| 4 | pickup | position; model name, after load `id` = model |
| 5 | hide point for aliens (`find_hide`, tr_alops.c:76) | position |
| 6 | connection (portal) | box; `id` = other arena; `param` = direction |
| 7 | fan volume (`FAN_Activate`, fan.c:67) | box; `id` |
| 8 | jump point for aliens (`find_jump_set`, tr_alops.c:1182) | position; `info`, `info2` |
| 9 | wind zone that starts sliding (tr_alcmd.c:2832) | box |

**Connections.** In the file a type-6 spot has `id` = 1000 + n and exists once in each of the two arenas with the same box. `fix_connect` 2775 pairs them, checks the boxes are equal and the directions complementary (0/1, 2/3, 4/5, 6/7), repairs a wrong direction, and replaces `id` by the other arena's index. `check_connect(arena, start, end)` 2844 (Mac and PS1 name) returns the arena entered by the move start -> end, or NULL. The tests below describe the current C. The source marks the byte match unresolved at traverse.c:2844. "Through" a range means inside it, or the move crosses one of its limits.

| param | Condition |
|---|---|
| 0 / 1 | through z [min.z-5, max.z] and y; end.x below / above min.x and start.x on the other side or on it |
| 2 / 3 | the same with x and y exchanged |
| 6 / 7 | through x and y; end.z below / above min.z-0.5, start.z not |
| 5 / other | through z, x and y, and `end` on the positive / negative side of the box diagonal min -> max in xy (`nz`) |

`traversal_action` calls it with `lastloc` and `pos`; on a hit the old arena becomes the shown neighbour (3044-3050). `calc_camera` calls it from the player (z+3) to the camera; if the camera is in `arenashow`, `camera_arena` = 1 and the draw order of the two arenas is exchanged. Chunks (`CHUNK_CheckMoveAndChangeArenas`) and aliens (`tinertia_alien`) use it too.

**Teleport.** Scripts set `damp_loc.teleport` (`newarena`, x, y, z, vpn). `traversal_action` 3040 runs `force_teleport` 2683: destroy the ridden alien, place the player, and for a corridor that is not resident find the last main arena with a connection to it, load that as hidden neighbour, drop unlinked corridors, load the corridor; then wait for loading and `show_arena`. `newarena == (arena_struct *)-1` means "end the level": handled at the end of the frame (3187) by `ENDLEV_Init`.

## 6. BSP structures and queries

`BspNode` (bsp.h, 44 bytes): plane `pln` (A,B,C,D; distance = A·x+B·y+C·z+D), children `posidx` (distance >= 0) and `negidx`, -1 = none, root = node 0; `samecnt/sameidx` the triangles in the plane that face the positive side, `oppcnt/oppidx` those facing the negative side (a run in the arena's triangle array); `pospvs/negpvs` unused; `front/rear` per-frame lists of `BspObject`s (bsp_object.h) hung on the node by `BSP_PlaceObjects` and drawn between the two half-spaces (drawbsp.c:92). `Triangle` (geometry.h, 36 bytes): vertex indices `t1..t3`, `matindx` (negative values are colour codes, inferred from drawbsp.c:42), three UVs, `extra.flags`:

| Bits | Meaning | Where |
|---|---|---|
| 0x01 | floor: sets `tri_is_floor` for the rasteriser when the camera has no roll | drawbsp.c:30 |
| 0x02 | starts hidden and without collision (becomes 0x30 at load) | drawbsp.c:718 |
| 0x04 | slippery ("SLIPPY") | traverse.c:3100, tr_damp.c:981 |
| 0x10 | not drawn | drawbsp.c:27 |
| 0x20 | no collision | interbsp.c:27, cyl_coll.c:217 |
| 0x100000, 0x200000, 0x400000 with 0x800000 | draw edge t1-t2, t2-t3, t1-t3 as a line | drawbsp.c:40-53 |
| 0xff000000 | group 1..255: `bsp_set_vis`, conveyor id, and for groups 1..16 the arena's hit tables (`BSP_RegisterHit`) | drawbsp.c:428, fan.c:145 |

**Segment against BSP: `intersect_bsp`, `intersect_floor_bsp` (interbsp.c).** State is in file statics (not re-entrant).

`intersect_bsp_node(node)`: d1, d2 = distances of the two ends. (1) Descend first into the child on the side of the start point. (2) If that found a hit, return it: it is nearer. (3) If the ends are strictly on different sides (d1·d2 < 0) and the plane passes the type filter, compute the crossing point (`get_inter`) and test it against the node's triangles with `point_in_triangle`; a hit returns this node. `intersect_bsp` (type ANY_FACE) tests both lists; `intersect_floor_bsp` (type FLOOR) takes only planes with |C| >= 0.5 and only the list that faces up. (4) Otherwise descend into the far child. Result: the node, the point in `outhitpt`, the triangle through `intersect_bsp_gettri()`. `point_in_triangle` (ray_test.c; Mac `pt_in_tri`) drops the largest component of the normal and counts edge crossings of a ray along +u in the remaining 2D plane.

**Swept box against BSP: `cyl_bsp_coll` (cyl_coll.c).** The "cylinder" is an axis-aligned box given by half sizes `cyl`. `cyl_bsp_coll(start, end, cyl, finalpos, maxslides, root, tris, verts, hitvalue, apln, fn)` returns the triangle that stopped the move (or NULL) and the final position.

Outer loop (68-83), at most maxslides+1 passes: `firstcolltime` = 5000, `dir` = end - start, walk the tree; if a pass slid, restart from the hit position toward `slidepos` and call `fn(plane, tri, hitpos, 0)`; a final blocking hit calls `fn(..., 1)`. `cyl_bsp_coll_node` per node:
1. `cyldot` = |cyl.x·A| + |cyl.y·B| + |cyl.z·C|, the reach of the box along the normal; `cylmag` = 2(|x|+|y|+|z|) is a looser margin.
2. Visit the positive child if the start is not farther than `cylmag` behind the plane, the negative child likewise.
3. If start and end together touch both sides and the move does not go away from the plane: `mindist` = start distance clamped to ±cyldot, `PnRd` = dir·normal, t = -(startdot - mindist)/PnRd = the time the box face reaches the plane. Only t <= 1 and t <= firstcolltime count.
4. Test the box at that position against the triangles facing the start side (`cyl_bsp_coll_trilist` -> `cyl_pt_in_tri`). If none, try again with the centre on the plane (t2 = -startdot/PnRd, at most 1); the time becomes t2.
5. On a hit record triangle, plane, time and position. If sliding is allowed: when (origdir·n)² > |origdir|²·hitvalue the move is too head-on and stops; otherwise `slidepos` = end minus the remaining normal part of the move, pushed out to cyldot + 0.01 (`plane_pushout`); when |C| < 0.75 and C and PnRd have opposite signs or one is zero (178-179) only x and y are corrected and z is kept (`plane_pushout_xy`).
6. Continue into the child that only the end point reaches (tail of the loop, 193-206).

`cyl_pt_in_tri` projects on each axis plane whose normal component is at least 0.1 and tests the 2D triangle against the box rectangle; any vertex inside accepts the projection, a common outside code or a failed edge test rejects the triangle. `cyl_bsp_col_plane()` returns the last hit plane. Callers: player (`push_damp`, 4 slides, tr_damp.c:523), aliens (2 slides, tr_alops.c:987), mortar (tr_bull.c:390), camera (0 slides).

**Segment against an alien: `find_hit` (findhit.c).** Transforms both ends into model space (inverse of `rmat`, scale divided out), tests every triangle of every visible part (`find_hit2` builds the plane from the vertices), shortens the segment at each hit so the last hit is the nearest, and returns part and triangle index and the world hit point in `*p2`. `trav_damp_collide` 2885 uses it with a vertical segment of ±3 to find the alien the player stands on (`collis.alplat`, `alplatobj` = 1 << part), unless the player is locked on a platform (`platlocked`).

## 7. Camera

`calc_camera` 136 runs once per frame after movement. In bird's-eye mode (`eventState`, a cheat) it calls `BirdsEyeView` 357: straight down from `eventPosition.z` (50) above the player, heading up on screen. Otherwise:
1. `vpn_zang` eases to the arena's `normalzang`: 15 % of the difference per frame; skipped for one frame after a script set it (`vpn_zang_changed`) and in sniper mode.
2. `climb` (PS1 `zdiff_avg`) is the smoothed vertical speed of the player (step clamped to ±0.5, filter 0.97/0.03, pulled to the step at 0.02 per tick when the direction reverses); it tilts the camera by -40° per unit.
3. `lookval` = `damp_loc.lookud`; while `vpn_zang` differs from `normalzang`, `lookval + vpn_zang` is clamped to [-60 - normalzang, 90 - normalzang].
4. `zang = vpn_zang + lookval - 40·climb + fall_pitch`; `fall_pitch` (PS1 `fallzang`) = 2/3 of `falling`, at most 40, decaying 40°/s.
5. `vpn = (-cos h·cos zang, -sin h·cos zang, sin zang)` with h the heading. `vrp = pos + (0,0,pivot_height - zoff) + d·vpn`; d is `pivot_distance`; looking down (zang > 0) the camera also moves forward by 5(1 - cos zang); looking up past -20° d shrinks linearly to 0 at -100°. Shake adds 0.2·(sshakex, sshakey).
6. `vup` from roll and pitch; `u = vup x vpn` (right), `v = -(vpn x u)` (down); `camera_check_walls` if the cheat switch `detail_toggle` is on and the player is not looking up or down; then `orth_mat`, `norm_mat`, the window (600 x 360, or the scope), `camera_arena`.

`camera_check_walls(pos, vpn)` 278 does not pull the camera in: it pushes the player. It sweeps a box of half size given by `camera_radius` (WALL_TEST) from the player's head (z+5.5) to the camera through both arenas.

On a hit: d = horizontal distance from the hit to the camera, (nx, ny) = the wall normal turned to the player's side, push = d·(nx, ny). If the player stands on a floor it needs a BSP intersection under the target (any face) (vertical probe ±4); failing that it tries the same push displaced by d/2 to either side along the wall, and gives up (returns) if neither has floor. `push_damp` then moves the player with collision and the camera is moved by what the player actually moved. Second, with aliens on: the head-to-camera segment is cut at every part box of aliens with flag 0x1000000 (not 0x810), and player and camera are pushed by the xy difference.

Stereo (`state_scale.c`): `draw_view(eye, ...)` saves the camera, `set_eye(±1)` shifts `vrp` by 0.25 along the right vector, adds `stereo_offset`/600 of row 2 to row 0 of `orth_mat` (a screen shift of half `stereo_distance` pixels; 12 normally, 20 in the scope, `set_stereo_distance`) and recomputes column 3.

## 8. Frame order in `traversal_action` (2985)

1. Cut-scene (`damp_loc.muse_action`): `muse_action()` and return.
2. `MDK_UpdateGameTimer` (level countdown), `run_timers` (music fades, alarm timers).
3. Sniper entry: `snipergo` 1 -> 2 (present the scope frame, `scope_view` = 1, zero pitch), next frame 2 -> 3 (palette fade in).
4. One step of loading (section 5).
5. `tmove_damp()`: input and player movement (tr_damp.c). Return if the mode changed.
6. Player box; `tfire_gun()` 1720: chain gun as a hit scan. Best target by `tfire_score` 1885 (range 140 + size, angle limit that shrinks with distance, squared distance with z weighted 4, line of sight in both arenas), else a ricochet on the BSP within 150.
7. If `enemies`: `tmove_aliens` + `clear_dead_aliens` for the arena, then for the neighbour if shown. The three sniper bullets are moved inside `tmove_aliens` (tr_alien.c:968). Then the arena scripts (`tcmd_alien(&arena->control)`) of both.
8. Pending teleport; arena change by `check_connect`; `check_hot`.
9. `calc_camera`; `camera_noroll`; `xform_set_scr`.
10. Draw order: while materials load only the player's arena; else `back` = neighbour and `front` = player's arena, exchanged if `camera_arena`. `ENDLEV_Run` at level end; particles (`CHUNK_ProcessChunkList`) and `FAN_HandleFans` of back, then front.
11. `draw_view` 3207 (twice for stereo): sky, `draw_visible_arenas` (`draw_arena` back then front), sniper bullet views (pass 0) and airstrike target, full-screen palette-effect quad, pickups, bullet views (pass 1), scope overlay and ammunition, `draw_status` (health bar, HUD, messages, death skull). `draw_arena` 440 projects all vertices, builds up to 192 `BspObject`s (player, aliens, alien lines, bullets, chunks) and calls `draw_bsp`.
12. `bsp_reset_visibility(arena, 0)`: hide again the groups a hit made visible for this frame. `trav_damp_collide` for the next frame.
13. Debug texts, `SOUND_Process`, screen shake, palette effects, `end_frame` / `move_video_view`; flash decay.
14. `++gametimer`; `timer_frame()`; `check_passwords()`; deactivate arenas that left the pair; level-end request.

## 9. Timing (`timer.c`)

`TIMER_do_framerate` (called through `timer_frame`): with `GAME_STATE.timer_mode` and `drawscreen` set it spins toward `last_ms + 34`. The time base advances by the measured whole quarter ticks converted back to milliseconds, so 34 ms is a target relative to that base (timer.c:94-113). `rate` = elapsed ms·120/1000 (units of 1/120 s). `timer_compute`: `scale` = rate/4; `g_frame_dt_ticks` = 0.75·old + 0.25·scale; `g_frame_dt` = that/30; `remainder` += rate; `g_frame_ticks` = remainder/4, the rest stays. Less than one tick becomes 1 and drops the remainder; more than 4 (smoothed or whole) is clamped to 4.

There is one simulation step per traversal iteration; the step length varies. At 30 fps a frame is 1 tick, at 15 fps 2; below 7.5 fps the game slows down. Above 30 fps (limiter off) float-scaled motion follows the filtered elapsed time but every integer countdown still loses a whole tick per frame. Demo recording stores `rate` per frame; playback reads it back, measures real time separately and clears `drawscreen` for up to 4 frames in a row to catch up (timer.c:57-81). `zap_framerate` resets to one tick.

## 10. `GAME_STATE` and its modes

`GAME_STATE` is the macro for the global `quit_game` of type `StateStruct` (state.h, 198 bytes; PS1 global `state`); some units address single members as symbols of their own (`fields.h`, written `FIELD(x)`: an identity macro, mdk.h:15). `game_state` (one byte, `enum modetype`) selects the frame function in `main.c:158-213`; a non-zero `menu_mode` (`enum submodetype`) runs a menu instead and freezes the game; `game_paused` skips the frame.

| Mode | Frame | Leaves to |
|---|---|---|
| 0 ModeOptions | `options_action` | the front end starts a game |
| 1 ModeIntro | `intro_frame` | see `intro.c` and [mode dispatch](../files/files.md) |
| 2 ModeFreefall | `FALL3D_Action` | 3 if alive (`traversal_init(0)`), else 0 |
| 3 ModeTraversal | `traversal_action` | when `endlev.finished`: `traversal_finit`, `STREAM_init` -> 5 |
| 4 ModeSVGA | falls through to options_action (main.c:213-214) | |
| 5 ModeStream | `STREAM_action` | alive: 6 if `level_index` < 4, else `level_index` = 5, save menu, 7; dead: 0 |
| 6 ModeStats | `stats_action` | `MDK_SetupLevel`; 2 if `level_index` < 5, else 3 |
| 7 ModeLastSave | one frame | `MDK_SetupLevel`, 3 |
| 8 ModeFinish | `finish_action` | see `finish.c` and [mode dispatch](../files/files.md) |

Members this area uses: `drawscreen` (0 = simulate without drawing), `timer_mode`, `scope_view`, `camera_noroll`, `tri_is_floor`, `town_ticks/town_duration/last_time_left`, `level_index`, `stereo`, `bsp_split_aliens`, `debug_enabled`, `cheat_mode`, `travname`.

## 11. Smaller units

**Fans and conveyors (fan.c; PS1 `a_fan_struct`).** A `Fan` is taken from `fans[32]` and linked to its arena. A fan is a box in which anything below the target speed is accelerated upward: `FAN_CheckFan` computes a factor from the height in the box by `fadetype` (0 constant, 1: 1-d², 2: (1-d)², 3: 1-d, 4: 1-d³, 5: (1-d)³, 6: full speed up to 5 below the top, then fading, with a wobble in the top 2 units), target = strength·factor, `vel.z += (target + 64)·dt` up to the target.

`fadetype` -1 marks a conveyor: the record's box fields then hold the unit direction (`area.min`) and the UV step per unit (`area.max.x/y`); `FAN_CheckConveyors` adds direction·speed·dt to whatever stands on a triangle of the conveyor's group and `FAN_HandleFans` scrolls the UVs of those triangles in the level data (wrapping at 512) and tries to emit a particle with probability 1/8 per ordinary fan per call. `affectflags` is a mask against the caller's `checktype` (bit 0 = the player).

**Colour octree (col_lut.c; Mac `coltree`, `clnode`).** `COL_GeneratePaletteTree` inserts the 256 palette colours into an octree of depth 7 (one bit of each channel per level). `COL_FindColour` descends by the bits of the wanted colour and, where a child is missing, takes the first existing sibling in the order: one channel flipped, two, three. It is an approximate nearest colour. `COL_GenerateTransparencyLUT(tree, colour, weight, lut)` fills `lut[i]` with the palette index nearest to colour·weight/256 + palette[i]·(256-weight)/256.

**Streamers (streamer.c).** Ribbon trails: up to 3 points of a model part (extremes along one axis, `STREAMER_AddSection`) are sampled every `STREAMER_Update` into a ring of 32 cross-sections stored relative to their centroid (index 3). `STREAMER_Draw2` draws flat shaded quads tapering with age; `STREAMER_Draw3` the textured version.

**Spline derivatives (derivs.c).** `CompAllDerivsOpen/Closed` compute Kochanek-Bartels (tension, continuity, bias) incoming `ds` and outgoing `dd` tangents for `PosKey` paths, weighted by the frame intervals.

## 12. Original bugs and quirks (the bytes are the original's: all must stay)

1. `draw_arena` 499: `-1 >> (32 - numobjs)` is an arithmetic shift on the target, so the mask is all ones and `partflags` keeps the bits above the part count. Unintended: the mask was meant to keep `numobjs` bits. Effect (inferred): the alien the player stands on can split into two draw objects even when all real visible parts belong to the platform (509).
2. `traversal_init` 2649: the third glass table is built with weight `glass[2][1]` (the green byte) instead of `[2][3]`. The two other copies of this block (870-873, 1538-1541) use `[3]` and replace the table as soon as an arena palette is applied.
3. `calc_camera` 234-239: the rows of `norm_mat` are multiplied by the vector lengths, not divided. No effect while u, v, n are unit.
4. `calc_camera` 148, 155 and `run_timers` 626, 638: per-frame constants not scaled by the frame time; the camera easing and the music fade depend on the frame rate. Same for the fan wobble (fan.c:206) and the fan particle rate (fan.c:352).
5. `calc_camera` 243: the scope window is set to top-left (107,79), centre (299,219); `scope_origin` and the scope projection use (108,80). One pixel apart (inferred unintended).
6. `BirdsEyeView` 395-397: row 2 of `norm_mat` is the view direction, in `calc_camera` it is the opposite vector; `vpn`, `vup` and the window are not updated in this mode.
7. `camera_check_walls`: the second parameter is never used; the early return at 332 skips the alien test; with aliens on, `push_damp(0, 0, ...)` runs every frame even when nothing blocks (354); the wall and line-of-sight tests use the neighbour arena whether or not it is shown (295, 1873, 1907).
8. `check_hot` 2744: show and load boxes ignore z.
9. `fix_connect` 2798: after "Mismatched connect coords" the search goes on and also reports "Unmatched connect".
10. `continue_material_load` 1386: with more than 16 overlay sounds `corr_loading` is never set, so the corridor step and `finished_material_load` never run (`debug_error` is the only reaction).
11. `play_arena_song`: music and ambient track share one volume and one previous volume; changing both in one call restarts the fade.
12. `draw_target` 2937 counts `bullet_hyst`, and `draw_sniper_bullets` 4120-4143 runs the reload timer, inside drawing code. `draw_sniper_bullets` 4159 returns between `begin_batch` and `end_batch` when the bullet model is missing.
13. `tmove_aliens` (tr_alien.c:968-972) moves all three sniper bullets and is called once per active arena (traverse.c:3031, 3033): with a shown neighbour the bullets move twice per frame (inferred from the call structure; no guard in `tmove_bullet`).
14. `intersect_bsp_node` 76: a segment that starts exactly on a plane (d1 = 0) never visits the negative side. Type WALL and the static `backface` are never used.
15. `cyl_bsp_coll_node` 154/162 and 189: after the retry the recorded time is t2 but the recorded position is still the first one. `cyl_pt_in_tri` 321-336: the inner comparisons can never be true (dead tests).
16. `FAN_Deactivate` (fan.c:239): an empty list dereferences NULL. A nonmatching successor stalls the loop, even after a successful unlink if another nonmatching successor remains. `FAN_SetStrength` and `FAN_Deactivate` call `sprintf("Fan %s not found")` without the argument on PC (native supplies it at fan.c:36). `FAN_CheckConveyors` always returns 0.
17. `STREAMER_Draw3` (streamer.c:228): the width factor is an integer division and is 0 for every section but the last two. `STREAMER_Draw2` 193 uses `maxlength - 6` only for age >= 6, which needs at least seven samples.
18. `project_point` (xform3d.c:233-239): a point nearer than 0.05 gets sx = sy = 0 and is then projected anyway unless z is exactly 0. The vertical factor 180.4 of the full view does not follow the pattern of the others (half size - 0.05 = 179.95).
19. `make_xform_deg` scales the translation, the other builders do not.
20. `timer_compute`: see section 9, integer ticks above 30 fps.
21. `find_hit2` uses d = 0 for a segment parallel to the plane, `get_inter` uses d = 1.
22. Blank-line gaps in traverse.c (923-1342, 2263-2599, 3319-3901) keep the original `__LINE__` values passed to the allocator.

## 13. Lifetime boundaries

- `traversal_init` (2623-2669) resets level memory before allocating LUTs, seeds the random generator with 12345, builds the streamer free list and calls the defaults and load routines. It resets timing before display setup and again after the key-release wait. Flag 2 also bypasses the initial platform probe.
- `trav_damp_collide` (2891-2929) clears bit 2 of `collis.flag_bits` each pass. A locked platform needs flag 0x800000. Loss of that bit forces sniper exit. Otherwise the lock reuses `platform_mask` and adds `platlockheight` to the platform's z. A fresh probe accepts live, nonzero-HP aliens with flag 0x100 and without 0x10 in the player's arena.
- `traversal_finit` (3962-3987) releases display resources, resets projection, deactivates both current and displaced arenas, releases resident corridors and tears down actors before animations, materials, MTO, sounds and HUD. It calls `free_arena` for every descriptor before closing BNI, ending the exit effect and chunks, and resetting level memory.
- `cyl_bsp_coll` uses shared sweep state (cyl_coll.c:27-65). Missing geometry returns NULL without setting the final position. A complete unobstructed pass also returns NULL but writes the endpoint (89-90). A slide followed by a clear pass can therefore report contact through the callback alone.
- `FAN_Activate` and `FAN_Create` convert fade type 6 strength to height divided by (strength - 0.5). Its overspeed correction averages the target and current vertical velocity (fan.c:101-102,118-119,216-217). Timed changes use a slope and clamp when they cross the target (273-274,343-350).
