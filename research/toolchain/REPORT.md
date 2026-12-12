# PC retail toolchain evidence

## Recommendation

Use the **base Watcom C/C++ 11.0 NT installation** at `C:\tools\watcom-11.0`, with the register libraries and WLINK 11.0. All three builds independently support this release. The strongest evidence is the combination of 83 CLIB3R code extents specific to this installation even against its Updates directory, game code that separates 11.0 from 10.6, and the PE layout produced by 11.0 alone in the link controls.

~~~text
wcc386 -zq -bt=nt -mf -5r -s -oaxt -of+ -fpi p.c -fo=p.obj
wlink system nt_win option stack=80000 name mini.exe file w.obj,d.obj
~~~

The second line is a two-object header experiment. The first is a reproducing profile for ordinary framed game code. Exact historical executable revisions, switch spelling, per-file options and link order remain open. No original build scripts or symbol files are assumed. The local hashes identify the tested tools. See [toolchain.json](toolchain.json) for the proposed pin, including the compiler and linker DLLs.

**Evidence levels.** Verified observations are measured on the supplied PE files or the indicated controls. Historical attribution is an inference. All addresses below are preferred VAs, with half-open intervals. Results apply to research extents only. No canonical boundaries, verifier, source tree, pins or accepted state were changed.

## Runtime identification

[Counts](counts.json) are identical across the three targets for every scanned library. Each cell below gives single-placement exact+sites member candidates / release-exclusive candidates. The last column combines PLIB3R and PLIBMT3R. Dashes mean unavailable. Zeroes are measured.

| Local tree | CLIB3R | CLIB3S | MATH387R | MATH387S | MATH3R | PLIB R + MT R |
|---|---:|---:|---:|---:|---:|---:|
| 9.5a-nt | - | - | - | - | - | - |
| 9.5b | 3/0 | 0/0 | 1/0 | 0/0 | 0/0 | 0/0 |
| 9.5c-nt | - | - | - | - | - | - |
| 10.0 | 22/0 | 5/0 | 4/0 | 1/0 | 0/0 | 2/0 |
| 10.0a | 23/0 | 5/0 | 4/0 | 1/0 | 0/0 | 2/0 |
| 10.5 and 10.5-pck, each | 43/0 | 11/0 | 6/0 | 1/0 | 0/0 | 2/0 |
| 10.6 | 47/1 | 13/0 | 6/0 | 1/0 | 0/0 | 2/0 |
| **11.0** | **166/116** | 17/2 | **11/4** | 1/0 | 1/0 | 0/0 |
| 11.0/Updates only | 58/29 | - | 8/1 | - | 1/0 | 0/0 |
| Open Watcom 1.4 shared libraries | - | - | 3/0 | 0/0 | 1/0 | 0/0 |

MATH3S and stack PLIB variants had zero qualifying hits where available. The sole MATH3R hit in 11.0 is the same ldclass extent as MATH387R. The four exclusive MATH387R candidates are strtod, math87e, ldcvt and efgfmt. Other hits include sqrt387, asin387, atan387 and fchop. The standalone NT CHKSTK.OBJ files in 10.5 through 11.0 are COFF. Initial OMF parsing failed with "no MODEND". Reading the complete relocation-free COFF .text yielded zero hits.

### How to interpret the counts

