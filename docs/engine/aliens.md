# Aliens: the enemy objects and their script interpreter

Sources: `src/main/tr_alcmd.c` (interpreter `tcmd_alien`, orders, homing, actions, spawning), `tr_alops.c` (movement, collision, visibility, pool), `tr_alien.c` (frame loop, animation, draw set-up, paths, doors, pickups, death, command
table), `src/share/allocenm.c` (model clones), `strikean.c` (airstrike cut-scene). See the [opcode table](opcodes.md).
The original behaviours in section 10 must stay. Layouts are for 32-bit PC. Player fields refer to `Damp` (`traverse.h:237-323`).
`run_state` clears one shared scratch actor, installs the arena, hit type and script, runs it once and clears commander links (tr_alcmd.c:3611-3630).

## 1. What an alien is, and the frame

An alien is any scripted object of a level: enemies, their projectiles, doors, pickups, thrown weapons, platforms, explosion sprites, the airstrike plane. All use one record, `alien_data` (814 bytes, `traverse.h:32`, checked in
`savegame.c:351`). Behaviour comes from a script (`cmdptr`), a path (`path`), an action (`action`) and physics.

| Function | Called from | Purpose |
|---|---|---|
| `arena_aliens(arena)` | `show_arena` in `traverse.c`, once per arena (arena flag 4) | create the aliens of the arena's hotspots |
| `tmove_aliens(arena)` | the traverse frame, while `damp_loc.enemies` | run every alien of the player's arena, then of the shown neighbour `damp_loc.arenashow` |
| `clear_dead_aliens(arena)` | right after each `tmove_aliens` | return dead records to the pool |
| `tcmd_alien(&arena->control)` | the traverse frame, after the aliens | the control script of each of the two arenas |
| `run_state(offset, arena, hittype)` | `BSP_RegisterHit` (`drawbsp.c`) | run a script once when a wall group is hit |
| `setup_alien_draw(alien)` | draw-list build in `traverse.c` | world matrix, bounds, sniper lock; then `draw_alien` or `draw_blit_alien` |
| `GenerateBonesAirstrike()` | `create_bullet` (`tr_bull.c`) | airstrike, section 9 |

Per alien, `tmove_aliens` (`tr_alien.c:907`) does, checking `alive` between groups of calls:
1. `target_kind == 1`: `alternate_target = alien`. Type handlers by flag: door, pendulum, cow.
2. `newarena` set: `change_alien_arena` relinks the record into the other arena's list; on success skip the rest of this list pass. A transfer into the next arena can be processed again there (975-1016).
3. `tcmd_alien` if `cmdptr`; `tpath_alien` if `path`; `toper_alien` (action); `tgrav_alien` and `tinertia_alien`
   (physics, walls); `trun_thrownpickup` (flag `0x1000`) or `trun_pickup` (`0x200000`); `animate_alien`.
4. `moved = (pos - lastpos) / g_frame_dt_ticks`; rolling: `troll_alien`; the player standing on this alien
   (`damp_loc.alienplat`) is carried by the same displacement and turn; `lastpos` and `last_vpn` are updated.
   After the list, each active sniper bullet moves once per arena pass (`tmove_bullet`).

## 2. Units and conventions

- World units, z up. Heading `vpn` in degrees, 0 = +x, growing toward +y (`x += speed*cos`, `y += speed*sin`);
  pitch `vpnz` in degrees, positive up; `tilt` is roll. `sincosd(angle, &sin, &cos)`.
- Time: `g_timing.g_frame_dt` in seconds (`SECONDS`), `g_frame_ticks` (integer) and `g_frame_dt_ticks` (smoothed)
  in ticks of 1/30 s. Script times are seconds; state timers count ticks.
- `vel` is a lasting velocity, `push` a velocity for one frame; both in units per second
  (`step = (vel + push) * dt`, `tr_alops.c:365`). `ainertia` is friction and `ginertia` gravity in units/s^2; the
  fall speed is limited to 220.
