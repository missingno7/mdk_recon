# Round 6 independent binding review

MDKD3D at 61c20a5. **Zero new STRICT functions.** One existing 292-byte claim closes. The two other byte-exact bodies are still held, and the 484-byte DirectInput match is diagnostic only. All 159 existing claims across ten TUs survived fresh pre/post comparisons. No source, inventory, catalog, verifier or ledger publication.

## Integration choices

* **ACCEPT** the five guarded changes in [amend.json](amend.json). The dry preview `python -B tools/symbols.py amend candidates/r6bind/amend.json` reports 2,383 rows including 626 confirmed and 28 hypotheses. The spelling of each confirmed PC role is inferred. No PC public spelling was recovered from a Mac or PS1 name.
* The catalog alone closes map_item_. [publish_manifest.json](publish_manifest.json) keeps all four optkey claims for optional replay immediately after **exactly** those five changes on the stated baseline, with source unchanged. [optkey.manifest.json](optkey.manifest.json) is the original pre-amend pubmk output. No re-publication is necessary for the identity change itself.
* Four separate patches are review artifacts. endlev.patch carries r5d's source correction as well as the arena rename. muse5.patch uses the same name. tr_alien.patch carries the two round 4 member corrections. draw_tri.patch demonstrates the canonical renderer call, with the C type caveat below. Each passes git apply --check. Other TUs are unchanged copies, with no empty patches. [peers.manifest.json](peers.manifest.json) is an **alternative**, only for that same amendment plus all four exact patches. It preserves 66 accepted claims in those four TUs and optkey, and requests no held or differing function. Check base hashes after applying changes. Regenerate if the integrator takes a subset, changes line endings or publishes anything else first.
* [sdk.proposed.json](sdk.proposed.json) is **withheld**. It is the proposed guarded amendment for the two SDK identities only after a supervisor-approved validation path exists. Current symbols.amend rejects it. No speculative inventory edit, standalone member symbol, or second renderer name is included.

## 1. Arena and ENDLEV_PlacePolys_

**ACCEPT** draw_arena_current at 00490dc0, D40 B with independent sites. The zero DGROUP word has precisely three primary HIGHLOW references. The Mac crosswalk gives both draw_arena and muse_draw_arena an arena_struct pointer. Each saves input EAX, respectively at 004185fe and 00478bf6, reloads it at 0041897e and 00478e60 and stores through 0041898b and 00478e67. The subsequent calls at 004189a8 and 00478e8a reach draw_bsp_, which calls PlacePolys at 0040c64b. Field 0040b46f (+37h through +3ah) loads the same word for comparison with the current polygon's +68h pointer. This explains the storage across all three TUs. PS1 globals.json independently describes external drawing_arena as a four-byte arena_struct pointer, a semantic parallel only. No defining TU is inferred from the stores.

**ACCEPT** the shared-return interpretation, **NEED-MORE** for gate admission. The pinned inventory already gives [0040b438,0040b4e8) with one range conflict. The Mac high-confidence BspNode pointer signature, separate caller, entry frame and the last jump at 0040b4e3 back to 0040b462 support that extent. Both calls at 0040b4bc and 0040b4de target the matched BSP_PutObjectAtNode_ at 0040c5b4. EBX tracks the root or signed child index. This supports r5d's three-argument correction.

The JEs at 0040b44f, 0040b45c and 0040b467 all reach 0040b18d inside splitPoly_ [0040af9c,0040b238). Both frames start 5589e55351525657. The tail 8d65ec5f5e5a595b5dc3 resets ESP to EBP-14h, restores the same five registers and returns. HIGHLOW 0040af8c points to the owner, already claimed STRICT. Fresh OMF offsets for owner, tail and reader are 1468, 1965 and 2648, with the same 49ch entry separation as the primary. There are five intervening publics. The 176-byte reader now has equal complete hashes and no unknown fields. The only rejection is boundary needs review.