* [libraries.py](libraries.py) adapts the sibling libscan approach to AUTO. It scans the named NT and shared libraries, including separate NT PLIBs where present. It requires a single nonempty CODE segment, full OMF initialized coverage, only four-byte fixups, a contiguous fixed anchor of at least eight bytes, equality of **all** non-fixup bytes and exactly the predicted PE HIGHLOW sites. Each counted member has one qualifying placement. Repeated placements, short wrappers and multi-segment modules are excluded from the count. The sibling short-wrapper inference pass is deliberately separate from this conservative definition and was not used. These are lower-coverage identification statistics, not a census of linked objects.
* [libraries.json](libraries.json) lists paths, SHA-256, eligibility and exclusions. Of 1,050 base CLIB3R members, 1,016 have code and 778 were eligible. [members.jsonl](members.jsonl) gives every qualifying candidate and its public VAs. The 166 include 24 without fixups. Evidence with unresolved fields is at most RELOC_NORMALIZED. Even equality without fixups does not identify a unique source symbol.
* Exclusivity compares the same image, start and size across all scanned library kinds, folding 10.5-pck into 10.5 and Updates into 11.0. Equal-length aliases can inflate candidate counts. There are **157 distinct CLIB3R extents, 112 exclusive to the 11.0 family and 83 specific to base 11.0** after excluding Updates. All 14 distinct 11.0 CLIB3S extents occur in CLIB3R. All 56 distinct Updates CLIB3R extents occur in base. The one 10.6-only candidate is stkwnt, a 96-byte prefix of the 116-byte 11.0 stk at 00481430 in D3D, including the latter's additional alloca helper in the longer extent. No separate 10.6 runtime is needed.
* [relations.json](relations.json) cross-checks relative external fields against candidate publics from 11.0 CLIB3R and MATH387R. In each image 695 agree, 29 are unbound and one conflicts. In D3D both mbsncmp and mbsnicmp fit at 0047B7E7. The field at 0047B80E leads to _mbcicmp_ at 0047EF5D, contradicting mbsncmp's _mbccmp_ at 00482140. This check is corroboration with alias candidates still present. It cannot certify all destinations or data.
* The old PLIB hits are two names for fatalerr inside the 11.0 CLIB xmsgwnt extent, at 004818C3 in D3D. A supplemental scan of individual segments in multi-segment objects found only a repeated eight-byte 10.0/10.0a PLIB fragment at one location per image, no 11.0 examples. No positive evidence for game C++ runtime linkage emerged.
* The 9.5a/c trees supply compilers and headers only. The 9.5b directory's compiler reports **9.5**. Its library label is the installation name. Open 1.4 here is DOS-hosted with only DOS and shared libraries. No NT compiler trial was possible for that tree. The 10.5 BINW C payload is truncated to 65,536 bytes. Compiler trials use the 567,558-byte replacement in 10.5-pck per its PROVENANCE.txt. Both 10.6 and base 11.0 CLIB3R contain the 1988-1995 runtime banner.

### Startup and ABI

| Image | PE entry | CRT destination | game WinMain candidate | __CHK | __CHP calls |
|---|---|---|---|---|---:|
| MDKD3D | 0047974C | 0047C2E6 | 0040272C | 00481431 | 267 |
| MDK95 | 0047D524 | 00480042 | 00401ABC | 004851E9 | 232 |
| MDK3DFX | 00474F82 | 004776AA | 004026A4 | 0047C915 | 291 |

The entry jumps to the 170-byte wmainwnt family. The following absolute word points to 00401003 and is followed by the banner. Four 11.0 CLIB3R startup variants share the 116-byte pattern. The destination, GUI subsystem, call to GetModuleHandleA and four pushed WinMain parameters favor cstrtwwt and wmainwnt. The narrow/wide wrapper variants alias after masking and require data provenance to separate completely. Six relative CRT calls per image resolve to the expected independent library candidates, including memset_, __GRO and exit_. The startup control object's external is _wstart_.

Register arguments are evident around 00402735 in D3D. The memset_ calls use EAX for destination, EDX for zero and EBX for count. At 00401320 the first four values arrive in EAX, EDX, EBX and ECX with another on the stack. Ordinary integer game calls fit Watcom register convention. WinMain, COM, Win32, variadic calls and floating parameters have different contracts. For example, 004402B4 loads the angle from [EBP+8], uses FSIN and returns with RET 4.

[images.json](images.json) records the exact scan bounds. Raw E8 target searches before the estimated runtime region find zero calls to __CHK, __STK, __GRO or the tested __FD arithmetic helpers in all three images. The CRT itself calls __GRO. CHECK helpers can be present without game stack checks. The bounds are heuristics, and E8 scans can include data. The 55 89 E5 frame signature occurs 1,104 / 1,013 / 1,063 times respectively, always at a multiple of four. Of those, 1,000 / 921 / 962 also have a direct-call candidate. Many starts are off a 16-byte boundary. These are pattern counts, never function inventory.