- "BLU" offsets are (back, left, up) relative to the alien (`GenerateBLUPos`, `tr_alcmd.c:3893`); see bug 2.
- `hitpts >= 65000` means indestructible: such a value is never reduced. Names are compared exactly, with case
  (`strmatch`). `rndint(n)` is `(rand() * n) >> 15`.

## 3. The record `alien_data`

Offsets are hexadecimal (`traverse.h:32-170`). Bracketed labels are PS1 counterparts.

| Offset | Members | Meaning |
|---|---|---|
| 000 | `next`, `atype`, `alive`, `target_kind` [dummy] | list link; index into `enemies[80]` (0 explosion sprite, `0xffff` blit alien); 0 = dead and waiting for `clear_dead_aliens`; target rule (section 5) |
| 008 | `hitpts`, `model` [enemy] | hit points; private clone of the model, NULL while suspended |
| 010 | `pos`, `origin`, `vel`, `speed`, `maxspeed`, `accel`, `decel`, `ainertia`, `ginertia`, `vpn`, `last_vpn`, `tilt`, `scale`, `flooroff` | motion; `origin` is the spawn point, pendulum pivot or pickup start |
| 060 | `arena`, `minsx` ... `maxz` | owning arena; screen bounds from `setup_alien_draw` |
| 07c | `tform[12]` / `saveId`, `rmat[12]` | view-space and world matrices (3x4, translation in 3, 7, 11); the save game puts its id into the first word of `tform` |
| 0dc | `frameno`, `framespd`, `iframeno`, `pathpause`, `pathspd`, `path`, `pathidx`, `pathoff`, `pathangle`, `pathleftoff` | animation position; path state (section 7) |
| 108 | `cmdptr`, `ordercmdptr`, `death_command`, `anim` | script restart point; last order; death script; animation |
| 118 | `animpause`, `rank`, `report_rank`, `timeout`, `action` [command], `cmdopt`, `homein`, `homein2` | pause frame (-1 none, -256 finished); command ranks; `timeout` is set to 7 and counted down but never tested; action (section 6); goal and waypoint |
| 138 | `commander`, `vpnz`, `soundno`, `soundfr`, `id`, `flags`, `status` | commander; pitch; sample played at animation frame `soundfr`; instance id; flag words |
| 150 | `hitsound`, `diesound`, `ambient`, `ambname`, `wounds[8]` | sample names; looping voice and its name; wound effects per reference point |
| 180 | `lastpos`, `moved`, `bbox`, `refs[8]` | last position, speed per tick, world box, the model's 8 reference points in world space |
| 210 | `contact` [hitloc], `lost_part` [hitob], `hitType`, `hitPart` [wasshot], `hitFlags` [hitcolor], `hitCount` [hitpoly], `hitAngle`, `hitPitch` [hitvpn, hitvpnz] | the last hit (section 8) |
| 22c | `pausetime`, `pauseloc`, `vars` = `float vars[4]; int flags; int depth` [vars, varflags, gosubcnt] | script wait; script variables, 32 script flags, gosub depth |
| 24c | `gosubsr[4]`, `gosubsl[4]`, `timers` (5 words), `gluePart`, `glueRef` [gluer1, gluer2], `gluealien` | gosub return addresses and restart points; a timer per gosub depth; glue: own and other reference index, other alien |
| 27c | `limitbox`, `push`, 2 bytes [stuckcnt, stuckdcnt], `max_hp` [orighitpts], 12 bytes [stuckdiff] | position clamp (active when `max.x > min.x`); frame push; stuck detection; script-given hit points |
| 2b0 | `standface`, `standplane`, `buddy`, `newarena` | floor triangle and plane; partner; pending arena change |
| 2c0 | `touchscale`, `hitrange`, `objhideflags`, 4 bytes [objphideflags], `linecolour`, `lineflags`, `line[2][2]` | touch box scale; reach of area damage; hidden parts (bit per model object); parts hidden for good; two line segments |
| 302 | union, 44 bytes | per-type state, below |

`clear_commanders` clears `commander`, `gluealien` and `buddy` pointers to a dying alien. The save game stores them as ids and script pointers as offsets from `command_table` (`storeAlien`, `savegame.c`).

