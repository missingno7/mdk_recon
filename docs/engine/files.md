# From startup to shutdown

This guide follows the 32-bit Windows code in `src/main`, `src/share`, `src/d3d` and `src/movie`. Disk words below use the PC little-endian layout. Sizes are bytes unless indicated. References without a path use the named source unit.
See [menus and statistics](menus.md) for individual screens, [platform details](platform.md) for input tables, timing, audio and movies, [world](../world/world.md) for DTI and BSP, and [aliens](../aliens/aliens.md) for CMI and model animation.

## Process lifetime

`WinMain` (main.c:348-447) owns the game session. `GAME_STATE` names the packed `StateStruct` at `quit_game` (state.h:17-43). The first int is the quit request, followed by byte-sized mode and signed menu selectors.

1. `MemInit(-1)` enables heap diagnostics. Zero state, keyboard, mouse, joystick, loading and memory records. Enable the frame limiter, sound, effects, disc check and pause. Select 100 initial health, 10230 KiB and `TRAVERSE`. Record `processor_type()` and remove `debug.err` (353-375).
2. Read `mdk_nodie`, `mdk_development` and the first character of `mdk_language`. Tokenize the writable command line at whitespace, temporarily inserting NULs. `parse_option` accepts dash-prefixed tokens. `HEL` forces software emulation and `mapok` toggles control locking. Other prefixes go through `match_option` and can change memory size, data directory, language, diagnostic and device settings (231-317,376-385).
3. Select the speed check for CPU low byte 1-4 unless ignored. Initialize the window, DirectInput, configuration and game block. Load `MISC\MDKFONT.FTI` or `MISC\FONT%c.FTI` into game memory. The pointer called `gameInitialized` is also the early-error gate (387-397, readbin.c:451-472).
4. Initialize sound, input, display, colour tree and palette. Seed random numbers from wall time. Initialize option effects and archive, timing and fonts (398-408). The source calls `verify_cd` conditionally at 410. The distributed call site differs as recorded in docs/decisions.md D14 and D58.
5. The non-debug path reports BADEXE if `MISC\FONTG.FTI` opens. A software device reports missing acceleration. The normal branch calls `options_init(1)`, `ReadNPickups` and `event_loop` (412-427).
6. The common exit calls the empty `timer_start`, drops colour, graphics, sound and keys, then finalizes the active intro, fall, stream, statistics or traversal mode. It frees the game block, runs `MemTerm` in debug mode, closes DirectInput and the window, reports logged errors and clears temporary scratch files (429-447, timer.c:147-153).
7. `QuitGame(status)` is a shorter exit for fatal errors. It closes graphics, sound, keys and window, reports errors, clears scratch and calls `exit` (450-459). Window initialization failure returns 1 directly (387-388).

## Dispatch and state transitions

`event_loop` sets the floating-point control word and truncation, enables polygon sorting and alien splitting and loops until `state.quit_game` (main.c:74-215). Each iteration does the following.

1. Pump events, sample input and advance past invalid demos. Add the previous whole ticks to `blink_counter` and increment `frame_count`.
2. Pause is available in nonzero modes other than Finish without a menu. Pause suspends sound. Pause or Escape can resume outside the performance menu. While paused, `pause_message` draws the indicator for 30 of every 45 ticks and the loop skips dispatch (main.c:94-113, pause.c:16-44).
3. Update idle time. Escape requests abort outside statistics and the active intro, subject to the menu gate. Handle profiling toggle, `frame_hook` and, in order, help, save, load, abort, brightness or options (115-141).
4. A nonzero `menu_mode` takes the frame. The load, options, save, abort, sound, joystick, mouse, keys, performance, display and help branches call `SOUND_Process(NULL)` after their handler. D3D calls `update_d3d_options` alone. The declared HMI submode has no case (143-157, state.h:11-15).
5. Otherwise dispatch by `game_state`. The handlers below own presentation and timing. Transitions follow main.c:158-214 unless a different function is cited.

