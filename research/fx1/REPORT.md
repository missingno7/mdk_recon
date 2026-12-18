# MDK3DFX reconstruction census

**1,224 game entries / 504,754 bytes.** 89.3% of entries and 68.3% of bytes are IDENTICAL by the comparison below. **Budget 82 functions / 17,485 bytes for new or substantially revised bodies**, then 49 variants. These are whole function extents in the 3DFX image. Only the compile sample has STRICT results.

| Class | All functions / bytes | Backend | Shared files |
|---|---:|---:|---:|
| IDENTICAL | 1,093 / 344,934 | 12 / 847 | 1,081 / 344,087 |
| SAME-SHAPE | 49 / 142,335 | 3 / 292 | 46 / 142,043 |
| DIFFERENT | 72 / 16,337 | 39 / 9,708 | 33 / 6,629 |
| 3DFX-ONLY | 10 / 1,148 | 10 / 1,148 | 0 / 0 |
| Total | 1,224 / 504,754 | 64 / 11,995 | 1,160 / 492,759 |

[Functions](functions.csv) includes the complete inventory, hex VAs, exclusive ends, counterpart, evidence, delta and Glide calls. [TU totals](tus.csv) cover 118 proposed groups. [Summary](summary.json) uses [count, bytes]. [Unpaired D3D](d3d_absent.csv) lists 53 / 16,187. All nine D3D acceptance gaps have peers here, seven IDENTICAL / 10,814 and two SAME-SHAPE / 3,996. They still need source proof.

## What to build

* **Backend** has 52 non-identical functions / 11,148 bytes. Of [26 embedded paths](paths.csv), 24 are shared and only `3dfx/texture.c` and `3dfx/gfxtback.c` are new. Five inferred groups cover palette, overlay, draw, display and texture memory. Their names and cuts are provisional. The five texture allocator helpers alone span 712 bytes. The other unpaired routines handle initial state, two framebuffer locks, backdrop clearing and an uncalled eight-byte stub of uncertain identity.
* Omit the D3D object set. No optd3d or device enumeration suite survives. d3d_execute, d3d_overlay, d3d_device, d3d_init and main/ddraw have replacement roles, with palette, texture and gfxtback partly shared. DirectDrawCreate survives, DirectDrawEnumerateA disappears. A D3D label denotes a proposed peer even where the implementation is entirely different.
* **Shared files** have 79 changes / 148,672 bytes across 29 groups. Six winvideo entries and savegame's captureThumbnail add 1,460 bytes of direct Glide integration outside the backend. In all, 25 functions / 7,869 bytes directly call Glide. Other substantial changes include winsound (15 changed / 1,627), stream, traverse and finish. Removed begin/end batch calls in draw_arena, missing sprite texture setup in traversal_init and changed diagnostic line numbers in four files support conditional variants. No whole TU was proved to need only a define or header.
* **One outlier** accounts for 104,260 bytes. In tcmd_alien, 23,186 non-fill instruction tokens, 3,400 direct edges including 581 calls, and 279 switch destinations agree after address and branch normalization. Of 812 data references, 643 agree with other readers and 169 lack another anchor. Alignment grew from 11 to 397 bytes, leaving six bytes of branch encoding growth. Investigate compiler alignment first. Unchanged tr_alcmd.c under base-d2 gives 26/27 RELOC_NORMALIZED, with the dispatch 392 bytes short. Base gives 0/27 ([experiment](command.csv), [data](dispatch.csv)). Excluding this function leaves **130 / 55,560** non-identical.
* Start with a separate FX inventory, symbols and relocation ledger. Rebuild unchanged groups first, then isolate rendering and sound variants. Re-establish data ownership, archive order, import library, WLINK 2.18 layout, section fill and relocations before a whole-image test. Review the GOG WinMain opcode separately (004028bd, same pattern as 00402945 in D3D). No patch was applied.

## Glide and data

