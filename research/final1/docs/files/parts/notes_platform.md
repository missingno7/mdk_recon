# Part notes: input, cheat codes, pause, timing, CD check, sound layer, movie player

Sources: `src/main/{input,keys,control,password*,pause,strmatch,timer,processor,perfchec,cdcheck}.c`,
`src/share/win{input,keys,sound,time}.c`, `src/movie/`, `src/asm/mve_*.asm`. Player-record members use the names of
`build/k/inc/traverse.h` (`cheats_used`, `arena`, `chuting`).

## Input
### Per-frame path
`event_loop` (main.c:86-87) calls `pumpEvents()` (window.c:147, at most 17 Windows messages per call) and then `mouse_key_read()`
(input.c:51). Every modal loop does the same pair (abortcon.c:43, error.c:36, cdcheck.c:74, options.c:173, optsave.c:73).
1. `mouse_key_read` calls `update_keys` (keys.c:196), which calls `poll_keyboard` (winkeys.c:30).
2. `poll_keyboard` reads up to 64 buffered DirectInput events (`GetDeviceData`; buffer size 128, wininput.c:231) and sets bits in
   `*key_bits`. Without a DirectInput keyboard, `window_proc` feeds `update_scan_code` from `WM_KEYDOWN/UP` (window.c:103-116);
   `di_keyboard_acquired` keeps the two paths apart.
3. `update_keys` derives the edge words, fills `keys` (menu and function keys) and `keyinput` (bound game actions), appends letters
   and digits to the cheat history, then copies `down` to `pressed` (keys.c:228-347).
4. Unless a demo is playing or recording, `mouse_key_read` calls `sample_mouse` and, with `config.joyon`, `sample_joystick`
   (input.c:57-78). During a demo it zeroes `mouse` and `live_joystick` (input.c:81-84): a demo carries keyboard state only.
5. In a level, `tmove_damp` calls `input_read_axes` (tr_damp.c:771; PS1 `control_traversal`, CONTROL.CPP), which turns `keyinput`,
   joystick and mouse into the `control` record. Other modes: `control_endlev`, `control_freefall`, `control_stream`.

### Key codes and the keyboard words
Key numbers are PC set-1 scan codes 0-95; keys with the E0 prefix move to 96-127 through `extended_scan_codes[128]` (winkeys.c:17,
58-59; the table is data outside these files). keys.c:23-27 and 265-270 name Esc 1, Enter 28, Ctrl 29, Shift 42, RShift 54, Alt 56,
NumLock 69, RCtrl 97, RAlt 101, Home 102, Up 103, PgUp 104, Left 105, Right 106, End 107, Down 108, PgDn 109, Ins 110, Del 111.
`read_key` folds the right-hand modifiers onto the left ones (keys.c:159-161).

`KeyState` (keys.h:38) is eight 32-bit words, bit `n & 31` of word `n >> 5`. `down[]` is the live state. `pressed[]` latches every
key that went down since the last `update_keys` and is reloaded from `down[]` at the end of each update, so a key tapped between two
frames is seen once. keys.c keeps two more sets: static `pressed[]` (new this frame, the `HIT` macro) and `previous[]`. `DOWN(n)`
tests the latched member, not `down[]` (keys.c:20).

`KeyInfo keys` (keys.h:23) is 57 ints, addressable as `values[KEY_*]` or by member; members ending in `1` are edges, the others
levels. `KEY_YES` is any of T, Y, O, S, J and `KEY_NO` is N (keys.c:252, 259; several languages, inferred). `pause_button` is Ctrl
with NumLock, the code pair of the Pause key (keys.c:287). The six modifier entries hold bit masks, not 0/1 (keys.c:291-296).
`key_character` maps scan codes 0-63 to `1234567890_` and capital letters for save names, anything else to 0 (keys.c:51-52, 166).

### Bindings, buttons and axes
`config.key` (`KeyBindings`, config.h:6; `BINDING(name)`) holds one scan code per action (`MDK.CFG` keys `KeyLeft` to `KeySideR`).
Defaults (readcfg.c:130-131): left 105, right 106, up 103, down 108, jump 56 (Alt), side 45 (X), fire 29 (Ctrl), sniper 57 (Space),
turbo 42 (Shift), sturbo 58 (CapsLock), lookup and zoomin 30 (A), lookdown and zoomout 44 (Z), items 2-11 (1 to 0), itemnext 27
(`]`), itemprev 26 (`[`), itemuse 28 (Enter), sidel 51 (`,`), sider 52 (`.`). `keyinput` takes the level for movement, fire, look
and zoom and the edge for sniper, sturbo and the item keys (keys.c:298-328); `sturbo` toggles `damp_loc.sturbo` (control.c:75).

