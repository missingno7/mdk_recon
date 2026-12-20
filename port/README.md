# MDK native port

## Install the Windows release

You need Windows 10 or later on x64, OpenGL 3.3 and your own copy of MDK.
The ZIP contains no game data.

1. Install MDK from GOG or Steam. Open the game folder containing `MISC`, `TRAVERSE`, `FALL3D` and `STREAM`.
2. Extract `mdk-port-0.1.2-win64.zip` into that folder. Keep the new `mdk-port` folder next to those four
   folders. Windows treats `mdk.exe` and `MDK.EXE` as the same name, so keep the port in its own folder.
3. Double-click `mdk-port\mdk.exe`. Leave `SDL3.dll` beside it. Press **Alt+Enter** to toggle fullscreen.

After installation the game folder can be read-only. Paste `%APPDATA%\mdk` into File Explorer to find
`SAVES\`, the game's own `MDK.CFG` and the optional `settings.cfg` for [video options](#video).
The port uses SDL's per-user preferences folder and leaves the original settings and saves alone.
To uninstall, remove just the `mdk-port` folder. This keeps your saves.

## Install the Linux release

You need 64-bit Linux with glibc 2.35 or later (Ubuntu 22.04, Debian 12, Fedora 36 or newer), X11 or
Wayland, OpenGL 3.3 and your own copy of MDK. The archive contains no game data.

1. Find the game folder containing `MISC`, `TRAVERSE`, `FALL3D` and `STREAM`. A GOG or Steam copy installed
   through Wine, Proton, Lutris or Heroic works, and so do the files copied from your own disc.
2. Extract `mdk-port-0.1.2-linux-x86_64.tar.gz` into that folder: `tar xzf mdk-port-0.1.2-linux-x86_64.tar.gz`.
3. Run `mdk-port/mdk`, or `./mdk --data "/path/to/MDK"` from anywhere. Leave `libSDL3.so.0` beside it.

Saves, `MDK.CFG` and `settings.cfg` go to `~/.local/share/mdk` (`$XDG_DATA_HOME/mdk`). File names in the
game folder are matched regardless of case.

## Build from the repository root

This C17 build shares the reconstruction in `../src`. It needs CMake 3.20 or newer, a 64-bit compiler and
the SDL3 shared library development package (3.2 or newer). The tested platform is Windows x64 with
MinGW-w64 GCC 12.2, MinGW Makefiles and SDL 3.4.16. Use a matching x86-64 SDL package for your compiler.
The build reads only `port/` and `src/` in this repository.

```powershell
cmake -S port -B build/native
cmake --build build/native --parallel
ctest --test-dir build/native --output-on-failure
```

For MinGW, put the compiler and `mingw32-make` on PATH. If CMake needs the generator and SDL location,
use this first command instead, adjusting the path to the directory containing `SDL3Config.cmake`.

```powershell
cmake -S port -B build/native -G "MinGW Makefiles" -DSDL3_DIR=C:/SDL3/x86_64-w64-mingw32/lib/cmake/SDL3
```

Windows builds copy `SDL3.dll` beside the executable. `-DMDK_BUILD_APP=OFF` builds the game library and
non-SDL tests alone. Machine-specific presets can go in the ignored `port/CMakeUserPresets.json`.

## Package a Windows release

Use the x64 MinGW-w64 toolchain with `gcc`, `windres` and `mingw32-make` on PATH. CPack comes with CMake.
Adjust the path to the SDL3 development package. Packaging needs no game files.

```powershell
cmake -S port -B build/rel -G "MinGW Makefiles" -DCMAKE_BUILD_TYPE=Release -DMDK_WERROR=ON -DSDL3_DIR=C:/SDL3/x86_64-w64-mingw32/lib/cmake/SDL3
cmake --build build/rel --parallel
ctest --test-dir build/rel --output-on-failure
cpack --config build/rel/CPackConfig.cmake -C Release -G ZIP -B build/rel
```

`build/rel/mdk-port-0.1.2-win64.zip` contains the stripped `mdk.exe`, `SDL3.dll`, `README.txt`, `LICENSE`
and `THIRD_PARTY.md` together under `mdk-port\`. Run `mdk.exe --version` to check the version or
`mdk.exe --help` for launcher switches. Both work without game data.
For unattended startup tests, `--frames N` with a positive frame count also suppresses error dialogs.
Errors still go to stderr and startup failures return a nonzero exit code.

## Package a Linux release

The release is built on Ubuntu 22.04 (GCC 11, glibc 2.35) against SDL 3.4.16 built from source, so that it
runs on that release and newer ones. The archive carries `libSDL3.so.0`, and `mdk` finds it beside itself
(RUNPATH `$ORIGIN`).

```sh
cmake -S SDL3-3.4.16 -B build/sdl3 -DCMAKE_BUILD_TYPE=Release -DSDL_TESTS=OFF -DCMAKE_INSTALL_PREFIX=$PWD/build/sdl3-install
cmake --build build/sdl3 --parallel && cmake --install build/sdl3
cmake -S port -B build/rel -DCMAKE_BUILD_TYPE=Release -DMDK_WERROR=ON -DSDL3_DIR=$PWD/build/sdl3-install/lib/cmake/SDL3
cmake --build build/rel --parallel
ctest --test-dir build/rel --output-on-failure
cpack --config build/rel/CPackConfig.cmake -C Release -G TGZ -B build/rel
```

With a distribution's SDL3 development package (3.2 or newer) the plain build above also works.

## Play with your own files

Install MDK or copy its data from your own disc. Use the directory containing `MISC/OPTIONS.BNI`,
`TRAVERSE`, `FALL3D` and `STREAM`. Keep the original subdirectories intact. The game expects trusted
original files. The port ships no data and does not launch a retail executable.

```powershell
.\build\native\mdk.exe --data "C:\GOG Games\MDK"
```

An explicit `--data` path takes precedence. Otherwise the launcher tries the `MDK_GAME_DATA` environment
variable, `data=...` in `settings.cfg` under SDL's user preferences, `gamedata` beside the program,
its own directory and parents, then common GOG and Steam install paths. Game settings, logs and `SAVES`
use the user directory (normally `%APPDATA%\mdk`). Set `MDK_USER_DIR` to a separate writable
directory to isolate a test profile. Keep it outside the game data.

## Video

Choose **Options → Video** from the main menu, or press **F12** during play and select **Video**.
Use Up and Down to select a row. Left and Right cycle its values. Enter or a mouse click selects
the next value. Press Escape or choose Back to return.

Display mode and VSync take effect immediately. With the enhanced renderer you can also change
render scale, anti-aliasing, anisotropic filtering, texture filtering, the 2D filter, view and
depth while playing. Scale changes in 25 percentage point steps from 25% to 400%. The menu
offers the MSAA levels your GPU supports. Anisotropic filtering requires linear texture filtering.
With the original renderer, **Direct3D options** opens the game's own controls and feature test.
Changing **Renderer** takes effect **after restart**. The page keeps showing the controls for
the active renderer until then.

The enhanced renderer uses OpenGL 3.3 core through SDL3. It renders 3D at the drawable resolution
with perspective-correct textures and colours. Sprites, the HUD and text share that resolution.
By default, the enhanced renderer fits the same 600 by 360 area to the window at 5:3 throughout
the game. Menus, transitions, movies and gameplay keep the same scale. At 2560 by 1440 this
gives a 2400 by 1440 picture with 80 pixels on either side. Narrower windows have bars above
and below. Smaller pictures such as the ending movie keep their position within the view.
Pause shows the frozen view. The quit and options menus clear to black as in the original.
The scope fills the same 5:3 view. Its decorative surround extends into any available margins.
Use `--view original` for the complete 4:3 page, including the original letterbox and scope rim.
If OpenGL cannot start, the port prints a diagnostic and selects the original SDL software renderer.

Alt+Enter switches between a window and fullscreen. In menus the game's pointer follows the
system cursor, so the window can be moved, resized or left; play captures the mouse while the
window has focus.

Video saves each change in the user directory's `settings.cfg`. You can also edit it by hand using
one `name=value` per line. The game keeps its own options, including Direct3D, in `MDK.CFG` beside it.
Command-line values override the file for one run. A switch becomes a saved preference only if
you change that same setting in Video. Alt+Enter alone leaves your saved display mode unchanged.
Use `--name value` or `--name=value`. For example, `--render-scale 125` and `--render_scale 125`
are equivalent. Invalid values produce a warning and restore that option's default.

| Name | Default | Values and effect |
|---|---|---|
| `renderer` | `enhanced` | `enhanced` or `original` |
| `view` | `fill` | Enhanced only. `fill` fits the 600 by 360 area at 5:3 on every screen. `original` keeps the entire 640 by 480 page at 4:3 |
| `window` | `1280x960` | Initial window width and height in SDL window coordinates, e.g. `1920x1080` |
| `fullscreen` | `off` | `desktop` uses the current display mode, `off` opens a resizable window |
| `vsync` | `on` | `off`, `on` or `adaptive` with ordinary sync as fallback |
| `render_scale` | `100` | Integer percent on each axis of the drawable (`fill`) or 4:3 page (`original`), 1–400, subject to GPU limits |
| `msaa` | `0` | 0, 2, 4 or 8 samples, limited by the GPU |
| `texture_filter` | `linear` | `linear` uses trilinear filtering on 3D and linear scaling on CPU images. `nearest` uses point sampling |
| `ui_filter` | `sharp` | `sharp` uses sharp bilinear scaling for indexed 2D images and text. `linear` smooths the full image and `nearest` uses the closest texel |
| `anisotropy` | `8` | 1–16 for linear filtering, limited to hardware support. 1 disables it |
| `texture_size` | `full` | `full` uses the source dimensions. `game` follows the game's Direct3D size limit |
| `depth` | `off` | `off` preserves draw order. `on` also tests depth and can change overlapping effects |

The last seven options and `view` apply to enhanced rendering. The original renderer always shows
the 4:3 page and keeps the filtering and texture size from the in-game Direct3D options.

```powershell
.\build\native\mdk.exe --window 1920x1080 --msaa 4 --render-scale 125
.\build\native\mdk.exe --view original
.\build\native\mdk.exe --fullscreen desktop --vsync adaptive
.\build\native\mdk.exe --renderer original
```

## Test with game data

Set the CMake cache entry to enable archive, level, model, movie and program tests. The program tests
use SDL's dummy drivers, with captures and separate user directories under the build tree. They include
an automated New Game run through freefall into the first level.

```powershell
cmake -S port -B build/native -DMDK_GAME_DATA="C:/GOG Games/MDK"
ctest --test-dir build/native --output-on-failure
```

To capture the front menu manually in a PowerShell session, run

```powershell
$env:SDL_VIDEODRIVER = "dummy"
$env:SDL_AUDIODRIVER = "dummy"
$env:MDK_USER_DIR = "$PWD\build\native\smoke"
.\build\native\mdk.exe --data "C:\GOG Games\MDK" --frames 360 --screenshot menu.bmp
```

`--frames` uses a simulated clock and closes the program after the requested game frames.
`--screenshot` saves a BMP of the final frame. Enhanced captures include the bars at the drawable's
pixel dimensions. Original captures are always 640 by 480. The dummy video driver exercises fallback.
Omit the dummy drivers for interactive play.

This is a work in progress. Full playthroughs, save interchange and other compiler ABIs remain unverified.
See [architecture](docs/ARCHITECTURE.md), [source inventory](docs/PROVENANCE.md),
[decisions and limitations](docs/DECISIONS.md) and [licensing](LICENSE).
