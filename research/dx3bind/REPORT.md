# DX3 evidence for init_direct_input_ and the D34 imports

2026-12-18, MDKD3D.EXE, Watcom 11.0. Ledger SHA-256
`b0861eca8281e12f45bcdfbc17807192faff8a28a85995cc88ccdaca0f34d8ab`.
**The scratch gate returned STRICT, pending-binding.** No publication, full-ledger claim or new library credit.

## Replay from the root

```
python -I -B research/dx3bind/sdk.py
python -I -B research/dx3bind/replay.py
python -I -B research/dx3bind/crosscheck.py
```

All passed. Scratch logs are in build/dx3bind/{replay,crosscheck}.log. The replay copies gate.py and
compare.py into build/dx3bind/tools, installs the validator there and applies the patch to that copy.
The compiler wrapper still enforces the 42-character cwd using a shorter private directory name.
The scripts use the existing Capstone package and installed 7-Zip, read the downloaded SDK as data
and never execute downloaded files or linked images. Library hashes are in sdk.py and crosscheck.py.
See [DX3 provenance](../dx3/REPORT.md) for identical 3.0 and 3.0a library inputs.

## Format suppliers and reader

[sdk.py](sdk.py) ports [held2](../held2/REPORT.md). build() has no image argument.
The first section of each dilib object holds LIBC and OLDNAMES directives. Section 2 is .text.
The PUBLIC is symbol 6. Symbol 7 is the private array with suffix $S18691.
The DXGUID archive uses // long names. Each relevant dxguid_guidN.obj has .rdata between
.debug$S and .debug$T. Debug relocations stay outside the measured payload.

| DX3 member | AUTO interval | PUBLIC | Consumer field | Bytes | DIR32 |
|---|---|---|---|---:|---:|
| dilib1.obj | [00484ad0,00484b58) | _c_dfDIMouse 00484b40 | 0046eb28 | 136/136 | 4 |
| dilib2.obj | [00484b60,00485b78) | _c_dfDIKeyboard 00485b60 | 0046eb62 | 4120/4120 | 257 |

GUID member numbers 67/68/69/74/76/77 supply X/Y/Z/Key/SysMouse/SysKeyboard at
00499ca8/9c98/9c88/9cb8/9c38/9c48. All six 16-byte values agree uniquely in DGROUP.
Both complete placed payloads are unique in AUTO and disjoint from inventoried functions.
The validator checks every relocation offset, type, zero addend and exact symbol, including each
self-pointer, and exact intersecting HIGHLOW multisets. It also checks the two incoming references
per span, both SetDataFormat sequences and the two CreateDevice system GUID operands.
Bases are explicit placement hypotheses checked against the primary. No independent link-order
proof or credit for gaps, AUTO data generally, runtime functions, objects or sections follows.

The ledger gives src/share/wininput.c profile base. With explicit placement of init_direct_input_
at 0046ea04 the stock gate reports RELOC_NORMALIZED, 36/38 resolved, only these two missing.
Two fresh full-TU builds reproduce the stock stamps, six protected claims and existing data records.
Both staged comparisons give STRICT, 484/484 bytes, 38/38 fields, SHA-256
`8d5589d996d7aa146648d74d498ad2c9911588764a5347e5013754a20bb8cafb`.
The sole residual closure dependency is object-bss segment:_BSS at 0057ffc0.

All four replay tests passed. Each archive truncation or bad pin refused. Below the pins each
PUBLIC shift, repeated DIR32, changed target, type, addend or payload refused for both objects.
Wrong GUID bytes, overlapping owner, repeated payload, shifted base and duplicate, missing, extra
or crossing HIGHLOWs refused. Wrong TU, renamed reader, swapped symbol, relative field, wrong LOC
or nonzero OMF addend prevented STRICT. Returning either verified address plus four gave DIFF.

**Proposed installation after review and a written decision.** Copy research/dx3bind/sdk.py to
tools/dx3sdk.py and apply [gate.patch](gate.patch) to tools/compare.py. The fallback runs only
for those unresolved absolute Intel OMF LOC 9 EXTDEFs with no displacement or addend in the named
484-byte reader. It rechecks the pinned archives and primary on each use, recording dx3-format
dependencies. No symbols database or D34 change required. The supervisor still owns acceptance.