### Views

The record is declared as byte ranges overlaid by anonymous structures, and four headers add cast macros onto the same bytes. Only the last union differs per type. Real per-type state (union at +302):

| Member | Used when | Contents |
|---|---|---|
| `door` | flag `0x100000` (opcodes 149 to 153) | other arena, open and close animations, trigger radius, flag word, four sample names, part masks `hideClosed`, `hideOpen`. `flag_slot` only pads the flag word to pointer size for the port (inferred) |
| `pickup` | flags `0x200000`, `0x1000` | `stage`, `tooth` [bombno], `kind` [type], `ticks` [lifetimer], `chute` [parachute] |
| `part_hp[8]`, `part_max[8]` after `context`, `part_count`, `command_value` | flag `0x2000` (opcode 198) | PS1 `bits`: `header` (prefix of the part names), `idindex` (place of the digit in a part name, not a count), `action`, `hitpts[8]`, `ohitpts[8]` |
| `blit` | `atype == 0xffff` | sprite width, depth (`reserved_scale`), height, texture name |
| `pathSpeed`, `pendulum`, `cow`, `wobbleRising` | flags `0x10000000`, `0x400000`, `0x40000000`, `0x1` | path speed thresholds; pendulum speed, length, accel, target heading; drop target and delay; wobble direction |
| `rotation[9]`, `rotation_radius` | flag `0x40` (opcode 85) | PS1 `roll`: rolling matrix and ball radius |
| `duration`, `elapsed` | actions 61 and 229 | bullet life left; jump time and time flown |

Several views address the same bytes.

| View | Is the same as |
|---|---|
| words `context`, `script`, `command`, `param`, `target`, `target_flags`, `commands[4]`, `extra` | typed members: `script`, `command`, `commands` = door animations and samples; `param` = `door.radius`; `target_flags` = the door flag word; `target` = `pickup.chute` (`storeAlien`); `context = (void *)1` = `wobbleRising = 1`; `extra` = `door.hideClosed` (`DISABLED_PARTS`, `tr_damp.h:79`) |
| `ALIEN_KIND`, `SCREEN_BOUNDS`, `CONTACT`, `PICKUP_STATE` (`alien_views.h`) | `atype`/`alive`; `minsx..maxz`; `lastpos`/`moved`/`bbox`; `cow` and `pickup.kind` (never used) |
| `MOTION`, `TRANSFORM`, `ANIM_PAUSE`, `HIDE_FLAGS` (`motion.h`) | `pos..flooroff`; `tform`, `rmat`, `frameno`, `framespd`, `iframeno`; `animpause`; `objhideflags` |
| `SCRIPT`, `STUCK`, `TIMERS`, `ID` (`tr_alcmd.h`) | the only typed access to `vars`, to the stuck counters and to `timers`; `ID(a)` is `a->id` read as the high half of `soundFrame` |
| `DEST`, `MOVE_MODE`, `MOVEMENT`, `PUSH`, `LIMITS`, `BOX_SCALE` (`tr_alops.c`); `a->vars[16]` (`tr_alien.c:1883`) | `homein`, `action`, stuck difference, `push`, `limitbox`, `touchscale`; the low byte of the script flags |

`commander_id`, `gluealien_id` and `buddy_id` are never used. `trail_length` (`fall_3d.c`) and `stream_frame`
(`stream.c`) exist because the free-fall and stream sections take records from the same pool.