[Imports](imports.csv) lists all 34 decorated Glide **2.x** stdcall names. All are exported by the hash-checked bundled glide2x.dll (nGlide 2.10 distribution). This does not identify the historical SDK minor. No complete SDK found in refs, the tools catalog or installed headers. DOSBox-X has partial substitute declarations. Try the [DOS/Win32 Glide2 2.40 SDK](https://3dfxarchive.com/reference.htm) as an ABI reference. It postdates this build. Check glide.h, 3dfx.h, sst1vid.h and transitive glidesys.h / glideutl.h ([SST1 header](https://sources.debian.org/src/glide/2002.04.10ds1-12/glide2x/sst1/glide/src/glide.h)), structure packing, TMU count and Watcom import decorations. No SDK downloaded.

DGROUP raw size falls from 48,640 to 43,520 and declared zero-fill from 1,043,968 to 779,776. [Paired references](data.csv) give 1,924 DGROUP pairs (1,892 equal first dwords, 31 relocated differences and one other difference) and 1,269 BSS pairs. One initialized-section address moves to BSS. Projecting accepted [contributions](contributions.csv) by consistent reader shifts gives equal bytes and relocation positions after masking for 47/61 _DATA (12,295 bytes) and 71/85 CONST (17,650 bytes). 43/62 BSS contributions have one inferred shift, ten split and nine lack anchors. Zero-fill cannot prove placement. In data1/gamevars.csv the first 18 bases shift by -0x3ac00 and quit_game/player by -0x3ac0c. Readers confirm 19/20 bases, excluding fans.

## Method and proof limits

AUTO has 1,864 entries. Game includes 1,127 C / 475,525 and 97 assembly / 29,229 (all assembly IDENTICAL), including the movie library. Watcom contributes 502 / 46,634 and imports 138 / 828. [Unassigned ranges](gaps.csv) total 7,400 bytes including tables, banner, alignment and raw tail. These are research boundaries. Watcom entries project canonical offsets within matching archive members, with ambiguous wrappers distinguished by calls/imports and the five-byte bridge checked separately. Ghidra's extra 00479a38 is interior to the projected ldcvt extent.

Rechecked tumap against current canonical spans, extending matches by placement, including the movie run at -0x4c50. Filled residual runs using aligned Watcom frames, callers, string references, terminals, switch prefixes and Ghidra ranges. Five residual frames lack Ghidra starts. Role pairs, especially scene stubs and merged functions, are hypotheses. 3DFX-ONLY means no defensible peer found.

1,095 / 345,210 agree after masking HIGHLOW at equal offsets and external E8/E9 rel32. [Field checks](fields.csv) demote SOUND_Init (wrapper bypassed) and read_palette (split buffer). Among IDENTICAL, 99 have no fields, 646 have corroboration, 346 depend on at least one single-reader data pair and two use the majority palette mapping. Reader votes are consistency evidence. For changed code SAME-SHAPE requires at least 85% symmetric instruction LCS and at most 64 unmatched instructions per side, plus the independently checked dispatch exception. Tokens retain register and immediate bytes, masking absolute addresses and reducing direct branches/calls to mnemonics. The threshold is a triage choice.

[Unchanged sample](sample.csv) used the pinned wc110 base profile and 42-character scratch cwd. **21 functions / 2,694 bytes STRICT** across strmatch, picture_frame, fade, derivs and gfx_fade. Checked public offsets, complete text, all [52 OMF fixups](sample_targets.csv), HIGHLOW sets and individual extents using objcert. Targets came from the peer map, library members, gamevars and unique D3D constant windows with 16 preceding bytes. A flipped resolved field failed comparison. blit_scale, findhit and draw_tri yielded only RELOC_NORMALIZED (6 / 6,822) due to unbound data. No canonical promotion, executable link or runtime test.

## Replay from root

```powershell
python -B tools/pe.py check mdk3dfx
python -B tools/pe.py census mdk3dfx
& ./research/fx1/gh.ps1
python -B research/fx1/libs.py
python -B research/fx1/census.py
python -B research/fx1/dispatch.py
python -B research/fx1/sample.py
python -B research/fx1/command.py
python -B research/fx1/check.py
```

## Effects and features

**No 3DFX-exclusive gameplay mechanic or major missing D3D effect established.** The most visible differences predicted by the code are the coverage of damage flashes, Kurt's sprite filtering, pickup highlights and brightness. The one distinct displacement effect found is in MDK95. This is a static comparison. No game or wrapper was executed. [33 comparisons](features.csv) give both sets of entry VAs and evidence. D, F and S mean MDKD3D, MDK3DFX and MDK95 respectively. Addresses are hex in the named image.

| Path | D3D | Glide |
|---|---|---|
| Red and white flashes | With option 0x20000, draw_view overlays two -1037 triangles after the world, before pickups, scope and HUD (traverse.c:3223). | 46f24c blends a derived palette, 16-bit remap and tint entries, then updates the texture palette. sky_draw tests alpha at 472149 and submits -1037 at 472301/47232e **before** the world. No corresponding final overlay in 43861c. Later palette-based drawing can be affected. |
| Kurt, pickups, brightness | Option 0x10000 selects textured Kurt or plain RLE. draw_box_shadow adds and clamps RGB channels in CPU code. Palette brightness adds 16 per step. | 40aa84 draws optional shadow and RLE sprite directly. 46f920 draws a blended four-vertex tint. 46f0df sets gamma from eight floats at 492c10 (1.0 through 2.4). |
| Filtering and masks | Linear or nearest. A masked texture uses key zero or binary texture alpha. Size cap 64/128/256/512. | 46fa15 sets linear min/mag on TMU0, wrap and no mip sampling. Zero chroma key is enabled per masked texture. Size cap 256 at 492c98. Only larger source images can benefit from D's higher cap. |
| Sky, scope and HUD | DirectDraw backdrop tiles. DAMP_SniperControls changes VIEW.width. Sky uses 384x280 at (108,80) in scope mode. draw_scan, draw_status and draw_hud follow. | Same zoom controls, sight and status logic. Converted backdrop copied through a linear framebuffer (LFB) lock, with clipped edge fills. Sniper ammo still draws models at 439339 despite the removal of batch calls. |
| Menus and detail | optmenu_action case 8 opens seven renderer controls and a feature test. optperf_action has adapter diagnostics. parse_option supports -HEL. | 420f90 changes nine entries to eight. No renderer page, test, HEL override or diagnostics suite. Performance test remains. Same effect-detail gates in passwords, alien debris and commands. The dispatch comparison above is strong evidence for shared game logic, not exhaustive gameplay proof. |

**Borders.** Glide does **not** clear the entire buffer at each flip. Like main/winvideo.c, 46e340 compares the stored current and previous origins (492be0/4 and 492be8/c). The unequal branches call 471d28 at 46e38e/423/44a/45d to clip, clear a newly exposed strip with one extra pixel and restore the view. Equal origins skip both clears. 46e3bd swaps with interval zero, installs the supplied positions and reclips to 600x360. D flips conditionally. Both end_frame paths recenter at (20,60). start_frame clears only the view (D palette 0, F black), clear_frame_color uses entry 16. F clearVideo at 46e668 explicitly clears and swaps twice. Full 640x480 indexed presentation is separate. D normally sets 640x480x16, 555 or 565, with a non-flip fallback and a debug desktop path. F opens mode 7, two colour buffers, no auxiliary buffer at 470ea8 and uses RGB565 LFB words.

**Common effects.** D and F clip in draw_tri, then submit projected triangles or fans with perspective UVs. Both use BSP order, sorted lists and explicit no-sort paths. D disables depth test and writes, F disables depth writes and requests no depth storage. Both use flat palette colours, texture colour or CPU-supplied vertex colours. Stream geometry gets interpolated RGBA through STREAM_DrawClippedTri. Neither backend shows a general hardware lighting or fog pass. FALL3D_GenerateLUTs builds five green blends, 24 haze levels and eight further blends. The landscape and clouds use CPU tables. CHUNK_DrawBlit and draw_blit_alien submit billboards, STREAMER_Draw2/3 generate ribbon faces and draw_effect clips coloured lines.

Glass uses four level-supplied RGBA values (traverse.c:2144) selected by -1024 through -1027. Values below -1028 select tint entries. Explosion frames share indexed pixels at successive offsets, with separate materials selected by draw_alien and FALL3D_RenderAliens. No dedicated additive explosion pass found. The HUD flashes health digits during immunity (hud.c:67). Neither this nor the generic translucency path identifies a particular shield or water surface. Assigning those names needs an object-to-material trace.

**A software-only effect.** S dispatches -1028 at 40c967/40c975 to 46e940. It offsets existing indexed pixels horizontally within each triangle span, choosing copy direction by sign. At 46ea39 the initial table index is (frame_count + first row) & 1023. The loop advances a byte per row. 46da0a-46da62 builds 1,384 signed samples from 4 times the product of two degree sines with periods 256 and 64. D d3d_execute.c:418/471/505/572 and F 470083/470454/4706c9/470ab5 explicitly skip this ID. Asset use and player visibility remain unverified. S also implements a debug GIF screenshot (428340 to 417d20) and indexed box remap (416b54) where both accelerated builds have empty hooks.


### D3D capability fallbacks and GOG

| Test in src/d3d | Consequence |
|---|---|
| d3d_init.c:87, d3d_execute.c:79 | Linear requires textureFilterCaps & 2 and option 1, else nearest in both directions. Lack of subpixel support disables both subpixel states. |
| shadeCaps & 0x1000 or 0x4000 | Prefer flat alpha blend, otherwise Gouraud alpha. Ordinary alpha uses SRCALPHA and INVSRCALPHA. With neither, 0x2000 selects stippling (option 0x10), halves glass/tint RGB and swaps alpha blend for stipple states. If all three are absent the code can still request blending. No guaranteed substitute or removal of glass geometry found. |
| shadeCaps & 0x4000 plus option 2 | Enables smooth stream shading. Without it the optional smooth path drops out. A Gouraud-only alpha device can still force that shade mode. Different line endpoint colours explicitly request smooth shading independently. |
| d3d_device.c:123, texture.c:363/432/469/580 | ARGB1555 or 4444 plus MODULATEALPHA (8) permits alpha masking. Without key support (textureCaps & 8 clear) this sets option 4. With both, the menu can choose. With no alpha route the menu clears option 4 and uses index zero or a packed black key. No reliable fallback found if neither works. |
| optd3d.c:141-235 | Kurt and full-scene fade switches are independent. Screen fades use a bit set unconditionally by enumerate_devices. D can suppress the traversal overlay without removing shared palette fades. The mask choice and capability are distinct, and option 8 affects texture error checks. |

Use the numeric bits in the installed DX5 SDK include/d3dcaps.h. Some reconstructed CAP names are misleading. The menu presents a choice of masking method. It does not measure rendered quality.

**Bundled GOG ddraw.dll advertises all four capabilities** on the normal v1 hardware path. [Static checks](wrapper.csv) follow the EnumDevices and EnumTextureFormats vtable jumps. For the 0xac device description, triangle caps begin at +0x64. The wrapper writes shade 0x15aaa (flat and Gouraud alpha), filter 0x700073f (linear), texture 0xd (perspective and transparency) and blend 0x1fff (modulate alpha), then passes the descriptor at 1801f3f4. It enumerates RGB565, RGB555, ARGB1555 and ARGB4444. Device.GetCaps separately writes texture caps 5 at 18004464, which would give a different keying answer. create_device copies the enumerated description.

WinMain calls init_window before read_config. The latter can overwrite initial option choices, including the 128 default cap without P8. With assets/gog/MDK.CFG, -1073545113 = 0xc0030067 requests linear, smooth stream, texture alpha, textured Kurt, scene fades and a 512 cap. No mdk_cfg environment override or C:\MDK.CFG found during inspection. These take precedence over OpenDirect. dxcfg.ini requests 3840x2160@240, fit scaling, outside the game's mode. These results establish the local files' behaviour conditional on their selection. Actual device selection, successful rendering and the in-game display were not observed.


## Renderer boundary

**Implement an ordered draw interface just below clipping.** Use Glide as the clearest GPU submission reference. The five F entries at 470074, 470440, 4706b4, 470aa0 and 470be8 consume material triangles, coloured triangles, material fans, coloured fans and lines. They expose the state a modern renderer needs without D's execute instruction stream. Use D's accepted source for the core, optional features and draw order. Use S as the reference for indexed composition, lookup tables and displacement. A full bit-matching Glide executable is unnecessary for that first port milestone.

[Boundary](boundary.csv) lists **442 roles** including internal helpers and integration sites. The 71 rows marked variant include all additional functions with a code difference or weaker S pairing, even when only a diagnostic or alignment changed. [Three-way inventory](ports.csv) gives TU, function and VA for every D and F game entry plus the S mapping. [Edges](edges.csv) gives individual sites, including core-to-core calls. D/F/S prefixes in the caller column group builds with identical caller sets. A dash means no incoming reference found. Names and argument lists use the D source as the common contract, with inferred roles for other entries. They describe logical inputs, not verified cross-build C prototypes. For example F constrain_texture_size takes an additional texture-info output and the two leading arguments of S sw_submit are passed as 0 and 1 but appear unused. Addresses taken include callbacks and are not proof of execution.

| Area and TUs | D | F | S |
|---|---|---|---|
| share/window, main/ddraw, main/winvideo | DirectDraw and D3D device, surfaces, locks, optional Flip | 470e3c opens Glide, 470f78/471020 map/unmap the view, 46e340/46e468 swap | 47aa74 sets 640x480x8 at 47aafb-47ab0f. 46c670 copies indexed rows and clears margins, 46c86c copies 150 dwords per row for 360 rows then conditionally flips. |
| main/draw_tri, draw_effect, d3d_execute or F draw | draw_tri 40e770 clips, 471954 submits, begin_batch/end_batch own execute storage | 40dd30 keeps clipper. 46faf0 binds material. begin_scene/resume_scene increment 492c48, end/suspend are empty | 40ca00 triangulates into 40c860. draw_line_3d 40da54 uses raster_line or raster_line_lut. draw_effect 40b730 uses gfx_line_fade. |
| share/loadmats, main/picture_frame, texture, gfxtback | Indexed source, resident DirectDraw surfaces, generation stamps and conversion, tiled sky | 471a14 scales UVs for aspect, 471b08 stages indexed data, allocates and evicts TMU ranges and downloads. 46fd5b/6a bind texture and palette. | No upload layer found. 40c8c2 looks up material, 46daac sets gradients. 46ec60 calls wrapped sky copier 41c640. |
| palette, main/fade, gfx_fade, col_lut | Packed display remap, texture palette and distinct scene overlay | Base 546048, derived 546448, remap 546848. read_palette reads the base. | 46d208/46d348 update DirectDraw palette, 46d4fc adjusts entries via 46d0d0. Glass remaps destination indices at 412970. |
| main/gfx_rect, gfx_rle, sprite_draw, draw_scan, share/blit_scale | CPU word writes plus optional Kurt texture | Same RLE and scan code. gf_fillrect 416dd0 uses a clipped colour clear via 471d28, while outlines still use a lock. | Byte buffer, draw_anim 409760 calls clip600 415ff0. CHUNK_DrawBlit, draw_blit_alien and STREAM_DrawLight call blit_scaled_to_frame instead of triangle submission. |
| main/finish, savegame, stream | Movie surface callback, locked thumbnail, stream background surface | Movie still creates DirectDraw, 4724b5 takes a **front write** lock at 471054. Thumbnail calls Glide directly at 427b30. STREAM_DrawBG uses an LFB lock. | 47af4c presents movie, 427e8c samples screen indices, 42e620 routes stream faces through draw_tri. |
| share/wininput, winkeys, wintime, main/input, keys, control, timer | DirectInput, WinMM joystick/timer, Win32 messages | Same 32 input and control functions by census. profile_display still touches display memory. | All 32 also match D masked. Platform imports and polling remain. |
| main/3d_sound and share/winsound | SOUND_Init calls SndInit then SoundInit. 23 platform sound routines. | 18 routines, no SndInit wrappers, direct SoundInit at 46de68. Same effects/music sliders, sound_item loses the fallback text argument. | Matches F's 18 bodies with address fields masked. SoundInit 46c198, SndPlay 46c31c. All three use DirectSound. |

S sorts vertices by screen y and dispatches on the signed material. Ordinary flat colours go to 415260, backdrop IDs to 47a770, and -1028 to the displacement routine. S 46da6c selects one of two 12-entry tables at 49bcb4 and 49bce4, copied to 54dc00. WinMain and parse_option select the family. The textured path calls indirectly at 46e097. It also tests material fields +28/+32 (46e140/46e16d), then can forward to 46e52c, selecting a span routine with the low two option bits at 46e544. The 24 destinations are listed as span entries, without asserting 24 independent C functions. speed_grid and optperf_draw can bypass the triangle dispatcher.


### Shared state and proposed split

* Keep BSP traversal, projection and sorting in the core. share/drawobj.c keeps up to 4,096 sort records and a pointer list. An Object supplies vertices, transformed storage and a Triangle list. In geometry.h each 36-byte Triangle holds three 16-bit indices, signed material, three float UV pairs and a flags/lookup union. projected.h's 24-byte Point3D2D holds camera xyz, screen xy and clip flags. drawtri.h reinterprets the last word as a float. Pass explicit screen position, reciprocal camera z, UV and colour to the GPU. Preserve submission order, including no-sort and blended draws.
* Resolve materials.active_textures at submission. The core changes it for individual models, effects and explosions. D/F material slot pointer is at +52 in the 56-byte matdef, bitmap at +36. S 40ca3a copies 54b724 to 4ce518 for dispatch. Move device slots, residency lists and scene stamps behind texture handles. Forward indexed pixels, stride, dimensions, mask, palette and animation changes. Keep the special signed materials explicit. Snapshot or version palettes and the glass_rgba_or_stream_alpha union when queuing. Its contents mean different things in traversal, stream and fall.
* Provide view begin/clear, ordered primitives, indexed blit, tint, palette update, readback and present operations. Retain the 600x360 logical target inside 640x480, track current and prior positions, and distinguish full-image and view clears. Keep a CPU staging buffer for RLE, text, movies and fall/cloud code initially. Upload in order and flush before dependent reads. screen (D 574430, F 539820, S 541650) is an indexed pointer, distinct from a locked accelerator view and its byte pitch.
* Pull begin_batch/end_batch and main_batch out of draw_arena, draw_view, sniper, stream, statistics, performance test and museum drawing. CHUNK_DrawBlit, draw_blit_alien and STREAM_DrawLight already bypass draw_tri. Route them through the same submission interface. Split STREAM_CreateBackground, palette effects, direct surface and lock users, captureThumbnail, and the movie callbacks out of game logic. Keep a D-compatible final flash option and F-style palette tint selectable during comparison.
* Give SDL3 the window, event/cursor, input devices, presentation, clock and sample voices. Preserve key transitions, timing and SOUND_Process spatial logic. Replace the Win32 message loop in play_end_movie too. First compare a moving view, a masked sprite, glass over sky, sniper zoom and a red flash with HUD. These probe clipping, palette lifetime and ordering before tackling the full game.

### Evidence and limits

[State references](state.csv) list 681 direct references to selected D symbol bases, with aligned operands in masked peers. These are references, not an exhaustive read/write analysis of members or pointers. [Platform calls](platform.csv) list 229 IAT/thunk sites including D and F movie-library calls, excluding the S movie library and indirect COM dispatch. The movie decoder itself remains a separate library.

The three-way inventory maps 1,163 of 1,267 D functions to S, including 1,007 equal after masking, 86 inferred by calls, 48 by role/order, 18 by bracketed order and four by sound-block placement. Remaining S entries include ten inferred helpers and 24 span targets. S groups are analogues, not recovered source filenames. Blank means no independent peer established. Masked equality does not prove target identity. For example SOUND_Init changes the callee. S evidence is weaker than the D/F census and supplies no new STRICT claims.

Edges use direct rel32 calls and jumps, relocated code pointers and the two explicit span tables. Changed S bodies use known-entry landings, including scanned E8 sites where Ghidra missed instructions. Other indirect edges, data-driven dispatch and inlining may escape the map. All Ghidra decoded near calls from the S game region before 47d1a0 to entries in that region land on mapped targets. This does not certify every boundary or internal register convention. The internal S span register conventions and F 4715fc stub remain unresolved.

Replay from root after the census. The S headless job completed with a successful import and post-script export in sw.log despite a nonzero shell status. The exported image hash was checked. Reuse build/fx1/sw.csv if present.

```powershell
& ./research/fx1/sw.ps1
python -B research/fx1/ports.py
python -B research/fx1/features.py
python -B research/fx1/evidence.py
```

