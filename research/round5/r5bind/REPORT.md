# Round 5 / r5bind

Six targets measured in five translation units. Zero new reproducible STRICT functions. All 29 existing STRICT peers passed the final full-TU comparisons. The two top-level patches are **research leads only**. No publication is requested. The proposed AUTO rule needs review. No accepted source, verifier, inventory or configuration changes were made.

| Entry | Oracle bytes | Best retained size | Differing bytes (before / after) | Disposition |
|---|---:|---:|---:|---|
| 0046ea04 init_direct_input_ | 484 | 484 | 0 to 0 | RELOC_NORMALIZED, two missing targets |
| 004093e0 cyl_bsp_coll_ | 660 | 652 | 217 to 217 | UNRESOLVED |
| 00430cf0 setup_one_ob_ | 728 | 724 | 115 to 115 | UNRESOLVED, corrected buffer |
| 00409680 cyl_bsp_coll_node_ | 1472 | 1540 | 1035 to 1035 | UNRESOLVED |
| 00429100 load_menu_ (optload_action) | 1577 | 1577 | 394 to 51 | UNRESOLVED, optload.diff |
| 0040bddc BSP_PlaceObjects_ | 2008 | 2008 | 1767 to 1767 | UNRESOLVED, rejected lower score |

The diagnostic counts differing byte positions outside candidate fixup fields plus the absolute length difference, without realignment. It is a search score. Only the repository gate decides STRICT. DIFF in a receipt means UNRESOLVED here. No equivalence or boundary correction is claimed. Results use the C public names. The question mark and optload_action in the task list refer to init_direct_input_ and load_menu_.

## Review request for DirectInput data in AUTO

### Independent evidence

The 484-byte init_direct_input_ already matches after relocation masking. Its only missing external fields in wininput.before.json and wininput.after.json are the two below. Each immediate is a PE HIGHLOW in a push instruction immediately preceding device setup. Both virtual calls are through slot +0x2c, consistent with IDirectInputDeviceA::SetDataFormat. The globals holding the device pointers are 00492280 and 00492284 respectively.

| C name / OMF external | Push field to header | Table start | Call | Rows / HIGHLOWs inside table plus header |
|---|---|---|---|---|
| c_dfDIMouse / _c_dfDIMouse | 0046eb28 to 00484b40 | 00484ad0 | 0046eb34 | 7 / 4 |
| c_dfDIKeyboard / _c_dfDIKeyboard | 0046eb62 to 00485b60 | 00484b60 | 0046eb6e | 256 / 257 |

Read-only scan of mdkd3d, mdk95 and mdk3dfx found each five-DWORD header prefix once in each file. All six headers are in AUTO. In every case the pointer at header +20 addresses the immediately preceding array. Each range has precisely one external HIGHLOW reference, to the header. Each call uses the same slot. The two secondary images place the headers at 00488920 / 00489940 and 0047fef0 / 00480f10. After zeroing only the verified pointers, the full spans have the same digest in all three images. Every GUID target was separately dereferenced and checked. See auto.json for per-image hashes, GUID VAs, relocation coordinates, raw push and call bytes. Run `python -B candidates/r5bind/check_auto.py` from the repository root to regenerate this evidence. Add `scan` for the library survey.

Round 4's candidates/r3bind/round4/directinput.json identifies DX5 dinput.lib (SHA-256 4164d8a8f4f866d0826f24a2a1a80819836c08e5a5b1fa07614c286f2285d211) members dilib1.obj and dilib2.obj. The COFF exports are at 112 and 4096 bytes respectively, immediately after their object arrays. Placing the SDK keyboard object reproduces all 4120 bytes. The SDK mouse header matches but each of seven type DWORDs has one different byte. For example, 00484ad8 is 0000ff03 in the primary and 00ffff03 in DX5. The primary's narrower instance mask recurs in both secondary images. The survey of 4,886 local .lib files (2,601,485,280 bytes, 11 hits, no read errors) found no complete earlier mouse pattern among archives containing the name or header prefix. This is a raw signature search, with no claim about unavailable or compressed versions. The exact mouse library version remains unknown. The evidence supports the public data identities independently of the precise release.

### Proposed representation and verifier contract

