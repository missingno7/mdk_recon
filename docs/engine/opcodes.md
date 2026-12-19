# Alien script opcodes (`tcmd_alien`, `src/main/tr_alcmd.c`)

The switch at `tr_alcmd.c:527` implements 250 command bytes. Byte 255 ends a run before dispatch. Five values report errors. Grouped line numbers follow operand order.

**Names.** The names here are ours, chosen from what the code does. Hints from the
game's strings: 29 "CreateChain", 61 "Bullet", 89 "sfx", 112/173 "Teleport", 252/253 "Gosub". The PS1 symbols name
only the readers: `CmdGetStateFunc`, `CmdSetStateFunc`, `CmdSetStateElseFunc`, `CmdGetStr`, `CmdGetflixed`,
`CmdGetVarflixed`, `CmdGetCompare`, `CmdAngle0To360Range` (here the macros `GET_STATE`, `SET_STATE`, `ELSE_STATE`,
`READ_NAME`, `READ_SCALAR`, `READ_VALUE`, `READ_COMPARE`, `NORMALIZE_HEADING`).

**Operands**, in stream order, little-endian, unaligned:

| Code | Meaning |
|---|---|
| `b`, `sb` | unsigned, signed byte |
| `w`, `sw` | unsigned, signed 16-bit |
| `i` | 32-bit integer |
| `f` | 32-bit float |
| `p` | point: three floats x, y, z |
| `off` | 32-bit offset from `command_table`; zero becomes NULL only in readers such as READ_STATE_TARGET (341-345) |
| `str` | counted string: length byte, then that many bytes including the NUL (empty: one 0 byte) |
| `val` | value: `b`=3 then `f`; or `b` variable type (0 global, 1 arena, 2 own, other buddy) then `b` index 0..3 |
| `var` | variable or flag: `b` type, `b` index (flags: bit number, type 5 = door flag word) |
| `cmp` | comparison: `b` type (1 `<`, 2 `>`, 3-6 use tolerance 0.05, 7 inside inclusive, 8 outside including endpoints, see tr_alops.c:25-37), `f`, and a second `f` for 7 and 8 |
| `st` | state operand: `b` tag; 12 goto `off`; 0xfc gosub `off`; 0xfd return; 0xfe gosub `off` if true else gosub `off` |

"Test ... `st`" means: if the test is true, do what the state operand says; if false, continue (tag 0xfe: gosub the
second target). "Target" is the player, the decoy or the alternate target (see `aliens.md`, section 5); "player"
is always the real player. BLU = (back, left, up) relative to the alien. Flags are bits of `alien->flags`.

## Script control

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 1 | set_restart | | `cmdptr` = next command: later frames start the state here | 845 |
| 9 | stop_script | | `cmdptr = NULL`, depth 0, timer 0; return | 1001 |
| 12 | goto_random | `b` n, n x `off` | goto one of n targets (n <= 1: the first) | 833 |
| 252 | gosub_random | `b` n, n x `off` | gosub one of n targets | 835 |
| 253 | return | | return from gosub ("Gosub underflow" kills the script) | 837 |
| 94 | goto_weighted | `b` n, n x (`b` weight, `off`) | goto, probability by weight | 840 |
| 95 | gosub_weighted | `b` n, n x (`b` weight, `off`) | gosub, probability by weight | 842 |
| 125 | clear_gosubs | | depth = 0 | 844 |
| 64 | wait | `val` seconds | `pausetime` = value (0 becomes 0.00001), resume after this command; return | 846 |
| 154 | wait_anim_frame | `sw` frame | `cmdptr` = this opcode; return unless the animation is finished, or frame >= 0 and `iframeno >= frame`, or frame == -1 and the animation stands at its pause frame or has none | 952 |
| 182 | on_goto | `var`, `b` n, n x `off` | index = (int)variable. In range the code always reads target[1]; out of range skips 4 bytes only (bug 1) | 1663 |
| 183 | on_gosub | `var`, `b` n, n x `off` | gosub target[(int)variable] if in range; out of range skips 4 bytes only (bug 1) | 1680 |
| 255 | end | | end of this frame's run; `hitPart = 0` | 519 |
| 0, 7, 30, 141, 254 | (none) | | "Unknown command opcode", script stopped | 3007 |