## Game code experiments

[probes.c](probes.c) contains independent C snippets, split at blank lines by [run.py](run.py). The names are descriptive. Selected intervals come from direct targets, control flow and final returns. The switch includes its 16-byte leading table. The other isolated bodies exclude inter-function filler. The adjacent pair control includes the two intervening padding bytes. Each isolated comparison uses the entire generated CODE segment, including any table. There is no truncation. [probes.jsonl](probes.jsonl) records 40 configurations times ten comparisons, plus four source controls. Each row has flags, compiler, source and oracle slice hashes, lengths, first difference, public names, fixup sites and disposition.

| Probe | MDKD3D interval | Bytes | Proposed profile | Discriminating observation |
|---|---|---:|---|---|
| relativeOffset | 0042EBB0..0042EBC6 | 22 | STRICT | unsigned guard and subtraction |
| absoluteOffset | 0042EBC8..0042EBDC | 20 | STRICT | sentinel comparison and addition |
| distanceSquared | 00417480..004174AA | 42 | STRICT | running sum and reused delta, eight-byte local area |
| sameString | 0043A040..0043A06D | 45 | STRICT | loop, register allocation and duplicated exits |
| putBuffer | 0042ED14..0042ED3E | 42 | RELOC_NORMALIZED | loop with byte load and call to 0042EC80 |
| applyIndex | 004240A0..004240C2 | 34 | RELOC_NORMALIZED | three calls to 00424194, 00424224 and 00431B00 |
| selectScale | 00433ADC..00433B25 | 73 | RELOC_NORMALIZED | entry 00433AEC, four table entries, dispatch reference and three stores to 00491CC4 |
| textWidth | 004159D4..00415A1E | 74 | RELOC_NORMALIZED | load and write-back of 00574424, fallback width six |
| smallTextWidth | 00415B8C..00415BD6 | 74 | RELOC_NORMALIZED | peer with 00574420 and fallback width four |
| offsetPair | 0042EBB0..0042EBDC | 44 | STRICT | overlapping control only, includes 8B C0 padding |

The nine disjoint slices span 426 bytes. The four fixup-free ones cover 129 bytes. Each of those four occurs exactly once in each executable at the locations in images.json. The five other slices agree byte-for-byte **when assigned the listed provisional addresses**, including table targets and PE relocation locations. External bindings were read from the target instructions before compiling and are not independently established symbol identities. A deliberate one-byte change to the putByte destination fails. None of these probes is a whole original TU.

### Which choices matter

* **Release and front end.** With identical C and the proposed options, all seven older C compilers reproduce the same four of nine bodies. In 10.6 sameString is 38 bytes, putBuffer 31 and selectScale 74 with first differences at +13, +3 and +0. The width functions have the right length but diverge at +22. WPP386 11.0 gives six of nine and loses sameString and both width probes. WPP386 generated W? decorated publics in the controls. The images have no COFF symbols, export directory or credible W? name strings. There are 25 / 24 / 26 distinct mdksrc .c paths. In combination with the PLIB results, **WCC386 is strongly favored** for the sampled code. C++ in another TU cannot be excluded from a stripped PE.
* **CPU and frames.** Every tested stack profile (-3s through -6s) fails all nine. With 11.0 C, -3r loses both loops and both width functions. -4r and -6r lose sameString. -4r also breaks offsetPair placement. Removing -of+ or replacing it with -of loses every isolated slice. The sample supports Pentium integer scheduling with forced traceable frames. It does not show that every module used it.
* **Optimization.** Removing -oa from -oaxt leaves seven successes but produces 84 bytes instead of 74 in both width routines. The observed cached pointer and store back reappear under -oaxt. Plain options, -ot, -os, -od and -ox all fail peers. -ox alone loses the adjacent-pair placement. Dropping explicit -s from -oaxt changes none, consistent with the compiler's -ox help including -s. Removing -s from the -ot control loses every body. -bm is neutral here. CreateThread is imported but also occurs in the small runtime-linked control.
* **Floating point.** Inline x87 with default scheduling or explicit -fp3 fits. -fp5 and -fp6 both lose distanceSquared. -fpc loses that and the switch with float constants. -fpi87 ties -fpi on every isolated body. However -fpi adds an undefined __init_387_emulator and requests EMU387, while -fpi87 requests NOEMU387 without that undefined symbol. The two NT-compatible 11.0 files have the same hash. Their two RETs and the priority-one XI and YI pointer pair make a useful combined signature. The -fpi link alone includes it, as do the retail images at 004793D8, 0047D598 and 00474C1E. This supports at least one -fpi object or an equivalent explicit reference. It cannot settle every TU.
* **Packing.** [packing.c](packing.c) returns 24 for char/double/int under the 11.0 NT default and -zp8, versus 13, 14 and 16 for -zp1, -zp2 and -zp4. All nine game probes are insensitive to tested packing. D3D at 004193E9 takes a base plus 0446h and loads floats at offsets 0 and 12. This suggests some sub-four-byte layout or custom data, insufficient to pin global packing. Leave it unset and test specific structures against actual field loads and array strides.
* **Source controls.** [initial.c](initial.c) uses the reverse sentinel branch and three simultaneous deltas. They fail at +6 and +5. The latter reserves 12 bytes. In textWidth, changing declaration order or removing the glyph local gives the same 74-byte length and wrong registers from +13. Earlier ternary and reversed-branch versions also failed. An exploratory four-argument range test at 0041EAA4 reproduced the argument order but missed the short equal branches. It is not counted among the nine.