Do not extend or split either function. Comparison.shared_tail currently checks an adjacent 00415368/004153ec pair. A written, reviewed exception for this **nonadjacent** pair would need to find the prior claimed STRICT owner by VA in the same segment, pin the primary, public offsets, exact conflict, frames, three transfer targets, tail, owner entry witness, caller and next entry, carry the owner's dependencies and reject any missing or changed witness. Count the return once in splitPoly_. A generic exception for jumps into code would be unsafe. No such change was made.

## 2. Polygon call

**ACCEPT** destination and role, **REJECT** introducing d3d_submit_polygon as a second canonical name. The single inventory caller has E8 43 28 06 00 at 0040f65c. Field 0040f65d adds 62843h to 0040f661, yielding 00471ea4. It has no HIGHLOW. Count three goes separately to 00471954. The other branch supplies vertices, UV, material and count in EAX, EDX, EBX and ECX. The callee preserves these inputs, calls the material routine at 00471f58, consumes projected offsets +8/+12/+16 with stride 24 and UV stride 8, and emits 32-byte vertices. At 004720a7..004720ee it appends triangles (base, base+i-1, base+i) for i starting at three. This distinctive topology is D40 A despite a single call. Mac draw_tri corroborates the caller's types. There is no corresponding platform proof of the Windows renderer spelling.

src/d3d/d3d_execute.c and the ledger's site map already use d3d_submit_fan_. A second address record conflicts, and metadata aliases do not link OMF externals. draw_tri.patch uses the existing fan name with the caller's Point3D2D view. The header still declares the old polygon spelling. The renderer defines struct Vertex *, a distinct C type with compatible accessed offsets and stride in this code. Unify the declarations and projected type before treating this diagnostic patch as a final interface. The field resolves exactly. draw_tri_ retains 36 differences beginning at +9ffh. The fan itself retains eight stack displacement differences.

## 3. Sound slots

**ACCEPT** both round 4 member corrections. **REJECT** new globals healthSound or nukeBlast at those addresses. The confirmed traverse_sounds base is 00574440. The existing packed TraverseSounds in src/include/tr_sounds.h supplies the addends. Mac and PS1 agree on both tr_alien routines, with medium PS1 confidence for the nuke mapping. The slot proof comes from the primary.

| Intended field | Independent initialization through SOUND_Lookup_ 00403c38 | Primary use |
|---|---|---|
| runner_sample +74h | RUNNER at 00494374, call 0041aef3, write field 0041aef9 to 005744b4 | 0043de49, then SOUND_SpotEffectOne_ 00402fd8 |
| explosion_sound +4ch | EXPLODE at 00494340, call 0041ae99, write field 0041ae9f to 0057448c | 0043f0bc, then SOUND_Start3DDup_ 00402db0 |

APPLE at 00494354 feeds health_sound +64h through 0041aebd. That would be the wrong pickup slot. Two more reads at 0043cc51 and 0043d4c5 corroborate the explosion slot. The corrected OMF externals resolve to the right addresses but appear at 0043de41 and 0043f0bb. Four previously unknown bytes per routine now contribute to the diagnostic score. Pickup still lacks four healthRun/healthIdle fields. Nuke has no missing field and still differs. No catalog change is needed.

## 4. Keyboard

**ACCEPT** all three hypotheses as D40 A. The historical matrix uses key_label for 00427a98. Mac traceback identifies map_item(int, char *, int), and the current ledger already claims map_item_. LANG at 004950f0 is a unique string, proven as local CONST through 00427b1a. The call at 00427b1e retrieves the setting. The default load precedes the null check. F and G checks at 00427b37 and 00427ba7 override it.

| Field | Primary | Distinguishing scan-code rows | MDK95 | MDK3DFX |
|---|---|---|---|---|
| 00427b2a | 004911d0 english_keys | QWERTY, brackets, ASDF | 0049aaa8 | 00491a40 |
| 00427b41 | 00491250 french_keys | AZERTY, QSDFGHJKLM | 0049ab28 | 00491ac0 |
| 00427bb1 | 004912d0 german_keys | QWERTZ, DC D6 C4 | 0049aba8 | 00491b40 |

