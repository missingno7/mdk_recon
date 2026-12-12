# Follow-up: migrate the infrastructure to the identified toolchain (Watcom 11.0)

The toolchain lane (read `research/toolchain/REPORT.md` and `research/toolchain/toolchain.json`) found strong
evidence that all three executables were built with **base Watcom C/C++ 11.0** (`C:\tools\watcom-11.0`, not its
Updates directory): WCC386 C front end, profile `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`, runtime CLIB3R +
MATH387R + EMU387 (NT), WLINK 11.0. Four probes STRICT, five RELOC_NORMALIZED (bindings unproven). MDK95 contains
a large hand-assembly span renderer (0046EDC0..0047A764 in MDK95); MDKD3D 00401010..00401314 is frameless raster
code of open authorship; the large framed region from 00440BC8 in MDKD3D is probably several functions.

Same ownership as before: `tools/` (except psxsym.py/psxiso.py), `config/toolchain.json`, `config/oracles.json`,
`docs/verification.md`, scratch `build/infra/`. You may also write the proposed (not installed) inventory to
`build/funcs.json` and a proposed symbol file `build/infra/symbols_proposed.json`; do NOT overwrite
`config/functions.json` — write `build/infra/functions_proposed.json` and a diff summary instead (the supervisor
installs it after review). Do not edit `research/`.

1. `config/toolchain.json`: add install `wc110` (pin hashes of binnt/wcc386.exe, binnt/wccd386.dll, binnt/wlink.exe,
   binnt/wlink.dll, the libraries, include dirs h and h/nt) and profile `base` = the 11.0 flags above; make it the
   default. Keep the 10.6 profiles only as named alternatives for A/B probes (e.g. `wc106-frame`). Add a profile
   mechanism for per-TU flag overrides (e.g. a debug-style `-d2`/`-od` profile may be needed for some modules).
2. `tools/libscan.py` → scan the 11.0 libraries (CLIB3R, MATH387R, EMU387, plus the NT-specific ones) so the
   runtime library is classified as completely as possible; regenerate the proposed inventory and report how the
   runtime-library byte count changes (it was only 7,224 bytes with 10.6 — expected to be much larger).
3. Reproduce the toolchain lane's nine probes through the canonical tools (`tools/try.py` with profile base)
   using its `research/toolchain/probes.c` code (copy into `build/infra/`): the four fixup-free ones must come out
   STRICT through our verifier; for the five relocated ones, show what bindings would be needed and confirm
   STRICT with test-only bindings (clearly marked as unproven, not installed).
4. Inventory review: re-examine the 112 review holds and the 103,868-byte extent at 00440BC8 with the 11.0
   knowledge (calls, prologues `55 89 E5`, alignment, tables); split it where evidence supports; classify the
   frameless raster code at 00401010 and any hand-assembly regions in MDKD3D as `asm-candidate` (a separate class,
   not counted as game C) with the evidence. Record every boundary change and its evidence in
   `build/infra/inventory_changes.md`.
5. Add a `tools/xref.py` (or extend show.py) that lists, for a function VA: callers, callees, referenced data
   addresses, referenced string literals, and any `..\mdksrc\` path strings used by the function (these
   assertion paths are the main TU-identification evidence). Also a `tools/tumap.py` proposing TU groupings:
   contiguous runs of functions that reference the same `..\mdksrc\*.c` path string, with boundaries.
6. Keep `python tools/test_gate.py` green; add tests for anything new. Update docs/verification.md.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
