# MDKD3D whole-image assessment

**UNRESOLVED. All 120 units built. WLINK 11.0 returned 1 and emitted no PE.** The current tree has 495 unresolved names at 8,915 sites. The [scratch patch](../../build/image3/patches/bindings.patch) removes all seven unresolved calls and leaves **478 names at 8,850 absolute data references**. There is a source body for every inventoried game start. Recover shared storage first.

## Actionable inventory

B means a link blocker, runtime dependency or credible observable risk. I means a remaining identity or proof issue with no demonstrated play impact. B does not assert a tested malfunction. The counts below partition the baseline E2028s. Proposed actions are inferences.

| Impact and cause | Names | Sites | Recommended next step |
|---|---:|---:|---|
| B, unowned BSS | 296 | 7,532 | Recover aggregates, then replace field externs in all readers. Start with Damp, Camera, StateStruct and the stream arrays below. |
| B, unowned initialized data | 164 | 1,122 | Recover initializers, types, pointer targets and sharing. Include explicitly initialized zeros. |
| B, views inside existing definitions | 18 | 187 | Use members of timer, input, loading and palette objects. Check offsets, widths and signedness. |
| B, existing PUBLIC under another name | 6 | 52 | Unify reader names with the six producers in the patch. |
| B, private definition | 1 | 1 | Expose the existing nukeSound pointer to endlev. |
| B, draft data spellings | 3 | 10 | Bind hardware_missing to is_software_device. Share light_luts and damp_loc.falling with the other readers. |
| B, draft call spellings | 5 | 7 | Use the five already compiled targets below. |
| B, SDK data spelling | 1 | 3 | Use DX3 IID_IDirect3DTexture. |
| B, decoder end address | 1 | 1 | Export the end of the actual decoder code for VirtualProtect. |
| **Total** | **495** | **8,915** | **79 source units, 1,017 distinct unit/name pairs.** |

**Facts.** [inventory.csv](inventory.csv) lines 2-496 give each spelling, object fixup counts, readers, first evidence field, source lead, catalog status and trial replacement. Fields in the oracle identify 447 confirmed catalog names and 38 hypotheses. Ten more are inferred from drafts. The 316 BSS, 173 DGROUP and six AUTO targets include aliases. CSV impact describes direct dependencies only. A STRICT caller with no missing direct reference can still reach an incomplete callee. Definition counts cannot be inferred by counting names. The 14 local `_cursor` uses at 491174 belong to keys.c:49. The external at 573a10 is a different object (src/main/endlev.c:37, CSV:252). Exporting the local would misbind it.

### Shortest route to storage closure

**Recommendations, in dependency order.** VAs are hex, ends exclusive, sizes decimal. These are comparison windows. Check their owners against independent evidence before defining storage. [assessment.json](assessment.json) lines 777-4068 give every uncovered interval, neighboring contributions, nonzero counts, names and sites. Gaps include alignment and tail fill.

