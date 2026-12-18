# Two uncalled units and Watcom's math callback

Investigation at 459e139, with 1,250 accepted claims. No new credit. Addresses are hex and ends exclusive.
Run from the root with Python -B. All generated inputs and links stay under build/units2.
- research/units2/evidence.py reads pe.load's three locked images, the Mac update (code hash checked) and PS1 symbols.
- research/units2/check.py builds scratch sources and runs gate.verify with only the RLE source and preprocessed hashes updated in memory.
- research/units2/link.py rebuilds both cases serially. Run research/units2/anchors.py with the printed new directory as argument.
- My runs used old3idjqz7m, newv8pmz7iv and chkehfe_m3_. Each scratch ledger source matched its pin except the intentional RLE edit.
  The two unledgered drafts already exist under src. The trials replace their scratch copies with research/dead's C.

## Boundaries independent of candidate equality

D7, research/tumap/{functions,boundaries,tus}.csv and direct PE reads give this order. The middle numbers are zero bytes.
All four gaps end at the next paragraph. No callers, pointer targets or conflicts for either primary entry.

| Image | flic_copy end / gap / wrapper / gap / gf_text_find | final RLE end / gap / intervening code / line / gap / gfx_setfade |
|---|---|---|
| MDKD3D | 415536 / 10 / 415540..415614 / 12 / 415620 | 416cf5 / 11 / none / 416d00..416f77 / 9 / 416f80 |
| MDK95 | 4147a6 / 10 / 4147b0..414884 / 12 / 414890 | 415fe5 / 11 / clip600 415ff0..416190 / 416190..416407 / 9 / 416410 |
| MDK3DFX | 414ada / 6 / 414ae0..414bb4 / 12 / 414bc0 | 4163d5 / 11 / clip600 4163e0..416580 / 416580..4167f7 / 9 / 416800 |

Both siblings agree on ordinary bytes of these functions and screen_plot after excluding HIGHLOW words and near-call operands.
The 416 extra bytes are the same clip600 as D3D 4160c0, moved across RLE. This separates RLE and line independently.
FLIC ends in C3 at 415535. Wrapper calls 40f9c0 at 415609 (siblings target 415260, 415640) and returns at 415613.
RLE ends in EB ED at 416cf3. Line branches at 416dac and 416ede reach 416de3, returning with C2 08 00 at 416de9.
The later blocks stay inside the function. At 416ee7 JL reaches 416f72 and 416f75 EB 80 returns to 416ef7.

### Data and path evidence

FLIC starts at 4149b0, CODE 0xb86 including its table. CONST 493ff0..493ff3 is "rb" plus NUL, then one zero.
gf_text CONST 493ff4..49405c begins with the font diagnostic. FLIC _DATA 490d84..490d9c ends with the pointer at 490d98 to 4154dc.
The eight zeros before gf_text _DATA 490da4..490dac are live null_uv (18 relocated references, config/symbols.json).
The same pattern follows the last FLIC callback in MDK95 at 49a760 and 3DFX at 49170c, with 15 and 18 references to slot+4.
This is compatible with a graphics data owner between FLIC and text. The wrapper has no data reference or emitted data.
Its ownership of null_uv remains unproved. Do not treat those bytes as fill or assign them for this test.
RLE starts at 4162c0, CODE 0xa35. Only _BSS 574430..574434 (screen), no CONST or _DATA.
gfx_fade CONST 49405c..494068 immediately follows gf_text. Neither new object contributes nonempty data.