## Tests

| Op | Name | Operands | Test | Line |
|---:|---|---|---|---:|
| 10 | if_followers | `str` model, `b` count, `st` | number of commandable aliens of the model in the arena (rank rules of `give_order`) == count | 1002 |
| 13 | if_debug_key | `st` | `script_trigger && cheat_mode`; clears `script_trigger` | 850 |
| 14 | if_sees_player | `w` dist, `b` angle, `st` | `damp_visible`: within dist, inside a view cone of 90 degrees narrowing to `angle` at dist, line of sight | 981 |
| 57 | if_not_sees_player | `w` dist, `b` angle, `st` | the opposite of 14 | 995 |
| 87 | if_player_looks | `w` min, `w` max, `b` angle, `st` | `alien_visible`: the same from the player's heading | 987 |
| 243 | if_ref_sees_player | `b` ref, `w` dist, `st` | `damp_visible_loc(refs[ref], dist)` | 3001 |
| 17 | if_anim_done | `st` | no animation or `animpause == -256` | 944 |
| 92 | if_anim_frame | `w` frame, `st` | animation done or `iframeno >= frame - 1` | 947 |
| 18 | if_timer | `f` seconds, `st` | state timer >= seconds x 30 ticks (then cleared); else timer += frame ticks | 963 |
| 155 | if_timer_val | `val` seconds, `st` | as 18 | 966 |
| 47 | if_chance | `f` percent, `st` | `rndint(10000) < percent x 100` | 969 |
| 48 | if_chance_per | `f` seconds, `st` | probability frame time / seconds | 975 |
| 22 | if_hit | `st` | `hitPart` not 0 and not -3; clears `hitPart` | 868 |
| 212 | if_touched | `st` | `hitPart == -3` (touch damage from another alien); clears it | 862 |
| 42 | if_hit_part | `str` part (an empty string, then `str` part: do not clear), `st` | `hitPart` names that model part, or the string is "ANY"; clears `hitPart` | 874 |
| 195 | if_hit_type | `sb` type, `st` | `hitType == type` | 890 |
| 208 | if_part_hidden | `str` part, `st` | the part exists and is hidden; then `hitPart = 0` | 2901 |
| 27 | if_alarm | `st` | `damp_loc.alerting` | 856 |
| 44 | if_idle | `st` | `action == 0` | 859 |
| 231 | if_stuck | `st` | `action == 0` and stuck count > 0 | 676 |
| 34 | if_no_commander | `st` | `commander == NULL`; then `action = 0` | 1086 |
| 37 | if_on_floor | `st` | `status & 2` | 1139 |
| 102 | if_no_path | `st` | `path == NULL` | 580 |
| 33 | if_path_at | `i` key, `st` | no path or `(int)pathidx >= key - 1` | 959 |
| 38 | if_vel_z | `cmp`, `st` | `vel.z` | 1208 |
| 185 | if_speed | `cmp`, `st` | `speed` | 1210 |
| 127 | if_hitpoints | `cmp`, `st` | `hitpts` | 2697 |
| 160 | if_heading | `cmp`, `st` | `vpn` reduced to [0, 360) | 2701 |
| 238 | if_coord | `b` axis, `cmp`, `st` | own x (0), y (1) or z | 1582 |
| 237 | if_in_box | 6 `f` (min xyz, max xyz), `st` | own position inside | 1568 |
| 54 | if_goal_dist | `cmp`, `st` | distance to `homein` (horizontal when on the floor) | 1589 |
| 45 | if_target_dist | `cmp`, `st` | distance to the target | 1519 |
| 188 | if_target_dist2d | `cmp`, `st` | horizontal distance to the target | 1535 |
| 62 | if_target_angle | `cmp`, `st` | angle between heading and direction to the target, 0..180 | 1594 |
| 234 | if_target_side | `cmp`, `st` | the same, signed, -180..180 | 1599 |
| 191 | if_player_delta | `b` axis (+128: signed), `cmp`, `st` | player minus own coordinate, absolute unless bit 7 | 1523 |
| 96 | if_player_in_rect | 4 `f` (min x, min y, max x, max y), `st` | player inside | 1543 |
| 103 | if_player_in_box | 6 `f`, `st` | player inside | 1554 |
| 225 | if_player_on_floor | `st` | `damp_loc.standface != NULL` | 1539 |
| 241 | if_player_health | `cmp`, `st` | `player.health` | 2699 |
| 174 | if_ammo | `b` type, `cmp`, `st` | `player.bullets[type]` | 1195 |
| 175 | if_pickups | `b` type, `cmp`, `st` | number of pickups of that type the player holds | 1198 |
| 108 | if_touches_player | `st` | bullet alien (action 61): `status & 4`; else own box x `touchscale` meets the player's box and a visible part | 1479 |
| 114 | if_player_on_me | `st` | `damp_loc.alienplat == alien` | 2629 |
| 209 | if_fired_from_me | `st` | player stands on it, fires, and is not above `damp_loc.collis.alplatheight` | 2898 |
| 171 | if_player_rides_me | `st` | `damp_loc.controlalien == alien` | 2635 |
| 176 | if_collected | `st` | flag `0x40000` | 2632 |
| 123 | if_not_player_arena | `st` | `arena != damp_loc.arena` | 2694 |
| 115 | if_wall | `f` angle, `f` dist, `st` | wall within dist in direction heading + angle (`alien_wall_ad`) | 2638 |
| 121 | if_floor_below | `f` depth, `st` | BSP hit straight down within depth | 2665 |
| 236 | if_no_floor | 3 `f` BLU, `st` | no floor at that offset (`alien_floor_blu`) | 2710 |
| 192 | if_no_flat_floor | 3 `f` BLU, `f` limit, `st` | no floor there, or its plane's z component below limit | 2716 |
| 250 | if_any_in_box | `b` who (255: `str` model; else bullet mask 1, 2, 4, 8 = types 1..4), `b` dims (2 or 3), 4 or 6 `f`, `st` | a live alien of the model, or a flying player bullet of a masked type, is inside | 1142 |
| 119 | if_alive_count | `str` model, `cmp`, `st` | number of live aliens of the model with hit points, in the arena | 2652 |
| 163 | if_group_damage | `b` group, `cmp`, `st` | `arena->bspvisdamage[(group-1)%16]` | 2522 |
| 165 | if_no_wmib | `st` | `damp_loc.wmib == NULL` | 1332 |
| 166 | if_wmib_in_sight | `st` | a WMIB exists and no wall is between (5 above both) | 1335 |
| 213 | if_buddy_dist | `cmp`, `st` | distance to the buddy (0 without one, else at least 1) | 2881 |
| 214 | if_buddy_side | `cmp`, `st` | signed angle to the buddy (0 without one) | 2889 |
| 219 | if_target_fire | `f` y, `f` z, `st` | `alien_target_fire` (shooting gallery: aim at the player with lead or at an alien in the row; may set `vpn`) | 2861 |
| 222 | if_opcount | `cmp`, `st` | opcodes executed so far in this call | 2851 |
| 232 | if_detail | `b`, `st` | `== effects_detail` | 2728 |
| 233 | if_sample_playing | `str` sample, `st` | `SOUND_IsPlayingOne` | 790 |
| 249 | if_ambient | `b` kind, `st`, then `str` if kind == 1 | 0: ambient voice playing; 1: playing and named so; other: not playing | 778 |
| 67 | if_var | `var`, `cmp`, `st` | the variable | 1694 |
| 71 | if_flag | `var`, `st` | flag set | 1711 |
| 72 | if_not_flag | `var`, `st` | flag clear | 1716 |