| `flags` bit | Meaning (set by opcode) |
|---|---|
| `0x1`, `0x80` | tilt wobbles between -10 and 10 (23); no banking tilt (97) |
| `0x2`, `0x4` | ground object: gravity, and friction, homing and forward motion are horizontal (36); collides with the BSP (35) |
| `0x8` | animation loops (59 sets, 3 clears) |
| `0x10`, `0x20`, `0x800` | not drawn, hit or solid (63, open doors); dying or effect, not a target; not solid for the player, camera and thrown weapons |
| `0x40` | rolling: `rotation` replaces heading and pitch (85) |
| `0x100`, `0x800000` | the player can stand on it (41); permits locking the player (tr_damp.c:2001-2005) |
| `0x200`, `0x400`, `0x8000000`, `0x10000000` | path: pitch follows the slope; play once; move by push and keep z (2); speed depends on the player (164) |
| `0x1000`, `0x4000`, `0x20000`, `0x40000`, `0x200000` | thrown weapon; landed and active (on an explosion sprite: hold the last frame); pickup landed; pickup collected; pickup |
| `0x2000`, `0x8000` | per-part hit points (198); not split by the BSP when drawn |
| `0x10000` | homing and paths do not turn it; straight-line homing |
| `0x80000`, `0x1000000` | may cross into the neighbouring arena; blocks the camera and thrown weapons |
| `0x100000`, `0x400000`, `0x40000000` | door (149); pendulum (226); cow |
| `0x4000000`, `0x20000000` | a ridden alien the player cannot steer (`tr_damp.c:2243,2549`), bounce on wall and floor contact (`tr_alops.c:370-383`) |
| `0x80000000` | animation without root motion (only inside `resume_alien`) |

Bits without an opcode are set by spawn code or by scripts through opcode 116 (inferred for `0x10000`,
`0x4000000`, `0x20000000`: no C code sets them). `status`: 1 touched a wall, 2 on the floor, 4 bullet alien reached the player, 8 stuck while homing, 16 touched another alien; `tinertia_alien` clears 1, 2 and 16 each frame.

## 4. Allocation and lifetime

- **Pool.** `aliens[400]`; level load chains all records into `free_alien`. `get_free_alien(arena)` pops one, clears
  it, sets `alive = 1` and links it at the head of `arena->alive_alien`. With the pool empty it takes a record from
  an arena that is neither the player's nor the shown one: a model `XG` or `XF` (no death script, not dying, not
  indestructible) or `BOLT`/`BIGBOLT`; else "No Aliens available!" and NULL (`tr_alops.c:903`).
- **Models.** `enemies[80]` is the level's model table from the command file (`setup_all_ob`); an entry with
  offset 0 is an overlay model, loaded from the arena's MTO buffer on first use (`enemy_resolve`).
  `enemies[i].debris` is the model named `<ename>D`. Each alien owns a clone (`make_enemy_clone`: own object
  records and vertex arrays, shared triangles) because animation rewrites vertices. `enemies[0]` (explosion) is
  used directly; `destroy_alien_quiet` also never frees `&enemies[1]`. Blit aliens get a generated box model.
- **Creation.** `arena_aliens`: hotspot type 2 ("HotGen": model index in the high word of `info`, id in the low
  word) and type 4 ("HotPick": pickup, `hitpts = 1`, flags `0x2008a0`), unless an alien with the same type, id and
  origin exists. Scripts spawn with `gen_alien` and `gen_blit_alien`. `setup_alien_defaults` sets hitpts 10,
  maxspeed 50, accel 10, decel 15, framespd 30, ainertia 64, ginertia 32, scale 1, pathspd 1, touchscale 1,
  hitrange 1000 and runs the model's set-up script once.
- **Death.** `destroy_alien(alien, pos, yaw)`: with a `death_command` the alien lives on with `hitpts = 0`, flag
  `0x20` and that script. Otherwise `destroy_alien0`: death sound, white flash by distance, debris chunks from the
  `D` model (or 16 plain chunks), slime, then `destroy_alien_quiet` and an explosion sprite alien.
  `destroy_alien_quiet` frees wounds, the ambient voice and the clone, zeroes the record except `next` and `arena`
  (so `alive = 0`) and calls `clear_commanders`. `clear_dead_aliens` moves dead records to the pool.
- **Suspension.** An alien that moves into an arena that is not visible is suspended (`suspend_alien`: clone freed;
  actors with either bit of 0x5000 are destroyed instead, tr_alien.c:2185-2192); `resume_alien` clones again and replays the animation. An alien 200 units
  below its arena's bounds is destroyed (`destroy_alien_quiet_ds`).

## 5. The script language