Each joystick button (`config.joybuttons[i]`) and mouse button (`config.mousewbuttons[i]`) carries a mask of actions
(control.c:34-52). `exclusive_buttons[16]` (control.c:12), indexed by bit number, lists the actions the menus clear when that action
is assigned (optjoy.c:124, optmouse.c:117). Defaults: joystick `0x104, 1, 2, 0x200`, mouse `1, 4, 2, 0`.

| Bit | Action | Bit | Action |
|---|---|---|---|
| 0x0001 | fire | 0x0100 | zoom in (`want_zoom++`) |
| 0x0002 | sniper (edge made in control.c:110) | 0x0200 | zoom out |
| 0x0004 | jump | 0x0400 | strafe modifier (`want_side`) |
| 0x0008 / 0x0010 | look up / down | 0x0800 / 0x1000 | sidestep left / right |
| 0x0020 | use item | 0x2000 / 0x4000 | forward / back (`movectl`) |
| 0x0040 / 0x0080 | next / previous item | 0x8000 | turbo |

An axis map is a string with one letter per device axis: `A` turn, `B` move, `C` sidestep, `D`/`E`/`F` the same inverted, `G` zoom,
`H` zoom inverted (control.c:114-202, 295-319). Defaults: joystick `"AB"`, mouse `"ABG"`.

Joystick: `sample_joystick` reads device 0 with `joyGetPosEx` for the axes in `live_joystick.mask` (bit i set when map character i
is a letter, input.c:26-39), scales each to -1..1 with the centre and half range from `joyGetDevCapsA` and zeroes values below 0.2
(wininput.c:50-134). Keys win over the joystick for turn, move and sidestep. A joystick axis sets turbo when `config.joytype != 0`
(control.c:129).

Mouse: DirectInput relative deltas per frame (`GetDeviceState`, wininput.c:159), or window-message deltas around a cursor pinned at
(320,200) when DirectInput has no mouse (window.c:119-140). `mouse.pointer_x/y` is a menu pointer on the 600 by 360 screen, starting
at (300,180). In `input_read_axes` a delta is divided by `config.mousewxscale[i]` (defaults 16, 16, 50), zeroed below 0.2, divided
by `g_timing.g_frame_dt_ticks` and clamped to +-4 (`LIMIT_MOUSE`, control.c:54). Mouse values replace the keyboard values of turn,
sidestep and move and set `control.mouse4turn`. `config.mouseyreversed` is applied by the consumer (tr_damp.c:1015), not here.

`control` (`ControlData`, control_data.h:16) holds acceleration and maximum pairs per vehicle. Base constants per 1/30 s tick: walk
40/900 and 20/30, turbo 80/900 and 40/30 (control.c:60-63); turn .9 and 4.0, turbo 1.3 and 6.0. `want_zoom` is a signed count of
pending zoom ticks, clamped to +-8 for the mouse and decayed by `g_frame_ticks`.

## Cheat passwords
`update_keys` writes each newly pressed a-z or 0-9 key into a 32-byte ring (keys.c:330-343). `key_history` returns NULL when nothing
was typed, otherwise a pointer to the END of a linear copy (keys.c:124). `check_passwords` (password.c:57; PS1 `PauseCode`) runs
once per level frame after `timer_frame` (traverse.c:3178-3179).

The typed text is enciphered; the stored strings are never deciphered. `password_shift` (password_shift.c:7) walks from the last
character backwards and adds 3, 10, 17, ... (step 7) modulo 26 to letters and modulo 10 to digits; `CODE(s)` compares the last
`strlen(s)` characters with `strmatch`. Plain text, recovered by inverting the shift:

