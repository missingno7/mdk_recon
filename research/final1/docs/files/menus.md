# Menus and statistics (front end, options, load/save, end-of-level screens)

Files: `src/main/options.c` (front end), `opt*.c` (one screen each, `optutil.c` = helpers), `stats.c`; `abortcon.c`
and `src/d3d/optd3d.c` only in summary. Function names are mostly Mac traceback names, in `stats.c` PS1 symbols.

## 1. Engine: there is no menu structure

`menu.h` holds prototypes only. Each screen is a pair `xxx_init` / `xxx_action` (plus `xxx_finit`) with a static row
index. The current screen is the byte `GAME_STATE.menu_mode` (`enum submodetype`, `state.h:11`; assigned as bare
numbers). While it is nonzero the main loop (`main.c:143-157`) calls one `*_action` per frame, then `SOUND_Process`;
the game mode does not run. Otherwise ModeOptions (0) runs `options_action`, ModeStats (6) `stats_action`.

| menu_mode | Screen | init | per frame | opened by |
|---:|---|---|---|---|
| 1 | Load | `open_load` | `optload_action` | front row 2, F3 in game |
| 2 | Sound | `optsound_init` | `optsound_action` | options row 1 |
| 3 | Joystick | `open_joystick` | `joy_menu` | options row 2 |
| 4 | Mouse | `open_mouse` | `optmouse_action` | options row 3 |
| 5 | Keyboard | `open_keyboard` | `optkey_action` | options row 4 |
| 6 | Performance | `optperf_init` | `optperf_action` | options row 5 |
| 7 | Display | `optdispl_init` | `optdispl_action` | options row 7 |
| 8 | Save | `optsave_init` | `optsave_action` | F2 in game, after each level |
| 9 | Abort | `abortconfirm_init` | `abortconfirm_action` | Esc, F10 |
| 10 | Help | `opthelp_init` | `opthelp_action` | options row 0, F1 in game |
| 11 | Options | `optmenu_init` | `optmenu_action` | front row 3, F12 in game |
| 14 | Direct3D | `open_d3d` | `update_d3d_options` | options row 8 |

Hot keys (`main.c:126-141`, only when `menu_mode == 0 && game_state != 0`): F1 help, F2 save, F3 load, F10 abort,
F11 `cycle_brightness`, F12 options (`keys.help_key` ... `keys.options_key`, `keys.h:31-32`). Esc opens the abort
screen in every mode except ModeStats and the intro (`main.c:121`). Sub-screens of Options return with
`menu_mode = 11`; Options, Load and Abort return to 0; Help and Save return to the mode they came from
(`previous_mode`, `old_menu`). The pause key works only while `menu_mode == 0` (`main.c:103-104`); the save screen
also clears `GAME_STATE.pause_enabled`. Screens opened in game call `SOUND_Pause()` on entry and `SOUND_Resume()`
plus, in ModeTraversal, `traversal_resume()` on exit. A typical `*_action`: navigation (`options_up/down/left/right`,
mouse hit test, Esc, `options_click`), `start_frame()`, text, `draw_pointer()`, `end_frame()`, `finish_frame()`
(`options_action`, `optperf_action` and the stats screens end with `timer_frame()`). Helpers in `optutil.c`:
- `options_up/down/left/right` (four copies): read the held-key words `up_key` ... (`keys.up` etc.) and auto-repeat on
  `GAME_STATE.blink_counter` (timer ticks): at once, again after 30 ticks, then every 3. Each report plays SND_PUSH.
- `options_click`: Enter (`accept_key` = `keys.enter1`) or a mouse button that was released since the last click.
  Every screen clamps the pointer to 590, 350 and maps y to a row only when the mouse moved or a button is down.
- `options_get_zoom(active, x, y)`: one global zoom animation. The active item is identified by its (x, y); it grows
  0.65 -> 1.0 over 5 units of `g_timing.g_frame_dt_ticks`, the previous item shrinks back.
