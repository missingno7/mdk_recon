# Open questions and blockers

| # | Question | Status | Notes |
|---|---|---|---|
| Q1 | Are the GOG executables unmodified original retail files (v1.1 patch level?) | **answered: no (at least one site)** | 2026-12-12 lane core17: WinMain at 00402945 has `mov eax,imm32` (B8) where the source has `call check_cd` (E8); the imm32 equals the rel32 to check_cd (00479160) in all three GOG exes (MDKD3D, MDK95, MDK3DFX), a one-byte no-CD patch (E8 to B8 keeps the displacement; EAX nonzero means CD present). Evidence candidates/core17/winmain.json. Other patch sites: to scan (infra-5). PE checksum fields are 0 (no evidence either way). Pristine retail exe still unavailable. |
| Q2 | Exact Watcom release and flags | largely answered (D4) | per-TU flag variants still open |
| Q3 | Which portions are hand-written assembly | in progress | |
| Q4 | Does MAIN.SYM (PS1) describe the shipped PS1 executable; overlap with PC source | in progress (research/ps1) | |
| Q5 | What is on the magazine discs; is a 1996 build unoptimized | in progress (research/demo) | |
| Q6 | Struct packing: PC `anon_PLAYER` has an unaligned float at +199 (research/crosswalk) — -zp1 globally or per struct `#pragma pack`? Toolchain lane: WCC386 11.0 NT default packs to 8 | open | test with a matched function touching such fields |
| Q7 | Symbol DB key convention (C name vs Watcom external `name_`/`_name`) and merge of labels + PS1 originals | open → infra-3 | |

## Q8 Movie (MVE) library compiled with MSVC, not Watcom (opened 2026-12-12, lane movie01)
`[00485b80,00487c29)` is cdecl, 16-byte zero-filled alignment, and reproduces under MSVC 4.2 `/O2 /Ob0 /G4 /Gy`
(49 of 63 bodies equal with relocation fields substituted; discriminating examples 00485b80, 00485c70; Watcom
11.0/10.6 profiles do not). Likely a third-party movie-player library (MVE format) linked as COFF objects by
WLINK. Open: exact compiler build, original object membership and names, whether mve_decode (25 KB, asm lane)
is assembler. Needed: a COFF + MSVC 4.2 profile in tools/cc.py and the gate (per-TU toolchain override),
then STRICT proof is possible. Inventory class for this range (game vs third-party library) is a D-decision.

## Q9: Was tr_alcmd.c compiled without optimisation?
lean-vm01a (candidates/vm01a/REPORT.md) matched local_to_world STRICT only under the `debug` profile
(`-d2 -od`); with the base profile the oracle's argument spills to the frame ([ebp-0x24]..) do not appear at all.
Under `debug` the remaining 23 functions differ late (jump targets off by a few bytes, owned fill). Hypothesis: this
TU (home of the 104 KB interpreter) was built with -od, perhaps because of the function's size. Open: -od vs -d2 vs
-d1 discrimination, and whether other TUs share it. Tests must be one-axis probes on several functions.

## Q10 (resolved 2026-12-13) Retire src/include/mac_names.h
The D33 pass retired all 77 mappings present at integration. Old spellings remain in symbol aliases.
For port evidence, read name_class and evidence independently of the link status. A different,
unadopted medium spelling is recorded in name_candidate. See research/mac/pc_names.csv and
research/crosswalk/{names,globals}.csv by PC VA. All accepted functions and D32 scopes replayed.

## Q11: base-d2 output depends on the scratch path

**Mechanism found 2026-12-15 (research/q11/REPORT.md); gate pinned by D42.** WCC386 11.0 allocates absolute
paths on its heap; the cwd length shifts later allocations. setupob: the multiply optimizer reads a stale temp
pointer byte as a constant kind (wccd386.dll 7db1c). tr_alcmd (-d2): an uninitialised block field inherits a
previous block's alignment sentinel. Still open: the original absolute build path (setup_one_ob_'s natural
spelling matches only at cwd 37..40), and tr_alcmd's rare fixed-path variation with heap region order.
infra7 observed that nested or long scratch paths can change tr_alcmd.c output under base-d2 (consistent with
the recycled-memory alignment state, research/align). Canonical verification and promotion must use the
default short scratch root (as verify.py does). Open: the mechanism (path length in the compiler's memory
image?), a threshold, and whether the original build path can be inferred from the alignment state.

## Q12 | Which MASM built mve_decode?

**Answered for reproduction on 2026-12-13 (D38). Historical attribution remains open.**
DOS MASM 6.00B from disk 057 under DOSBox-X with `/c /Cp` reproduces 85/85
entries and the complete 6,464-byte data contribution. Use
`python -B tools/build_masm600b.py` to install the pinned pair.

The two discriminating features are the direction bit of `CMP AL,AH` and
the order of the three-byte alignment fill. Earlier probes found reversed
fill with 6.00 and 61/85 entries with 6.12 through 6.14. A fresh 6.11d
control matches all 84 fills but emits `38 E0` at 16 sites, limiting it to
77/85. Version 6.00B emits the required `3A C4` and preserves every fill.
See `research/masm600b/REPORT.md` and `build/integ11/results.json`.
Independent evidence such as original build records would help identify
the historical assembler. Matching bytes alone cannot identify it uniquely.
