# DirectX 3 SDK: the input format tables of MDKD3D come from it (2026-12-18)

**Finding.** The DirectInput data formats linked into MDKD3D.EXE are those of the DirectX 3 SDK `dinput.lib`, not DX5.
- `_c_dfDIMouse` (dilib1.obj, .text 136 B, 4 DIR32) at 00484ad0: all 136 bytes equal, the four fields resolve to
  _GUID_XAxis 00499ca8, _GUID_YAxis 00499c98, _GUID_ZAxis 00499c88 and the private array 00484ad0, and the image's
  HIGHLOW sites in the span are exactly these four. DX5's dinput.lib differs here at seven bytes (DIDFT_ANYINSTANCE
  00ffff00 in DX5, 0000ff00 in DX3 dinput.h line 135), which research/held2 had left unexplained.
- `_c_dfDIKeyboard` (dilib2.obj, 4,120 B, 257 DIR32) at 00484b60: all non-fixup bytes equal (as with DX5).
- The six GUIDs MDK uses (X/Y/Z axis, Key, SysMouse, SysKeyboard) in DX3 `dxguid.lib` equal the 16 bytes at
  00499ca8/9c98/9c88/9cb8/9c38/9c48.
So both tables now have an exact, independent supplier; held2's condition "require an independent exact mouse source
before admission" is met for init_direct_input_ 0046ea04 (fields 0046eb28 mouse, 0046eb62 keyboard).

**Provenance.** Downloaded with the owner's permission, never run, unpacked with 7-Zip into extracted/dx3sdk/ (not committed):
| Archive | Item | SHA-1 (matches archive.org metadata) |
|---|---|---|
| DIRECTX3.rar (DX 3.0, files dated Aug-Sep 1996) | archive.org/details/directx3sdk | 11b777e71afaba9cdad6e3f90c6959dd1fe15c9a |
| DIRECTX3A.EXE (DX 3.0a) | archive.org/details/directx3asdk | df671514a0c7c9b3037b06bbedac2a78dc327867 |

Libraries (identical in 3.0 and 3.0a), SHA-256:
- DINPUT.LIB d22f74ae0e7a5f972c0314df0796800762f7096e25f1bba2f10b30fbb1851ce2 (11,886 B, 1996-08-30)
- DXGUID.LIB d88e2b841e82c55b76f79c16189606cb3fbaaca06aa659d7a4cb590b57c90773
- DDRAW.LIB d76faea02fcd6ff491254a8413f63dda2e6a67a81115200150d84f46e0fe5db8
- DSOUND.LIB d08752225301c5a563a4c8234e63d94110649c3361052074bfd88c79d9235349

**Scope and open points.**
- Proves the supplier of the two data tables and the GUID values. It does not prove where WLINK placed them
  (placement remains the explicit hypothesis held2's validator states), nor which SDK headers the game's C was
  compiled with.
- D34 links imports through the DX5 import libraries; whether DX3's import members reproduce .idata equally is
  untested. The SDK pin in config/ should follow the evidence (DX3) once that is checked.
- Admitting the binding changes the verifier's data-binding rules (held2's D40/D37 proposal), so it needs a
  written decision and the owner's approval.