**File.** `LEVELn.CMI` is read whole into `command_table`. All on-disk script references are 32-bit offsets from its start;
`READ_STATE_TARGET` maps zero to NULL, while raw `READ_OFFSET` produces the table base (tr_alcmd.c:219-222,341-345). After 16 header bytes that these units do not read come four tables, each an `int count` and entries
`{counted string, int offset}`:

| Table | Accessor | Key | Value |
|---|---|---|---|
| init | `cmdtab_get_init` | `ARENA$MODEL_id` (aliens), `ARENA$MODEL` (pickups) | first script of a hotspot alien |
| models | `cmdtab_get_obtab` | model name | model data, 0 = overlay model |
| set-up | `cmdtab_get_setup` | `ARENA$MODEL` | script run once in `setup_alien_defaults` |
| arenas | `cmdtab_get_arena` | arena name | record `{string music, string ambient, int control script}` |

A counted string is a length byte and that many bytes, the NUL included; the empty string is one 0 byte.

**Execution.** A script is a set of *states*; `cmdptr` points to the start of the current one. Each frame
`tcmd_alien` (`tr_alcmd.c:476`) executes from `cmdptr` to opcode 255 and does not store where it stopped: the next frame runs the same state again from its start, until a test leaves it.

1. Target: `dampyloc` and `dampyvpn` are the player's position and heading; unless `target_kind == 2` they are
   replaced by the decoy (`damp_loc.decoy`) or else by `alternate_target`, the alien whose `target_kind` is 1
   (opcode 251). Aiming, distance and angle opcodes use the target; visibility, box and push opcodes (14, 57, 87,
   96, 103, 189, 191, 243, 248) use the real player.
2. Wait: `pausetime > 0` is reduced by the frame time; the call returns while time is left, then resumes at
   `pauseloc` instead of `cmdptr`.
3. Fetch `op = *xcmdptr++` and dispatch (250 cases). 255 ends the run and clears `hitPart`. 0, 7, 30, 141 and 254
   report "Unknown command opcode" and stop the script; so do more than 1,000 opcodes in one call.

Control flow:
- Opcode 1 sets `cmdptr` to the next command: what precedes it in a state runs once.
- Opcode 64 waits (seconds); opcode 154 puts `cmdptr` onto itself and returns until an animation frame is reached.
- Every test ends with a *state operand*, a tag byte and its targets: 12 = goto `offset`; `0xfc` = gosub `offset`;
  `0xfd` = return; `0xfe` = gosub `offset1` if true, gosub `offset2` if false. With the other tags a false test
  goes on with the next command. 12, 252 and 253 are also the opcodes of the unconditional forms.
- Goto sets `cmdptr` and clears the timer of the current depth; execution continues at the target in the same
  frame. Gosub first saves the return address in `gosubsr[depth]` and the old `cmdptr` in `gosubsl[depth]`; a fifth
  level is "Gosub overflow" and kills the script. Return restores both.
- Timers: opcodes 18 and 155 branch when `timers[depth]` reaches `seconds * 30` and clear it, else add the
  frame's ticks (unsigned comparison of a 16-bit slot, tr_alcmd.c:385-394).

Operands are bytes, 16-bit and 32-bit integers, floats, points (3 floats), counted strings, offsets, and
- **value**: byte 3 and a float, or a variable `{type, index}`;
- **variable**: type 0 global (`damp_loc.vars`), 1 arena (`arena->vars`), 2 own, other = the buddy's (a dummy without
  one); index 0 to 3, falling back to slot 0 (tr_alcmd.c:144-160). Flags take the same types and a bit number 0 to 31; flag type 5 is the door flag word
  (`get_var_ptr`, `get_flag_ptr`);
- **comparison** for input a and operands b, c. Types 1 and 2 test strict < and >. Types 3 and 4 test a - 0.05 < b and a + 0.05 > b.
  Types 5 and 6 test absolute difference < or >= 0.05. Types 7 and 8 test b <= a <= c or (a <= b or a >= c), so both accept endpoints (`opcompare`, tr_alops.c:25-37).