Tests that also act: 46 `find_hide` (`st`; picks a hide hotspot, type 5, out of the player's sight and starts action
43; true if one was found, 1604); 197 `move_hide` (`st`; the same without sight tests, action 197, 1609); 221
`find_jump` (`b` type, `st`; picks a jump hotspot, type 8, action 221, 1614); 229 `jump_turn_go` (`f` rate, `st`;
turns to the jump target and, once facing it, launches: action 229, 1620); 49 `release_chain` (`b` count, `st`;
count times frees the chain link with the highest id; true when none is left, 1626); 200 `move_toward` (`f` speed,
`p`, `st`; sets `push` toward the point without overshoot, horizontal for ground objects; true within 0.5, 2941);
207 `turn_to_heading` (`f` rate, `f` angle, then `b` 255 or `st`; true when reached, 2909); 158 `touch_damage`
(below); 227 `flank` (below).

## Variables and flags

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 65 | var_set | `var`, `f` | variable = f | 1648 |
| 66 | var_add | `var`, `f` | variable += f | 1653 |
| 216 | var_add_rate | `var`, `f` | variable += f x frame time | 1658 |
| 68, 69, 70 | flag_set, flag_clear, flag_toggle | `var` | bit of the flag word | 1699, 1703, 1707 |
| 116, 117 | flags_set, flags_clear | `i` mask | `alien->flags` | 2646, 2649 |
| 111 | set_id | `i` | `id` | 2548 |
| 11, 73 | set_rank, set_report_rank | `b` | `rank`, `report_rank` | 681, 682 |
| 251 | set_target_kind | `b` | `target_kind`: 0 none (drops being the alternate target), 1 this alien is the alternate target, 2 always the real player | 648 |
| 77 | debug_message | `b` quiet, `str` | formats `model:id (x,y,z,vpn) "text"`; shown by `debug_error` when quiet == 0 | 1744 |

