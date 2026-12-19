# What we learn from mdk-sdl

[mdk-sdl](https://github.com/nautilusbits/mdk-sdl) (Marek Draškaba, GPL-3.0, read at 367cc6f, 2026-11-21) is a
complete C++20/SDL3 port of MDK: every level, the fall and the stream, menus, movies, saves. It is the third
generation of one port (Godot GDScript, then C#, then C++) and reimplements behaviour from data files and
Ghidra study of MDKD3D.EXE. It does not compare against the running original. We copy nothing from it and
this note records ideas and where our evidence differs.

## Ideas worth taking

- **Layering.** Format readers that only turn bytes into data; one engine layer that alone includes SDL; a game
  layer that sees meshes, palette textures and keys. The native build separates file readers, game code and SDL.
- **One screen at a time.** The game runs one screen object per frame (menu, fall, level, stream, briefing),
  which is the original's `game_state` machine (0, 2, 3, 5, 6, 8). Our core keeps the original's own state code.
- **A small renderer interface.** Theirs is about six calls (index texture, palette, mesh, draw, image, present).
  The original's three renderers should give us a boundary of similar size (mdk_recon research/fx1).
- **Paletted rendering on a GPU.** 8-bit index textures plus a 256-entry palette texture keep the original look
  and its palette effects on modern hardware.
- **Finding the data.** An environment variable, a config file, the folders above the program and the usual GOG
  and Steam folders; a marker file; case-insensitive names (the GOG copy has mixed-case names such as
  `MISC/mdkfont.fti`). Settings and saves in the user's folder.
- **A hidden test mode.** Command-line switches that run a level headless for a number of frames, take a
  screenshot or a state hash, so every system can be scripted in CI.
- **Original and enhanced looks kept apart by design**, with a pixel test that the original look does not change.

## Where they had trouble

- **Depth buffer instead of the original's order.** The original draws back to front through its BSP; a depth
  buffer needs extra machinery for coplanar faces and for the two arenas sharing the depth range. Following the
  original's draw order may be simpler and more faithful.
- **Smoothing above 60 Hz** needs interpolation between fixed steps.

## Where our source is the better evidence

- **Timing.** The original advances one step per frame scaled by the measured frame time, in 120 Hz units with a
  smoothed delta, a carried remainder and a bound on ticks (mdk_recon src/main/timer.c). They run fixed 1/60 s
  and 1/30 s steps.
- **Random numbers.** The original uses Watcom's `rand()` throughout; their scripts use .NET's generator.
- **Arithmetic.** Their rounding and conversions follow C#; ours follow the original's code (with native
  arithmetic and corrections where supported by evidence).
- **Saves.** They keep their own JSON format; the original's save files are in src/main/savegame.c.
- **Effects.** They follow MDKD3D and do not draw what that build skips (for example the RIPPLE material);
  the 3DFX and software builds may have more (mdk_recon research/fx1).
- **Their open points**: the slide factor of object sweeps, the stream's light blend, the fall's radar colours
  and smoke trails, all approximations there and compiled code in mdk_recon.

Their `docs/formats.md` documents every data format with field tables; it is a useful map of what exists, but
our readers follow mdk_recon's source and its tests use the real files.