No direct path for either unit in tumap/paths.csv or demo/MDKD3D.xref.csv. The nearest D3D source references bracket both
at 412fda (main/fall_3d.c) and 41979e (main/traverse.c). 415683 references the font diagnostic, not a path.
Retain share/float_raster_wrap.c and main/gfx_span.c as low-confidence historical names, established project stems for D32.
raster_triangle_clipped is descriptive. PS1 DUMMY.CPP lines 218 and 379 offer two gf_reflect argument orders only.
DOS demo MDKDEMO.asm.txt has a diagnostics routine ending 1e4aa, five zeros, wrapper 1e4b0..1e5d8, eight zeros,
then flat line 1e5e0..1e7e9. Calls 44c76 and 44cea supply colours 11 and 13 to the wrapper, which calls 1fd90.
No six-int fade identified there. The flat line calls 201a0 four times. DOS gfwrite.c at 20260 belongs to a later group.
Mac functions.csv and tracebacks.csv put FLIC_FLICopy_SB 62478 directly before gf_text_find 624fc, with no wrapper.
Mac gf_line 65270 precedes the fade group. gfx_line_fade__Fiiiiii 65e5c follows gfx_flickerflash 65e30 and precedes
InstallConsole 6628c. Strong function name and six-int evidence, different order from PC, no historical filename.

### Fresh compiler controls and colour

Base Watcom 11.0 emits paragraph-aligned _TEXT (OMF align 3). Merging uses four-byte internal alignment instead.
- Appending wrapper adds 8B C0 to flic_copy_ (90 to 92), putting wrapper at +b88 instead of +b90.
- Prepending wrapper leaves gf_text_find_ at +d4 (212), twelve bytes early.
- Appending line adds 8D 40 00 to rle_blit_indexed_flipped_ (425 to 428), putting line at +a38 instead of +a40.
- Prepending line adds 90, putting gfx_setfade_ at +278 (632) instead of +280 (640).
Standalone sizes are 212 and 631. Eight builds each and eight for edited RLE gave one stable.whole hash per TU.
Both real gate reports have only "boundary needs review". apply_uncalled_reviews rejects both. A private name-binding
probe in GateComparison cleared that sole objection only for the intended TU and public. Wrong TU and wrong public each failed.

At 416d94, 416dd6, 416ec6 and 416f0c a full dword from FISTP enters EBX without narrowing. Calls are 416da4,
416dd9 and 416ed6, the last reused via 416f0f. Siblings target 4155c0 and 4159a0. 4162e1 stores BL.
DOS 1e6b7 loads a dword, 201b2 saves EBX and 201cb uses the low byte. Mac directly stores bytes at 66014, 66074,
661e0 and 66240. No separate Mac plot prototype or PS1 plot match found. PS1 LineG2__Fiiii has four parameters.
An unsigned-char plot declaration gave 654 bytes. int fits the observed ABI, though an unprototyped call could promote.
All seven RLE bodies (2,613 bytes) stayed STRICT, including all data obligations. Full gate replay retained all 1,250 claims.

## D34 and image2

link.py calls idata.setup/rebuild/link_objects/verify/reviewed_order and replays image.rebuild's link commands on current
sources and profiles, avoiding image.py's historical REV, outputs and pins. D34c reported only movie/mve_player.h.
112 to 114 frozen sources preserves every old rank relative to its peers, including under today's minima (19 minima changed).
All 109 first module ranks rise by two. Only the input digest also changes under reviewed_order. The old pin fails as required.
Trace transfer 48c3c8 to 48c728, 603 undefined in both. Clean transfer 48e13c, all 109 thunks and IAT targets verified.
Both full links use 120 sources, eight then six path-ordered extras. Undefined 599 to 598 (raster_triangle_sorted_ removed).
Both full transfers are 48e008. Full image UNRESOLVED. Scoped and whole links give identical .idata at file 8d800, RVA 8f000,
3,584 bytes, SHA-256 01bc8f18ea935a476574aa0aa3467c282b5d08beda15a72e7b36d37d7c925975.
Full MAPs give 414580/415110/4151f0 and 415e90/4168d0/416b50, each triple uniformly 430 below primary.
Swapping with the successor preserves imports but fails both MAP order and relative offsets. See PROPOSAL.md.

## Runtime

Fresh D37 replay checked the pinned member, incoming pointer and closed outgoing target. AUTO has one E9 rel32 to 402ab8.
libscan.scan found no __mtherr hit. The gate already verifies it as a dependency. See the proposal for the interval and review.
