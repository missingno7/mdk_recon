# SDL3 gameplay soak

MinGW GCC 12.2, SDL 3.4.16, Windows x64, dummy video and audio, original software renderer.
The working-tree RelWithDebInfo suite and the staged UBSan trap suite each passed 15/15 CTests.
Each suite ran 30,000 active traversal frames and 35,703 game loop frames across six processes.
Coverage includes each opening area. No level was played to completion.

| Campaign | Data map | Total | Active | Moving | Firing | Jump | Chute | Scope | Zoom | Resumes | Final HP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 7 | 6757 | 5000 | 1592 | 2240 | 220 | 398 | 850 | 455 | 0 | 150 |
| 2 | 6 | 5572 | 5000 | 2121 | 2240 | 202 | 515 | 850 | 455 | 0 | 100 |
| 3 | 3 | 5934 | 5000 | 2518 | 2227 | 180 | 811 | 801 | 425 | 1 | 77 |
| 4 | 4 | 5934 | 5000 | 2533 | 2088 | 119 | 1462 | 255 | 91 | 1 | 100 |
| 5 | 8 | 5572 | 5000 | 2207 | 2111 | 220 | 578 | 850 | 455 | 0 | 21 |
| 6 | 5 | 5934 | 5000 | 2349 | 1773 | 183 | 519 | 404 | 182 | 1 | 12 |

Movement through zoom columns count frames and can overlap. Each run also spent 120 frames in
Options and 90 paused. All counters and the 19 distinct 640x480 BMPs matched between builds.
See shots.sha256 and build/soak/shots. The checks compare port runs, without a retail rendering oracle.

## Running

From the repository root with CMake and MinGW on PATH and SDL3_DIR set to the MinGW SDL3 package,
use these commands for the working tree. Each CTest has its own disposable profile and SAVES folder.

    cmake -S port -B build/soak/rel -G "MinGW Makefiles" -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_C_COMPILER=C:/msys64/mingw64/bin/gcc.exe -DCMAKE_MAKE_PROGRAM=C:/msys64/mingw64/bin/mingw32-make.exe -DSDL3_DIR="$env:SDL3_DIR" -DMDK_GAME_DATA=D:/Prog/mdk_recon/assets/gog -DMDK_SOAK_FRAMES=5000 -DMDK_SOAK_DIR=D:/Prog/mdk_recon/build/soak
    cmake --build build/soak/rel -j8
    ctest --test-dir build/soak/rel -L soak -j6 --output-on-failure

MDK_SOAK_FRAMES defaults to zero. A 1000-frame trial missed sniper mode on level 4.
The supported minimum of 3000 allows three cycles. A test has a 300-second timeout.
The game polls multiple times per tick. The first attempt held movement during traversal_init's
key-release wait and hit the stall check. The harness now releases all controls on entry.
The test checks modes, level, camera, position, frame progress, coverage and capture success.
Level 1 takes New Game, the briefing and 1141 freefall frames. Levels 2–6 use the menu's
level_select flag and SDL number keys mapped by level_order. Death selects Resume via LASTGAME.
An independent xorshift stream varies turn direction, duration and running. All controls use SDL.
The descent accepts steering. The jump key deploys the chute when falling during traversal.

## Sanitizer evidence

GCC could not link -lasan or -lubsan. Used GCC trap instrumentation with the following CMake flag.

    "-DCMAKE_C_FLAGS_RELWITHDEBINFO=-g -O1 -fsanitize=undefined -fsanitize-undefined-trap-on-error -fno-omit-frame-pointer -fstack-protector -D_FORTIFY_SOURCE=2"

- build/soak/san with current shared source traps in draw_anim at sprite_draw.c:136 before play.
- build/soak/other adds -fno-sanitize=alignment to isolate other checks. All six passed.
- build/soak/obs uses recoverable GCC instrumentation with observe.c for site collection only.
  Compile it unsanitized and archive as build/soak/libubsan.a. Replace the trap option with
  -LD:/Prog/mdk_recon/build/soak in a separate build. Relink test_soak after changing the archive.
  alignment.csv lists 433 distinct file/line/column/alignment combinations after the platform fix.
  These are repeated manifestations of packed access, including macro expansions.
- build/soak/trap uses the full trap flags above with no callbacks or excluded checks.
  Copy port and src into build/soak/stage, overlay research/soak/src there, use the staged port
  as the CMake source and a separate output directory for captures. All 15 tests passed.
  ASan memory coverage remains unavailable. Passing runs cannot rule out other paths or UB.

## Findings and proposed changes

(a) port/platform/ddraw.c, lockFrame. Freefall passes the packed Landscape.frame slot.
The 8-byte pointer store was misaligned. Copying the pointer with memcpy removed this report.
This is the only production edit. CMake and test_soak.c add opt-in tests only.

(b) Shared alignment assumptions. Full proposed copies are under research/soak/src.
- sprite_draw.c reads signed hotspot members directly. flic.c reads words and copies pairs at byte offsets.
- tr_alcmd.c and tr_alien.c decode unaligned script operands, tables, delta frames and animation keys.
- bni.c and readbin.c copy pointer outputs to packed slots without a typed store.
- traverse.h aligns the actor tail, actor stride, arena runtime pointers and floor and debris slots.
  This resolves faults in matrix math, freefall, scripts, AI, sound, collision and list traversal.
  The inasm.c and loadbsp.c reports also disappear with aligned shared inputs and output slots.
- chunks.h aligns successive effect matrices. bsp.h, materials.h and 3d_snd2.h allow native alignment
  for runtime nodes, material lists and samples. PC disk and save packet offsets stay separate.
- All six C copies passed tools/keep.py check TU --file COPY in the final sweep. Header edits are
  exclusively MDK_NATIVE blocks. Additional checks with staged headers passed for 3d_sound, drawbsp,
  traverse, chunks, loadmats, tr_alien and tr_alcmd. See build/soak/keep.txt.
  Earlier tr_alcmd checks varied by four bytes, including an unchanged-source control (D42).
  Six stable.py runs gave different whole-object hashes with no differing function hashes.
  Recheck before integration. No publication or new STRICT claim.

(c) No original gameplay defect established. The three deaths followed the game's normal resume path.
