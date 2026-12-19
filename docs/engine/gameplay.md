# Gameplay: the player, weapons, pickups, the special modes and sound

Sources: `src/main/tr_damp.c`, `tr_bull.c`, `tr_pick.c`, `muse5.c`, `endlev.c`, `stream.c`, `fall_3d.c`, `3d_sound.c`, `soundset.c` and their headers. Line numbers are those of `src/`. Member names of the player record are the new ones (`src/include/traverse.h:237-323`). Statements marked *inferred* are conclusions, not text of the code.
Bare line references in player sections refer to tr_damp.c, weapon sections to tr_bull.c. Player aliases at +148, +1b4 and +268 share storage (`traverse.h:275,285,304`).
## 1. Modes and entry points
`main.c:158-209` runs one mode per frame. A level is: free fall (`ModeFreefall` 2) -> traversal (`ModeTraversal` 3) -> stream (`ModeStream` 5) -> statistics -> next level. Levels 0 to 4 have a free fall and a stream; level 5 has neither (`main.c:183`, `main.c:195-200`). `level_index >= 4` marks the last free fall and stream (`fall_3d.c:116`, `stream.c:48`).

| Mode | Init / per frame / exit | Ends when |
|---|---|---|
| Free fall | `FALL3D_Init` / `FALL3D_Action` / `FALL3D_UnInit` | returns 1: `fall.time > 33` s, or dead and faded out |
| Traversal | `traversal_init` / `traversal_action` / `traversal_finit` | `endlev.finished` (set by `ENDLEV_HandleDamp`) |
| Cutscene | inside traversal: `damp_loc.muse_action != 0` makes `traversal_action` call `muse_action` only (`traverse.c:2992`) | script command clears it |
| Stream | `STREAM_init` / `STREAM_action` / `STREAM_finit` | returns 1 when the palette fade-out completes |

Order inside `traversal_action` (`traverse.c:2985-3193`): game timer and `run_timers` (song fades, alarm timers); scope entry steps (`snipergo` 1->2->3); one step of background loading (materials, else corridor, else song); **`tmove_damp`**; player box (x, y +-1.25, height 4.25); `tfire_gun` (chain gun); aliens of both arenas, which also moves the three bullets (`tr_alien.c:971`); arena
scripts; pending teleport; `check_connect` (arena change); hotspots; `calc_camera`; `ENDLEV_Run`; chunks and fans; `draw_view` per eye (sky, arenas, bullet views pass 0, `draw_pickups`, bullet views pass 1, scope overlay, status); `trav_damp_collide` (platform under the player); `SOUND_Process`; shake, palette flash, `end_frame`; flash decay; `gametimer++`; a teleport request of -1 starts
`ENDLEV_Init`.

The player's animation is advanced in `draw_damp`, the draw callback of the player sprite (`tr_damp.c:73`), not in `tmove_damp`. Game events hang on animation frames there: `activate_pickup` at frame 8 of the throw (`:415`), the climb displacement (`:179-189`), `snipergo = 1` (`:361`), `flight = 1` after take-off (`:91`). The sprite is not queued while the scope is up or a mount hides the player
(`traverse.c:459-460`), so the animation stands still then.

## 2. Units and conventions
- World: x, y horizontal, z up (gravity subtracts from `zvel`). Heading `vpn` in degrees, 0 = +x, counter-clockwise: forward is `(cos vpn, sin vpn)`, right is `(sin vpn, -cos vpn)`
  (`tr_damp.c:1274-1283`). A positive `turn` lowers `vpn`. Camera yaw is `90 - vpn`. Pitch (`lookud`, `VIEW.vpn_zang`, bullet `vpnz`): negative looks up; a bullet moves `z -= speed * sin(vpnz)`
  (`tr_bull.c:497`).
- Time: a tick is 1/30 s. `TICKS` = whole ticks of this frame (int), `DT` = smoothed ticks per frame, `SECONDS` = frame time in seconds (`tr_damp.h:60-62`). Counters named `*_ticks`, `timer`, `death_timer`
  count ticks; `gametimer` and `bullet_hyst` count traversal frames and target draws respectively.
- Speeds: `forward`, `side` in units per tick and `turn` in degrees per tick (multiplied by `DT`); `zvel` and `slide_velocity` in units per second (multiplied by `SECONDS`); bullets in units per
  second.
- Screen: logical view 600 x 360, centre (300, 180); scope view 384 x 280 (`muse5.c:309`). Frames are 16 bit (`stream.c:1524-1529`, `fall_3d.c:2394`); game graphics are 8-bit indices through a
  768-byte RGB palette.
- Sound: volume 0..32767, pan -32767..32767, frequency in Hz.
- `collis.flags`: 1 = standing (set on landing, `tr_damp.c:2031`), 2 = an alien platform is under the player and `collis.alplatheight` is valid (`traverse.c:2903`, `:2920`).
- `draw_flags` (state of a mount): 0x10000 droid, 0x20000 snowboard, 0x40000 bomber (`tr_damp.h:92-94`), 0x8000 board on ground, 0x1 damage goes to the mount (`tr_damp.c:2070`), 0x2 chain gun allowed
  (`traverse.c:1728`), 0x20 player sprite hidden (`traverse.c:460`). Bits 0x8 and 0x10 are set for droid and bomber; their readers are outside this area.