| Value | Handler and next state |
|---|---|
| 0 Options | `options_action` also catches unhandled values including 4 (SVGA). `MDK_StartGame` sets up game and level then enters `stats_init(1)` for briefing (mdkinit.c:24-29). |
| 1 Intro | `intro_init` allocates a 600 × 360 heat field. `intro_frame` updates rows 300-358 with a weighted neighbourhood, random cooling and palette indices 48-63, then reseeds the bottom row. No transition in the frame routine (intro.c:7-9,240-285). |
| 2 Freefall | On completion tear down fall. Positive health enters `traversal_init(0)`, otherwise return to options. |
| 3 Traversal | Run `traversal_action` until `endlev.finished`. The next dispatch clears it, finalizes traversal and initializes stream. Scripts can enter Finish separately (muse5.c:196-199). |
| 5 Stream | On completion clear video and finalize. Death returns to options. Surviving levels below index 4 enter `stats_init(0)`. Later indices select 5, open the save prompt and set LastSave. |
| 6 Stats | `stats_action` completes the sequence, then clear, finalize, reset palette and set up the selected level. Indices below 5 enter free fall, otherwise traversal. |
| 7 LastSave | When the menu releases dispatch, clear and reset palette, set up level 5 and enter traversal. |
| 8 Finish | `finish_action` finalizes traversal on the first frame, optionally runs the ending FLC, plays the movie, then returns to `options_init(1)` (finish.c:140-168). |

`MDK_SetupGame` reseeds with 12345, resets the three town counters to 1000, clears camera and player, sets width 2.4 and health 100 (mdkinit.c:51-64).
`MDK_UpdateGameTimer` subtracts smoothed ticks while positive except on index 5 or during the level ending. Expiry shakes the screen. If `damp_loc.varflags` bit 0x80000000 is set, add 0x20000000 and post OOT_LnA. Otherwise add 0x40000000 and post OOT_Ln. Both messages use type 3 for five seconds (31-48).

## Configuration, menus and input

`read_config` starts with `defaults` and the live renderer flags. It tries the `mdk_cfg` environment path, `C:\MDK.CFG`, then local `MDK.CFG`. With no file it returns immediately. After parsing, a zero `hduse` becomes 6 (readcfg.c:123-170,240-249).

- `ConfigKey` stores a name, type byte and destination address. The parser reads 256-byte lines, skips leading spaces and requires an alphabetic first character. Write `Name = value` with space before the equals sign. The scanner consumes the delimiter and then tests for another equals sign, so ordinary `Name=value` is skipped (172-203).
- Values end at semicolon or newline with trailing whitespace trimmed. `strmatchul` compares names. Decimal and hex entries use `strtol` with base 0, real entries use `strtod`, Boolean true starts with T ignoring case, strings copy verbatim (205-237). Unknown names leave defaults unchanged.
- `write_config` tries the environment path, the root path if source 2, then the local path. It writes CD and HD directories and `hduse` even when unchanged. Other entries compare against the corresponding offset in `defaults`. Boolean text is TRUE or FALSE (138,252-303).
- The front end offers resume after `probeSave`, start, load, options and quit. The options menu covers help, sound, controls, performance, skill, display and Direct3D. Modified settings are written on exit. [Menus](menus.md) describes the intro selected from OPTIONS.BNI, idle slide show, save restrictions and stats stages.
- `open_d3d` sets submode 14 and resets selection and test stage. Exit returns to 11. Renderer bits 1, 2, 4 and 8 control bilinear filtering, smooth stream, texture alpha and D3D errors. Bits 0x10000 and 0x20000 select player texture and screen fades. Unsupported alpha is cleared while drawing. Bits 30-31 select 64, 128, 256 or 512 pixels (optd3d.c:55-65,101-106,138-230, readcfg.c:243-247). Test stages 1-7 advance after two seconds each (optd3d.c:253,586-595).
- `abortconfirm_init` pauses audio and saves 768 palette bytes. Choosing No restores the palette and sound, then rebuilds options or resumes traversal. Choosing Yes silences sound and quits from Options, otherwise tears down the current mode and reopens Options (abortcon.c:35-95).