1. Add two global catalog rows under the C spellings above, with kind `data`, status `lib`, empty aliases and no ABI overrides. Both names are absent from this snapshot. Use the existing underscore decoration. Add a reviewed per-oracle SDK data record referenced by the two rows, keyed by canonical name and exact header VA. Carry the image hash, section, table VA, 24-byte export size, row size/count, object schema and version, raw span hash, full relocation-to-target map, GUID byte values, permitted caller sites and SDK reference provenance. Keep the private arrays and GUID witnesses distinct from exported names. The only exported starts are the two headers. This data belongs to library objects and cannot prove user TU data coverage or new function boundaries.
2. Current tools/symbols.py check_target accepts data only in DGROUP or .bss. Retain the default rejection of AUTO. Route only these reviewed records through an explicit library-data validation path at catalog load, binding creation, promotion and replay. Require exact oracle/name/kind/status/VA agreement. Reject arbitrary offsets, aliases without review, additional exports, out-of-bounds or overlapping ranges, code ownership, and collisions with object-data claims. Validate file-backed AUTO coverage over [00484ad0,00484b58) and [00484b60,00485b78). Do not admit the intervening gap.
3. On the pinned original, require each unique little-endian DIDATAFORMAT to equal (24,16,2,dataSize,count,tableVA). Mouse uses (16,7) and keyboard (256,256). Verify each 16-byte DIOBJECTDATAFORMAT as (GUID pointer, offset, type, 0). Mouse offsets are 0,4,8,12,13,14,15. Use 0xff03 for axes, 0xff0c for buttons, OR 0x80000000 only at zero-based indices 2,5,6. The first three GUID pointers must equal 00499ca8, 00499c98, 00499c88 and contain GUID_XAxis, GUID_YAxis, GUID_ZAxis. The four button pointers are null. Keyboard row i uses GUID_Key at 00499cb8, offset i and type 0x8000000c + 256*i. Pin the actual 16-byte GUIDs in auto.json. Require exact raw span SHA-256 values 05fecd766592f2d15ac4489f7668eca9f23e0864ad30363f73790a81e44fa9ed and 6e5042b34be4e8872653554ca2b208e376a86a9d579af5ab24926ff358debdc3 respectively. These are original-image hashes. A DX5 substitution would fail.
4. Require the exact multiset of HIGHLOW sites at header +20 and each non-null GUID field, with no other effective relocations inside either span. Require the original external sites above, each targeting its own header. Check object fixup identity, absolute 32-bit type, zero addend, field position, and PE HIGHLOW agreement. Resolve via the checked catalog and run the usual unmasked full-extent comparison with peers, data and ledger replay. If an identity or witness fails, leave it unresolved. The 484 bytes can count only after normal successful verification.
5. Store each reviewed witness inline on its catalog row under a new `sdk_data` key, so the existing symbol database hash covers it. Require a guarded `expect=absent` amendment with evidence and provenance for each name. Extend the field list copied by `symbols.amend` for this key. Reject the key on any other kind or status. One possible record layout for the mouse is shown below. The keyboard uses the second row in the table. The schema defines all per-row type values and expands the GUID runs into the full relocation map. Version 1 accepts only the two enumerated schema/name pairs and the checked coordinates, with no inferred sites.

    ```json
    {
      "schema": "DIDATAFORMAT.mouse.v1",
      "image_sha256": "fabf7169eeb6bb23b813969350e240cec33b0c1f0407e5dd1fb8dbb9e1c787a5",
      "section": "AUTO",
      "header": "00484b40",
      "header_bytes": 24,
      "table": "00484ad0",
      "rows": 7,
      "stride": 16,
      "guid_targets": ["00499ca8", "00499c98", "00499c88", null, null, null, null],
      "guid_le": {
        "00499ca8": "e0026da3f3c9cf11bfc7444553540000",
        "00499c98": "e1026da3f3c9cf11bfc7444553540000",
        "00499c88": "e2026da3f3c9cf11bfc7444553540000"
      },
      "span_sha256": "05fecd766592f2d15ac4489f7668eca9f23e0864ad30363f73790a81e44fa9ed",
      "external_fields": ["0046eb28"]
    }
    ```

    The enclosing row supplies the public VA and provenance, including the independent DX5 comparison and its limitations. The keyboard schema `DIDATAFORMAT.keyboard.v1` uses 256 copies of 00499cb8, GUID bytes `208272553cd3cf11bfc7444553540000`, and the keyboard span hash above. Derive the HIGHLOW map from the header and table fields plus that explicit list of GUID targets. The header pointer is always at +20.