- Triangle `extra.flags`: 4 slippery, 0x10 taken by the end-of-level whirl, 0x20 not a blast target, bits 24-31 destructible group number + 1 (`tr_damp.c:981`, `endlev.c:189`, `:261`,
  `tr_bull.c:812-813`).
- Alien `hitpts >= 65000` means indestructible (`tr_bull.c:466`, `:754`, `tr_damp.c:2071`).

## 3. The player record `damp_loc` (type `Damp`, 724 bytes)
One object, cleared by one memset and saved whole. Several actor pointers have an `_id` twin for the save game.

| Group | Members | Meaning |
|---|---|---|
| Position | `pos`, `lastloc`, `tloc`, `vpn`, `bbox` | feet position; position of the previous frame (sweep tests, `tr_pick.c:99`); projected position; heading; world box |
| Arenas | `arena`, `arenashow`, `arenashowon`, `oldarena`, `oldarenashow`, `current_arena` | arena the player is in; selected neighbour and its show switch, previous pair, main arena owning the overlay |
| Sprite | `cursor_x`, `cursor_y`, `sprite_scale`, `active`, `pivot_distance`, `pivot_height` | screen position of the sprite; pixels per world unit; vertical sprite offset (-101, or `sprite_scale * pivot_height + 29` entering the scope, `tr_damp.c:359`, `:494`); camera pivot (8 / 4.5, scope 0 / 4) |
| Inertia | `forward`, `side`, `turn`, `zoom_speed`, `lookud` | per mode, see below; look pitch |
| Switches | `gravity`, `enable_control`, `enemies`, `firing`, `sturbo` | gravity on; collide with the world (`tr_damp.c:519`); aliens run; chain gun held; turbo latch |
| Platform | `collis` {`flags`, `alplatheight`, `platlockheight`, `alplat`, `alplatobj`}, `alienplat`, `platform_mask`, `platlocked`, `aliencoll`, `standface`, `standplane` | platform found under the player this frame; platform stood on, its part mask, lock to it (alien flag 0x800000); alien touched this frame; floor triangle and plane |
| Air | `zvel`, `hang`, `chuting`, `falling`, `jumping`, `hold`, `landing`, `jump_lock`, `newturnhyst`, `flight` | section 6 |
| Animation | `anim`, `animlast`, `animframe`, `run_frame`, `animpri`, `animdir`, `fwdbck` | section 5 |
| Scope | `sniper`, `snipergo`, `enemylock`, `lockalien`, `lock_offset`, `lock_scale`, `bullet_hyst`, `scope_scale_x/y`, `fadedout`, `airstrike`, `airstriketarget` | section 7 |
| Shake, flash | `shakesize`, `shake_lx[2]`, `shake_ly[2]`, `sshakex`, `sshakey`, `flashlut`, `flashlutlast`, `hurtlut`, `hurtlutlast` | shake amplitude, the last two view offsets, scope offset; white and red palette flash 0..255 and the values last sent |
| Health | `hurtmeter`, `indestructible`, `death_timer`, `alienhealth`, `alienhealth_timer` | section 9; enemy health bar |
| Slide | `sliding`, `wind_zone`, `slide_velocity[2]`, `slide_limit`, `slide_normal`, `push_x`, `push_y` | section 8; knock-back velocity |
| Mount, items | `controlalien`, `draw_flags`, `targetvpn`, `brun_bombs`, `brun_bomb_timer`, `decoy`, `wmib`, `activepowerup`, `teeth_in_flight`, `debris_list` | section 8 and 10 |
| Songs, loading | `song_a`, `song_b`, `song_volume`, `previous_song_*`, `song_loading`, `song_overlay`, `music`, `ambient`, `ovsounds[16]`, `mat_loading`, `corr_loading`, `palette_count` | section 15 |
| Level | `vars[4]`, `varflags`, `level_ending`, `teleport`, `muse_action`, `alerting`, `exit_alarm_ticks` | script variables; whirl running; pending teleport (`newarena` NULL none, -1 end the level); cutscene code |
| Statistics | `stats` {`num_cg_shots`, `num_cg_hits`, `num_sg_shots`, `num_sg_hits`, `numheadkills`, `naliens`, `nkills`}, `cheats_used`, `gametimer`, `idle`, `tracking`, `view_active` | chain gun ticks fired / on target, sniper rounds fired / hit, head shots, aliens created / killed; frame counter; `view_active` draws the player's box |

The four inertia words change meaning with the mode: walking `forward`, `side` (units/tick), `turn` (deg/tick); scope `turn` = sidestep speed, `side` = yaw rate, `forward` = pitch rate, `zoom_speed` = zoom rate (`tr_damp.c:989-1036`); bomber `forward`, `side` = sight position in pixels, `turn`, `zoom_speed` = its velocity (`:2559-2570`); end of level `forward` = orbit rate, `turn` = climb speed
(`endlev.c:466-471`).

