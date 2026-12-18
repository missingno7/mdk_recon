# held2 | Technical review, 2026-12-18

Baseline 7879c0a, recovery SHA-256 b0861eca8281e12f45bcdfbc17807192faff8a28a85995cc88ccdaca0f34d8ab.
Run `python -B research/held2/replay.py` from the root. Four tests passed. See build/held2/replay.log.
All patches apply to scratch copies. The only rule change is [gate.patch](gate.patch) in tools/compare.py,
where gate.GateComparison delegates the decision. No inventory, ledger, source, tool or oracle was installed or changed.
The tests use locked images, current base profile, gate.compile_checked, full TUs and D42's 42-character
ASCII cwd under build/held2/cc. Stock stamps agree. gate.protect and check_records retain 13 + 6 + 8
claims and their existing data records. Separate stable.py runs on the staged endlev and main copies gave
one variant each in 12 runs with three jobs (17974be4eba1 and d8f2560451e7). No whole-ledger replay or publication.

## 1. ENDLEV_PlacePolys_ 0040b438

**Current src/main/endlev.c is short.** It emits 172 B with all three correct JEs but gets both
`extent 172 != 176` and `boundary needs review`. The round 6 note described a candidate.
Reapply [r6bind/endlev.patch](../round6/r6bind/endlev.patch) in scratch. It uses draw_arena_current,
the fourth vertex and the BSP_PutObjectAtNode third argument (root or signed child index).
Now [0040b438,0040b4e8) has six resolved fields, exact sites, no missing fields and equal SHA-256
bff6bf409d56e7a51fe26d431e7ea2744f8e6a04afcfd0370a179314f12da12d. Only the boundary fails.

D7 holds the sole conflict 0040b18d. D18 shared_tail recognizes only 004153ec and the immediately
previous STRICT 00415368 at -132. Here five publics separate splitPoly_ and the reader.
The module offsets are 1468, 1965 and 2648 for owner, return and reader. Each JE at
0040b44f/45c/467 uses a literal in-segment rel32 (-712/-725/-736 decimal) to that same offset.
Both frames start 5589e55351525657. The tail 8d65ec5f5e5a595b5dc3 resets ESP to EBP-20,
restores EDI/ESI/EDX/ECX/EBX, then EBP and returns. The last jump goes to 0040b462.
HIGHLOW 0040af8c names the owner. CALL 0040c64b names the reader. Next entry is 0040b4e8.

**Proposed D18 addendum.** Admit only this named reader and conflict in primary src/main/endlev.c,
with the earlier claimed 668 B STRICT splitPoly_ at 0040af9c in the same CODE segment at delta 049ch.
Require the above entry witnesses, frames, three transfers and return, retain owner dependencies and
all ordinary extent, coverage, byte and fixup checks. Charge the return once to splitPoly_.
No generalized code-interior binding. Scratch result STRICT closed. Each altered displacement, wrong TU,
missing owner claim, altered owner tail or changed conflict independently refuses the reader.

## 2. init_direct_input_ 0046ea04

With explicit placement the 484 B row is RELOC_NORMALIZED, 36 of 38 fixups resolved.
The two missing absolute zero-addend fields are 0046eb28 _c_dfDIMouse and 0046eb62 _c_dfDIKeyboard.
Both push a format before SetDataFormat (+2ch). GUID_SysMouse and GUID_SysKeyboard at 0046ea46
and 0046eaa0 already resolve. symbols.check_target excludes AUTO data, and status lib currently
requires an inventoried runtime function and libscan evidence. The r6bind amendment cannot supply either.
The two proposed PUBLIC offsets alone predict all 484 bytes including the two addresses
(SHA-256 8d5589d996d7aa146648d74d498ad2c9911588764a5347e5013754a20bb8cafb). This is conditional only.

