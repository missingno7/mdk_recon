# Task: PS1 Japanese release — extract the disc and the original debug symbols (MAIN.SYM)

Assets: `D:\Prog\mdk_recon\assets\ps1_japan\MDK (Japan) (Track 01).bin` (MODE2/2352 data track) + cue.
Your directories: `extracted/ps1/` (disc contents), `research/ps1/` (report + data), `tools/psxsym.py`
and `tools/psxiso.py` (you own these two tool files only).

1. Convert/extract the ISO9660 filesystem of track 01 (raw 2352-byte Mode 2 sectors; handle Form1/Form2 and XA
   files correctly — write a small Python extractor `tools/psxiso.py` if no suitable tool exists; 7-Zip 9.13 at
   `C:\program files (x86)\universal extractor\bin\7z` fails on the raw bin). Inventory every file with size and
   SHA-256 (`research/ps1/files.json`). Identify the boot executable (SYSTEM.CNF), all PS-X EXEs and overlays.
2. Find `MAIN.SYM` (or any *.SYM / map / debug file). Determine its exact format (Psy-Q SN Systems SYM, which
   version byte) and write a complete parser `tools/psxsym.py` covering every record type present (symbols,
   labels, source files, line-number records, function start/end with params and locals (register and stack),
   block scopes, struct/union/enum/typedef definitions with member offsets/sizes, global variable types, array
   dimensions, overlay records). Do not silently skip unknown record types: count them and fail loudly.
3. Emit machine-readable outputs in `research/ps1/`: `functions.json` (name, address, size/end, source file, line
   range, return type, params, locals with storage), `globals.json`, `types.json` (structs/unions/enums/typedefs
   in a normalized form), `sourcefiles.json` (file paths + which functions), `lines.json` if line records exist.
   Also generate `types.h`-style C rendering of the recovered types (`research/ps1/types_render.h`) for reading.
4. Establish the relation between MAIN.SYM and the executable on the disc: does the SYM describe that exact
   binary (check function addresses against code in the exe, e.g. jr ra / prologue positions)? Which overlays?
5. Summarize what information is present and absent (names, locals, line numbers, types...), the source tree
   layout it reveals (compare with the PC `..\mdksrc\main\*.c`, `..\mdksrc\share\*.c`, `..\mdksrc\d3d\*.c`
   paths embedded in the PC exe `assets\gog\MDKD3D.EXE`), and counts.
6. Cross-check with `refs/external/mdk-recomp` (a PS1 static recompilation project; it may already parse the
   SYM — see its `symbols.toml`, `psx_symbols.h`, docs). Note agreements/disagreements; do not copy its output
   as your result, derive it independently from the SYM.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