1. **B, fix sharing before allocating anything.** After the patch 18 views remain alongside 460 unowned names. The timer alone accounts for 134 sites. `_g_frame_ticks`, `_g_frame_dt_ticks` and `_g_frame_dt` are +4, +12, +16 from g_timing (src/main/timer.c:25-42, src/include/mdktime.h:7-11). Use one compatible declaration for the outer FrameTimer and its Timing member. For the other 53 sites review src/main/input.c:11-14, src/include/keys.h:22-36, mouse.h:7-17, loading.h:7-17 and src/d3d/palette.c:10-15. CSV dependency offsets are decimal distances from the preceding PUBLIC. Verify C field names separately.
2. **B, concentrate on 51a274-573f90.** The largest BSS gap spans 367,900 bytes, 113 names and 4,279 baseline sites. Camera [5738ec,5739c0) covers eight names and 815 sites. Damp [5739c0,573c94) covers 92 and 2,610. Start with src/include/player.h:23-26, camera.h:7-20, traverse.h:220-328 and world.h:6-7. The save view and full clear (src/main/traverse.c:2005) support a single 724-byte Damp. CSV `group_hint` records address arithmetic only.
3. **B, recover level pools in the same interval.** Stream 51a274 + 6630h reaches fall 5208a4. Its 480 bytes reach enemies 520a84. Eighty 136-byte entries reach aliens 523504, then 400 x 32eh reaches fans 572ce4. Check src/include/stream_render.h:12-42,131, stats.h:21, src/main/fall_3d.c:81-82 and stream.c:26-31. Validate allocation, clears and ownership across modes.
4. **B, unblock startup and traversal.** 573fb4-574430 has 67 names and 1,261 sites, including 40 names and 588 sites within StateStruct [57425e,574324). Reconcile GAME_STATE with the individual fields (src/include/state.h:17-43). Recover player, file paths and keys alongside it. 501474-501574 has memblock and control views (307 sites, mdkmem.h:19 and control_data.h:16-35). 574434-574b30 has 845 sites including `_command_table` (411) and `_traverse_sounds` (109). Check src/main/traverse.c:2029,2100,2189, savegame.c:368,396-397 and src/include/tr_sounds.h:6-24.
5. **B, finish smaller pools.** Check diagnostics and font state at 4d0c0c, compiler-helper scratch around 4d3a38 (src/include/inasm.h:9,143-146, leave the header pinned), message and display state at 57ec8c, stream light at 57f870 and animation state at 57ff6e. The 59a228-59ae00 tail carries 58 movie names and 492 uses. Pair those with 18 initialized movie names at 499cc8-499f0c and the callbacks below. Retrieve formats and sharing from src/movie/mve_player.h:159-176 and src/asm/mve_decode.asm:8-32.
6. **B, reconstruct initialized contributions.** Start with 490018-490058 (flags and version), the 1,744 zero bytes at 490598 (`_endlev`, 89 uses, src/main/endlev.c:66-79), 490dac (camera and profiling), 491190 (31 names, 310 sites), 4919d1 (save/demo), 491ccc (colour ramp, src/main/stream.c:128-140), 491ee4 (49 names including board_airtime at 4920d4, tr_damp.c:2388-2397) and the scan table at 4921fc. Match the initializer and intended segment even when the value is zero.
7. **B/I, follow pointers beyond E2028.** Twelve HIGHLOW fields lie in unpaired DGROUP ranges. Six at 490dc8-490de0 point to 490dc4, 491d20 to blit_skull_row_ at 45d800 (src/asm/pixel_lookup.asm:25), 4920d8 to the DROP string at 49758c, 499ef0 and 499efc to movie_setup_noop and movie_write_palette (src/movie/mve_setup.c:97, src/asm/mve_decode.asm:9757). Check these before first use. The other two at 4923e4/8 point to build date/time strings at 4994bc/c8. Those and eight unassigned bytes at 4900f0 have no demonstrated live use here (I).
8. **I, verify after each owner group.** Preserve D39 reader evidence and D47 alignment, including renderer typedef effects. Repeat the strict link after each batch, then the integrator's TU stability and protection gates. Keep alignment and unowned storage separate. See docs/decisions.md:205-213,238-239,546-565.

## What the scratch test establishes

**Facts.** [Evidence and source lines](../../build/image3/patches/EVIDENCE.md) cover all 17 names and 74 retargeted operands. WLINK again returned 1, with no new unresolved names and no PE. WinMain still needs the state base, memblock, gameInitialized and startup flags (CSV:511). Nine sites now share still-unresolved bases. No loadable source segment changed size or fixup position. The only payload changes were two +136 addends at traverse _TEXT offsets 494 and 510. The DX3 library contributes one additional 16-byte GUID. The source patch adds no instructions or storage. See assessment.json:20280 onward.