| Typed | Effect (password.c line) |
|---|---|
| screwyviewing, movemecrazy, screenshots | toggle `view_codes`, `detail_codes`, `extra_codes` (64-75) |
| iamanerd, framerate | toggle `cheat_mode` with `cheat_mask` = -1 or 0; `cheat_mask ^= 4` (76, 99) |
| seethewholegame | toggle `level_select`; then `t` + digit teleports to DTI marker n (81, 92) |
| givemealliwant | toggle `pickup_codes`, which enables the three-letter codes (85, 166) |
| healme, ineedabiggun, tornadoaway, holokurtisfun | powerup 7, pickups 6, 3, 1; once each: bits 1, 2, 4, 8 of `damp_loc.cheats_used` (102-125) |
| iliketolob, nastyshotthanks | `SW_LGREN`; `SW_SGREN` and `SW_HGREN`; bits 16, 32 (126-138) |
| tohmothanks, meatistoohard, letmeseetheboss, toomanytargets, nomoreofthis, getovergunt | teleport to marker 5 in level 2, 3, 5, 1, 0, 4, only from arena 0 (139-156) |
| showmoviemdkbzk, exit, kill | `finish_init(0)`; `quit_game = 1`; `player.health = 0` (96, 157-163) |
| dum wmi nuk thu twi tii hbo gat; bon hom sgr hgr lgr | pickups 1 2 7 4 3 3 5 6; `SW_BONES`, `SW_HOME`, `SW_SGREN`, `SW_HGREN`, `SW_LGREN` (167-205) |
| sea, end | five pickups 8; `damp_loc.enemies = 0` and `ENDLEV_Init` (206-212) |
| tooscaryforme, iwillnotbekilled | toggle `effects_detail` (reloads `BHOLE`/`BHOLE2`); toggle `no_die` (213-222) |
| cameratesting, birdseyeview | need `detail_codes` / `view_codes`: `detail_toggle`; `eventState`, `damp_loc.view_active` (225-238) |
| conshow, sortmethod, bsalmethod | need `cheat_mode`: `option_a`, `interobject_polysort`, `bsp_split_aliens` (239-250) |

The mode flags also enable Tab super speed (`detail_codes`, control.c:272), the F8 profile bars (`cheat_mode`, main.c:123) and the F
key hook (`extra_codes`, main.c:108). `strmatch`/`match_name` compare exactly, `strmatchul`/`NameMatches` after `& 0xdf`.

## Pause
`event_loop` owns `game_paused` (main.c:93-113): Pause or P pauses in a game mode without a menu; Pause, P or Esc resumes. While
paused the loop calls only `pause_message` (pause.c:16), which draws the `PAUSED` box for 30 of every 45 ticks (twice in stereo,
once per page), presents it and advances the timer. `pause_message_clear` erases it.

## Timing
`time_ms` is `timeGetTime` (wintime.c). `timer_frame` (timer.c:53; Mac `TIMER_update_framerate`) is called once per presented frame
by each mode and menu and fills `g_timing` (`Timing`, mdktime.h:9). The game tick is 1/30 s.

| Member | Meaning |
|---|---|
| `rate` | elapsed time in 1/120 s, `(now - last_ms) * 120 / 1000` |
| `scale` | `rate * 0.25`: this frame in ticks, unsmoothed |
| `g_frame_dt_ticks` | smoothed ticks: `0.75 * old + 0.25 * scale` |
| `g_frame_dt` | `g_frame_dt_ticks / 30`, seconds |
| `g_frame_ticks`, `remainder` | whole ticks to simulate, `(remainder + rate) >> 2`, 1 to 4; `remainder` carries 0 to 3 units of 1/120 s |

With `GAME_STATE.timer_mode` set and the frame drawn, `TIMER_do_framerate` busy-waits until 34 ms after the previous frame
(timer.c:102-113), which caps the rate just under 30 Hz; below 7.5 Hz the game slows down (clamp to 4 ticks, timer.c:127).
`finish_frame` (Mac `TIMER_wait_frame`) forces the wait once. `zap_framerate` resets a timer to one tick.
Demo: while recording, each frame's `rate` is written as packet `RATE`; while playing it is read back, so the simulation repeats the
recorded steps, and a second timer `playback` measures real time. When playback is behind, up to four frames in a row are simulated
without drawing (`GAME_STATE.drawscreen = 0`); more than 50 units behind, the counters are resynchronised (timer.c:57-81).
`update_keys` records and replays the four `pressed` words as packet `KEYS`; a real key press ends playback (keys.c:200-226).

Cycle counter: `inasm_timestamp` is `rdtsc`, low half (inasm_cpu.h:7). `timer_now` returns it only for CPU family 5 to 15
(timer.c:155). `TIMER_GetTimer(name)` hands out up to 32 named accumulators per frame and `profile_display` draws them as a
512-pixel bar, eight rows high (timer.c:163-232; used by traverse.c:3028-3093). `timer_init` and `timer_start` are empty.
Processor: `processor_type` (processor.c:19) returns the family in bits 0-3 (CPUID leaf 1, or 4 without CPUID), `0x100` MMX, `0x200`
FPU, `0x400` TSC, and the vendor in bits 16-23: 0 Intel, `0x10000` Cyrix, `0x20000` AMD, `0xff0000` other. Without CPUID a Cyrix
chip is recognised by the flags left after `DIV` and by its configuration registers at ports 22h/23h (`cyrix_type`). WinMain sets
`check_speed` when the family is 1 to 4 and `ignore_cpu` is off (main.c:384).