Each has one primary site. Each 128-byte window occurs once per image, in the same order, with its own address reference. The layouts and dispatch independently distinguish the roles. The default label describes this program's mapping. No claim about every English keyboard locale or historical C spelling follows. [optkey.promote.json](optkey.promote.json) shows all four claims closed with the staged catalog.

## 5. DirectInput library data

**ACCEPT** both public roles at D40 A. **REJECT** an exact DX5 mouse object attribution. **NEED-MORE** for admission under the present verifier. The two exports sit in PE AUTO. The SDK COFF members happen to put these objects in .text. Neither interval overlaps an inventoried function. The current inventory records the keyboard array as data-in-code and the remaining portions as unknown.

[sdk.py](sdk.py) independently parses the COFF archive at C:/tools/dx5sdk/LIB/dinput.lib, decodes its symbol tables and places every DIR32 using the private array symbol or a GUID verified against INCLUDE/dinput.h. See [sdk.json](sdk.json) for file hashes, relocated hashes and every differing byte. The header defines the GUIDs near lines 64-73, the type masks near 397, both structures and externs at 422-445, and SetDataFormat at 714. Under the 32-bit ABI the six DWORD header fields are (24,16,DIDF_RELAXIS=2,data size,object count,array address). Both unique header prefixes lead directly back to the preceding array. All rows are (GUID pointer,offset,type,0).

| SDK public and object | Primary half-open span | Header | Size, count | HIGHLOWs inside | External push field, call |
|---|---|---|---|---|---|
| _c_dfDIMouse, dilib1.obj +112 | [00484ad0,00484b58) | 00484b40 | 16, 7 | 4 | 0046eb28, 0046eb34 |
| _c_dfDIKeyboard, dilib2.obj +4096 | [00484b60,00485b78) | 00485b60 | 256, 256 | 257 | 0046eb62, 0046eb6e |

* Mouse offsets are 0, 4, 8, 12, 13, 14, 15. The first three point to XAxis, YAxis and ZAxis at 00499ca8, 00499c98, 00499c88. Four button GUIDs are null. Types are 0000ff03 and 0000ff0c with bit 31 set only on indices 2, 5 and 6. Exactly seven of 136 bytes differ from placed DX5, at +10 decimal in each row. The original instance mask is 0000ff00 and DX5 uses 00ffff00. This excludes a byte-identical DX5 member and leaves the exact library version open.
* Keyboard row i uses GUID_Key at 00499cb8, offset i and type 8000000ch + 256*i for i from 0 to 255. All 4,120 placed bytes agree.
* In each of MDKD3D, MDK95 and MDK3DFX the same outcomes recur. Internal effective relocations match the complete COFF map at every non-null GUID and header+20. Each interval has exactly one exterior HIGHLOW, to the header. Each primary push precedes a device load from 00492280 or 00492284 and a vtable call at +2ch, slot 11, SetDataFormat. The platform crosswalk supplies no stronger proof of Windows SDK exports.

[wininput.object.json](wininput.object.json) places both OMF externals at offsets 1656 and 1714 in CODE. [controls.json](controls.json) checks the fresh object and fills just these independently verified addresses in a diagnostic copy. The resulting 484-byte SHA-256 equals the original 8d5589d996d7aa146648d74d498ad2c9911588764a5347e5013754a20bb8cafb. Six peers remain protected. The actual result is RELOC_NORMALIZED with two missing fields. The SDK amendment preview rejects 00485b60 and the explicit claim with --imply rejects 00484b40. No claim manifest is justified here.

### Proposed tool changes only

r5bind's narrow exception is sound if effective at both catalog and use sites. The schema can generate the complete relocation map, so storing another copy of 256 repeated entries or scanning SDK archives during every replay is unnecessary. The prototype [sdk.proposed.json](sdk.proposed.json) stores compact inline witnesses. Only a reviewed schema with independent constants can establish their truth.