- B, WinMain calls at 402909 and 402929 lead to alloc_screen_ and options_init_binfile_. STREAM_init calls at 433b7a and 433b84 lead to clear_frame_color_, 433c21 and 434032 to setup_material_textures_, 4345fc to set_stereo_distance_. See src/main/main.c:434,439, stream.c:19-38,84 and build/image3/assess.py:284-307.
- B, DXGUID member 12 supplies all 16 bytes at 499c78. The trial adds its PUBLIC, exposes nukeSound and labels the decoder end. Its measured interval is 477f78-47e488, length 6510h. The transfer table starts much later at 48e088. The original decoder ended exactly at the first thunk, 48e13c. The label is an inference from the protected range, with no extra import request (trial/image.map:510,1398,1897-1909,2107, research/idata1/REPORT.md:73).
- I, the first scratch include layout changed stream and tr_alcmd sizes by +36 and +12. Using only affected headers and the short lane path for tr_alcmd restored lengths. Renaming drawbsp definitions moved bsphitpos from +36 to +28. Removing the reader macros preserved the offsets. A MAP WinMain shifted by one byte in memory was rejected. An independent scratch application of the patch reproduced all tested source files. Integration still requires peer and binding review.

## Function inventory and runtime risks

**Facts.** Recovery records 1,258 STRICT game functions (509,397 of 524,235 bytes), including all 97 assembly starts. All nine remaining game starts have emitted bodies in six units. No missing function implementation was found. Of 39 UNRESOLVED comments, 33 describe bodies already STRICT in the ledger. Six draft comments remain relevant. The movie pairings use COFF slots and image2's hypotheses. The empty setup_stub_ already has a seven-byte STRICT extent (src/main/setup_stub.c:1-4). The three extra RET/gap labels carry no function credit. See inventory.csv:497-2265,2375-2494 and assess.py:184-243,310-326.

| Impact and draft | Oracle / object bytes | Evidence and priority |
|---|---:|---|
| B, WinMain 40272c | 856 / 856 | src/main/main.c:380-481. The source calls verify_cd by default. GOG loads a nonzero immediate at 402945. A missing disc can change startup (cdcheck.c:19-37, docs/questions.md:5). No bypass applied. |
| B, calc_camera 4174d0 | 2,584 / 2,440 | traverse.c:115-167. Resolve falling and camera views, then check pitch and wall logic. |
| B, check_connect 41c550 | 3,444 / 3,444 | traverse.c:234,2846,3045. Same length leaves traversal and camera connectivity unverified. |
| B, STREAM_init 433b50 | 3,168 / 3,180 | stream.c:11-43,121-155. Calls, pools and colour ramp precede frame generation. |
| B, DAMP_ControlSnowBoard 46ac4c | 4,684 / 4,632 | tr_damp.c:2182-2192,2388-2397. Check the non-advance heading path and airtime. |
| I, MemError 424540 | 16 / 16 | mem.c:33-37, docs/decisions.md:1064-1075. No inventoried caller or pointer. Verify held review and neighboring BSS (research/data5/REPORT.md:3-16). |
| I for entry proof, B for shared data | 25 / 25, 24 / 24, 37 / 37 | src/movie/mve_setup.c:20,36,106. Timer query 485ba0, I/O buffer 485be0 and VGA timing 485d40 have no inventoried callers or pointers. The first two still reference missing state. D46 at docs/decisions.md:441-452. |

**B, startup and exit.** CRT startup, __WinMain and _WinMain@16 are present (image.map:2014,2320,577). The ten XI and three YI six-byte records retain their member order at 49a514 and 49a550. Review actual dispatch after closure. WinMain clears state, initializes input, config, memory, sound, renderer, palette, archive and timer before disc and hardware checks. Normal shutdown tears down the active mode, memory, input and window. QuitGame has a separate exit path (src/main/main.c:386-493). Existing calls depend on missing objects even in STRICT code.