**Other objects** are reached through the target, the buddy (opcodes 179, 228, 245), the commander, the glued alien, or by model name within the alien's own arena list, with an id as `NAME_id` (opcode 74) or as a pair.
Orders (opcode 4, `give_order`) take a selector: 2 all of a model, 3 everyone, 4 the first of a model, 5 model and id, 6 model within a radius and in sight, 7 own subordinates of a model, 8 own subordinates, 9 the buddy,
10 model with `pos.y` at least a value. Selector 9 calls `give_order2` directly for a non-null buddy (tr_alcmd.c:47-50). Other selectors require an actor alive with hit points, in the same arena, not under a different
commander of equal or higher `rank`, with `report_rank >= rank` of the sender. Orders: 7 enter a state (gosub form
252), 1 follow in formation, 43 go to a point near the target.

## 6. Actions (`action`, handler `toper_alien`, `tr_alcmd.c:3297`)

| Action (= the opcode that starts it) | Behaviour |
|---|---|
| 1 | formation: goal = commander's position plus the offset `homein2` turned by its heading; push at `maxspeed`; within one frame of the goal snap to it and turn to the commander's heading at 180 degrees/s |
| 6 | attack run: `thome_weak` flies at the target moving `pos` directly; within 30 degrees it fires a 150-unit ray 30 degrees downward (`ALIEN_Strafe`, 1 damage) |
| 15 | alarm: in the player's arena, alarm sample every 32 ticks and `damp_loc.alerting = 10` |
| 30 | chain link: released if the commander or a link with a lower id is gone; the link with id 0 places all links, each turned 90 degrees more, joined at reference points 1 and 0 |
| 43, 78, 197 | homing to `homein` (near the target, a point, a hide point) with `homeinxy` (ground) or `homeinxyz` |
| 61 | bullet: straight flight along heading and pitch; destroyed after `duration` seconds or at a wall; reaching the player's box sets status 4 for opcode 108 |
| 74 | glued to `gluealien` at reference points; ends when that alien dies |
| 88 | forward: accelerate to `maxspeed` (`cmdopt` 1) or brake to rest and end (`cmdopt` 0) |
| 221, 229 | jump: a jump hotspot (type 8) was chosen; in flight, ends on landing after half the flight time |

Homing: `homein` is the goal, `homein2` the waypoint. `move_home_fix` tests the ray from 8 above the alien to 8 above the goal; if blocked it looks for a midpoint moved sideways (0.1 to 1.2 of the distance, both sides) with two
free legs. `homeinxy` turns at 180 degrees/s (`thome_turn2`), drives `speed` toward `maxspeed` (half when more than 80 degrees off) and adds it to `push`; at the waypoint it takes the goal, at the goal it stops. While the
alien touches a wall and its summed movement over 15 ticks (8 for action 197) is below half its speed, status 8 is set; `toper_alien` then counts: action 197 gives up at once, the others try `move_home_stuck_fix`, and after two
tries action 78 moves straight through and 43 gives up. Scripts read the outcome with opcodes 44, 54 and 231.

## 7. Animation and paths

`Animation` (animation.h:5-8) is a separate frame-offset table. Model tracks use `AlienAnim` (tr_actor.h:7, traverse.h:13-17).
- `AlienAnim`: `{float speed; int npieces, nframes; offsets[npieces]}`, a root displacement per frame, reference
  points per frame, and pieces (offsets count from `&npieces`) matched to model objects by name. A piece with
  `ascale != 0` has first-frame points and delta records `{short frame; signed char xyz per vertex}`; with
  `ascale == 0`, base points and a 3x4 fixed-point matrix per frame. `frameno += anim->speed * framespd * dt`; root
  displacements go to `push`. A script reference is an animation or `{0, name}` (`anim_resolve`, arena MTO buffer).
  Matrix keys follow base vertices. Each has 12 signed shorts divided by `32768 >> rotfix`, except translations 3, 7 and 11 which use `tlatefix` (tr_alien.c:295-315). The root array is followed by a reference count and points (214-216).