## 4. `tmove_damp` (`tr_damp.c:614`)
1. Clear `aliencoll`, `fwdbck`, the roll flag. In `flight`, run `ENDLEV_HandleDamp` and return.
2. Clear the requested animation. Looping animations (600, 601, 300, 400, 500) drop their priority to 0.
3. Controls by state: mount released (leave it) or steered (`DAMP_ControlAlertDroid`, `DAMP_ControlSnowBoard`, `DAMP_ControlBomber`); scope (`DAMP_SniperControls`); locked animation `anim >= 800`
   (knock-back push, sliding, jumping, looking only); else `DAMP_StandardControls`, then mounting: an alive touched alien with flag 0x02000000 becomes `controlalien`; the model name selects the kind
   ("XD", "XD2" droid; "XSNOWB" board; "X_STRIKE", "XE" bomber).
4. Roll (`VIEW.vup_ang`) returns to 0 unless a handler set it.
5. `damp_debug_keys`, then `input_read_axes`: the handlers of step 3 used the `control` values of the previous frame.
6. Death: with health 0 the controls are zeroed and `death_timer` runs from 240 ticks (30 faster per frame once below 210 and no longer falling).
7. `DAMP_HandlePickups`. Idle choice: animation 100, or 101 with 5 % chance per frame.
8. Death fade (`anim == 1002` or timer at 1): `hurtlut` +100 per second; above 255: `player.deaths++`, save LASTGAME.SAV, leave the level. Otherwise the hurt reaction of section 9.
9. The requested animation replaces the current one if its priority is higher (`:857`).
10. Locked on a platform: x, y follow it. `level_ending`: force animation 1000, then `flight` once off the ground.

Input consumed (`ControlData`, `control_data.h`): `move_*`, `turn_*`, `sidestep_*`, `jump`, `fire`, `sniper`, `lookup`, `lookdown`, `itemuse`, `itemnext`, `itemprev`, `item0..9`, and the per-mode axes `sniper_*`, `slide_*`, `droid_*`, `snow_*`, `bomber_*`, `endlev_*`, `fall_*`, `stream_*`. Mouse deltas are read directly in the scope and the bomber (`tr_damp.c:1013`, `:2559`).

### Walking physics (`DAMP_StandardControls`, `:1201`)
| Quantity | Value | Where |
|---|---|---|
| Speed limit walk / turbo | 20/30, 40/30 units per tick | `control.c:61-63` |
| Acceleration walk / turbo | 40/900, 80/900 per tick^2, times `accmod` | `control.c:60-62` |
| `accmod`, `decmod` | floor 1, 1; slippery face 0.5, 0.1; no floor 0.75, 0.75 | `:1209-1216` |
| Friction | `decmod` x 4/45 per tick^2, doubled above 2/3 units per tick | `:1255`, `DAMP_LoseInertia2` |
| Turn | limit 4 (turbo 6) deg per tick; decay 0.55, 1.6 above 4 | `control.c:206-210`, `:1259` |
| Reversal | an input against the motion replaces the velocity by one step | `DAMP_AddToInertia` `:1408` |
| Roll | +-0.25 deg per tick to +-10 while moving and turning; back at 0.35 x angle, 0.05..2.5 per tick | `:1241-1252`, `:755-769` |
| Slopes | walking down a floor with `C > 0.25`: `zvel = min(zvel, -(delta . normal_xy) / SECONDS)` | `:1749-1765` |
| Collision | `push_damp`: swept box using ground_radius or air_radius, four slides locally and a zero-slide retry on a miss in a shown, ready neighbour while unmounted, then alien parts | `:500-608` |

`newturnhyst` blocks turning while it is 1 or 2 until the turn input changes sign (`:1222-1234`). The droid repeats these tests (2162-2167). The board can leave these values through its tick counter (`:2248`). The standard path just clears a leftover.

## 5. Animations
`anim` is a number, its priority is `anim / 100` (`:1630`). Handlers write `next_damp_anim` and `next_damp_animpri`; one-shot animations set `animpri = 0` when they end, in `draw_damp`.

| Id | Sprites | Use | Id | Sprites | Use |
|---|---|---|---|---|---|
| 100, 101 | K_STILL, K_IDLE | stand, idle | 803 | K_STILL | enter scope |
| 200 | K_LAND | landing | 804 | K_LOOKU/D | look up, down |
| 201, 801 | K_SURF, K_SURFJ | snowboard, board jump | 805 | K_SPWEP | throw item (frame 8) |
| 300 | K_SHOT | fire standing | 806 | K_CRASHL | crash landing |
| 400 | K_TRN45 | turn; frame = heading | 807-810 | K_SLIP, K_SLIDE, K_FSLIDE, K_BSLIDE | slide start, slide, faster, braking |
| 500 | K_SIDE | sidestep | 900 | K_STILL | leave scope |
| 600, 601 | K_RUN, K_RUNFIR | run, run firing | 901 | K_BANG + K_BFLIP | knock-back |
| 700, 701 | K_FALL, K_CHUTE(C) | fall, parachute | 1002 | K_BANG | death |
| 702, 703 | K_JUMP, K_RJMP | jump, running jump | 1000, 1001 | K_TAKEOF, K_FLOATC | end of level |
| 800 | K_HANG | climb a ledge | | | |