Performance check: with `check_speed`, `options_action` runs `measure_speed` (perfchec.c:132) and refuses to start below 30
(`FAIL486`, options.c:273). It loops for up to 10 s with the frame cap off, calling `speed_grid` (96 rotating triangles:
transformed, clipped to the box and sorted by y, but not drawn in this build), and returns `125 / mean(scale)`; it stops after 3 s
once two one-second samples differ by under 5 %. A value of 30 is about 7 Hz. Blank padding keeps the `__LINE__` of its two
allocation calls (142, 211).

## CD check
`verify_cd` (cdcheck.c:19) loops: `find_cd_drive` takes the first drive from C: to Z: of type `DRIVE_CDROM` and reads its volume
label; no drive gives the error `CD_NONE`; a label equal to `MDK` under `strmatchul` passes; otherwise `cd_dialog` asks to retry or
quit. The call is in WinMain's source (main.c:410), but the distributed executable has its opcode patched out (D14, D58).

## Sound platform layer (winsound.c)
`SndInit` creates the default DirectSound device with cooperative level normal (1). `sound_buffers[256]` holds `BufferSlot`s (24
bytes): COM buffer, owning `s3d`, flags, PCM format, sample pointer. Flags: 1 used, 2 duplicate, 4 active (callback owed), 8 paused,
16 looping. `SndLoad` takes a slot and creates a static secondary buffer (frequency, pan, volume control) with a copy of the
samples. `SndPlay` first collects finished buffers; if the slot is still playing it plays a `DuplicateSoundBuffer` in a new slot
marked duplicate, released when it stops. A finished active slot gets `SOUND_FinishedCallback(sound)` once (`SndPoll`,
`collect_finished_sounds`). Volume 0..32767 maps to -2500..0 (1/100 dB); pan -32768..32767 maps to -10000..9999.

## Movie player (src/movie, src/asm/mve_decode.asm)
The player is the Interplay MVE library in a Windows build (MSVC 4.2, cdecl, DirectDraw and DirectSound). The public names of the
same library are in `research/mve_public/REPORT.md` (`movie_play` = `MVE_RunMovie`, and so on).
Container, as the code reads it. Header, 30 bytes (`MovieFileHeader`, mve_player.c:90): `"Interplay MVE File\x1a\0"`, words
`0x001a`, `0x0100` and a check word with `~version - check == -0x1234`, then the first chunk header (size, type). A chunk is read as
`size + 4` bytes: its payload plus the next chunk's header (`movie_next_chunk`). Inside a chunk each opcode has a 4-byte header:
length (word), kind (byte), version (byte).

| Kind | Name | Handling in `rmstepmovie` (mve_player.c:185) |
|---|---|---|
| 0, 1 | end of stream, end of chunk | return -1; read the next chunk |
| 2 | create timer | period in ms = `(rate * subdivision + 500) / 1000`, kept negated |
| 3 | init audio | flags word: bit 0 stereo, 1 sixteen-bit, 2 DPCM (version >= 1); rate; buffer bytes |
| 4 | start audio | `movie_sync_audio`: wait for the frame deadline, start or stop the ring, decide frame dropping |
| 5 | init video | width and height in 8-pixel blocks, field count, high-colour flag; two system-memory surfaces |
| 7 | show frame | palette range, then `movie_present`; returns 0 to the caller |
| 8, 9 | audio data, silence | track mask word, length; PCM or DPCM into the looping DirectSound ring (60-entry position queue) |
| 10 | change mode | skipped here: `movie_mode` clears `movie_mode_initialized` |
| 11-13; 14, 15 | gradient, palette, packed palette; skip map, decode map | 6-bit RGB triples in `movie_palette_data`; pointers kept for the next video opcode |
| 6, 16, 17 | video | swap surfaces if bit 0 of word 6, lock both, call the assembly decoder with the changed block rectangle |

Video decoding is in assembly. Kind 17 has three decoders: 8-bit, 8-bit scaled and 15-bit (`_movie_decode_packed`, `_packed_scaled`,
`_packed_hicolor`). The decode map holds one nibble per 8 by 8 block, low nibble first; each of the 16 encodings has a handler
(`mve_block_{a,b,c}_0_` to `_f_`): 0 copy from the previous frame, 1 leave, 2 and 3 copy from the current frame by a table vector, 4
and 5 copy from the previous frame by a table or explicit vector, 6 skip blocks, 7 to A two- and four-colour patterns (inferred from
the selector tables), B 64 raw pixels, C 2 by 2 cells, D four quadrant colours, E one colour, F a two-colour dither. Handlers 7 to A
store ModR/M bytes into their own instructions, which is why `movie_make_decoder_writable` unprotects the code range with
`VirtualProtect` (mve_player.c:143). The file also holds the DPCM decoders, the palette unpacker and DOS-era VGA and bank-switch
routines; `mve_vga.asm` (double-scan bit of CRTC register 9) and `movie_program_vga` are of that kind.