- `PathData` stores a count then keys of integer time and three points (position, incoming, outgoing). `tpath_get_point` evaluates cubic Hermite segments.
  `pathidx` advances by `g_frame_dt_ticks * pathspd` and wraps unless flag `0x400`; `pathoff` shifts the curve;
  `pathpause` stops at a key time; the heading follows the movement plus `pathangle`.

## 8. Collision and hits

World: `tinertia_alien` (`tr_alops.c:326`) applies friction, then moves by `(vel + push) * dt` plus conveyors in two steps through `tpush_alien`. Horizontal hits set status 1. Downward hits set status 2 and `standface`. Vertical hits zero z velocity unless flag 0x20000000 reflects it (368-386).
Without flag 4 there is no test, only the `limitbox` clamp. The test volume is a swept box with xy half sizes one quarter of box spans and initial z half size half the distance from origin to box top (tr_alops.c:311-317,361-377)
(`cyl_bsp_coll`); with flag `0x80000` a miss can retry in the neighbour while materials are ready. A wall touched by an alien is reported to `BSP_RegisterHit` (hit kind 16, type -10). For the player, aliens with hit points and without flags `0x810` are
solid, part box by part box (`tr_damp.c:555-576`). Script touch tests scale the bounding box by `touchscale` (opcodes 108 and 158, tr_alcmd.c:1479-1487,2797-2807,3742-3743).

| Damage source | `hitPart` | `hitType` |
|---|---|---|
| chain gun (`tfire_gun`) | -1, or part + 1 when a part's own hit points run out | weapon kind, 0 for the part |
| sniper bullet (`tmove_bullet`) | -2, then part + 1 if the alien survives | bullet type 1 to 4 |
| `damage_area` | -2, or part + 1 | -5 script, -6 airstrike, -7 tooth, -8 nuke, -9 WMIB |
| thumper; another alien's touch (opcode 158) | -1; -3 | -3; -4 |

`contact` is the hit point, `lost_part` and `hitCount` the object and triangle (opcode 130 stamps a dent into the texture there), `hitAngle` and `hitPitch` the direction (opcode 81). Tests: 22, 42, 195, 208, 212. `hitPart` is
cleared when a run ends at opcode 255, not when it ends by a wait or a `return`.

## 9. The airstrike

1. While the scope holds bullet type 5, `HandleAirstrikeTargetGFX` (`traverse.c`) sets `damp_loc.airstrike` and
   `damp_loc.airstriketarget`. Firing calls `GenerateBonesAirstrike` unless `player.air_strike` is set; from level
   index 4 on the first call sets it (`create_bullet`).
2. `airstrike_anim(0)` (`strikean.c:49`) is a modal loop: fade out, model `X_STRIKB` with `strikeAnim`, camera from
   the model's reference points 1 (eye) and 0 (look-at), until the animation ends or Escape.
3. `GenerateBonesAirstrike` (`tr_alien.c:2252`) spawns `X_STRIKE` 50 units behind the player and 30 above the
   arena (flags `0x85e20`, 65,000 hit points, `pickup.kind = 0x80`) and builds a 5-key path in a static buffer:
   The approach starts at key 0. Key 1 advances toward key 2 by 9% of the original xy gap per attempt, testing up to ten sweeps (2302-2316).
   Normal strikes mirror the exit in xy, retain start height and test key 3 in 10% steps. Late clearance can raise key 2. With `air_strike`, the exit mirrors all axes and key 3 bisects the exit leg (2285-2337).
   Each segment takes floor(distance * 30 / 150) ticks. `CompAllDerivsOpen` supplies the tangents (2338-2365).
4. `trun_thrownpickup`, kind `0x80`: without `player.air_strike` the plane drops up to ten teeth along the path
   (part `BOMB_n` hidden, alien `X_TOOTH`, kind 5: 150 damage in radius 40 to aliens, 75 to the player) and is
   removed at the path's end. With `player.air_strike` it leaves the path halfway to the target and explodes on
   contact (450 in radius 80 to aliens, 67 to the player).

## 10. Original bugs and quirks (all must stay)