`mouse_key_read` first calls `update_keys`. `poll_keyboard` consumes buffered DirectInput events. The window scan-code path is the fallback. `KeyState` latches short presses between frames, and `update_keys` derives new edges against `previous` before reloading the latch from the live words (input.c:51-84, winkeys.c:30, keys.c:196-347).
Four 32-bit words address 128 scan codes. Movement, fire and look use held levels. Scope, turbo latch and item selection use edges. Demo recording and playback clear mouse and joystick state. Otherwise the game samples the mouse and optionally joystick 0.
`input_read_axes` combines those inputs into `ControlData` late in `tmove_damp` (tr_damp.c:771). Joystick axes are centred and dead-zoned at 0.2. Mouse deltas use configured scale, a 0.2 dead zone, division by smoothed ticks and a ±4 clamp (wininput.c:50-176, control.c:54-210). End-level flight, fall and stream have separate control functions.
New letters and digits enter a 32-byte history. `check_passwords` compares its suffixes after `timer_frame` and records single-use awards in `damp_loc.cheats_used` (keys.c:330-343, password.c:57-138, traverse.c:3178-3179).

## Timing

`time_ms` uses `timeGetTime` (wintime.c). `timer_frame` supplies the next simulation step through `g_timing` (mdktime.h:9-17, timer.c:43-133).

- The first measurement supplies one tick. With the limiter and drawing enabled, wait against `last_ms + 34`. Convert elapsed milliseconds to integer units of 1/120 s in `rate`, advance the baseline by the converted whole units and keep the new deadline.
- One game tick is 1/30 s. `scale = rate / 4.0`. Smooth ticks as 75% previous plus 25% current scale. Divide by 30 for seconds. Add `rate` to the remainder, take whole ticks by shifting right two and carry the low two bits.
- A zero whole step becomes one with no carry. Otherwise if either tick count exceeds four, both become four, seconds are recomputed and carry clears. Integer countdowns therefore still advance at high frame rates. `finish_frame` temporarily forces drawing and the limiter (135-145).
- Playback supplies recorded RATE values while a separate measurement tracks real time. If behind, suppress up to four successive draws. A larger lag than 50 quarter ticks or reaching the skip limit resets the comparison baseline (57-81). Simulation still runs.

## File selection and scratch copies

`SavePath` and `get_scratchpath` append SAVES and SCRATCH under `config.hddata`. `HardDiskPath` uses that root directly. Empty roots produce relative paths. A trailing alphanumeric, underscore, tilde or dollar sign requests an extra separator (mdkfopen.c:35-123).
`OpenDirect` calls `fopen`. `mdk_fopen_hd` tries HD then `mdk_fopen_cd`. The CD routine normally uses `cddata`. In mode 6 it tries HD first, temporarily switches to CD mode to construct the fallback path and restores 6. `FindData` returns an empty path on failure (201-247).

| `hduse` | Ordinary level and levelx | Overlay levelo | `ClearScratch` |
|---|---|---|---|
| 1 | CD | CD | keep |
| 2 (default) | CD | alias in scratch | keep |
| 3 | CD | alias in scratch | clear |
| 4 | scratch | alias in scratch | keep |
| 5 | scratch | alias in scratch | clear |
| 6 | HD then CD | HD then CD | keep |

`mdk_fopen_level` caches by basename. `mdk_fopen_levelx` uses the alias rules only in modes 4 and 5. `mdk_fopen_levelo` uses them in every mode except 1 and 6. Alias validation reads 256 bytes and calls `NameMatches` at byte 4 through the first dot of the original basename. The comparison masks each byte with 0xdf (mdkfopen.c:56-73,249-298, strmatch.c:57-73).
Debug mode additionally requires equal modification time and length (`SameFile`). A miss copies in 65536-byte blocks, reports progress before each block and copies file timestamps when stat succeeds (128-199). `ClearScratch` enumerates SCRATCH\*.* and removes matching files only in modes 3 and 5 (340-365).