Run `python -B research/held2/sdk.py` (expected exit 1 for mouse). sdk.build takes no image input.
The placement hypotheses are explicit. The library supplies every unrelocated byte, symbol, offset,
addend and DIR32. MDKD3D is used only to test the predictions. No claim of independent link order.
The validator pins C:/tools/dx5sdk/LIB/dinput.lib (D34 research/idata1/inputs.json, 4164d8a8...)
and adds a local pin for dxguid.lib (1f41db91...). See sdk.py for both full digests.
It reads .text data from dilib1.obj and dilib2.obj, and .rdata GUIDs from guid122/123/124/130/133/134.obj
(X/Y/Z/Key/SysMouse/SysKeyboard) at 00499ca8/9c98/9c88/9cb8/9c38/9c48. All six 16 B GUIDs agree.
It tests full payloads, unique placements, absence of function overlap, exact intersecting HIGHLOW
multisets, internal targets and external uses. Neither eight-byte inter-member/trailing gap is credited.

| Member | Range and PUBLIC | Result |
|---|---|---|
| dilib2.obj | [00484b60,00485b78) +4096 | 4120/4120 B, 257 HIGHLOWs, exact |
| dilib1.obj | [00484ad0,00484b58) +112 | 129/136 B, 4 HIGHLOWs, refused |

Mouse differs at decimal offsets 10,26,42,58,74,90,106. DX5 DIDFT_ANYINSTANCE is 00ffff00
(dinput.h line 408). The image uses 0000ff00. DX5 predicts SHA-256 e6cc26e9192a7333c75d14a604dca9a68fd643f207e852ff703a897902132920,
whereas r6bind's 05fecd76... is the observed mouse span. No exact mouse supplier established.

**Proposed D40/D37 scope.** Withhold the combined amendment. If adopted separately, allow only the
verified keyboard PUBLIC at 00485b60 for the absolute zero-addend field 0046eb62 in this named TU and reader.
Recheck the archive and consumer on every binding and replay. No generic AUTO data or runtime credit.
Keyboard alone leaves RELOC_NORMALIZED with 0046eb28 unresolved. Require an independent exact mouse
source before admission. Tests reject altered archives, PUBLIC, target, type, addend, duplicate DIR32,
GUID or payload, missing/duplicate/extra/crossing HIGHLOW, competing owner and wrong keyboard address.

## 3. _WinMain@16 0040272c

**The review file alone does not restore this row.** MDK_Main is inactive (original-candidate).
Stock replay leaves the PUBLIC unplaced. With explicit placement the gate reports DIFF at +219h
and six missing fields. data_map anchors do not automatically provide external bindings.

| Field | Proposed independent binding |
|---|---|
| 004027cd | processor_type_ 0042db70, CPUID and three vendor literals |
| 004028c2 | init_direct_input_ 0046ea04, wininput map and GUID/device calls |
| 0040290a | gfx_init_ is matched alloc_screen_ 004162ec |
| 0040292a | load_archive_ is matched options_init_binfile_ 0042614c |
| 00402946 | check_cd_ 00479160, verify_cd candidate, cdcheck map, CD_NONE and MDK |
| 00402a22 | _hardware_missing is confirmed _is_software_device 00582a84 |

[main.amend.json](main.amend.json) stages four guarded identities including the startup PUBLIC
(CALL 0047c37f, WINAPI, RET 16). [main.patch](main.patch) uses three existing spellings.
With those correspondences today's unchanged object and the renamed build yield the same 856 B
with 111 fields resolved. Only 00402945 differs. The compiler emits e8 16 68 07 00, GOG b8 16 68 07 00.
Interpreted as rel32, each unique MOV followed by 85c00f85 leads to the independently mapped check
at 00402945 -> 00479160, MDK95 00401cf1 -> 0047cf40, MDK3DFX 004028bd -> 00474500.

**Proposed D14 disposition.** Retain the owner's code-equivalent note and unmodified STRICT denominator.
[oracle_patches.json](oracle_patches.json) is a technical review proposal pending supervisor adoption.
The test supplies oracle_patches.reviewed(img, path) to the normal comparison with the staged inputs.
Without that record DIFF. With it STRICT_RESTORED, restored_sites [00402945], original want and mismatch retained.
gate.verify collects this separately, gate.accepted excludes it. No pristine retail or behavioral proof.
Wrong call destination, another changed byte, missing field or opcode inside a fixup each defeats restoration.