## Animation, parts, sound

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 3 | anim_once | `off` anim | start the animation if it is not the current one (or the current one is finished); clear flag 8 | 601 |
| 59 | anim_loop | `off` anim | the same; set flag 8 | 605 |
| 19 | anim_finish | | `animpause = -256` | 614 |
| 118 | anim_pause_at | `i` frame | `animpause = frame - 1` | 616 |
| 58 | set_anim_rate | `val` | `framespd` | 819 |
| 186 | anim_rate_by_speed | `b` (unused), `f` stride | `framespd = speed x 30 / stride` | 821 |
| 24 | anim_sound | `b` frame, `str` sample | play the sample once when the animation passes frame - 1 | 703 |
| 25, 26 | set_die_sound, set_hit_sound | `str` | `diesound`, `hitsound` | 709, 707 |
| 89 | sound | `b` mode, [mode&16: `p` offset from the alien; else mode&32: `b` ref; else mode&64: `p` position], `str` sample | mode&3: 0 start, 1 start one instance, 2 start unless playing, 3 stop. mode&4: the voice becomes the alien's ambient. mode&128: not positional | 711 |
| 107 | set_ambient | `str` sample | stop the ambient voice; start a looping positional one (empty: none) | 1468 |
| 31 | hide_parts | `b` n, n x `str` | set hide bits of the named model parts ("ALL": every part) | 1059 |
| 32 | show_parts | `b` n, n x `str` | clear them, except parts blown off | 1070 |
| 129 | blow_off | `b` mode, `b` n, n x `str` | mode 0: `ALIEN_BlowPartOff` (parts hidden for good, flying debris); 1: exploding debris; 2: only at full effects detail | 912 |
| 128 | wound | `str`, `b` slot, `b` kind | at full detail: "OFF" with slot == kind releases `wounds[slot]`; else creates a wound effect at `refs[slot]` | 894 |
| 130 | dent | | `special_130` (PS1 `ALIEN_CreateDent`): stamp the hole bitmap into the texture where the last hit landed | 921 |
| 90 | model_texture_frame | `str` material, `f` frame | `texture_set_frame` on the model's material, frame - 1 | 2214 |
| 83 | set_scale | `b` 255, `f` target, `f` rate; or `val` | grow or shrink toward target; or set `scale` | 1929 |
| 23 | set_wobble | `b` on | flag 1 and wobble direction; off also clears `tilt` | 799 |
| 97 | set_banking | `b` on | on: clear flag `0x80`; off: set it, `tilt = 0` | 2252 |
| 85 | set_rolling | `b` on | flag `0x40`; the first time copy the 3x3 of `rmat` into `rotation` | 1951 |
| 169 | set_roll_radius | `val` | `rotation_radius` | 1949 |
| 63 | set_visible | `b` on | on: clear flag `0x10`; off: set | 1082 |
| 242 | set_lines | `b` on, [4 `p`] | two line segments, `lineflags = 255`; off: `lineflags = 0` | 2991 |