1. In tools/symbols.py let amend copy sdk_data only on these two expect=absent, global, kind=data, status=lib rows. Reject renames, scope, aliases, ABI overrides, extra exports or witnesses on other rows. Preserve duplicate and collision checks. Dispatch explicitly in check and check_libraries to a common validator. Keep check_target, record, implicit hypotheses and ordinary libscan runtime-function checks unchanged.
2. That validator pins each name, schema, primary image hash, section, bounds, header VA, row shape, GUID coordinates and values, raw span hash and sole caller site to independently reviewed expectations. Require full file backing, no overlap with code or other claims, exact structures and GUID contents, exact internal HIGHLOW multiset and outside xrefs as above. Exclude the alignment gap and all private array addresses as exports. No TU coverage or boundary credit. Bindings and bindings should retain validated per-external site restrictions and source lib. Reject conflicting scoped or ledger entries.
3. In tools/compare.py guard Comparison.evaluate before resolve for either a restricted external or a reserved site. Require src/share/wininput.c, init_direct_input_ at 0046ea04, the corresponding site, exact OMF external, target method 6, FLAT absolute loc 9, zero raw addend and displacement, and matching original HIGHLOW and header address. Reject public shadowing, other sites, swapped symbols and every other field form. Preserve normal dependency recording and complete unmasked comparisons. gate.verify already calls check_libraries for lib dependencies. No changes proposed to gate.py, promote.py, libscan.py, inventories or scoring.
4. In tools/test_gate.py add positive replay with six peers and negatives for altered name, status, scope, image, site, relocation, addend, target, GUID, count, null button, mask, span, ownership, private address, unrelated AUTO and inferred binding. Require a reviewed decision, tests and a new normal proposal before counting any bytes.

## 6. CODE ownership

The prior leads in research/zero1/PROPOSAL.md and research/tumap/REPORT.md were checked against the installed spans, PE references and fresh objects. [controls.json](controls.json) records the positive observations and raw negative comparisons.

**0040fec0 — ACCEPT the radar template role, NEED-MORE for its owner.** The unique [0040fec0,0040ff78) interval begins with a zero now classified as padding. HIGHLOW 00412fb3 is its only relocated reference. ECX=2eh and rep movsd at 00412fbe copy 184 bytes to EBP-cch, precisely the stack allocation. Decoding 46 four-byte faces gives indices 0 through 24 and band counts 6, 12, 12, 12, 4. The Mac and PS1 crosswalks agree on FALL3D_SetupRadarModel. PS1 FALL_3D.CPP lines 3161-3226 give a local unsigned char [184] radarLUT at stack-200. This is strong independent evidence for a local initializer.

The current fall_3d CODE segment starts at FALL3D_StartWind_ with no prefix, contains no such template and uses external _radarLUT at object offset 12239. The single reader cannot establish which PC object emitted the data. The 280-byte routine stays RELOC_NORMALIZED. A natural typed initializer emitting the entire interval, a same-object fixup to its start and the correct first public at 0040ff78 with peer checks, or an original object/link map proving the contributor, would settle ownership. Keep the four bytes before 0040fec0 separate. Reject a general CODE external binding.

**00475fd0 — ACCEPT the optd3d prefix evidence, NEED-MORE for admission.** The unique [00475fd0,00475fe8) holds (0,0,80) and (160,160,210) as floats, consistent with scratch.target and eye. Filler classification consumes the first ten bytes. The two HIGHLOW operands 00476b0e and 00476b19 reference +0 and +12. Three movsd instructions at 00476b12..14 and three at 00476b23..25 consume both triples. These are two references from one reader, with no independent Mac or PS1 Windows renderer symbol proof.