The sprite sets are `Animation` blocks {frame count, offsets} from the traverse BNI; the six slide and board sets come from the level sound bank (`read_damp_anims`, `:935-966`). Run frames advance with speed (`damp_run_anim_frame`); footsteps play on frames 0 and 13 (4 and 17 when firing), alternating two sample pairs (`:99-104`).

## 6. Air states
- **Jump** (`DAMP_HandleJumping`, `:1690`): on the ground with `landing == 0`, `control.jump` sets `zvel = 40`, `jumping = 1`, `hold = 6`, `landing = jump_lock = 1`, animation 703 if moving (`fwdbck`)
  else 702. While the key is held `hold` counts down; releasing early subtracts `hold * 20 / 6` from `zvel`. `landing` forces a key release between jumps. `jumping` clears when the animation is no
  longer 702 or 703.
- **Falling**: `falling` starts when `zvel < -16` and then counts ticks; it clears on the ground or when rising. Running forward wears it down to 20 (`:1302-1306`). While set, the animation is 700.
- **Parachute**: `falling` and jump held and not `wind_zone`: `chuting = 1`, animation 701. `chuting` is recomputed every frame. A fan (`FAN_Check`) also sets it and replaces `zvel` (`:1971-1981`).
- **Gravity** (`DAMP_ApplyGravity`, `:1928`): 64 units/s^2, terminal -250; with the parachute 64/3 and, below -8, +256 back to -8. While rising it integrates per tick, otherwise per frame. Rising is
  capped at 40 outside locked animations and mounts. The vertical `push_damp` returns the floor triangle (`standface`).
- **Landing**: `zvel < -100` outside a wind zone gives animation 806 and `hurt_damp2(10)`; else `zvel = 0`. A move shorter than `0.35 * SECONDS` is undone (no creep). Hitting a ceiling zeroes `zvel`.
  With `collis.flags & 2` the player lands on the alien platform at `alplatheight` instead. Below `arena->bounds[0].z - 50` health becomes 0.
- **Hang** (`DAMP_CheckHang`, `:1771`): moving forward, `zvel <= -0.25`: probe 1 to 3 units ahead at height 4.604 (6.5 x 17/24) between `lastloc` and `pos` for a floor polygon with `|C| >= 0.85`; find
  the crossed edge; the edge must face within 30 degrees and the space above must be free. Then `hang = 2`, heading snaps to the edge, animation 800. Gravity is off while `hang` is set. `draw_damp`
  moves the player along `climb_height`/`climb_offset` (16 steps, two frames each) and clears `hang` at the end.

## 7. Scope (sniper mode)
`control.sniper` on the ground (not on a conveyor) sets `sniper`, `snipergo = 0`, animation 803. `draw_damp` plays the sound, moves the pivot and sets `snipergo = 1` with the conic sound space; `traversal_action` then presents the scope frame (2) and fades in (3). In the scope: sidestep only, yaw and pitch from keys or mouse scaled by `VIEW.width / 2.4`, pitch +-50; zoom changes `VIEW.width`
between 1 and 0.25 (down to a quarter of `lock_scale` if that is smaller and an alien is locked, `:1066-1104`). `enemylock`/`lockalien` are set by the alien draw when a box crosses the scope centre (`tr_alien.c:580-590`). Fire needs `bullet_hyst >= 5` and `player.load_time == 0`. Leaving: the key, a conveyor, a fall (`zvel < -30` or rising while off the ground), damage, or `sniper_forceout`
(`:37`).

## 8. Sliding and mounts
**Sliding** (`sliding_init` from a script inside a type 9 hotspot, `tr_alcmd.c:2832-2841`; `DAMP_HandleSliding` `:1546`): the floor normal is low-pass filtered into `slide_normal`; the slope (normal x
10) accelerates `slide_velocity` by slope^2 per second (dead zone 0.1 in x, 0.01 in y, friction 2 inside it); heading follows the velocity. Speed is capped by `slide_limit` (50; lean forward raises it
to 80, braking lowers it to 15). A blocked move averages heading and speed with what was achieved. Gravity is 128. Sliding ends after 20 ticks without floor, 15 ticks after an arena change (`sliding = -15`), or on flat ground at rest (animation 901).

**Droid** (`DAMP_ControlAlertDroid`, tr_damp.c:2143): walks like the player at reduced rates, heading in `targetvpn`; fire raises the alarm (`alerting = 10`). Leaving throws the player up (`zvel = 40`, animation 703).

**Bomber** (`DAMP_ControlBomber`, tr_damp.c:2538): the view drops from 50 to 0 over two seconds; the sight (`forward`, `side`) moves within 128..472 x 64..296; a bomb ("XBN_BOMB", thrown-item kind 129) is released per trigger pull, 10 in
stock, one back per second. The flight time is `sqrt(2 h / g)` to the traced point, 2.5 s without a hit. Damage to the bomber (kept at 10000 hit points) is passed to the player.