**B, environment.** No original game EXE or DLL enters compilation or linking. The assessment reads the locked EXE after linking for comparisons. No source dependency on launching or reading that EXE was found. The dynamic library lookup imports come from clib3r/excptwnt. A playable build still needs compatible 32-bit Windows, legacy DirectX devices, game files and writable config/save paths (src/d3d/d3d_init.c:31-44, src/main/readcfg.c:174-195,288-290, main.c:425-430, finish.c:432-436). Test decoder permissions and device fallback separately. No game executable or DLL was run and no playability claim follows.

## Platform and runtime evidence

- **B dependencies satisfied at symbol level.** WLINK selected 209 Watcom members, including all 206 with recorded placements. The other three are dosseg, _istricm and atoi. No missing runtime member surfaced. D55's __matherr is present at 48a69e, with its game target matherr_ already defined. D37 records 307 STRICT, three RELOC_NORMALIZED (wrapper identity, atoi versus atol, independent WinMain binding) and leaves 192 other runtime inventory starts outside this credit. I, keep those proof questions separate (docs/decisions.md:236,1118-1127, tools/runtime.py:29-46,298-327, assessment.json:519-735).
- **B imports, I order.** All 109 D34 names have fixup consumers and indexed suppliers. KERNEL32 76, USER32 22, WINMM 4, GDI32 3, DDRAW 2, DINPUT 1, DSOUND 1. First requester, external spelling and index agree on all 109. The three D34 runs remain monotone by MAP module rank then external index. The failed MAP omits the import list. These tests support the order but cannot prove actual IAT slots or bytes (tools/idata.py:183-237, assessment.json:747-754, CSV:2266-2374).
- **B SDK inputs.** DX3 supplies both input formats and eight selected GUIDs, plus the ninth in the trial. Its DINPUT format objects request LIBC and OLDNAMES via .drectve (tools/dx3sdk.py:67-79). Both links warn W1008 for these foreign libraries (image.log:1-2). There are no unresolved CRT calls. Keep the Watcom startup and check default-library policy separately. No reason emerged to mix CRTs.
- **B review.** Twelve compile warnings remain. Inspect two pointer mismatches in src/share/cyl_coll.c:140,169 and ten qualifier warnings in share/readbin.c:202,409,435,457,481,498,515 and main/winvideo.c:174. They did not prevent object generation. Review cross-unit declarations such as command_table (byte pointer versus void pointer) and d3d_error_string (src/include/d3d_errors.inc:139 versus render_texture.h:105).

## Layout facts and limits

**I unless a dependency above is involved.** No linked file exists for a byte comparison. The locked PE has 671,232 bytes, 1,024 header bytes, image base 400000, 1,724,416 mapped bytes and an 80,000-byte stack reserve. MAP values are provisional. Section spans and payload sums exclude different kinds of padding (image.map:524-550, assessment.json:271-379,4069-20279).

| Region | Oracle VA and file bytes | Baseline MAP / object evidence |
|---|---|---|
| AUTO | 401000 / 578,560 | Same head. Transfer 48e088 versus 48e13c, 180 bytes early. End 48e316. Draft lengths total 14,654 versus 14,838. All 1,556 unpaired oracle bytes are zero. |
| .idata | 48f000 / 3,584 | Same start and directory size 3,103. Transfer length 654. D34's section certificate remains scoped to its own proof. |
| DGROUP | 490000 / 48,640 | Last initialized byte before 49aa8c. Paired 43,515 bytes. Of 5,125 unpaired oracle bytes, 1,571 are nonzero. No inference that all slack is missing data. |
| .bss | 49c000 / 0 | Declared zero-fill 1,043,968. MAP _BSS starts 49b010 for 665,640 bytes. Paired payload 665,382 in 60 source and 12 runtime contributions. The 378,586 unpaired bytes include fill. |
| .reloc | 59b000 / 39,424 | Directory 39,192, 18,937 HIGHLOW. Potential sites from objects, SDK and transfers total 18,915 before missing definitions, including 8,908 unresolved absolute operands. Drafts account for ten fewer sites, unpaired data for twelve. Actual blocks, headers, timestamp and file offsets await link success. |

