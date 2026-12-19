# The MDK engine

How the reconstructed game works, for a C programmer who has not followed the reconstruction. Each document covers one
area, names the files and functions, gives `file:line` references, states units and conventions, and lists the
original behaviour that looks wrong but must stay (the bytes are the original's). Names come from the PS1 debug
symbols and the Mac traceback tables where those exist; everything else is a reconstructed name
(`python tools/symbols.py show NAME` prints a name's class and evidence).

| Document | Area |
|---|---|
| [world.md](world.md) | coordinate system and matrices, levels and arenas, BSP and collision, the camera, the traversal frame loop, game timing |
| [aliens.md](aliens.md), [opcodes.md](opcodes.md) | enemy objects, their allocation and lifetime, the alien script interpreter and its opcode table |
| [gameplay.md](gameplay.md) | the player record and movement physics, weapons and bullets, pickups, the stream and free-fall modes, end of level, 3D sound |
| [rendering.md](rendering.md) | projection and clipping, polygon sorting, materials and palettes, the Direct3D 3 execute buffers, 2D blits, text, HUD, presentation |
| [files.md](files.md) | file formats (BNI, MTI, DTI, SNI, GIF, FLC, MVE, CFG, saves, demos), the file layer, memory, start-up and shutdown, the top-level states, input, timing |
| [menus.md](menus.md) | front end, options, load and save, statistics screens |
| [platform.md](platform.md) | Windows input, timing, DirectSound and movie playback |

Conventions used throughout: world z is up; angles are degrees; matrices are 3x4 row-major floats; a tick is 1/30 s
(`g_timing.g_frame_ticks`, `g_frame_dt_ticks`), `g_frame_dt` is in seconds; game graphics are 8-bit palette indices
remapped to 16-bit RGB565 or RGB555 on the surface.

How the source relates to the compiler: `docs/codegen_rules.md`, `docs/decisions.md` (D59 explains `FIELD(name)` and
why some fields are read through their own symbols), `research/final1/fields/REPORT.md`. The native port's changes:
`port/docs/ARCHITECTURE.md`, `port/docs/PROVENANCE.md`.

The audits that accompanied these documents (889 findings with proposals and risk classes) are in
`research/final1/docs/*/audit.csv`; what was applied is logged in `research/final1/audit_apply/`.