**Snowboard** (`DAMP_ControlSnowBoard`, `:2223`; the original heading on a path step without advance remains unresolved, see 2228-2229 for the source fallback). Per frame: steering angle (`pathangle` of the board alien, +-30 deg, ramped over the
first 15 ticks on ground, back to 0 at 3 deg per tick); on ground `side = steer * (-25/30) * forward / 80` and `forward` moves toward 2.5 (accelerate), 35/30 (brake) or 1.5; two `push_damp` calls;
slope following; `DAMP_ApplyGravity`; ground probes 4 units before and behind the board give the pitch `vpnz` (90 deg/s, +-45); the slope adds `-sin(vpnz) * 2/30` per tick to `forward` within
35/30..80/30; jump `zvel = 28.5` (not in arena "CMEAT_1" at y >= 2131); sounds SKI, SKILAND, SKITURN. **Path following**: from `pathidx` step along the path by 1.0 while the horizontal distance to
the player falls, then by 0.2; if the index advanced, the heading wanted is the direction from the old to the new path point, and a player moving less than 0.5 units per tick is pushed 2 units toward
the old point. `targetvpn` turns toward that heading at 40/30 deg per tick (more or less with the steering angle; 0.4 in the air), the board alien takes position, heading + steering and the camera
rolls with its tilt. Touched aliens are destroyed and cost 5 health.

## 9. Damage and health
`player.health`: 100 normally, 150 after SW_H150 or the stream's apple. `hurt_damp` and `hurt_kurt` (same body, `:2047`, `:2083`): ignored while `indestructible > 0`, in animations 806, 901, 1002 or
dying. Damage x 2/3 (minimum 1) on easy, x 2 on hard. Red flash `hurtlut += 25 x damage`, clamped 75..180. With a mount and `draw_flags & 1` the mount loses the points; else `health -= damage` and
`hurtmeter += damage`. `hurt_damp2` skips the immunity test (falls, bomber). When `hurtmeter >= 5` and the player is not hanging or mounted: in the air only if ground is within 13 units (then `zvel <= -64`); leave the scope; animation 901 (or 1002 dead); `hurtmeter = 0`, `indestructible = 3` s. `hurtmeter` decays 2 per second (`:812-856`).

## 10. Weapons
**Chain gun** (`tfire_gun`, `traverse.c:1720`): 1 point per tick to the best target in front; 6 per tick while `player.bullets[0]` (super chain gun ticks) lasts.

**Sniper rounds** (`create_bullet`, `tr_bull.c:199`): `player.bullets_loaded` selects the type, `bullets[1..5]` are the stocks, the magazine holds 3 (`nbullets_loaded`). A shot adds 1 to `load_time`
(3 when the magazine empties); `load_time` runs down at 4 per second and reloads one round per step (`traverse.c:4120-4143`).

| Loaded | Model | Motion | Speed, life | Effect |
|---|---|---|---|---|
| 0 | default | straight | 1100 /s, 75 ticks | 8 points |
| 1 | SW_HOME | homing | 400 /s, 240 ticks | 8 points |
| 2 | SW_SGREN | straight | 1100 /s, 75 ticks | blast 150, radius 25 |
| 3 | SW_HGREN | homing | 400 /s, 240 ticks | blast 150, radius 25 |
| 4 | SW_LGREN mortar | ballistic | 150 /s by pitch, 450 ticks | blast 150, radius 50 |
| 5 | (air strike) | none | | `GenerateBonesAirstrike` when a target has 1000 clear vertical units, no active powerup and no player.air_strike latch (tr_bull.c:205-214,854-869) |

There are three bullet slots (`bullets[3]`), each with its own camera window (140 x 70 at (72,10), (228,0), (384,10)). States: 1 flying, 2 killed its target, 3 hit a target, 4 hit a wall or expired, 5
exploded; `timer` is the remaining flight or camera time, `timer2` the time the window stays. Homing starts after 7 ticks: yaw accelerates at 540 deg/s^2 to 270 deg/s, pitch at 120 deg/s, speed moves
to 250 (100 when more than 35 deg off) (`BulletTurn`, `:533`); it aims at a part named "HEAD" if there is one. Mortar: drag 60 and gravity 32 units/s^2, terminal -220; a bounce removes 1.75 x the
normal speed (1.05 horizontal, 1.25 vertical when the wall says so); fans act on it; a script can put it on a path (`mortar_path`).

`damage_area(centre, strength, radius, score, direct, flags, type)` (`:691`): flag 2 aliens (linear fall-off, blocked by walls, per part for multi-part aliens), flag 1 the player (only within half the
radius, at most 15 before skill scaling, `hurtmeter` doubled), flag 4 destructible wall groups. A grenade calls it with the strength for aliens and walls and half of it for the player.