`MDK_SetupLevel` maps through `level_order`. It preloads LEVELnO.MTO and LEVELnO.SNI as TLEVEL.MTO and TLEVEL.SNO in overlay-cache modes. Modes 4 and 5 also stage MTI, CMI, DTI, base SNI, traversal and stream files, plus fall resources below index 5 (mdkinit.c:66-133).
`loading_update_one` sets completed files and clears inner progress. `CopyProgress` sets current file bytes. `loading_draw` adds the inner fraction to the outer count and draws two 580-pixel bars when copying (loading.c:6-55).

## Archives and textures

| Reader | Layout and ownership |
|---|---|
| `read_bin_file_cd`, `readBinAlloc`, HD and level variants | Signed 32-bit size followed by exactly that many bytes. The CD convenience wrapper uses `MemAllocMsg`, the other readers call a supplied allocator. The sized levelx variant also returns the count (readbin.c:403-525). |
| `read_bin_lbm_cd` | LBB starts with 768 palette bytes, two unsigned 16-bit dimensions and width × height indexed pixels allocated separately (readbin.c:195-221). |
| `binfile_check` | BNI body starts with int count and packed entries of name[12] and unsigned 32-bit body offset. `strmatch` is exact. A miss returns NULL, while `binfile_find` reports a fatal data error (bni.c:5-56). |
| BNI accessors | Raw returns the entry address. File and ABB skip four bytes. BMSZ reads two 16-bit dimensions and returns pixels and their product. Only one archive pointer is current. All views borrow level memory and `binfile_finit` clears only that pointer (bni.c:13-32,59-82). |

`load_mat_table_mem` (loadmats.c:23-168) skips 16 body bytes then reads a count and 24-byte MTI entries. An empty table returns NULL. Each starts with an eight-byte name and 32-bit options.
For -1 the next word supplies `ysize` and eight bytes are skipped. Otherwise two floats give the minimum non-perspective distance and factor, then a body-relative offset points to the bitmap.
The normal bitmap header contains two unsigned 16-bit dimensions. Flags 0x10000 or 0x20000 select four words of 16 bits each. Word 0 replaces the option high half, word 1 is skipped and words 2 and 3 give dimensions. Pixels immediately follow.
The loader derives the power-of-two horizontal stride exponent and masks, calls `create_texture`, then clears the two masks overlaid by lookup fields. `fix_mat_lookup_x` resolves ten-byte names against main then arena materials, unless the main table is empty, in which case every result is NULL. Otherwise it uses an optional warning and `fallback_material` on a miss (326-388).
Base descriptors and image bytes use the caller's allocator. Arena descriptors use a separate heap allocation and borrow overlay pixels. `free_omats` releases textures and the arena table. `free_mats` releases main textures and clears the lists (39-47,193-246,402-406).

`load_overlay_init` skips 20 file bytes and reads the count and directory into level memory. Each MTO entry has an eight-byte name and absolute file offset to a size word. `load_overlay_alloc` visits each size and reserves the largest body once (loadmto.c:21-51, overlay.h:6-11).
`load_overlay` selects an entry, seeks, reads size and resets the cursor. `mto_load_arena_chunk` transfers up to 32768 bytes per call and returns 1 while more remain. `mto_close` closes the file and clears the buffer pointer (54-107). [World](../world/world.md) describes the palette, sound, material and geometry offsets inside that buffer.

## Memory ownership

`MemAlloc` and `MemAllocLevel` are heap allocations. Both reject zero, and options zero delegates to malloc. With tracking enabled each block starts with a packed `Packet` holding magic, size, next and previous links, file[20] and line. The circular root has magic 0x71625344. Live and level tags are 0x12345678 and 0x12345679 (mem.c:7-32,112-130,203-297).
Bit 1 adds a 16-byte `0123456789ABCDEF` guard on each side. `MemCheckBounds` reports and restores corrupted guards. `MemVfy` rejects other magic values. `mem_free` unlinks, sets 0x33abcdef and frees. `LevelFree` delegates to it. The Msg wrappers terminate on failure (43-89,299-352).
Bit 2 enables statistics output. Bit 4 makes `MemTerm` list outstanding blocks after checking them. `MemDump` sorts temporary records and writes addresses, sizes, sources and kinds (133-181,370-405).

