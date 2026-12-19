# Notes for the main document: options menus and statistics (details `../menus.md`, rows `audit_menus.csv`)

## Section to paste
**Menus.** There is no menu engine: each screen is `xxx_init` / `xxx_action` / `xxx_finit` with a static row index;
the byte `GAME_STATE.menu_mode` (`enum submodetype`, `state.h:11`) selects the one `*_action` the main loop calls per
frame instead of the game mode (`main.c:143-157`). Hot keys with no menu open in a game mode (`main.c:126-141`): F1
help, F2 save, F3 load, F10 abort, F11 brightness, F12 options; Esc asks to abort. A menu cannot be paused; screens
opened in game pause the sound and call `traversal_resume()` on exit. Shared input (`optutil.c`):
`options_up/down/left/right` (auto-repeat on `GAME_STATE.blink_counter`: 30 ticks, then 3), `options_click` (Enter or
a fresh mouse button), `options_get_zoom` (selected item grows 0.65 -> 1.0). The front end (`options.c`, ModeOptions)
plays one of three intros chosen by entries of `MISC\OPTIONS.BNI` (`PLAYMATE`, `INTRO2`, else `INTRO1A`), then shows
Resume (if `LASTGAME.SAV` probes good), Start, Load, Options, Quit over `MISC\FLIC\MDK12.FLC` or the still `MDKOPT`,
with a slide show `MISC\MDKS_nnn.GIF` after 5 s idle. Options (`optmenu.c`): help, sound (`config.soundfx`,
`soundmusic`, step 10), joystick, mouse, keyboard (hidden with `-mapok`), performance and diagnostics, skill
(`config.skill` 0..2), display (`config.brightness` 0..7, `config.forcepcorrect`), Direct3D, return; MDK.CFG is
written on leaving if `config.modified`. Load lists `*.SAV` (8-character names, sorted) with a preview: `state >=
1000` is a full save with its own 64 x 45 thumbnail, lower a between-levels save shown with `MISC\LOAD_<n>.LBB`.
Save: F2 (traversal only; refused during a cutscene, the level end or an air strike) and the question after a level.

**End-of-level screens** (`stats.c`, ModeStats, PS1 STATS.CPP names): INTERIOR picture -> DEBRIEF teletype over the
map (text by `player.savedflags & 0xe0000000`) -> SCORES (chain-gun shots and accuracy, sniper shots and accuracy,
kills of counted aliens, head shots as rotating heads; from `damp_loc.stats`) -> level index + 1, save question ->
MAP briefing -> next level. Every stage waits for a key (`stats.endtimer` is never counted down on PC); Esc skips an
animation, fire or jump doubles its speed. Teletype commands `\x \c \y \n \p \i \d` with an optional number.

## Five most important audit findings of this part
1. `optkey.c:104` off-by-one in the mouse hit test (`row > 10`, should be 9): y = 350, left column, selects item 10.
2. `optload.c:67` early return of `open_load` leaves stale state and a NULL name table; `optload.c:267-271` does not
   shut down ModeFinish before loading; `saved.level` from the file is an unchecked index.
3. `optdispl.c:97` F11 brightness never sets `config.modified`; `optsave.c:167` Enter tests the cursor position, not
   the name length; `optsave.c:108` overlapping `strcpy` (the `MDK_NATIVE` difference of that screen).
4. Misleading names: `function_keys` (`options.c:763`) is `keyinput.item3..item8` (item keys 3..8 start levels 3..8);
   `keys.debug_key1` is the F key; `optperf.c:118` writes the float 1.0e16 (`MinNonPerspDist`) as the integer
   `distance.signature = 0x5a0e1bca`; `mouse.keys` is the button mask.
5. Mechanical: `menu_mode` / `game_state` are bare numbers in every screen though the enums exist (about 27 sites);
   `#define click_a cycle_mouse_axis` and `"..\\mdksrc\\" __FILE__` for `SOURCE` can go with no code change; five
   entry points are `open_*` (ours) where the Mac convention is `opt*_init`.

## Could not determine
- Who sets the top three bits of `player.savedflags` (the name occurs only in `player.h:21` and `stats.c:250`).
- Whether `JOY_DIS`/`JOY_ENA` and `M_ENA`/`M_DIS` name the state or the action (`optjoy.c:227`, `optmouse.c:223`).
- The flag values 3 in `SOUND_Load(..., 32767, 3)` and `set_palette(..., 3)`; the unit of `g_timing.scale`.
- Where `display_row`, `previous_mode`, `save_name` are defined: `src/` has only `extern` declarations.
`src/` was edited by the integrator during the reading (FIELD() spellings, Damp member names, `optjoy.c:33`); line
counts did not change and all 228 rows were checked against the working tree afterwards.