**Thrown items** (`activate_pickup`, `tr_pick.c:290`): a clone of the item model starts at the player, 25 units/s forward (bomb 75), 15 up. Its `pickup.kind` selects the behaviour in
`tr_alien.c:1666-1688`: 1 decoy ("holodamp"; `damp_loc.decoy` makes aliens target it, `tr_alcmd.c:499`), 2 World's Most Interesting Bomb (`damp_loc.wmib`; aliens gather, `itemuse` detonates: 450 /
radius 80), 3 twister, 4 thumper, 5 hand grenade (150 / 40), 7 World's Smallest Nuclear Explosion (changes the state of door aliens within 50, *inferred* opens them; 200 / 60), 8 seal, 9 bone.
`activepowerup` is set while one is active and blocks a second throw except decoy, seal and bone (`tr_damp.c:1311-1315`).

## 11. Pickups (`tr_pick.c`)
A pickup is an alien with flag 0x200000 whose box (grown by 1, 5 below) the player's move crosses. The model name decides. Placement is by the level's alien lists and scripts; in free fall by the list `FALLPU_n`.

| Kind | Names | Effect |
|---|---|---|
| Inventory (5 slots) | SW_DUMMY, SW_INTER, SW_TWIST, SW_THUMP, SW_HBOMB, SW_GATT, SW_KEY, SW_SEAL, SW_SBONE | types 1..9; SW_HBOMB stacks 5 / 3 / 1 by skill (1 in arena "DANT_2"); SW_GATT adds 400 / 200 / 100 ticks to `bullets[0]` |
| Ammunition | SW_HOME 8, SW_SGREN 3, SW_HGREN 3, SW_LGREN 8, SW_BONES 1 | added to `bullets[1..5]`, halved on hard when more than 1; selects that ammunition |
| Health | SW_H01 +1, SW_H25 +10, SW_H50 +50 (each up to 100), SW_H100 raises to at least 100, SW_H150 to at least 150 | |
| Other | SW_EWJ, BONEFLC | a cow falls on the best alien within 600 in front; bone sound only during traversal (470-476) |

The collected alien gets flags 0x41000 and 30 ticks to disappear (tr_pick.c:109-160). The icon flies to its slot (32 + 48 n, 328). The PICKUPS ABB starts with 32-bit offsets relative to the block, indexed by item type (247-279,366).