**I, order diagnosis.** Only 172 accepted starts retain their VA. First displaced is draw_effect_ at 47e490 versus 40d6c0, leaving DRAW_SetSortType_ 1,072 bytes early. D34 ranks 114 units following docs/decisions.md:1114-1116. Six more are appended by path per image2. Seek evidence for draw_effect, password_shift, processor, strikean, loadbsp and setupob before changing those placements.
- OMF places VGA and decoder before the CRT. memset moves 4793c0 to 47f848. The current CRT puts strtol before tolower, reversing the oracle pair. COFF context starts 48af60 before the input tables at 48b470/48b500 and movie setup at 48c520. The oracle puts input tables before setup, then player and context, then decoder. Assess archive boundaries and segment order together.
- The decoder's 6,464-byte _DATA moves from 49a100 to 4913d8. First CONST moves 492f18 to 493864. Streamer BSS follows loading in the MAP at 50a1e0 versus 509604, reversing 501574 versus 573f90. Investigate these differences after restoring the intervening storage. No linker ordering was taken from the oracle.

## Reproduction and safeguards

Run from `D:\Prog\mdk_recon` with Python 3.10+ and the pinned installations.

```powershell
python -B build/image3/assess.py
```

This command builds fresh, tests the scratch changes, records both WLINK exit statuses and refreshes the CSV and JSON. Assessment exit zero means the measurements completed. For a clean checkout without the ignored build directory, `python -B research/image3/rebuild.py` does the identical current-tree compile and baseline link, needs no game EXE, prints the fresh run directory and returns WLINK's exit status. Keep the checkout path for D42 (tools/cc.py:68-77). The full comparison additionally needs the pinned assets/gog/MDKD3D.EXE read-only.

- Install the pinned WC11, WLIB, TASM32 5, MSVC 4.2, DOSBox-X and extracted MASM 6.00B from config/toolchain.json and tools/build_masm600b.py:9-34. Stage DDRAW, DINPUT, DSOUND and DXGUID LIB files in extracted/dx3sdk/sdk30 as documented in research/dx3/REPORT.md:15-25. The build reads those inputs in place.
- [rebuild.py](rebuild.py):30-116 uses serial builds, 107 Watcom C, three /Zl MSVC movie C, nine TASM and one ML. It keeps D34 SDK spelling flags and the movie archive, requests _movie_open_context, adds DXGUID after the other DX3 libraries and uses pinned Watcom defaults. No UNDEFSOK, placeholders, image padding, binary patching or original code input. image.lnk, image.map, image.log and inputs.json are in the printed directory, with separate trial/ results.
- An independent baseline run in `build/image3/rth5ggocq` reproduced 495 errors with a Python audit hook rejecting file opens in assets/ and refs/ and writes outside the lane. The hook monitored Python opens and process launches. It did not trace child file I/O.
- Recorded runs `build/image3/rgpaezd8z` and `build/image3/rvi1b4hjv` agreed. HEAD at build start was 37901d4 with concurrent menu and palette changes. All 120 unit hashes agree with live recovery.json SHA-256 `5a84692841ea27b58f34a19b5703b10e0f06724804bcaf35929b85962781a24d`. Use the hashed tree in assessment.json:1-213. The older 535-error run predates those edits. The frozen image2 experiment remains unchanged.
- [assess.py](../../build/image3/assess.py):104-243 joins objects and MAP contributions. Lines 328-384 check non-debug source external destinations outside drafts against oracle fields with addends, covering 8,388 unresolved, 7,816 defined and 54 imported references. The full script reads the catalog and primary only for diagnosis. D32, D34 and D39 certificates are distinct from link closure. The ledger contains 21 object certificates, three segment certificates and 239 D39 consumer records (README.md:20-38). No acceptance gate or publication was run. An early isolated patch probe used the compiler wrapper's default temporary directory under build/infra/cc. Its temporary files were removed by the wrapper. Both recorded builds direct all scratch work into image3.