## Import experiment

D34 actually uses Watcom 11 DDRAW and DSOUND plus DX5 DINPUT. [crosscheck.py](crosscheck.py)
first rebuilt D34 and passed reviewed_order (existing D34c movie header drift reported).
It reused those objects and movie archive for two traces, substituting all three libraries together.
Each reproduced the 109 resolutions, first uses, defaults and library order. Each clean nodefaultlibs
link passed idata.verify with all 3,584 bytes including fill, 109/109 thunks, HIGHLOWs and targets.
The three .idata SHA-256 values equal the primary
`01bc8f18ea935a476574aa0aa3467c282b5d08beda15a72e7b36d37d7c925975`.

| Import | D34 offset/hint | DX3 offset/hint | DX5 offset/hint | PE hint |
|---|---:|---:|---:|---:|
| _DirectDrawEnumerateA@8 | 10310/8 | 7296/7 | 7544/7 | 2 |
| _DirectInputCreateA@16 | 1290/0 | 1248/0 | 1290/0 | 1 |
| _DirectSoundCreate@12 | 2052/0 | 1968/0 | 3948/3 | 1 |
| _DirectDrawCreate@12 | 8650/6 | 6164/5 | 6412/5 | 1 |

Offsets are decimal archive member header offsets. Each __imp_ alias selects the same member.
Member names DDRAW.dll, DINPUT.dll and DSOUND.dll and undecorated .idata$6 strings agree.
All four import by name, none by ordinal. DX3 vs DX5 COFF objects differ in timestamps and
section auxiliary record tails. Only DirectSoundCreate changes a hint. WLINK assigns per-DLL
hints starting at one, so **.idata does not discriminate**.

The unmodified idata.trace warning check rejects DX3. Its incomplete diagnostic link additionally
reports W1008 for LIBC.lib and OLDNAMES.lib via .drectve. The experiment requires exactly those
two extra warnings over D34 and checks the MAP libraries. The clean links produced no warnings.
A D34 migration would need separate review of trace policy, pins and member offsets.

## Other evidence and likely SDK interfaces

The full-file scan of all 87 DX3 and 183 DX5 DXGUID members found the same nine unique values.
The other three are IID_IDirect3D 00499c58, IID_IDirectDraw2 00499c68 and IID_IDirect3DTexture
00499c78. No DirectSound GUID or SDK-exclusive hit. Only two static (24,16) DIDATAFORMAT size
pairs exist. Neither SDK's joystick headers occur. No additional DIDFT construction appeared in src.
The reconstructed declarations are local. The following inferences concern original interfaces.

- share/wininput.c fits dinput.h. PUSH 0300h at 0046ea17 precedes CALL 0048e3be at 0046ea23
  (DirectInputCreateA). DX3 line 22 defines that version. DX5 lines 26-27 allow overriding 0500h.
  Both headers declare the two formats. DX3 line 135 defines DIDFT_ANYINSTANCE as 0000ff00 vs
  DX5 line 408's 00ffff00, explaining the seven mouse bytes in the library, independent of game C.
- main/ddraw.c and main/optperf.c fit ddraw.h. DDCAPS size 316 at 00473e05/16/36 and 00473f66
  matches DX3 through dwReserved6. DX5 defaults to 364 but supports DIRECTDRAW_VERSION 0300h.
- d3d/d3d_init.c fits d3d.h including d3dcaps.h. _enum_device@24 loads 43 DWORDs twice at
  00472e8f and 00472eb4 for REP MOVSD at 00472eb2/c4. Destinations differ by 172 bytes.
  DX3 D3DDEVICEDESC ends at dwMaxVertexCount (line 194). DX5 adds eight unconditional DWORDs
  (lines 208-211), yielding 204 bytes. This strongly favors the DX3 layout for whole-struct copies.
- share/winsound.c fits dsound.h. The five-field Win32 DSBUFFERDESC is 20 bytes in both.
  Header layouts and defaults support DX3, while literals or private declarations remain possible.