## 12. End of level (`endlev.c`)
`ENDLEV_Init(centre)`: sets `level_ending`, frees the aliens, allocates `4 x ntri` `EndPoly` and `ntri` `EndPolyRec` in one block (fewer if memory is short), and sorts the current arena's eligible triangles and those of a shown neighbour when materials are ready (112,126-160) by
their highest z, top first. Per frame `ENDLEV_Run` activates 0 to 7 triangles: the original is hidden (flags 0x30) and an `EndPoly` copy runs a state function: `ENDPOLY_Check4Split` (halve at the longest edge
while the squared cross product exceeds 100000) -> `delayPoly` (0 to 6.5 ticks) -> `ENDPOLY_Rise` (z speed +0.025 per tick^2, rotation about the centre up to 2.5 deg, tumbling with one of 8 random
matrices) until it has risen `maxmovedht` (500 plus the player's climb). `ENDLEV_PlacePolys` hangs the polygons into the BSP for drawing. The player (`ENDLEV_HandleDamp`) orbits and climbs, steerable
on screen; above climb speed 3 the view pitches up, then the screen fades to white and `endlev.finished = 1`.

## 13. Stream (`stream.c`)
In `STREAM_init` (stream.c:34-136) STREAM.MTI and STREAM.BNI supply materials, palette, background, sprites, models and animations. The level reset rebuilds the pool. `STREAM_finit` (465-493) releases models, clones and wind before level memory resets.

A tunnel of 32 ring-buffered layers 10 units apart, 16 points each. `STREAM_AddLayer` turns the next layer by the angles `del`, `dtw`, `daz` (random walk, x 0.8 above `maxdangles`), jitters the radius
by +-10 % and stores two wall planes per segment. Kurt flies at 6 layers per second; when he passes a layer `currentviewdepth` advances and a layer is added. He steers within +-45 deg; touching a wall
plane (distance below 1.5) pushes him back, slows him to no less than 4.5 and costs health. Objects are aliens from a 400-entry pool, kept per layer: light blobs, Gunter (last stream), the planet, the
150-health apple (first 16 layers ahead, slower than Kurt), Bones.

| Skill | `maxdangles` | `maxradius` | `minradius` | Wall hit |
|---|---|---|---|---|
| 0 | L + 6 | 17 - L/2 | 10 - L/2 | 2 |
| 1 | L + 8 | 17 - L | 10 - L/2 | 2 or 3 |
| 2 | L + 10 | 13 - L/2 | 10 - L/2 | 4 or 6 |

(L = `level_index`, integer halves.) There is no score. Health never falls below 1 except in the last stream, where 0 ends the game. Bones rescues Kurt past layer 177 or as soon as health is 1; the last stream starts fading at creation depth >= 186 inside the same depth/health gate (stream.c:505-530). Walls are flat-shaded from a 64-colour ramp in 6 transparency levels by distance.

## 14. Free fall (`fall_3d.c`)
Five seconds of intro, then 33 seconds: Kurt falls at 200/3 units/s from z 5270 inside x +-1000/17, y +-600/17. A radar beam (a cone rebuilt each frame from four hexagon rings) sweeps between random
points, pickups and the player at `radarspeed`; within 15 units of Kurt it locks, adds `missilesperradar` (+0 or 1) missiles and retracts; the next radar comes after `radargap` + 0..63 ticks. A
missile rises for 60 ticks, then homes at 250 units/s on Kurt plus a random offset of `missileaimoffset`; a hit costs 4 (easy), 4..11 (normal), 8..22 (hard). Pickups fall from above, open a parachute
and are collected on contact. After 30 s the controls stop, at 33 s the mode ends.

| Skill | `radarspeed` / (2000/17) | `missileaimoffset` | `missilesperradar` | `missilegap` | `radargap` |
|---|---|---|---|---|---|
| 0 | 1 + 0.1 L | 7.5 - L | 2 + L/5 | 32 - L | 63 - 3 L |
| 1 | 1 + 0.2 L | 6.5 - L | 2 + L/3 | 32 - 3 L | 63 - 7 L |
| 2 | 1 + L/3 | 5.5 - L | 2 + L/2 | 32 - 5 L | 63 - 9 L |

FALL3D_Init (fall_3d.c:107-242) loads FALL3D_n.MTI, FALL3D.BNI and FALL3D.SNI. FALLPU_n has 12-byte names until a slot starts with zero. The game consumes them backwards, with 31-158 ticks between spawns (721-727). Difficulty divisions for missile counts truncate.
Objects are aliens from the same 400-entry pool in one list headed by `fall.kurt`; several `alien_data` members are reused (`arena` = missile trail, `script` = parachute model, `context` = pickup name). `FALL3D_LoseAlien` releases clones and returns the slot to the free list. `FALL3D_UnInit` ends the mode and resets level memory (324-383).

## 15. Sound
**Voices and samples** (`3d_sound.c`): 64 voices (`s3d`) on an active and a free ring, 128 samples (`ssam`) on two lists, all inside `sound_mode`. There are no priorities: with no free voice the sound
is dropped (`SOUND_GetSound`, `:360`). `...Dup` starts another voice, `...One` stops or reuses the voice of that sample. A stopped voice returns to the free ring only after the mixer's callback set
FINISHED and `SOUND_Process` saw it.

Voice flags: 1 full volume, 2 attenuate, 4 pan, 8 Doppler, 0x100 position once then fixed, 0x10000 own position, 0x20000 follow `ownerpos`, 0x40000 offset in the owner's matrix, 0x20000000 paused,
0x40000000 finished, 0x80000000 stopped. Sample flags: 1 loop, 2 music (volume scaled by the music setting instead of the effects setting).

**Sphere space** (`SOUND_ProcessSound`, `:462`), per voice and frame, with the position in listener space `q`: volume full within 20 units, linear to 0 at 250; Doppler factor `1 + (lastdist - dist) x 30 / (DT x 1100)` clamped 0.25..3; pan `(q.z r[8] - q.x r[9]) x 32767` on the normalised `q` (r = the camera matrix). **Conic space** (scope, `:529`): no pan; silent behind the view; gain `min(1, 300 / zoom / |z|) x (1.3 - r / |z|)`, where r is the off-axis distance less 2 units, scaled by the zoom.

**Sound sets** (`soundset.c`, files `.SNI` / `.SNO`): 16-byte header, `int count`, then entries {`char name[12]`; `u16 flags`; `u16 volume`; `int offset`; `int size`}; offsets from the bank body
(streamed file: after a leading 4-byte size). An entry is a complete WAV image (fmt chunk of 16 or 18 bytes, optional fact chunk). Flag 0x8000 marks a non-audio record (the board and slide sprite
sets). Banks: menu (MDKSOUND.SNI, own allocation), traverse (TRAVERSE.SNI; FALL3D.SNI in free fall), level (LEVELns.SNI), and the streamed overlay LEVELno.sni (alias tlevel.sno, traverse.c:1950-1951) that holds per-arena songs and corridor
geometry. `traverse_sounds` (`tr_sounds.h`) caches 38 sample handles by name; `damp_loc.ovsounds[16]` are the samples of the current arena overlay.

**Music**: an arena with flag 2 has its own pair (music, ambient), named by `cmdtab_get_arena_info`; all others use the pair of arena "C". `force_song_load` unloads the old overlay pair and starts
reading the new one into a 512000-byte buffer; `continue_song_load` reads one chunk per frame; when done the samples are registered and, if the player is in that arena, `play_arena_song` runs. It
moves the current pair to `previous_song_*` and starts the new one at volume 0; `run_timers` raises `song_volume` by 128 and lowers `previous_song_volume` by 256 per frame, stopping the old pair at
0. Returning to a track still fading out swaps the two volumes instead of restarting (`traverse.c:621-755`).

## 16. Original defects and oddities (all must stay: the bytes are the original's)
1. `soundset.c:7`: chunks are 63336 bytes when more than 65536 remain; 65536 was meant (*inferred*).
2. `endlev.c:111`: `rand() - 16834` for `rand() - 16384`; the tumble angles are not centred.
3. `fall_3d.c:1116-1118`: a missile's start angle is drawn in degrees and passed to `sin`/`cos` (radians).
4. `tr_bull.c:259`: among several lockable parts the homing round takes the one whose hit point is nearest to the world origin, not to the bullet (`sqrt(hit.x^2 + ...)` of a world position).
5. `BULLET_TraceTarget` (tr_bull.c:888-910) passes a mutable endpoint to `find_hit` (findhit.c:74-78). An alien hit shortens the subsequent BSP segment. A wall on that shortened segment wins, otherwise the shortened endpoint is the alien hit.
6. `tr_bull.c:813-814`, `muse5.c:521`: shifts by -1 or by 32, and `-1 >> n` on a signed int (the part mask is all ones, so it masks nothing).
7. `muse5.c:272-273`: the two smoothing lines weight old and new the opposite way (0.3/0.7 against 0.7/0.3).
8. `muse5.c:375-376` against `:502-503`: BOLT and BIGBOLT are moved in the Bones cutscene but not drawn.
9. `stream.c:199-201,218-220,237-239` builds the first transform using the zero scale from `STREAM_GetAlien` (268) before assigning 1.
10. `stream.c:595`: `stream.prof` is never set; `STREAM_HandleProf` and the PROFSHIP model are unused.
11. `stream.c:504`, `:591-592`: the frame stamp is an int compared with a short member; it differs for good after 32767 stream frames in one run of the program (the counter is never reset).
12. `stream.c:567`: `byte level = fadepalettein * 256.0` is 256 at exactly 1.0.
13. `endlev.c:221`, `:381`, `:494`, `traverse.c:626`, `:638`: polygons activated, whirl rotation, the player's orbit and the song fades advance per frame, not per tick; they run faster at higher frame
    rates.
14. `3d_sound.c:186`: `minfadedist` (the `distfade` argument, 50 or 200 at the call sites) is stored and never used.
15. `3d_sound.c:593-596`: in conic space a source exactly in the camera plane divides by zero.
16. `tr_pick.c:109-123`: an unknown pickup model ends the scan of the frame; `:262-287`: `pickupsvisible` is reset every frame outside the scope, so its countdown never hides the inventory.
17. `tr_pick.c:452`: the item named SW_H25 gives 10 points (`POWERUP_HEALTH10`).
18. `tr_damp.c:1529` against `:1510`: the slide dead zone is 0.1 in x and 0.01 in y (the PS1 locals `_0_1`, `_0_01` show both constants are original).
19. `tr_damp.c:2414`, `tr_pick.c:131`: behaviour keyed on the arena names "CMEAT_1" and "DANT_2".
20. `tr_damp.c:1060`, `traverse.c:2937`: the gap between sniper shots (`bullet_hyst >= 5`) counts calls of `draw_target`, that is frames, and two per frame in stereo (*inferred* from `draw_view`
    running per eye).
21. `tr_bull.c:644-648`: a fan in the player's arena quarters the mortar's horizontal speed, one in the neighbour arena does not.
22. `fall_3d.c:992`: animation flag 8 is set for `health < 0` only, after health was already tested `> 0`; a hit that lands exactly on 0 skips it. The health fade still runs (670-675).
23. `muse5.c:181`, `:131`: `muse5_do_flic` and `muse5_bones_free_end` have no caller; `muse5_command` repeats their bodies.


24. `corridor_overlay_load` (soundset.c:345-352) seeks back to a pending track's start and resets its destination, leaving the remaining byte count unchanged. Interrupting a partially read track could overwrite its prefix (inferred from 288-316).

## 17. Scripted cutscenes

`muse5_command` (muse5.c:188-206) receives opcode 131 arguments above 50 (tr_alcmd.c:917). Its command numbers and `muse_action` values differ.

| Command | Result |
|---|---|
| 51 | `muse5_plane` plays airstrike variant 1, anchors the camera to the caller, places the player and enters 71 (93-114). |
| 52, 55 | An active XBN starts 52 with camera state 0. At horizontal distance 12 state 1 follows at distance 12. Command 55 selects state 2, easing toward distance 25 and rising to z -2246 (117-128,229-274). |
| 61 | XGUNTAM starts 61 with a fixed view in state 11 (137-156,275-279). |
| 91, 93 | Use the caller as target from distinct fixed locations in state 12 (160-179,280-291). |
| 53, 92, 54, 81 | 53 and 92 clear the action. 54 returns unchanged. 81 calls `finish_init(1)`. |

`muse_action` (358-454) updates the countdown and returns for 81. At 61 or above it skips flags 0x201000 except in 91. Lower actions use the six names at 375-376. `muse_move_alien` runs commands, path, action, gravity, inertia and animation, saving position. Camera, chunks and fans precede per-eye sky, arena and HUD. Sound, shake, palette and timing follow.