1. Opcodes 182 and 183 skip their offset table with `for (...) dptr = ...; xcmdptr += 4;`: the increment is
   outside the loop (`tr_alcmd.c:1668-1677, 1689-1691`). 182 always jumps to table entry 1, and both skip just four bytes and can leave the
   stream misaligned when the variable is out of range. Inferred cause is a two-statement macro used as a loop body.
2. BLU offsets: the "left" axis is (-sin, -cos), perpendicular to the heading (cos, sin) only at multiples of 90
   degrees (`GenerateBLUPos`, `alien_floor_blu`, opcodes 80, 105, 113, 235, 248). Formation and opcode 43 use the
   correct (sin, -cos).
3. Opcode 196 ends with `return` (`tr_alcmd.c:2990`): the rest of the state does not run in that frame.
4. Order selector 8 reads no name, but `give_order` still compares one (`tr_alcmd.c:57, 641`): the name left in
   `whoname` by an earlier opcode of the same call, or an uninitialised pointer.
5. `setup_alien_draw` tests `vpnz` against 360 and 0 but corrects `vpn` (`tr_alien.c:510-513`).
6. `alien_object_center` adds vertex 0 twice and divides by the vertex count (`tr_alops.c:1141-1151`).
7. `move_home_stuck_fix` loops `pass = 0, 2`; the `pass == 1` formula is never used (`tr_alcmd.c:3123`).
   `alien_cyl_bsp_coll` ignores its cylinder and is a plain ray test (`tr_alcmd.c:3046`).
8. Spawn results are used without a NULL test: opcodes 149, 161, 206 (`tr_alcmd.c:2008, 2028, 2162`), the tooth
   (`tr_alien.c:1629`), the plane (`tr_alien.c:2278`). An empty pool then writes through NULL.
9. `airstrike_anim` returns early when the model or a record is missing, after it has faded the screen, paused the
   sounds and changed the projection (`strikean.c:57-70`).
10. Unset values: opcode 181 `hp` and `maximum` for modes other than 0 and 1; `angle_to_me_alien` `z` for options
    other than 0 and 1; opcode 129 does not read its part list for modes above 2. BSP group opcodes index with
    `(group - 1) % 16`; group 0 gives -1 (`tr_alcmd.c:2072, 2413, 2518, 2527, 2537`).
11. `ALIEN_BlowPartOff` allocates 36 bytes per vertex where 12 are used (`tr_alcmd.c:3560`). Debris models live
    255 player-arena passes of `clear_dead_aliens` (`tr_alien.c:1239`, `tr_alops.c:862-868`).
12. Opcode 49 repeats its state change for each iteration left once no chain link remains; with a gosub tag every
    repeat pushes a frame (`tr_alcmd.c:1629-1646`).

13. A second-arena collision sets `newarena`, yet `BSP_RegisterHit` receives the original room with the other room's triangle (tr_alops.c:989-1007). A group can therefore address the wrong arena's tables (inferred).

## 11. Special handlers before the interpreter

- `handle_door_alien` (tr_alien.c:1056-1129) requests transfer toward the player. A transfer swaps the far arena and turns the door 180 degrees (997-1005). Inside the trigger sphere, mask 0x43 inhibits opening. Outside, 0x2c inhibits closing.
- Opening (2) shows the far arena. Closing (4) starts the reverse transition. Missing or completed animation changes these phases to open (1) or closed (8), plays the completion sound and, on close, calls `show_arena(0)`. Bit 0x10 hides the fully open actor. The part masks depend on closed state, bit 0x40 and visibility bit 1.
- `handle_pendulum_alien` (1138-1186) integrates speed and pitch in smoothed ticks, placing the bob from the old angle. On reversal it adjusts the target plane toward the player by up to 15 degrees, then turns at 10 degrees/s.
- `handle_cow_alien` (2398-2432) applies touch damage of 1000 to actors and 10 to the player until bit 32 is set. In flight it approaches the target by up to 50 units/s on each horizontal axis. Floor contact sets bit 32 and counts down seconds to `destroy_alien1`.