Use by the game (finish.c:432-461): open `MISC\FLIC\MDKBZK.MVE`; register `alloc_movie`/`free_movie` (malloc, free),
`show_movie_frame` (copies the 8-bit surface to the 16-bit primary through the palette), `read_movie` (fread) and
`set_movie_palette` (6-bit to 8-bit); `movie_mode(640, 480, 640, ...)`, `movie_sound`, `movie_video`; `rmprepmovie(file, -1, -1, 0)`
(centred, track 0); `rmstepmovie()` once per shown frame from a message loop until it returns non-zero; `rmendmovie()`.
`movie_open_context`/`movie_step_context` (frame-grab interface) have no caller.

## Original bugs and quirks (all must stay: the bytes are the original's)
- input.c:66: the pointer's Y is clamped only when it reaches 600, then set to 359 (copied X test). input.c:72-76: `config.joyon` is
  tested twice; the inner clear cannot run.
- keys.c:64: `memset(&keys, sizeof(keys), 0)`, fill value and count swapped; it writes nothing.
- control.c:101: sixteen masks are read from `config.joybuttons`; `JoyWButtMap` has twelve, so buttons 12-15 use `JoyDButtMapA..D`.
- control.c:190-194: a mouse zoom step is rounded by the sign of `mouse.delta[0]`, whichever axis zooms. control.c:350-351: with the
  mouse moving, `slide_go_speed` is computed from the keyboard value `movectl`.
- control.c:49-50, 270: a "forward" button sets `movectl` but not `wmmovectl`, so the slide speed takes the backward factor 35 and
  sniper pitch and bomber Y stay 0 (inferred to be unintended).
- password.c:179-184: `twi` and `tii` both give pickup 3; `end` (210) and `birdseyeview` (229) do not clear the history.
- strmatch.c:45, 62: `& 0xdf` also turns a space into the terminator, so the volume label `MDK 2` equals `MDK`.
- timer.c:157: `cpu_type & ~0xff00u` leaves the vendor bits in, so `timer_now` is 0 on every non-Intel CPU (main.c:384 masks with
  255). timer.c:94: `last_ms == 0` means "not started"; `last_ms`/`next_ms` are shared by both timers.
- timer.c:186-188: `DRAW_COLUMN` modifies and reads `pixels` in one expression (unsequenced; `MDK_NATIVE` reorders it).
- processor.c:33-42: for `CyrixInstead` the CPUID family is ORed onto `cyrix_type`'s (6 | 5 = 7); 72-82: twin CCR3 branches.
- perfchec.c:149-157: the test texture is built and never drawn; the check times the empty frame loop.
- cdcheck.c:48-57: only the first CD-ROM drive is examined. cdcheck.c:69-71: `start_frame` runs before the `gameInitialized` test.
- wininput.c:41-43, 120, 146: `joy_failures` is never incremented, `joy_available` never set: no automatic switch-off.
- wininput.c:168: when `GetDeviceState` fails, the outputs keep the previous frame's deltas. wininput.c:178 with window.c:127:
  without DirectInput the button word is `wParam` (`MK_` flags), so bits 2 and 3 are Shift and Ctrl, not buttons.
- winsound.c:83: volume 0 is -25 dB, not silence. winsound.c:196-198, 225-231: `SoundInit` returns 0 when DirectSound already exists
  and ignores its argument; `SndUnInitialize` does not clear `direct_sound`, so a later `SndInit` fails.
- winsound.c:292: `SndPlay` ignores `pan`. winsound.c:306-311: if `DuplicateSoundBuffer` fails, the new slot stays used for ever.
  winsound.c:282: a failed `Lock` leaks the buffer. winsound.c:132: `status` is unset if `GetStatus` fails.
- mve_player.c:173, 445: `timeGetTime() + movie_clock_deadline < 0` is an unsigned comparison, never true, so `movie_timer_tick` and
  `movie_sample_clock` do not wait (`movie_wait_for_clock` casts to int and does).
- mve_player.c:354-367: flag values 1 and 2 select the same scaled decoder. mve_player.c:764-775: a gradient with one row or column
  divides by zero. mve_player.c:70: a track number of 32 or more is an undefined shift.