## Hand assembly and profile boundaries

**Strong evidence for a software span renderer in MDK95.** A table at 0049BCB4..0049BD14 holds 24 relocated entry addresses in six groups of four. The code at 0046EDC0..0047A764 spans 47,524 bytes. There are nine zero bytes before it after a normal framed return and twelve after it before 0047A770. The start is paragraph-aligned but individual entries such as 0046F3D2 and 00471F82 have no uniform four-byte alignment. There is no 55 89 E5 frame signature inside. The code interleaves x87 work with saving seven registers, uses unrolled indexed-byte stores and carries arithmetic flags across loads into SBB/ADC for pixel stepping. See the 24 pointers and instruction samples in images.json. The PE does not reveal the original module names or exact number of objects.

[span.asm](span.asm) is a source-level encoding control for 0046EE4D..0046EE6D. [Assembler results](assembler.json) show full equality for those 32 bytes under TASM32 4.0 and 5.0 with -ml -m5 and MASM 5.10A /Mx. Both WASM 10.6 and 11.0 with -4r -q choose 01 C5 / 19 C9 where the original uses 03 E8 / 1B C9. MASM 6.00 ML failed in the DOS runner before assembling. The sample disfavors the tested WASM defaults. It does not separate TASM from MASM or prove a version. No whole assembly function is claimed.

**Separate frameless raster code, authorship open.** D3D 00401010..00401314, MDK95 00412970 and 3DFX 0040EF80 share 772 bytes except for the two HIGHLOW operands at +12 and +131. They save ESI/EDI/EBP, allocate 50h bytes, use ESP-relative temporaries, convert coordinates via floating-point bias and remap pixels four at a time. Two MDK95 calls target this copy. No direct E8 was found to the other two. MDK95 00415260 has a similar frameless opening. These may be separately optimized C or assembly. A universal -of+ C profile is unjustified. The unusually large framed regions beginning at 00440BC8 / 004388D8 / 0043A238 include dense dispatch and repeated frame-relative accesses. Lack of intervening prologues alone is poor assembly evidence.


## WLINK, imports and SDK

[link.json](link.json) records links of [link.c](link.c) and the distance probe. All six tested installations (9.5b tree, 10.0, 10.0a, 10.5-pck, 10.6 and 11.0) emit PE linker **2.18**. Through 10.6 the first section is BEGTEXT, .idata follows .bss and a stack of 80000 commits all 80000 bytes. **Only WLINK 11.0** in this test reproduces every compared header property of all three targets. These include the 128-byte MZ stub, characteristics 0182h, OS 1.11, Windows GUI subsystem 3.10, heap 8192/4096, stack 80000/65536, zero VirtualSize fields and section names, flags and order AUTO / .idata / DGROUP / .bss / .reloc. Whole headers, section sizes, object order and layout are not claimed. PE import and base relocation directories alone have nonzero sizes. No embedded PE resource tree, debug directory or overlay was found.

