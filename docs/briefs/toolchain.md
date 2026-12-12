# Task: identify the exact original toolchain of the PC retail executables

Targets (read-only): `assets\gog\MDKD3D.EXE` (primary candidate), `MDK95.EXE`, `MDK3DFX.EXE`. All are PE with
sections AUTO/.idata/DGROUP/.bss/.reloc, linker version 2.18 (WLINK), runtime banner "WATCOM C/C++32 Run-Time
system ... 1988-1995", assert paths `..\mdksrc\main\*.c`, `..\mdksrc\share\*.c`, `..\mdksrc\d3d\*.c`.
Your directories: `research/toolchain/` and scratch `build/tc/` (keep paths short for Watcom).
Local compilers: `C:\tools\watcom-9.5a-nt`, `watcom-9.5b`, `watcom-9.5c-nt`, `watcom-10.0`, `watcom-10.0a`,
`watcom-10.5`, `watcom-10.5-pck`, `watcom-10.6`, `watcom-11.0`, `openwatcom-1.4`; assemblers `tasm-*`, `masm-*`,
WASM in each Watcom. Closest prior project (read-only, reuse its methods/tools by copying into your scratch, do
not run them in place): `D:\Prog\cyberstorm_recon` — `tools/libscan.py`, `tools/cc.py`, `tools/omf.py`,
`docs/toolchain.md`, `docs/watcom_playbook.md`, `config/toolchain.json`.

1. Runtime library identification: match the statically linked runtime (startup, CLIB3R/CLIB3S, MATH, PLIB if
   any) member by member against each candidate Watcom release's NT libraries; report exact/unique member counts
   per release (like cyberstorm's 17 release-specific CLIB3S members). Determine register (3R) vs stack (3S)
   runtime.
2. Game code conventions: register-based (`-3r/-4r/-5r`) or stack (`-3s..`) calling convention, `-fp*` mode
   (x87 inline vs emulator calls), CPU target (`-3/-4/-5/-6` scheduling, e.g. 5r style instruction pairing),
   function alignment, stack checks (`__CHK` calls?), `-s`, `-zp` struct packing hints, C vs C++ (wcc386 vs
   wpp386; name mangling, `W?` symbols).
3. Experimental flag identification: pick ≥5 small self-contained game functions of different kinds (leaf
   integer, float math, loops, switch, call-heavy) in MDKD3D.EXE, write C for them, compile under the candidate
   compilers and flag sets, and find a configuration giving byte-identical code (relocations aside). Document
   each probe (flags → result) including failures. Determine whether one global profile or per-module profiles.
4. Identify hand-written assembly modules (renderer inner loops are likely asm): code not matching Watcom
   output patterns, segment/alignment evidence, and which assembler (WASM/TASM/MASM) if determinable.
5. Linker: WLINK version (2.18 = which Watcom release), import library/thunk layout, DirectX/DirectDraw/DSound/
   D3D imports and implied SDK version, other third-party libraries (sound libs? e.g. Miles/HMI), resource data.
6. Output `research/toolchain/REPORT.md` and `research/toolchain/toolchain.json` (proposed pinned compiler,
   flags, hashes of the compiler files used) plus `probes.jsonl` (one record per probe) and the probe sources.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
