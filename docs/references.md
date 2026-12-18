# References and provenance

All hashes: `config/asset_hashes.json` (SHA-256 of every file under `assets/`, taken 2026-12-12).

## Assets (owner-supplied, read-only)
| Asset | What it is (verified) | Notes |
|---|---|---|
| `assets/gog/MDKD3D.EXE` | PE32, WLINK 2.18, Watcom C/C++32 runtime (c) 1988-1995; timestamp 1997-06-30 17:45:59 UTC; 671,232 bytes; sha256 fabf7169… | GOG primary play task. Sections AUTO .idata DGROUP .bss .reloc. Asserts name `..\mdksrc\{main,share,d3d}\*.c` |
| `assets/gog/MDK95.EXE` | PE32, same toolchain; 1997-06-05 00:04:18 UTC; 684,544 bytes; sha256 e57bd63b… | Software renderer (Win95) |
| `assets/gog/MDK3DFX.EXE` | PE32, same toolchain; 1997-06-05 00:19:37 UTC; 646,144 bytes; sha256 920292c1… | Glide renderer; extra `..\mdksrc\3dfx\*.c` paths |
| `assets/gog/*.dll` (ddraw, glide*, 3DfxSpl*) | GOG compatibility wrappers (nGlide, DX wrapper) | Not game code; not targets |
| `assets/ps1_japan/` | Redump-style BIN/CUE, 30 tracks: track 01 MODE2/2352 data, 02-30 audio | Analysed by research/ps1 |
| retrobench.ai v0.4.15 | Matching-decompilation model benchmark (N64/IDO), read 2026-12-12; used for model routing (D13a) | external, self-reported |
| `assets/PC_GAMES.ISO` | Magazine cover CD (ISO9660); has `GAME\MAIN.EXE` 1,631,562 bytes 1996-09-04 + DOS4GW.EXE | Analysed by research/demo |
| `assets/CDZone47.img` | PC Zone cover disc image (format TBD) | Analysed by research/demo |
| `assets/MDK (Shiny Entertainment)(CD-MCR-062-AP-E)(Mac CD)(1998).iso` | Mac CD, Apple partition map + classic HFS, 252,291,072 bytes; supplied 2026-12-18, differs from the Toast image | Analysed by research/mac3 |

GOG install writes registry key `SOFTWARE\Shiny Entertainment\MDK\1.1`: the GOG files are probably the 1.1
patch level. Whether GOG altered the executables is open (docs/questions.md).

## External projects (read-only checkouts under `refs/external/`, cloned 2026-12-12)
| Repo | Commit | Notes |
|---|---|---|
| github.com/nautilusbits/mdk-godot | d6ce122f263dc76b3327575a3480b5a885c93a86 (2026-10-09) | RE of MDKD3D.EXE, Godot reimplementation |
| github.com/nautilusbits/mdk-sdl | 367cc6fcddf34de3195a0ece71a010deb06820fd (2026-11-21) | SDL port |
| github.com/alexbeavs-ps1-ports/mdk-recomp | bef8ed8845d2e3b925657655a7ce217707b4a9e4 (2026-11-16) | PS1 static recompilation |

## Local toolchains
`C:\tools\watcom-*` (9.5a–11.0), `openwatcom-1.4`, TASM/MASM, DirectX SDKs 5–7, Ghidra 11.3.1/12.1. See
`config/toolchain.json` once pinned.

## Sibling projects (method reference, read-only)
- `D:\Prog\cyberstorm_recon` @ bb477ed — Watcom 10.6 Win32 PE (closest target); tools ported to `tools/`.
- `D:\Prog\rayman_recon` — Watcom 10.6 DOS PMODE/W; `docs/watcom_playbook.md` lineage.
- `D:\Prog\ai_decomp` — matching-decompilation skill (methodology).

## Repository
- Remote `origin` = https://github.com/missingno7/mdk_recon (private), branch `main`. The supervisor pushes verified commits; workers never commit or push. Assets, extracted/, refs/, build/ and candidates/ stay untracked (.gitignore).