`MemBlockInit` owns one tracked allocation of `memsizek << 10`. Suballocations round up to eight bytes (memblock.c:14-116).

1. `memblock_game` grows the permanent prefix. It also resets both level cursors, so permanent allocations must precede live level data.
2. `memblock_level` advances `levelend`. `memblock_reset_level` resets it to `gameend`, invalidating the whole level without separate frees.
3. `memblock_overlay` starts the reusable MTO area at `levelend` and assigns the rest to corridor geometry. It leaves `levelend` unchanged. Later level allocations can overlap the overlay.
4. `memblock_corridor` takes one slot from the bottom and one from the top. A third simultaneous request is fatal. `FreeCorridor` compares the returned address to the bottom to select the slot to clear. `memblock_finit` frees the enclosing block.


## Transient effects

The `chunk` lists hold moving effects, independent of file chunks. A node carries list links, arena and pending arena, callbacks, transform and delta matrices, speed, bounds, lifetime, priority and a union for the effect (chunks.h, chunks.c:105-133,298-346).

1. `CHUNK_Init` chains 96 level nodes through the circular doubly linked `unusedchunks` sentinel. Each arena has its own list head (traverse.c:2161).
2. `CHUNK_GetNewChunk` takes the free head. On exhaustion it needs a parent with an arena. Starting at the arena head, skip the parent and `processing_chunk`. Recycle the first remaining node only if its priority is strictly lower. Failure returns zero.
3. Inherit the parent's arena and append to its list. For a parent outside an arena insert immediately after the parent. Without a parent make a self-linked node. Reset flags and pending arena, set priority. Each constructor must initialize its own payload.
4. Traversal processes back then front before drawing (traverse.c:3068-3073). `CHUNK_ProcessChunkList` calls `runme`. Nonzero releases the node. Otherwise `newarena` moves it to the head of the player's arena or displayed neighbour, or discards it for any other destination. Insertion sort orders survivors by increasing priority then increasing life (chunks.c:597-648).
5. `CHUNK_ReleaseChunk` calls `STREAMER_Free` for flag 4 and frees the object list for flag 2. Unlink and push onto the free head (350-369).

`CHUNK_Process` multiplies the transform by `dmat` and projects the translation by speed times smoothed ticks (721-768).
`CHUNK_CheckMoveAndChangeArenas` tests the segment against its own BSP, then the player's if different, then the displayed neighbour if different and materials are ready. The first hit wins. Request a transfer if it belongs to another arena. Only on a miss call `check_connect` (1372-1393).
A hit places the chunk at contact, costs 20 life and changes velocity by `-1.4 (v·n)n`. Flag 1 breaks up debris on contact. A miss advances position and subtracts 64/900 from vertical speed per tick.
Deduct whole ticks from life. Flag 8 makes an explosion on expiry. Survivors pass through `FAN_Check` with mask 8, converting speed to units per second and back by factors of 30.

| Other update | Behaviour in chunks.c |
|---|---|
| Smoke, bubbles and wounds | `CHUNK_ProcessSmokeDropper` emits smoke (653-664). Bubbles grow and switch to BUBB_POP on collision or expiry for twice the frame count minus one tick (800-837). Wounds attach to a moving actor and shed slime (870-910). |
| Streamer | Spiral at 720 degrees/s, then switch after 1440 degrees to a 150-tick run (1213-1254). Move in seconds, reflect with factor 2 and offset contact by 0.1. Test the endpoint against eligible live actor boxes in the owning arena. Below 65000 hit points subtract twice the whole ticks. Record hits and kills. Deduct life inside the hit loop and again outside it (1273-1327). |

