# Third-party software in the MDK native port

| Component | Used as | Licence |
|---|---|---|
| SDL 3 (Simple DirectMedia Layer), 3.4.16 tested | `SDL3.dll` beside the program on Windows, the system library elsewhere | zlib licence |

The Windows build with MinGW-w64 GCC links the GCC runtime statically, under the GCC Runtime Library Exception.
No other library is used: the file formats, the screen conversion and everything else are written in this project
or come from mdk_recon (docs/PROVENANCE.md).

MDK, its program, levels, pictures, sounds, music and movies are copyright Shiny Entertainment or its successors in
title. None of them is part of this repository or of any release.
