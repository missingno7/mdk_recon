# rt1 | First runtime comparison of the playable build (2026-12-18)

Experimental build only (tools/playbuild.py, not the ledger). Our executable and the original GOG MDKD3D.EXE ran as
hash-checked copies made by tools/rundir.py (D56) in build/rt/play and build/rt/orig, each with the GOG ddraw.dll and
dxcfg.ini wrapper, the same MDK.CFG and its own Saves and Scratch. No asset was run or changed. tools/rtprobe.py
starts one copy, sends a timed key script and samples named variables from the process every 0.1 s
(ReadProcessMemory; addresses from config/symbols.json for the original, from build/play/MDKD3D.MAP for ours).

## Build

- st5 closes the link: 94 -> 0 unresolved, WLINK 11.0 exit 0, no UNDEFSOK (research/st5/REPORT.md). The PE has the
  original's size, 671,232 bytes, and section layout; contents differ (the experimental build is not byte-identical).
- GOG's executable replaces WinMain's verify_cd call with a nonzero constant at 00402945 (Q1). Our source keeps the
  call, so the first build waited for a disc dialog. playbuild now compiles src/main/main.c with
  -dverify_cd=play_disc_present, and play/nocd.c returns 1: the same branch as GOG, as the default, play only.

## Results

| Step | Original | Ours |
|---|---|---|
| Intro (playing_intro 2..6), no input | phases at frames 2, 33, 94, 155, 215; ends at frame 246 | same frames; starts ~1 s later |
| Menu after the intro, no input | game_state 0, ~30 frames/s | same |
| Enter at 14 s: briefing (game_state 6) | 14.23 s, frame 354 | 14.23 s, frame 354 |
| Enter at 22 s: freefall (game_state 2) | 22.73 s, frame 609 | 22.73 s, frame 610 |
| Freefall to traversal (game_state 3), no input | 38 s later, player at (0, 4, 9) | ~40 s later, player at (0, 4, 8.2) (run touched, see below) |

Startup, intro, menu, new game, mission briefing, freefall and landing in the first level all work in our build.

## Differences and runtime notes

- The first new game copies 12 MB of level data (TLEVEL.MTO, TLEVEL.SNO) to Scratch. With an empty Scratch the
  briefing came 3.1 s after Enter instead of 0.1 s. With Scratch filled the timing matched. Compare runs with the same
  Scratch state.
- In one of three early runs our build exited with code 1 after 2.2 s, before the intro. Not reproduced in the next
  four runs; open.
- The GOG wrapper puts the game window in front, topmost. There DirectInput (DISCL_FOREGROUND) reads the system
  keyboard and mouse and ignores window messages (src/share/window.c, winkeys.c), so rtprobe sends scan-code
  SendInput, only while the foreground window belongs to the game. Started without activation the window still comes
  to the front. On a private desktop the game exits at once with code 1 (Direct3D needs the input desktop).
- So the game also reads the user's own keyboard and mouse during a run. rtprobe compares GetLastInputInfo with its
  own sends; other input is logged as user_input and the run exits 2. The first no-input original run that left the
  menu by itself and the 100 s run of ours (abort dialog, return to menu) were such runs. Runs that need to be
  compared must be made while nobody uses the computer.