6. Two existing library checks also need explicit handling. `symbols.check` currently requires a runtime-library function inventory entry for every lib symbol. `symbols.check_libraries` checks all lib externals through `libscan.public_bindings`. Dispatch only lib/data rows with the reviewed witness to the new validator in both checks. Keep the runtime public checks for functions. This lets `symbols.bindings` and `gate.verify` repeat the validation and retain dependency source `lib`. Pass the permitted sites through the bindings for use when resolving each fixup. Keep generic `check_target`, `record` and `promote.imply` unable to infer AUTO data. Catalog review must precede any fresh promotion of init_direct_input_. The proposed record is illustrative and has no effect on existing tools.

7. Regression tests should reject swapped names, header interior pointers, a missing or extra relocation, a changed GUID target even when normalized bytes agree, a null button made non-null, a changed table count, DX5's mouse mask, and an unrelated AUTO address. Any generalization to other SDK data needs fresh independent evidence. No tools were edited.

## Code generation and identities

History was searched case-insensitively by VA across research, candidates and docs using a Python file scan because rg was unavailable. The path lists are in history.json. Inputs included the round 3 and 4 r3bind reports, leads, receipts and experiments, research/helpers/REPORT.md, the evidence matrix, and the current accepted sources. The setup buffer lead was reapplied before the search. Existing source in the other TUs incorporated the earlier improvements. The matrix gives grade A Mac evidence for the five code targets, including the node and menu aliases. The PC instructions take priority on differences between versions. There is no comparable Mac identification for the Windows DirectInput routine.

Before and after semdiff CSVs record the register-blind comparisons. scores.json uses the diagnostic metric above. Per-function wcctrace results in traces.json include validation and the first aligned allocator conflicts from the model. The first aligned conflict need not be the root cause. The v4 model runs used seed 5013 and one worker. vBSP, vcyl, vnode, vload and vsetup JSON record 8, 2, 193, 1 and 1 compiles including baselines, with no exact hits. Where the model exhausted its immediate suggestions the targeted full-TU searches below explored the actual expressions and control flow. The trial counts include repeated generated objects. Search hashes and partial scores are diagnostic only.

### 00430cf0 setup_one_ob_

The PS1 eight-local layout and signature support retaining the existing named locals. The model allocation uses an Object array and the PC allocation site requires line 48. setupob.diff keeps that line and restores the round 4 diagnostic_buffer correction. The image fields 00430eef and 00430efc both target 004d1a50. Independent sprintf/debug_error pairs at 00421a44 and 004747ce corroborate it. For the unequal extent, semdiff's resolved diagnostic went from zero to 004d1a50 twice. The raw receipt's missing list alone cannot expose this. The character buffer is already declared by the same name elsewhere in the project.

At 00430e41 the primary scales a vertex count using a scale-four LEA, subtract and shift. The retained spelling uses a LEA adding a register to twice itself. At 00430fba the original loads ESI from the enemy, ORs a shifted bit, then stores using the same pointer. The compiled OR updates memory. trace_first aligns EDI from [EBP-10h] at +322 with EBX from [EBP-14h] at +346 across different schedules. This is poor evidence for merely swapping local names. I tested pointer-based advancement, explicit end pointers, separated triangle reads, count lifetimes and natural mask forms to let WCC form the original scale and retain the enemy pointer. setup.json and shapes_v/m.json record the construct and asmshapes results. st, st3, st4, stable5 and headers include tests around that candidate, including removing the unused materials header. No artificial shift arithmetic was used.

