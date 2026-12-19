# MDK native port

This C17 build shares the reconstruction in `../src`. It needs CMake 3.20 or newer, a 64-bit compiler and
the SDL3 shared library development package (3.2 or newer). The tested platform is Windows x64 with
MinGW-w64 GCC 12.2, MinGW Makefiles and SDL 3.4.16. Use a matching x86-64 SDL package for your compiler.
The build reads only `port/` and `src/` in this repository.

## Build from the repository root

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

## Play with your own files

Install MDK or copy its data from your own disc. Use the directory containing `MISC/OPTIONS.BNI`,
`TRAVERSE`, `FALL3D` and `STREAM`. Keep the original subdirectories intact. The game expects trusted
original files. The port ships no data and does not launch a retail executable.

```powershell
.\build\native\mdk.exe --data "C:\GOG Games\MDK"
```

An explicit `--data` path takes precedence. Otherwise the launcher tries the `MDK_GAME_DATA` environment
variable, `data=...` in `mdk.cfg` under SDL's user preferences, `gamedata` beside the program,
its own directory and parents, then common GOG and Steam install paths. Game settings, logs and `SAVES`
use the user directory (normally `%APPDATA%\mdk`). Set `MDK_USER_DIR` to a separate writable
directory to isolate a test profile. Keep it outside the game data.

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
`--screenshot` saves the final 640 by 480 screen as a BMP. Omit the dummy drivers for interactive play.

This is a work in progress. Full playthroughs, save interchange and other compiler ABIs remain unverified.
See [architecture](docs/ARCHITECTURE.md), [source inventory](docs/PROVENANCE.md),
[decisions and limitations](docs/DECISIONS.md) and [licensing](LICENSE).