- `save_heading(y, text)`: big centred heading split at the two characters `\` `n` (also used by `error.c`). It writes
  a NUL into the text resource and restores it. `draw_pointer`: frame 1 of sprite `ARROW`.
- Texts come from the language table by key (`gf_text_find`). Screen 600 x 360; big rows 36 apart from y = 31, small 16.

## 2. Front end (`options.c`)

`options_init(intro)` sets `game_state = 0`, opens `MISC\OPTIONS.BNI`, starts the looping `MAINSONG` and probes
`LASTGAME.SAV`: if `probeSave` accepts it, row 0 "Resume" exists (`resume_available`). `intro = 1` (program start,
death, end of demo or finish) plays the intro first; `intro = 0` (abort, failed load) shows the menu at once.
`options_finit` stops the song, drops archive, slide and FLIC and calls `memblock_reset_level()`.

Intro (`options_runintro`, state `playing_intro`, `GAME_STATE.intro_active = 1`); any key skips once all keys were
released (`can_skip`, `skip_key` = KEY_ANY). The variant is chosen from the archive contents:
- entry `PLAYMATE`: `intro_playmate` (Mac `options_runintro3`). 1 show MDKOPT and load `MISC\FLIC\SHINY.FLC` whole
  with a progress bar (`options_openflic_nodisplay`, 256 KB reads); 2 play; 3 load `PIE.FLC`; 4 play.
- no `INTRO2`: `options_runintro1`. `INTRO1A` = palette A (768 bytes), palette B (768), RLE picture at +1536
  (`unrle_pic`: signed count byte, negative = literal bytes, positive = run of the next byte, 0 = end; 600 per row).
  1 black; 2 fade in A, 1 s; 3 hold 3 s; 4 cross-fade A -> B, 2 s; 5 hold 3 s; 6 fade out, 1 s.
- `INTRO2`: `options_runintro2`. 1-4 as above, 5 second picture in its palette B, 6 hold, 7 cross-fade to A, 8 hold, 9 out.

Main menu (`options_action`), rows by `front_row`, texts `OPT0`..`OPT4`; up/down wrap and skip row 0 when there is
nothing to resume. 0 Resume: `options_finit`, `SAVE_LoadSavedGame(LASTGAME.SAV)`, on failure `options_init(0)`.
1 Start: `options_finit`, `MDK_StartGame(0)`. 2 Load: `options_finit`, `open_load()`. 3 Options: `optmenu_init()`
(the front end stays loaded). 4 Quit: `GAME_STATE.quit_game = 1`, `options_finit`.

Background: `MISC\FLIC\MDK12.FLC` if it opens (decoded into the MDKOPT entry used as a 600 x 360 buffer), else the
still `MDKOPT` (768 palette + 4 + pixels). Slide show: after 5 s without input (FLIC finished) `next_slide` loads
`MISC\MDKS_001.GIF` (600 x 360); slide 1 is shown 4 s without the menu texts, later slides 2 s each with them; the
first missing number returns to the background. If slide 1 is missing the show is off for the session
(`slide_index = -1` is never reset, `options.c:117,1250`). Right arrow advances; any navigation ends slide 1.
On a 486 (`GAME_STATE.check_speed`) the first frame runs `measure_speed()` and quits with text `FAIL486` below 30.
With the level-select cheat (`GAME_STATE.level_select`, `options.c:343-382`) item keys 3 to 8 start level number
3..8 in traversal (`options_setquickkey`, `start_level`), F starts the free fall of level index 4, S the stream of
level 0, D the statistics screen with random figures.

## 3. Options tree (`optmenu.c`)

Opens on row 9. `optmenu_init` saves the palette and loads `menu_palette`; `optmenu_finit` (Esc or row 9) writes
MDK.CFG if `config.modified` and restores palette and sound. Left, right and click all activate a row. With
`GAME_STATE.lock_controls` (option `-mapok`) rows 2-4 are hidden and skipped.

| Row | Text | Target |
|---:|---|---|
| 0 | OM_HELP | Help: `HELP_TOP`, lines `HELP_01`..`HELP_18` (a TAB splits a line into columns at x 4 and 150), `HELP_BOT`. Esc, Enter, click or an arrow key leaves. |
| 1 | OM_SOUND | Sound: loads `MISC\MDKSOUND.SNI`, plays `OPTSONG`. Rows: `config.soundfx`, `config.soundmusic` (0..100, step 10, left/right only, `SOUND_NewVolume`), Done. |
| 2, 3, 4 | OM_JOY, OM_MOUSE, OM_KEY | Joystick, mouse, keyboard: see below |
| 5 | OM_PERF | Performance test, then diagnostics page: see below |
| 6 | OM_SK_0/1/2 | `config.skill` 0..2, cycles in place (left = down, right/click = up) |
| 7 | OM_DISPL | Display: `config.brightness` 0..7 (`DSP_BRGT` with %d), detail `config.forcepcorrect` 0/1 (`DSP_DETL`/`DSP_DETH`), Done. Shows four 48-step ramps (grey, red, green, blue) in palette entries 64..255. |
| 8 | "Direct3D" (literal; "Video" in the port) | `open_d3d`: bilinear, smooth stream, masked textures, error detection, max texture size, Kurt blit/texture, screen fades, test, return; bits of `renderer_options` = `config.d3doptions` |
| 9 | OM_QUIT | return |

Joystick and mouse (`optmouse.c` is a copy of `optjoy.c` with other data; both use the `JOY_*` texts). Rows:
0 `JOY_TEST` (title), 1 enable (`config.joyon`, held in `saved_joyon` because the open screen turns joystick game
input off; `config.mouseon`), 2 `config.joytype` 0 gamepad / 1 proportional (mouse: `config.mouseyreversed`),
3 `JOY_QUIT`, one row per axis (joystick: up to 6 from `joystick_caps`; mouse: 3), then 16 action rows
`JOY_BA`..`JOY_BP`. An axis row cycles one character of `config.joywaxesmap` / `mousewaxesmap`: `0` unused, `A`..`F`
(mouse `A`..`H`) = function named by text `JOY_A<c>`. An action row is a bit matrix: column = physical button, click
toggles bit `action` of `config.joybuttons[button]` / `mousewbuttons[button]`; setting a bit first clears the bits
of `exclusive_buttons[action]` (`control.c:12`). Live buttons, a bar per axis and an X/Y cross are drawn.

Keyboard: 19 bindings in two columns of ten (`KM_LEFT` .. `KM_IUSE`, members of `config.key`), `KM_RESET`
(`default_keys`) and `KM_QUIT`. Click starts capture (`KM_DOIT`); the next `read_key()` scan code is stored, Esc
cancels. The key cap is one character from `english_keys` / `french_keys` / `german_keys`, chosen by the first letter
of text `LANG`. A key may be bound twice.

Performance: 96 rotating triangles with a synthetic 256 x 256 texture; bars for the references `PRF_P90` (2.83),
`PRF_P166` (1.93), `PRF_P200` (1.25) and this machine, each 125 / value, the value being the mean `g_timing.scale`
per frame, timed with `timer_mode = 0`. P stops the drawing, item key 0 clears the elapsed time. The first click
shows diagnostics (version, CPU from `GAME_STATE.cpu_type`: bits 0-3 family, bit 8 MMX, bits 16+ vendor; primary
DirectDraw adapter, video memory, bank-switching warning `DGW_BANK`); the second click or Esc returns.

## 4. Load and save screens

Load (`open_load`): enumerates `*.SAV` in the save directory with `_dos_findfirst`, keeps up to 8 characters before
a space or dot (`SaveName`, 9 bytes) and sorts with `stricmp`. Six level pictures `MISC\LOAD_<n>.LBB`
(n = `level_order[0..5]`) and their palettes go to `save_luts` slots 1..6 (slot 0 = palette on entry). The list shows
13 names: Up/Down, Home/End, PgUp/PgDn (repeat every 7 ticks), a typed letter or digit (first name not below it),
mouse with edge scrolling. On a new selection `previewSave` reads level, health, deaths and state: `state >= 1000`
(1000 + game mode, `savegame.c:778`) is a full save with its own 64 x 45 thumbnail and palette (`save_preview`);
below that a between-levels save, shown with the level picture. A bad file shows `SVBAD`. Click shuts down the
running mode (intro, free fall, traversal, stream, stats) and calls `SAVE_LoadSavedGame(path)`, on failure
`options_init(0)`. Esc, or click with no or a bad file: `optload_finit(1)` returns to the game or the front end.

Save (`optsave_init(simple)`), both variants capture a thumbnail first (`captureThumbnail(&save_preview)`):
- `simple = 0` (F2): only in ModeTraversal without a menu, not while `damp_loc.muse_action` or `damp_loc.level_ending`,
  and not while an alien of type `X_STRIKE` lives in `damp_loc.arena` or the shown neighbour `damp_loc.arenashow`
  (refused silently). Opens the name editor with the previous name.
- `simple = 1` (after the score screen `stats.c:197`, before the last level `main.c:199`): first asks `SV_ASK` with
  `ABORT2` / `ABORT3`; the proposed name is the next level number.
Editor: up to 8 characters from `key_character` (A-Z, 0-9, `_`), typed over the cursor (no insert), Left/Right,
Backspace, Delete, Home, End (raw scan codes 14, 111, 102, 107). Enter writes `<name>.SAV` through
`SAVE_RecordGame(path, &save_preview, simple)`; Esc leaves.

## 5. End-of-level screens (`stats.c`)

`stats_init(newgame)` (ModeStats) clears the alien and enemy pools, loads `MISC\STATS.MTI`, `MISC\STATS.BNI`, nine
sounds and the head model `XGHEAD` (`enemies[1]`); `stats.lut` is `menu_palette` with entries 64..255 replaced per
screen. `stats.mode` runs INTERIOR (picture `L1_INTRM`, white fade-in) -> DEBRIEF (map `L<n>_MAP`, teletype texts
`DEBTOP`, `DEB<n><outcome>`, `DEBBOT`) -> SCORES -> `level_index++`, `optsave_init(1)` -> MAP (next map, text
`BRIEF<n>`, inventory reset, health raised to 100) -> return 1, and `main.c:177-187` loads the level. `newgame = 1`
(new game, load of a between-levels save) starts at MAP. The outcome suffix is `player.savedflags & 0xe0000000`:
0x8.. `SS`, 0x4.. `F`, 0xc.. `FS`, 0xe.. `FF`, 0xa.. `SF`, anything else `S` (`stats.c:250-258`).

Every stage fades in (2 per second), then waits for a key: on PC `stats.endtimer` is never counted down,
`stats_runendtimer` only clears it on input (any of the 31 `keyinput` words, or Esc), then fades out. Esc
(`skipcurrent`) finishes the current animation; holding fire or jump (`speed`) doubles every rate.
Score rows, from the player record (`damp_loc.stats`, PS1 `dampy_stats`):

| i | Text | Value | Shown as |
|---:|---|---|---|
| 0, 1 | ST_SHF, ST_ACC | `num_cg_shots`; `num_cg_hits * 100 / num_cg_shots` | count; percent |
| 2, 3 | ST_SNF, ST_ACC | `num_sg_shots`; `num_sg_hits * 100 / num_sg_shots` | count; percent |
| 4 | ST_KILL | `nkills` of `naliens` | "k/n" |
| 5 | ST_HEAD | `numheadkills` | rotating 3D heads, at most two lines of 8; skipped when `GAME_STATE.effects_detail == 0` |

`naliens` / `nkills` are counted by `stats_registeralien` (`tr_alien.c:631`) and `stats_registeralienkill`
(`chunks.c`, `tr_alien.c`, `tr_bull.c`, `traverse.c`) only for models whose name matches an entry of `enemy_types`.
Each row waits 0.5 s, counts up at half its total per second (chain-gun loop, ricochets on the accuracy rows, `ALDIE`
for kills, one head per second), then slides from its large position (`score_rows`) to its small one (`score_rows_2`:
x, baseline, bar width, zoom in 256ths) while the next row starts.

Teletype (`stats_print_teletype`): 15 characters per second (60 fast), 80-byte line buffers, unchecked. Commands:
`\` + optional number + letter: `x` left x (default 0), `c` centre on x (300), `y` down by n (36), `n` new line
(n + 36), `p` pause n characters, `i` instant text on, `d` off.

## 6. Original bugs and quirks (all must stay)

1. `optkey.c:104`: `if (row > 10) row = -1` should test 9: with the pointer on its lowest line (y = 350) in the left
   column, row 10 is accepted and selects the first item of the right column.
2. `optload.c:67`: `open_load` returns early when no file exists, without resetting `last_save`, `bad_save`,
   `save_status`. `optload_action` then skips the NULL `save_names` only because `save_row == last_save` (line 290).
3. `optload.c:267-271`: a load started in ModeFinish (F3 is accepted there) does not call `finish_finit`;
   `abortconfirm_yes` does (`abortcon.c:92`). `optload.c:301,309`: `saved.level` from the file is used unchecked.
4. `optdispl.c:93-102`: `cycle_brightness` (F11) does not set `config.modified`: saved only if another option changes.
5. `optsave.c:167`: Enter saves only if the cursor is not at position 0 (`name_pos` is the cursor, not the length); a
   failed write leaves the editor open silently. `optsave.c:108`: deleting a character is an overlapping `strcpy`
   (the port uses `memmove`). `$` is accepted (`optsave.c:160`, `optload.c:241`) but `key_character` never returns it.
6. `optjoy.c:88`: `close_joystick(cancel)` ignores `cancel`; Esc keeps every change. `joy_limit` is set to 6 and never
   changed, so the tests at `optjoy.c:143,225,252` are constant (remains of a calibration sequence, inferred).
   `config.joybuttons` has 24 entries; `joy_buttons` is not limited to 24 here (`optjoy.c:122`).
7. `optsound.c`: `sound_selection` is not reset by `optsound_init`; the `fallback` branch of `sound_item` and
   `play_sound_song` / `stop_sound_song` are unused; every navigation plays two sounds (SND_PUSH and OPTBUTT).
   `GAME_STATE.sound_only` is only ever cleared (`main.c:398`, `optsound.c:69`), so the jumps from the front end
   through Options into Sound (`options.c:286`, `optmenu.c:123`) are dead.
8. `options.c:137-138,185-186`: the FLIC frame buffer is the `MDKOPT` archive entry itself, zeroed from offset 0,
   palette included. If a later `options_setup_display` cannot open the FLIC, the still picture is black (inferred:
   `binfile_get_raw` returns a pointer into the loaded archive, `bni.c:59`).
9. `options.c:599`: state 5 of `options_runintro2` leaves `intro_time = 1`, so the hold in state 6 lasts 2 s, not 3.
   `options.c:218`: `start_level` searches 8 entries of the 6-entry `level_order` (no overrun for levels 3..8).
10. `optperf.c:372-373,398-406`: `primary_adapter` keeps the description pointer of its call; it is printed after
    `DirectDrawEnumerateA` returned, and `adapter[0]` is uninitialised if no primary device is listed. "Paused"
    stops drawing and averaging but the elapsed time keeps running; `show_raw` is never set.
11. `stats.c:26-32`: `XG_BOMB1` is listed twice in `enemy_types`. `stats.c:87`: the interior picture is always
    `L1_INTRM`. `stats.c:196`: `level_index == 6` cannot occur, stats run only for indexes 0..3 (`main.c:195`).
    `stats.c:412-415`: `stats_draw_heads` computes `camera.scale` from `VIEW.width`, then sets `VIEW.width = 2.4`.
12. `optutil.c:170-194`: the zoom timer advances per call with `active`; a screen that draws its items twice per
    frame (stereo in `abortcon.c:132-143`) animates at double speed.