| Image | Named imports | Consecutive FF 25 thunk interval | CS-prefixed indirect call sites | DirectInputCreateA call |
|---|---:|---|---:|---|
| MDKD3D | 109 | 0048E13C..0048E3CA | 165 | 0046EA23 |
| MDK95 | 109 | 00491F1C..004921AA | 165 | 0046BD33 |
| MDK3DFX | 138 | 004894EC..00489828 | 161 | 0046DA03 |

There is one six-byte absolute IAT jump per import. Each DLL has a separate lookup and address table, with name hints starting at one in import order. Calls through thunks and direct 2E FF 15 references coexist. [images.json](images.json) enumerates names, hints, slot and thunk addresses and CS call sites. Three observations constrain the SDK.

1. All three import DirectDrawCreate, DirectSoundCreate and DirectInputCreateA. D3D and 95 also import DirectDrawEnumerateA. Each pushes **0300h** as the second DirectInputCreateA argument, consistent with the DirectX 3 interface. D3D uses IID_IDirect3D, IID_IDirectDraw2 and IID_IDirect3DTexture. The IID references at 004730C4, 00473F50 and 00474793 lead to calls through vtable slot zero, consistent with QueryInterface. No separate D3D DLL import is needed. The 3DFX build additionally imports 34 decorated functions from glide2x.dll.
2. The GUIDs were checked against C:\tools\dx5sdk\INCLUDE, whose dinput.h defaults to 0500h but permits overriding the version. [dx.c](dx.c) compiled with decorated stdcall externs. WLINK 11.0 with just the local default paths and ddraw,dsound,dinput failed to find dinput.lib. Supplying the DX5 COFF dinput.lib with Watcom's other two libraries succeeded. All three DX5 COFF libraries also succeeded, giving the same named imports and E8-to-FF25 pattern. [supplement.json](supplement.json) records both alternatives and the failure. The evidence supports a DX3-era API target. The SDK release and import archive provenance are unresolved.
3. WINMM imports joyGetDevCapsA, joyGetNumDevs, joyGetPosEx and timeGetTime. DirectSound diagnostics, soundset.c and MDKSOUND.SNI occur in the data. Import and printable string searches found no affirmative Miles, HMI, Smacker or Bink signature. Stripped or dynamically selected libraries remain possible.

## Reproduction and follow-up

Use PowerShell at the repository root with Python 3, pefile and Capstone. Only the sibling OMF reader is required at runtime. The other copied references were consulted for the scan method and compiler environment. All scripts work on verified, read-only asset bytes and write only to the assigned paths. No linked test executable is run. Existing outputs are replaced when rerunning the analyses.

~~~powershell
New-Item -ItemType Directory -Force build/tc
Copy-Item ../cyberstorm_recon/tools/omf.py build/tc
python -B research/toolchain/libraries.py
python -B research/toolchain/relations.py
python -B research/toolchain/run.py
python -B research/toolchain/controls.py
python -B research/toolchain/survey.py
python -B research/toolchain/pin.py
~~~

The last command checks the recorded tool hashes including the copied reader, original asset hashes against config/asset_hashes.json and the proposal, probe outcomes and header controls. The --write mode of pin.py creates a new proposal and should be reserved for an intentional remeasurement. The manifest includes alternative tools and library inputs as well as the proposed selection. The scratch path is short for the NT loaders. See the reduced environment in toolchain.json and run.py.

**Suggested next work.** Integrate the 11.0 base profile as a candidate. Independently bind the five relocated probes, then verify adjacent functions, trailing fill and data in their owning objects. Test the frameless raster code separately and recover a layout that discriminates packing. For the MDK95 block, compare a complete entry with forward branches, relocation order and table references under both assembler families. Exact historical flags beyond the tested distinctions require stronger provenance or a larger set of discriminating objects.