`CHUNK_InitBlits` builds sheets for trail, slime and bubbles. `CHUNK_GetBlit` lazily caches another sheet on the source material using the high option word as frame count.
`CHUNK_BuildBlit` starts with the ceiling of the square root as column and row counts. Remove rows while the smaller capacity would still exceed the count. Store pixel origins in the UV table, copy each frame by rows and create a texture. `CHUNK_UnInit` releases device textures before their bitmaps (chunks.c:136-246).

## Pictures and movies

### GIF

`gif_load` opens the supplied path directly and calls `gif_read`. Of the six signature bytes only GIF is checked. The seven-byte logical screen record can introduce a global RGB table. Packed bit 0x80 signals a table of `2 << (flags & 7)` triples (gifread.c:112-151,450-461).
The image descriptor gives left, top, width and height as four 16-bit values then flags. Bit 0x80 selects a local palette. Bit 0x40 records interlacing. The output is a linear buffer of width × height indices, with the last image and palette returned (266-313,430-447).

1. `gif_get_code` unpacks low bits first across length-prefixed sub-blocks. The minimum code size sets the initial width to minimum + 1 and the clear code to `1 << minimum` (gifread.c:14,319-342).
2. Clear resets width and the next dictionary index to clear + 2. Clear + 1 ends the stream. Each dictionary entry points into the output and includes the first byte of the next expansion. Width grows to 12 bits, with at most 4096 codes.
3. Copy a literal or a prior expansion. For the still incomplete previous entry copy length minus one then repeat the last output byte (347-399). Return 0 on success, -1 without an image, 1 for read error, 2 for bad data or 4 for allocation failure (430-447).

`gif_write` emits GIF87a, screen dimensions, 0xe7, two zeroes, 768 RGB bytes, one image at (0,0), minimum size 8, compressed data, zero length and trailer 0x3b (gifwrite.c:225-254).
`gif_compress` uses a 5003-slot hash table and clears a full dictionary. `gif_output` packs 9-12 bit codes into blocks of up to 254 bytes (81-119,164-223).
`save_screenshot` enumerates prefix*.gif, adds one to the highest numeric suffix and formats the suffix to fill an eight-character stem (256-283).

### FLI, FLC and the ending

`FlicHeader` is 128 bytes. It stores a 32-bit size, six 16-bit fields (type, frames, width, height, depth, flags), 32-bit speed, 60 metadata bytes, two 32-bit frame offsets and 40 reserved bytes (flic.c:8-38).
0xaf11 converts speed from 70 Hz to milliseconds and uses offset 128 for both starts. 0xaf12 uses milliseconds and the supplied offsets.
`FLIC_OpenMem` borrows an image. `FLIC_Open` shares a static pointer, using overlay space for the whole file or a 131072-byte level buffer for streaming. Flag 1 loops, 2 selects memory, 4 marks incremental loading. The caller supplies pixels and byte pitch. `FLIC_Close` closes the stream. `FLIC_FreeTempMemory` forgets the shared pointer (52-170).

`FLIC_NextFrame` can display frame one immediately and spend subsequent calls loading 65536-byte blocks. A loop consumes the extra ring frame to restore frame one, then seeks to frame two.
Each frame has a 32-bit size, 16-bit 0xf1fa, 16-bit chunk count and eight reserved bytes. Each chunk has an inclusive 32-bit size and a 16-bit type. Bad frame magic returns -3, unknown type -5 (180-257).

| Type | Handler (flic.c:260-386) |
|---|---|
| 4 / 11 | A 16-bit packet count precedes byte skip/count pairs and colour data. Skip in RGB triples. Type 4 counts triples with zero meaning 256. Type 11 counts bytes including zero and writes 64 palette entries. |
| 15 | Ignore the row packet count. Decode to width. A positive signed byte repeats one pixel, a negative byte copies literals. |
| 7 | Delta lines use 16-bit controls for line skips and packet counts. Each packet skips bytes then copies pixel pairs for positive counts or repeats a pair for negative counts. |
| 16 | Copy raw rows using destination pitch. |
| 12, 13, 18 | Ignore line compression, black and thumbnail chunks. |