**Conditional exact match, rejected.** diagnostics/setupob.path-sensitive.c uses a Point3D cursor expression and advances past the triangle count separately. The locked compiler generated a 728-byte function and a 192-byte peer that both passed GateComparison when run in certain trial directories. workdir.json records direct whole-object checks. Holding source, arguments, INCLUDE and TMP/TEMP fixed, current directories of 37 through 40 characters passed in the search, lane and real-include layouts sampled. The 43-character directory corresponding to the requested checkout scratch path yielded 712 bytes and lost setup_all_ob_'s 0043105d CONST witness. Changing only TMP/TEMP did not rescue it. No sampled mirror-include directory passed. This shows a path dependency, without identifying its internal cause. paths.json and setupob.hit/lf.json cover cc.compile_one and normal try.py checks including line endings. Both dry runs using a fresh pubmk manifest failed peer protection in diagnostics/setupob.promote.*.json. The diagnostic manifest must not be published. Keep the two natural cursor changes together for a future compiler trace under both paths. Do not select scratch paths to claim a match.

### 00429100 load_menu_

No immediate, global or field substitution was identified by semdiff. The initial register conflict at +23 is EAX for save_row against EDX. The selected temporary interferes in the trace. Direct predecrement, the direct mouse clamp and testing escape_key shortened lifetimes and recovered the early register sequence. An intermediate 1,578-byte object matched all non-fixup positions in the first 1,032 bytes but shifted four constant sites by one byte. mt_trace.json shows an exclusion at +1041 where WCC adds EDX to EAX instead of EAX to EDX. Keeping EAX free for loading the name base would save a byte. A second conflict at 0042961e exchanges the list origin and name base in ECX and EDX.

The menu and m2 through m5 trials cover row/count clamping, scroll guards, palette selection, cancel forms, preview arguments, and name indexing. optload.diff is m5 trial (0,0,1,0,0). It retains a real local snapshot of the scroll origin across the two comparisons. For defined arithmetic the first branch can only set the new origin to row minus 12, below the row, so using the previous origin for the second guard gives the same choice. The spelling is inferred. It restores the extent and all six constant sites at 00429394, 0042940a, 0042951c, 004295b6, 004295e0 and 00429708. It also removes a reload present in the primary. Residue starts at 0042930e, covers the scroll logic from 004294cf, the name load, 0042957a and later list/preview register assignments. There are 19 unresolved fields against 20 primary accesses. The lower count is not a new symbol resolution. A further attempt should restore the reload while separating the name-index result from its base load.

sites.csv verifies every primary field against original HIGHLOW targets, including shifted and absent candidate fields. The proposed key identities are home_key 0057ea9c (clear row), end_key 0057eaa0 (select final row), page_up 0057ea94 and page_down 0057ea98 (repeat and change by 13). save_top 00491354 is the list origin. The previewSave call at 00429559 and src/main/savegame.c lines 1020 and 1045 onward independently identify the four output roles. EBX at 00429545 points to level 0057f220, ECX at 00429540 to health 0057f224, and the pushes at 0042954a and 0042953b to deaths 0057f228 and game.state 0057f22c respectively. The current labels save_info1, save_info2 and especially save_version obscure those roles. Confirm these globals against another reader or input writer before catalog changes. Existing SAVE_LoadSavedGame at 00430930 is already used.

### Shared x87 structure

helper_shapes.json records asmshapes disassemblies of two independently located primary blocks and counts from all three images. The 24-byte dot block occurs six times per image and the 29-byte plane-distance block seven times. Neither occurs in the retained compiled bodies below. Their repeated EAX/EDX inputs and EBX output agree with research/helpers/REPORT.md. They support a shared fixed-register helper hypothesis. They do not establish that the surrounding functions were assembly. No assembler substitute, hand-encoded helper or revised boundary is proposed.

**004093e0 cyl_bsp_coll_.** The primary uses the dot block at 004094b3 on origdir twice, writing maxslidedot before multiplying by stopmevalue. Scalar C interleaves initialization with direct memory x87 operations. The two global differences reported by semdiff are across reordered stores and initialization. At +319 the trace shows the cylinder input competing with the desired ECX allocation, with scratch decisions 7, 13 and 19. cy.json records 410 non-baseline attempts to release the input earlier via whole-structure copy, change the allow_slide branch or use a separate dot result. A shorter body with a better prefix failed to improve the whole score. Retain the 652-byte body and the proven sites 004094fb and 004095eb.