[optd3d.object.json](optd3d.object.json) has 24 fully covered, identical leading bytes without fixups and the first public open_d3d_ at +24. The reader render_d3d_test_ at object offset 2828 fixes offsets 2846 and 2857 to its own CODE segment with addends 0 and 12. All 24 single-byte changes and four shifted starts fail raw equality. These are diagnostic controls only. The first 32 body bytes agree with 00475fe8. The gate rejects the unowned prefix, and the reader has seven differing bytes and six missing fields.

Recommend a written D9/D29 decision, independent review and inventory regeneration for only this 24-byte interval. Preserve [00475fc1,00475fd0) as padding and all function extents. An unowned data-in-code span with object_prefix=true already maps to leading_aggregate=24 in tools/funcmap.py inventory. Require the complete prefix proof, negative gate tests for changes in either triple or a shifted start, and replay before granting any credit. No prefix bytes belong in the 32-byte function count.

## Verification and handoff

The evidence files [oracle.txt](oracle.txt) and [platform.txt](platform.txt) include the pinned PE observations, Capstone disassembly, historical matrix, PS1 and Mac extracts. The data in [results.csv](results.csv) use parked.masked on unresolved fields, byte differences on the common extent and absolute length delta. A zero score alone confers no credit. Raw gate DIFF is UNRESOLVED. No equivalence claims. No matching search, scratch path selection or cross-path stability claim.

* [summary.json](summary.json) lists TU, phase, peer count, public, diagnostic differences, raw result, closure, missing count and first two problems. Full *.pre.json and *.post.json retain every public. The pre phase uses the real source and catalog. Post uses individual candidate copies and the five reviewed changes. All 159 existing claims passed gate.protect in both phases.
* From the real root the literal tools/promote.py dry run with optkey and the unmodified catalog shows pending-binding in [optkey.stock.promote.json](optkey.stock.promote.json). There is no catalog flag. For the reviewed runs [review.py](review.py) sets only the symbols.DATABASE path in process to a scratch file made via symbols.amend and symbols.save, then calls the same promote.main. [receipts.py](receipts.py) supplies candidate, --tu, --placements, --reviewed-placements, --imply, --scratch build/r6bind and --json. No verifier substitution. The five successful staged proposals protect existing claims only. Nine *.claim.promote.json files record rejected additions with explicit --at targets. They must stay excluded.
* [manifests.py](manifests.py) invokes tools/pubmk.py, preserves claims and profiles, sets reviewed placements from the current TU data maps and pins the predicted exact catalog and candidate source hashes. The amended catalog SHA-256 is 4604a8aceabd55b07f646bf374b983ae5a08b0bf86a9467b32cb8dd84c1dea6a. [peers.receipt.json](peers.receipt.json) covers the alternative five-TU set via promote.prepare and promote.verify_proposal with the candidate sources and staged catalog. The combined replay preserved 1,133 STRICT and 399,267 bytes. No writer or publication was invoked. The two manifests have different source baselines. Do not apply both.
* All four patches pass git apply --check against 61c20a5. All 69 JSON files parse and the 12 CSV rows agree with the diagnostic receipts. A preliminary invocation of pubmk.py with -h treated that argument as a filename in the repository root. I verified the new empty-batch file against a freshly generated empty manifest and removed it. No unrelated file was removed.

Reproduction from the repository root on the stated baseline, with the previous lane inputs still available. The copies supplied here also permit omitting stage.py. The claims command collects expected rejections.

```powershell
New-Item -ItemType Directory -Force build/r6bind
python -B candidates/r6bind/oracle.py
python -B candidates/r6bind/sdk.py
python -B tools/symbols.py amend candidates/r6bind/amend.json
python -B candidates/r6bind/stage.py
python -B candidates/r6bind/review.py
python -B candidates/r6bind/controls.py
python -B candidates/r6bind/receipts.py optkey.stock optkey endlev draw_tri tr_alien muse5
python -B candidates/r6bind/receipts.py claims
python -B candidates/r6bind/manifests.py
```