`finish_start_flic` loads `MISC\FLIC\MDKEND.FLC` into level memory in blocks of up to 0x40000, with sounds from FINISH.BNI (finish.c:265-308). `finish_run_flic` handles the flash around frames 210-260 and holds frame 233 for 30 ticks (337-383).
`play_end_movie` opens `MISC\FLIC\MDKBZK.MVE`, registers allocation, input, palette and display callbacks, prepares track zero and steps to completion (432-461). [Platform details](platform.md) gives the MVE container, opcodes, sound ring and video surfaces.

## Saved games and demos

The shared file state holds one stream, a 512-byte write buffer, counters and two transformation bytes. `SAVE_WriteOpen` reserves two 32-bit words. `putByte` sums stored bytes and flushes every 128. `SAVE_WriteClose` backfills total file length and unsigned payload sum. `checkSave` compares both and seeks to offset 8 (savegame.c:16-20,182-215,231-281).
A packet contains four literal tag bytes, a signed 32-bit body size and the body. `SAVE_GetPacket` searches 32 slots. Ordinary reads and skips require the table size. `readSizedPacket` accepts up to the caller's limit (39-40,331-368,794-903).

| Order in `SAVE_RecordGame` | Contents (savegame.c:451-568,961-977) |
|---|---|
| SAVE 2 | Random key and step bytes. Starting with the next packet, XOR each byte with the key then advance the byte key by step (`putByte`, `getByte`). |
| THMB 3648 | 768-byte palette then 45 rows of 64 indices (savegame.h:7). `captureThumbnail` samples every eighth pixel and row starting at x = 44, minimizing absolute difference of packed 16-bit colours (savegame.c:938-958). |
| GAME 24 | Six ints in order, state, level index, reserved, health, deaths and air strike. Simple saves use 6 in Stats and 3 otherwise, with at least 100 health. Full saves use 1003 and actual health. |
| Full only, MORE 52 | Command table size as version, town timers, scope, frame, blink, sky, alternate target, event and position. |
| Full only, PLAY 239, DAMP 724, CAME 200 | Packed player, traversal record and legacy camera prefix. |
| Full only, repeated per arena | AREN 1126 includes the control actor. The saved `nverts` counts following ALIE 814 packets, `ntris` counts subsequent FAND 72 packets. |
| Full only, three BULL 252 | Bullet slots. Callback indices 0-3 select normal, homing, grenade and path updates (tr_bull.c:916-940). |
| SEND 0 | Writer terminator. `SAVE_LoadSavedGame` closes after game data without explicitly reading SEND (987-1031). |

`SAVE_WriteTravData` numbers each control and live actor from 1. Zero is a null actor ID. Arena and script references use 32-bit offsets from `ARENAS` and `command_table` respectively, with -1 for null. `storeAlien` converts type-specific fields. The writer clears song, overlay sound, debris and bullet transient links in its copies (savegame.c:22-33,403-546).

1. `SAVE_LoadSavedGame` reads SAVE, sets up the game, seeds 12345 and skips THMB. `SAVE_ReadGameData` uses states below 1000 directly and subtracts 1000 for full saves. It checks level 0-5 and health 1-150. Simple 3 starts traversal anew, 6 starts the briefing, 7 leaves dispatch to LastSave (773-791,987-1031).
2. `SAVE_ReadTravData` reads MORE and PLAY, sets up the level, calls `traversal_init(2)` and verifies command size. Read DAMP and CAME. A 200-byte camera gets three unit scales. A 212-byte camera includes them (628-661).
3. Copy selected arena state onto loaded geometry. Populate actor and fan lists, preserving list links. Then resolve IDs via `findAlien`, restore script and arena references, substitute the floor placeholders and restore bullet functions. Force the arena load, show current and optional neighbour and call `traversal_resume` (662-770,1077 onward).
4. `previewSave` reads through GAME for the menu. `probeSave` checks only the outer file (1033-1075).