**00409680 cyl_bsp_coll_node_.** The primary plane blocks start at 004096c9 and 0040973c and dot blocks at 004097eb and 004098d8. The PC frame is 58h against 54h. The first aligned store uses [EBP-38h] at +59 against [EBP-30h] at +70. Narrowing t2 and dot lifetimes, separating guards, and varying mindist and side flags did not recover it. The original compares t with firstcolltime at 00409821 before testing one at 00409835. Reversing the source guard to reflect this order produced 1,191 differences and moved all four constant sites three bytes early. None of the order-first variants in nd.json preserved 00409b72, 00409b9a, 00409bc6 and 00409bfb together. Keep the baseline pending the plane helper problem.

**0040bddc BSP_PlaceObjects_.** The three primary plane blocks start at 0040be94, 0040beb9 and 0040c0b9. The frame is 94h against 8ch and the first aligned home at +12 is [EBP-54h] against [EBP-34h]. The apparent +10h/+12h field swap is a branch inversion. At 0040bf77 the original jumps to the negative child at 0040bfbd and falls through to the positive child. The other layout uses the opposite branch and destinations. Swapping the struct fields would be wrong. The two missing draw_damp_ function pointer comparisons should use fields 0040c110 and 0040c15a, targeting 004646a4, where the candidate sites are two bytes later. The Mac traceback +000316dc to +00032f30 and the front/rear assignment behavior support draw_damp(BspObject *). Hold for independent confirmation of the PC identity.

bp.json records the scope, split-distance, branch and flag tests. The cached flags and reversed sign-test order gave 1,724 differences at 2,008 bytes and preserved the four _DATA sites and all 13 STRICT peers. The stronger promotion replay rejected loss of the previous _BSS site at 0040c57e. See diagnostics/drawbsp.promote.json and the rejected receipt. The final tree has no drawbsp change. Score improvements from speculative variants with separate distances were also discarded. Future searches need to guard the full prior object-data site map before ranking.

## Verification and checkout differences

The supplied starting count was 1,129 STRICT / 397,385 bytes. The checkout advanced independently during the investigation. The last checks use the refreshed 1,131 STRICT / 398,083 byte snapshot. The ledger, catalog, inventory, toolchain and complete effective source hashes are in [peer_manifest.json](peer_manifest.json). The increase belongs to other work.

### Full TU checks

I checked both top-level diffs with `git apply --check` against the real checkout and applied them only under `build/r5bind` using `git apply --directory=build/r5bind`. The mirror contained the entire src tree, including headers. Of 196 source tree files, only src/main/optload.c and src/share/setupob.c differ. All 59 tools files matched, excluding Python caches. Of seven config files only config/oracles.json differed. Its paths were made absolute to reference the same read-only originals with unchanged hash pins. I also copied recovery.json, research/tumap/functions.csv, the prior manifests used by the tools and extracted/toolchain. See [validation.json](validation.json) for file counts, pins and peer names.

For each of the five TUs I used the working-tree tools for the original source and the patched copy, then used the mirror tools for the mirror source. The command pattern was

```text
python -B tools/try.py <source> --tu <src/path.c> --scratch build/r5bind --find --segments --json --at <public_name_=VA>
```

Both cylinder entries were supplied in the same TU. The locked base profile used wc110 WCC386 with `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`, a relative main or share source path, and `-fo=unit.obj`. The source's parent came first in INCLUDE, followed by the Watcom headers and then src/include. Search compilations can repeat the TU include directory. They were used only to select leads.

- `*.before.json` used the real source and include paths. `*.after.json` used the copy under build/r5bind/src with real src/include. `*.mirror.json` used mirror-relative src paths, mirror src/include and a nested build/r5bind scratch directory. The mirror root was `D:\Prog\mdk_recon\build\r5bind`. Absolute paths therefore differed from the checkout.
- All rows after patching agreed with the mirror. Across the three runs, every previously STRICT peer retained its status, VA, extent, resolved fixups, leading table and diff base. This covers 6 in wininput, 5 in cyl_coll, 1 in setupob, 4 in optload and 13 in drawbsp. I repeated the mirror comparisons with the refreshed snapshot and the real absolute scratch directory. The five row lists still agreed. See [paths_compare.json](paths_compare.json).
- [diagnostics/experiments.md](diagnostics/experiments.md) records the trial definitions for interpreting the search tuples and the code used to reproduce the path effect. In particular, search scores can omit failed fixups or lost object-data evidence. The two rejected candidates and failed dry runs in diagnostics are for investigation only.