## Motion

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 50, 51, 52, 53 | set_maxspeed, set_accel, set_decel, set_speed | `val` | the member | 815, 816, 817, 818 |
| 82, 55 | set_friction, set_gravity | `val` | `ainertia`, `ginertia` | 829, 831 |
| 84 | set_floor_offset | `val` | `flooroff` | 1945 |
| 35, 36 | set_collide, set_ground | `b` on | flag 4, flag 2 | 1092, 1096 |
| 41 | set_platform | `b` mode | nonzero: flag `0x100`; 2: also `0x800000`; clearing flag 0x100 under the player calls `sniper_forceout` | 1512 |
| 239 | set_limit_box | `p` min, `p` max | `limitbox` | 2707 |
| 8 | set_heading | `sw` degrees | `vpn` | 808 |
| 218, 120 | set_pitch | `f` | `vpnz` (two opcodes, same code) | 813, 2663 |
| 79 | set_position | `p` | `pos` | 1791 |
| 220 | place_in_row | `f` xmin, `f` xmax, `f` y | `alien_target_place`: new `pos.x`, random in the range, at the player's x, or ahead of the player by his speed; kept 12 units clear of other aliens with the same y | 2853 |
| 211 | stop | | `vel = 0` | 2897 |
| 39 | push_forward | `val` | `push` += value along the heading | 1212 |
| 201 | push_at_angle | `f` amount, `f` angle | `push` += amount along heading + angle | 1217 |
| 40, 134 | turn, roll | `val` degrees/s | `vpn` or `tilt` += value x frame time | 1223, 1227 |
| 122 | pitch_to | `f` rate, `f` angle | turn `vpnz` toward angle | 2676 |
| 80 | add_velocity_blu | `p` BLU | `vel` += the offset turned by the heading | 1798 |
| 81 | push_from_hit | `b` per second, `val` | `vel` += value (x frame time if the byte is 1) along `hitAngle` | 1922 |
| 93 | accel_to_point | `f` speed, `p` | `vel` += speed toward the point (direction normalised by the sum of absolute differences) | 1906 |
| 157 | flee | `str` model, `i` id (-1 any), `f` speed | `vel` = speed away from that alien; `path = NULL` | 1765 |
| 170 | add_player_velocity | `f` factor | `vel` += the player's velocity x factor | 1881 |
| 187 | random_kick | `f` horizontal, `f` vertical | `vel` += random direction, 0.5 to 1.5 of each amount | 1894 |
| 189 | lob_at_player | `b` mode, [mode 0: `f` limit, `f` z; mode 1: `f` limit] | horizontal `vel` so that the fall to height z (mode 1: the player's) ends at the player, capped at limit | 1858 |
| 204 | bounce | | `bounce_alien`: turn away from an alien whose touch box overlaps | 2927 |
| 60 | face_target | | `vpn` toward the target | 1231 |
| 126 | pitch_at_target | | `vpnz` toward the target (3 above it) | 1258 |
| 101 | aim | | both (heading only if farther than 2) | 1265 |
| 104 | aim_scattered | `f` accuracy | aim, plus a random error proportional to (100 - accuracy) / range | 1276 |
| 235 | turn_to_target | `f` rate, `f` accuracy, `f` forward, `f` side | turn `vpn` at rate toward a point offset from the target in its own frame | 1415 |
| 105 | turn_aim | `f` rate, `f` accuracy, `f` forward, `f` side, `f` up | the same for `vpn` and `vpnz` | 1438 |
| 193 | face_by | `b` mode; mode 3: `str` model | 1: heading from `vel`; 2: heading and pitch from `vel`; 3: copy the heading of the first live alien of the model | 1236 |
| 246 | turn_to_buddy | `b` flags, `f` rate | bit 0 required; bit 7: also pitch | 1391 |
| 226 | pendulum | `p` pivot, `f` speed, `f` accel | flag `0x400000`; length = pivot.z - pos.z | 2817 |

## Actions, paths, orders, partners

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 6 | attack_run | | `action = 6` | 679 |
| 15 | alarm | | `action = 15` | 680 |
| 75 | stop_action | | `action = 0` | 1739 |
| 88 | forward | `b` opt | opt 2: `action = 0`, `speed = 0`; else `action = 88`, `cmdopt = opt`. `path = NULL` | 2204 |
| 78 | move_to | `p` | `homein` = point, action 78 | 1751 |
| 43 | move_near_target | `f` along %, `f` side % | goal = own position + along % of the way to the target + side % sideways, at the target's height; action 43; only in the player's arena | 658 |
| 167 | move_to_wmib | `f` radius | goal on a circle of that radius around the WMIB, toward the alien, with a random sideways shift; action 78 | 1352 |
| 227 | flank | `off` close, `off` move | with a buddy: if both are within 45 degrees as seen from the target, the player is in view within 32, there is floor 42 ahead and no wall: goto close; else step 20 units 60 degrees round the target (action 43) and goto move; nothing if they are more than 120 degrees apart | 2757 |
| 2 | follow_path | `off` path, `b` f1, `b` f2, `w` start, `b` relative, [relative == 0: `p` offset] | f1 bit 0: pitch follows the path (flag `0x200`), bit 1: move by push and keep z (`0x8000000`); f2 bit 0: play once (`0x400`), bit 1: backwards; relative: the path is shifted to start at the alien | 528 |
| 20 | path_stop | | `path = NULL` | 574 |
| 21 | path_pause_at | `i` key | `pathpause` (-2: here) | 577 |
| 91 | set_path_speed | `val` | `pathspd` | 827 |
| 124 | path_heading_offset | `f` | `pathangle` | 575 |
| 199 | path_side_offset | `val` | `pathleftoff` | 2987 |
| 164 | path_speed_by_player | `b` on, [4 `f` threshold, slow, middle, fast] | flag `0x10000000`: speed by how far ahead of the player the alien is | 564 |
| 28 | mortar_path | `off` path | `mortar_path` (`tr_bull.c`) | 583 |
| 4 | order | `b` order, [order 7: `st`; order 43: `f` along %, `f` side %], `b` who, [who 6, 10: `f`], [who 2, 4, 5, 6, 7, 10: `str` model], [who 5: `i` id] | `give_order`; orders and selectors in `aliens.md`, section 5 | 619 |
| 74 | glue | `b` own ref, `b` other ref, `str` "MODEL_id" | action 74: hold own reference point on the other alien's; it becomes the commander | 1721 |
| 245 | get_buddy | `b` 0, `b` option, `str` model; or `str` model (option 0) | `alien_get_buddy`: 0 random, 1 nearest, 2 nearest thrown weapon in sight within 200 | 1380 |
| 228 | pair_buddies | `b` 0, `b` (0: forget the buddy); or `str` model | pair all unpaired aliens of the model that are within 100 units | 2732 |
| 180 | snap_to_buddy | `b` has offset, [`p`] | `pos` = buddy's position + offset | 2051 |

## Spawning and removal

`script` is the first state of the new alien (0: none). New ids continue after the highest id of the model.

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 86 | spawn | `p`, `str` model, `off` script | `gen_alien` at the point | 2033 |
| 113 | spawn_blu | `p` BLU, `str`, `off` | at an offset from the alien | 2123 |
| 156 | spawn_at_ref | `b` ref, `str`, `off` | at a reference point | 2094 |
| 230 | spawn_as | `p`, `f` heading, `i` id (< 0: next), `str`, `off` | with id and heading | 2105 |
| 179 | spawn_buddy | `str`, `off` | at own position; both become buddies | 2043 |
| 206 | spawn_along_path | `off` path, `f` step, `str`, `off` | one every `step` of path time; flags `0x2008a6` | 2011 |
| 161 | spawn_pickup | `p`, `str`, `off` | flags `0x2008a6`; "SW_EWJ" and "BONEFLC" are sprites | 1989 |
| 159 | spawn_sprite | `b` mode (0 own position, 1 `p` BLU, 2 `p` absolute), 3 `f` size, `str` texture, `off` | `gen_blit_alien` | 1967 |
| 29 | create_chain | `b` count, `str` model, `off` script | count links at own position: action 30, commander = this alien | 1022 |
| 61 | fire | `b` named, (`b` ref or `str` part), `str` model, `off` script | bullet alien at the reference point or part centre: action 61, flags `0x80820`, own heading and pitch | 1293 |
| 106 | set_lifetime | `f` seconds | `duration`: life of a bullet alien | 1466 |
| 149 | spawn_door | `p`, `f` heading, `i` id, `str` model, `str` other arena, `off` | if that door exists, bring it to its other arena when it is in neither visible one; else create it: flags `0x1108000`, parts "LOCK" and "HC.." into the hide masks | 2136 |
| 150 | door_anims | `off` open, `off` close | | 2175 |
| 151 | door_sounds | 4 `str`: opening, closing, opened, closed ("NONE": none) | | 2182 |
| 152 | door_flags | `i` | door flag word: keep bits 0 to 3, take the rest | 2195 |
| 153 | door_radius | `f` | | 2202 |
| 110 | remove | | `destroy_alien_quiet`; return | 1501 |
| 184 | explode | `f` damage, `f` radius, `f` z scale | flag `0x20`; area damage (code -5) if both nonzero; scale the box height; `destroy_alien1`; return | 1502 |
| 76 | set_death_script | `off` | `death_command` | 1740 |

## Hit points and damage

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 16 | set_hitpoints | `w` | `hitpts` and `max_hp`; >= 65000: `hitFlags = 1`; 0: `destroy_alien1`, return | 684 |
| 56 | add_hitpoints | `sw` | unless indestructible; <= 0: `destroy_alien1`, return | 693 |
| 198 | part_hitpoints | `str` prefix, `b` digit index, `i` hp, `i` | flag `0x2000`: parts named prefix + digit get their own hit points | 589 |
| 205 | set_hit_flags | `b` | `hitFlags` (kind of ricochet effect) | 2925 |
| 177 | set_hit_range | `val` | `hitrange` | 1947 |
| 210 | set_touch_scale | `val` | `touchscale` | 2815 |
| 158 | touch_damage | `b` who (1 player, 2 aliens), `w` damage, `i` flags, [flags&2: `off` state] | `Alien_CheckTouchDamage`; flags&1: destroy itself on a hit; flags&2: goto state on a hit; return if it died | 2797 |
| 109 | hurt_player | `b` damage | `hurt_kurt(damage, vpn)` | 1491 |
| 240 | hurt_flash | `b` | `damp_loc.hurtmeter` = value (1 becomes 5, skipped while the player is indestructible) | 1494 |
| 244 | player_indestructible | `b` add, `f` seconds | set or add `damp_loc.indestructible` | 609 |
| 172 | explosion | `b` mode (3: `b` ref; else `p`: 0 absolute, 1 relative, 2 BLU), `f` size | `make_explosion` | 2362 |
| 178 | explosion_damage | as 172, then `f` damage, `f` radius, `b` who | and `damage_area` (who: 1 player, 2 aliens; code -5) | 2384 |
| 217 | add_stat | `b` kind, `i` | kind 1: `damp_loc.stats.numheadkills` += value | 2870 |

## Player, camera, level

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 248 | push_player | `b` mode, mode 0: `p` BLU velocity; else `f` strength, `f` up | knock the player back (animation 901, priority 9), away from the alien in the second form | 1806 |
| 112 | teleport | `str` arena, `p`, `f` heading | empty name: move within the arena now; else request a teleport; unknown arena stops the script | 2550 |
| 173 | teleport_same_place | `str` arena; or empty `str`, `str` arena, `p` offset, `f` heading offset | teleport to another arena at the same (or offset) coordinates | 2585 |
| 131 | special | `b` n | n > 50: `muse5_command(alien, n)`; else end the level (`damp_loc.teleport.newarena = -1`) | 917 |
| 5 | scope_min_width | `f` | in the sniper scope, the view width is at least this | 655 |
| 203 | camera_pitch_to_me | `b` opt, [opt 1: `f` height] | `angle_to_me_alien` | 2929 |
| 196 | camera_pitch_rest | `val` | `damp_loc.arena->normalzang`; returns from the interpreter (bug 3) | 2989 |
| 135 | shake | `f` | `DAMP_ShakeScreen` | 1100 |
| 215 | white_flash | `val` | `damp_loc.flashlut` at least this | 2877 |
| 224 | wind | `b` on, [`f` heading, `f` speed] | on: inside a wind hotspot (type 9) the player slides with that heading and speed, or is pressed down in the air; off: stop sliding | 2824 |
| 247 | message | `b` type, `str` id, `f` time | `GenerateMessage` | 2936 |
| 202 | set_sky_mode | `sb` | `sky_mode` | 2934 |
| 181 | health_bar | `b` mode; 0: `b` group, `i` max; 1: `b` arena variable, `f` low, `f` high, `i` max | while the player fires, show a health bar from a wall group's damage or an arena variable | 2065 |

## Arena

Group numbers address BSP triangle groups; the per-group tables have 16 entries, index `(group - 1) % 16`.

| Op | Name | Operands | Effect | Line |
|---:|---|---|---|---:|
| 98 | group_mode | `b` group, `b` mode | `bsp_set_vis`: 0/1 set/clear triangle flags `0x30`, 2/3 flag `0x10`, 4/5 flag `0x20`; mirrored in `bspvisoff1/2` | 2488 |
| 194 | group_mode_near_player | `b` mode, `b` first, `b` last, `b` before, `b` after | if the player stands on group g within first..last: groups g - before .. g + after get the opposite mode, the others mode | 2420 |
| 168 | group_hit_flags | `b` group, `b` flags | `bspcolflg`; bit `0x80`: also mode 2 | 2411 |
| 99 | group_on_hit | `b` hit kinds, `b` group, `i` script offset | script for `run_state` when the group is hit | 2532 |
| 162 | group_damage_set | `b` group, `sw` | `bspvisdamage` | 2513 |
| 137 | shatter | `b` group, `f` secs, `f` area, `f` speed | `bsp_shatter` | 2323 |
| 138 | shatter_from | as 137, then `p` position, `p` direction | sets `bsphitpos`, `bsphitdir` first | 2332 |
| 139 | shatter_at | as 137, then `p` position | direction 0 | 2343 |
| 140 | group_colour | `b` group, `sw` colour | `bsp_setcolour` | 2354 |
| 133 | arena_texture_frame | `str` material, `b` kind, `f` | kind 0: frame - 1; 1: rate x frame time | 2231 |
| 100, 223 | show_arena, load_arena | `str` arena | `show_arenaname`, `load_arenaname` | 2542, 2545 |
| 142 | fan_on | `b` id, `str` name, `b` direction, `b` fade type, `f` strength | `FAN_Activate` | 2259 |
| 143 | fan_off | `str` | `FAN_Deactivate` | 2270 |
| 144 | fan_create | `str` name, `p` min, `p` max, `b` direction, `b` fade type, `f` strength | `FAN_Create` | 2273 |
| 145 | fan_strength | `str`, `f` strength, `f` time | `FAN_SetStrength` | 2290 |
| 190 | fan_affects_player | `b` yes, `str` | `FAN_AffectsDamp` | 2286 |
| 146 | conveyor_on | `b` id, `str` name, `f` speed, `p` direction, `f` dU, `f` dV | `FAN_ActivateConveyor` | 2298 |
| 147 | conveyor_off | `str` | `FAN_DeactivateConveyor` | 2312 |
| 148 | conveyor_speed | `str`, `f` speed, `f` time | `FAN_SetConveyorSpeed` | 2315 |
| 136 | slime | `b` count, `p` velocity, `f` spread, `b` absolute, `p` position, `f` size | slime particles (one at low detail, none if count <= 1 then) | 1106 |
| 132 | bubble | `b` chance, `b` ref (255: `p`) | chance < 150: that percentage for a bubble at the point; else chance - 150 for a chunk 5 above the alien | 922 |