`startDemo` opens `DEMODEMO_SET.TXT`. `nextDemo` splits each line into a demo filename and picture filename at a single delimiter. It resets the mode, opens `demo/<name>`, reads the game state and shows `demo\<picture>` before the level. `waitDemo` pumps input for 2000 `clock()` units with playback disabled (demo.c:55-150).
`SAVE_DemoPlayback` expects DEMO 0, KEYS 20 and RATE 4 before game data (savegame.c:905-927). During play `update_keys` consumes or records marker 1 and four pressed words. A real key ends replay. `timer_frame` supplies the matching rates. A packet failure can set `illegal_demo` and advance the list. DEND suppresses the mismatch dialog (keys.c:196-226, timer.c:57-81, main.c:86-92, savegame.c:851-858).

## Messages and failures

`GenerateMessage` looks up text and queues its pointer, type and duration in a four-slot ring. Bit 2 prepends at the read end. `HandleMessages` splits the literal pair `\n` into up to two 36-byte lines, advances the read index and displays the text on subsequent calls (message.h:5-21, message.c:12-126).
Bit 1 zooms in and out over half a second each. Another pending message doubles the rate of the steady display countdown. Stereo advances timers only on the first eye. `FlushMessageQueue` clears indices and timers (message.c:36-98,129-134).
`debug_error` appends to debug.err only in debug mode. `show_error` routes nested calls there. `display_error` and `report_error` present a modal screen and wait for mouse, accept or Escape. Fatal file, lookup and data errors call `QuitGame(999)` (debug.c:11-79, error.c:11-55).

## Original behaviour to preserve

The following apparent mistakes affect the original bytes. Keep them in matching code. [Menus](menus.md) and [platform details](platform.md) cover additional screen, input, clock, sound and movie quirks.

- `read_config` skips compact assignments because it consumes the equals sign too early (readcfg.c:172-203). Modes 4 and 5 budget 18 progress steps but issue only 13 increments, or 10 on the last level. The bar can stop short (mdkinit.c:75-133).
- The LBB reader checks the palette and pixel transfers but ignores both dimension read counts. Truncated input can supply a stale dimension (readbin.c:206-219).
- Missing overlay data formats a diagnostic then logs only the name. Short reads still advance by the requested count, potentially exposing stale bytes (loadmto.c:71-76,96-99).
- Tracked allocation counts increase even when malloc fails (mem.c:216-232,264-280). `MemDump` adds the leading guard size even when bounds checking is off. Failure to open the report leaks the temporary array (mem.c:383-398).
- GIF transparency and interlace flags are read without applying them. Repeated images replace earlier allocations. Error exits skip cleanup (gifread.c:430-447). The incomplete LZW entry repeats the last byte even when the first differs (gifread.c:186-188,278-313,372-385).
- The ending sequence advances the load counter even on a short read, so an incomplete image still reaches the decoder (finish.c:286-289,308).
- FLIC loading counts the whole file from the first frame offset and requests full blocks even at the tail. It ignores short reads. Delta decoding skips the last-pixel opcode, leaving that pixel unchanged (flic.c:144-146,186-204,345-347).
- The blit grid keeps an extra row on exact fits. The lazy cache has eight slots with 32 origins each and no capacity check. Streamer life falls once per actor hit in addition to the normal decay (chunks.c:82-89,148,207-227,1323-1325).
- GAME writes an uninitialized reserved int. Loading updates globals before checking the range. `last_time_left` takes duration despite a dedicated saved field. An unexpected short camera reports literal `found d` and continues (savegame.c:558-566,778-788,475,640,653-660).
- `probeSave` leaves `quietSave` set, suppressing later diagnostics. `SAVE_StopDemoPlayback` calls the writer close routine on the input stream (savegame.c:1068-1075,930-934,231-244). Missing demo lists reach `fclose` with a null pointer. The second failed-line test cannot run (demo.c:34,64-73,126-130).
- Four queued messages wrap the write index onto the read index and appear empty. Failed priority lookup leaves the read index changed. Long text has no per-line bound (message.c:15-27,37,108-125).
- The error dialogs start a frame before testing initialization or recursion. Long messages split using the heading length and temporarily modify storage declared const at the call site (error.c:14-28,43-45, debug.c:6).