### Dry runs with existing claims

I used pubmk to keep all five current claims across the two changed TUs. The two unresolved targets remain reviewed entries. This manifest checks the research leads only. There is no publishable new claim.

```text
python -B tools/pubmk.py publish_manifest.json src/main/optload.c=compare_saves_@00428cf0 src/share/setupob.c=setup_all_ob_@00430fc8
python -B tools/promote.py --batch publish_manifest.json --scratch build/r5bind --json
python -B tools/promote.py --batch publish_manifest.json --scratch D:\Prog\mdk_recon\build\r5bind --json
```

Both CLI replays ran from the mirror and failed outside this lane. The relative scratch run on the earlier snapshot (diagnostics/long.peer_manifest.json) reported changed CONST and _BSS data obligations in src/main/tr_alcmd.c. The console listed CONST sites 00440d1d, 00441bf1, 00441c0c, 00441c29 and _BSS sites 00440bda, 00440bee, 00440c0b, 00440c20. The absolute scratch run after refresh stopped on flic_palette256_ at 164 bytes against 152, recorded in [peers.short.error.txt](peers.short.error.txt). Both the snapshot and path changed between those runs. A separate control on the same refreshed files showed flic_palette256_ at 152 STRICT in the real checkout, 164 DIFF in the mirror with the same absolute scratch path, and 152 STRICT in the mirror with nested scratch.

### Closest checkout replay

I then ran the actual checkout's promote.prepare and promote.verify_proposal in memory with just the two edited source paths supplied as overrides. This used the real tools, config, ledger, headers under src/include and every other source from the checkout. The two replacement files kept their mirror TU-local include paths. MDK_SCRATCH pointed at the absolute lane directory. I checked the manifest baseline with those two source hashes substituted before and after the replay. Both checks passed. [rootcheck.json](rootcheck.json) shows **1,131 STRICT / 398,083 bytes** retained. This API check omitted the batch CLI and writer. No checkout file was replaced and no successful CLI promotion is claimed.

The replay logic is below with the imports expanded and the receipt write omitted. To reproduce at the recorded snapshot, start with a fresh build/r5bind/src copy including headers and apply the two diffs there. The code only reads the checkout and uses lane scratch for builds.

```python
from pathlib import Path
import os, sys, json
b = Path("build/r5bind")
o = Path("candidates/r5bind")
sys.path.insert(0, "tools")
os.environ["MDK_SCRATCH"] = str(b.resolve())
import cc, gate, symbols
state = symbols.ledger()
ctx = gate.context(state)
import promote
manifest=json.loads((o/'peer_manifest.json').read_bytes())
catalog=symbols.load()
def effective_base():
 d=promote.baseline()
 for p in (b/'src/main/optload.c',b/'src/share/setupob.c'):
  d['sources'][p.relative_to(b/'src').as_posix()]=promote.sha256_file(p)
 return d
assert effective_base()==manifest['base']
sources={}
for item in manifest['tus']:
 tu=item['tu']
 sources[tu]=src=b/tu
 profile=item.get('profile') or cc.default_profile(tu)
 build=gate.compile_checked(src,tu,profile)
 at={k:int(v,16) for k,v in item['at'].items()}
 reviewed={k:int(v,16) for k,v in item.get('reviewed',{}).items()}
 state,rows,catalog=promote.prepare(state,tu,build,at,ctx,catalog,item.get('imply',False),reviewed)
 ctx=(*ctx[:2],symbols.bindings(*ctx[:2],state,catalog=catalog))
assert set(sources)=={'src/main/optload.c','src/share/setupob.c'}
funcs,strict,_=promote.verify_proposal(state,sources=sources,catalog=catalog)
res=dict(method='promote.prepare + promote.verify_proposal with sources override, in memory, no writer',base=manifest['base'],baseline_still_current=effective_base()==manifest['base'],strict=len(strict),bytes=sum(funcs[v]['size'] for v in strict),entries={s:state['tus'][s] for s in sources})
assert res['baseline_still_current']
print({k:v for k,v in res.items() if k not in ('base','entries')})
```
