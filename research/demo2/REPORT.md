# CDZone47 demo as a source guide

## Outcome

The preferred probe is Watcom 10.6 wcc386 -zq -bt=dos -mf -s -5r -d2 -of -fpi87. The evidence supports a family of builds. It does not uniquely identify the compiler or switches. Of 221 accepted functions with proposed counterparts, 187 compiled in this profile. Four bodies compared byte for byte without fixups, another 19 agreed after masking, and 38 more reached 0.90 byte Dice. Restricting to high and medium confidence gives 161 tested, 22 equal including raw, and 34 additional near. No demo comparison qualifies as STRICT.

Coverage grew from 89 to 260 of 574 entries. High, medium and low counts went from 34/32/23 to 88/135/37. There are 314 unresolved entries. Of the 260, 221 refer to accepted code, 36 to uncovered framed functions and three to runtime helpers. The evidence suggests one useful retail change in ten tested targets. None matched exactly.

## Inputs and measurement

Read the LE image using research/demo/images.py and the two existing frame inventories. Demo addresses are loaded linear addresses. Retail addresses are MDKD3D VAs. No asset or extracted executable was run. The accepted population uses git show d2a75344:recovery.json to keep the specified 1,060 baseline stable as the live ledger advanced by two. Source bytes came from the working tree. Retail trial controls use the live gate. Symbol labels are reconstructed. No boundary or verifier was changed.

From the repo root, prefix the scratch script names below with python -B build/demo2/ and run in order. The scratch scripts and caches are local working material.

1. sweep.py and more.py compiled 105 C translation units in 14 configurations. Each invocation copied the TU to a.c in a temporary directory, using the original parent, src/include, compiler h and h/nt include paths. The base switches were -zq -bt=dos -mf -s. profiles.csv gives the rest, compiler hashes and populations. failures.csv records the first diagnostic text per failed unit. 10.6 built 793 accepted bodies, failing on 13 units including traverse and gifwrite. 11.0 built all 971 accepted C bodies. Assembly was outside the compiler probe. Plain 10.5 gave loader read errors across the sweep, so it supplies no codegen evidence.
2. sim.py ranked instruction streams. export.py applied the reviewed assignments in maps.py and recompiled raw equality candidates. structure.py exported the 36 mapped uncovered functions. CSV validation found 574 unique demo addresses, 260 distinct mapped retail addresses and 36 consistent structure pairs with findings and suggestions.
3. trial.py ran full-TU controls and edits. extra.py and birds.py supplied the line-preserving follow-ups. The final trials.csv also includes the renamed height_preserve_lines row and five non-control birds.csv rows. Running trial.py alone replaces that combined table.

Compare OMF public-to-next-public CODE spans to loaded demo spans. Trim after the last decoded RET when the remainder is at most four bytes or zero fill. Otherwise retain the span. Mask four-byte fixups and E8 displacements with zeros. Byte Dice is twice the longest common subsequence length divided by combined length. Near excludes equality. Masking inflates similarity and discards target identity. Raw equality required rechecking original bytes with no fixups in either body. These diagnostic extents do not prove canonical boundaries or relocation targets. Even normalized equality can conceal an entirely different call, as in read_pickup_anims_ with readBinLevel versus get_resource_pixels.

The four raw pairs in case 2 are 0x16a80 compare_, 0x2bedc MemCompare_, 0x3b04c matmult_ and 0x3b360 matmult3x3_. For the 34 mapped accepted bodies missing from case 2, 11.0 adds one masked equality (absoluteOffset_) and four near. The correspondence table uses this fallback and also scores unaccepted candidates where available. Use profiles.csv for accepted-only counts.

## Compiler inference

To reduce selection bias, compare the 51 unchanged prior accepted pairs available across all working profiles. This is a calibration set, with no independent holdout. Case 2 gives 8 equal and 12 more near, mean 0.783637. Watcom 10.5-pck produces the same masked output on all 793 accepted bodies. Adding -od to -d2, dropping -fpi87 or adding -fp5 ties on the common set. -4r gives 8 and 12 with mean 0.783638. It differs on 20 of 793 bodies and scores slightly below -5r on the expanded set (0.791077 versus 0.791476). -3r gives 7 and 13. The earlier research/demo probes provide a starting point for the frame hypothesis.

The strong discriminator is the debug and frame combination. Both -od alone and -od -d1 give 0 and 16, omitting -of gives 0 and 1, and -ot gives neither. 10.0 gives 5 and 13, 11.0 gives 0 and 13. A better DOS header environment might recover additional 10.6 units. Source drift, platform conditionals, copied filenames and relinking also limit the comparison.

## Correspondence evidence and uncertainty

Of the prior 89 rows, 83 retain the retail address, five change and one is withdrawn. There are 172 newly assigned addresses. The 571 frame entries plus memset, __CHP and sprintf form the denominator. The search compared instruction LCS after excluding starts in the first 12 and last nine bytes, abstracting negative EBP slots and branch/call operands, with at least five demo tokens and a candidate token count between 0.34 and 2.9 times the demo count. The top two are leads, including on unresolved rows. Reviewed evidence includes strings, numeric constants, mapped callers and callees, sibling order and source comparisons. Graph and neighbor support can depend on other hypotheses.

Retained rows generally carry prior confidence. A strong automatic signal was instruction Dice at least 0.89, margin above 0.05 and at least 75 body bytes. Distinctive manual evidence can also support high confidence. Medium indicates a plausible family or structural assignment. Treat low as speculation, especially platform roles and arena_parse_world_. Identical cleanup bodies such as clear_error_log_, sky_release and free_sprite require context. The fatal open/read/find wrappers need their strings. The length-plus-five walk at 0x33914 has the arena-info caller. Its twin at 0x339b4 stays open.

- 0x15154 goes to free_colour_tree_ at 0x407f88 from col_lut.c cleanup after reset.
- 0x2a770 goes to load_material_file_ at 0x422e8c from clearing, calling the binary loader at 0x2d994 and registering.
- 0x311e0 goes to timer_now_ at 0x43a4bc from RDTSC in profiling paths.
- 0x3e734 goes tentatively to init_keys_ at 0x421920 from DOS keyboard interrupt startup.
- 0x4fd30 goes to set_palette_ at 0x474894 from DAC ports 0x3c8 and 0x3c9.
- Withdraw 0x44804 as camera_update_. It repeats HUD hotspot work. 0x413d8 calls BirdsEyeView then three sincos operations under the frame routine, supporting 0x4174d0.

## Structure and verification

Cross-reference the queue in research/perm5 against research/permtool3/rows.csv and the uncovered retail inventory, using config/functions.json and research/tumap/tus.csv for extent and TU context. All 48 insert/delete candidates were available for the 11.0 search. Eight have proposals, including one low-confidence pair. The other 40 lack adequate evidence. Two reorder cases, one operand case and 25 other leftovers complete structure.csv, including the ineligible ENDLEV_PlacePolys_. For functions without canonical implementations, use the retail disassembly as the comparison. Counts come from linear decoding. Backedges count backward jumps, including jumps to shared blocks. Stack fstp counts negative EBP stores only. Neither directly measures source loops or locals. Repeated expressions suggest macro or inline choices without proving either.

The retail base profile used Watcom 11.0 -zq -bt=nt -mf -5r -s -oaxt -of+ -fpi through tools/permute, explicit name and VA in compare.Comparison, gate context and assess peer checks. Lower is better. All 50 rows including ten controls were DIFF. Four edits failed peer protection. Nine queue controls reproduced their prior costs. The tenth target mat3_mul_vec_ tests a transform analogy only, without an independent demo identification.

Best peer-preserving edited scores follow. See trials.csv for every cost, missing count and rejection.

| Function | Control | Best edit | Change tested |
|---|---:|---:|---|
| BirdsEyeView_ | 2640 | 1822 | Inline both heights |
| transformPoint_ | 630 | 1118 | Matrix row forms |
| project_point_ | 1108 | 1653 | Matrix row forms |
| mat3_mul_vec_ | 511 | 946 | Matrix row analogy |
| damp_look_updown_ | 647 | 720 | Short flag or repeated step |
| model_draw_parts_ | 802 | 802 | Tail triangle increment |
| SOUND_ProcessConicSound_ | 1509 | 3456 | Round radius before division |
| gif_write_ | 4173 | 4173 | Two direct writes |
| COL_Reset_ | 15 | 15 | Index next node |
| ENDLEV_Init_ | 424 | 1758 | Reverse allocation sum |

For a scoped choice in src/main/traverse.c around lines 327-336, preserve halfWidth and both assignment line breaks. Remove the height local and substitute its expression directly into scale[1] after scale[0]. The scope denominator becomes ((VIEW.width * 280.0f * (1.0f / 384.0f)) * 0.5) with numerator 1.0. Use 360 and 600 in the other arm. Keep retail sincos. The only_height trial saved 818 with 46 STRICT peers intact. Deleting lines lost arena_switch_, consistent with line-sensitive diagnostics. Three arithmetic variants lost prepare_arena_ and the float numerator worsened cost. Next try varying scale store order independently of precision while preserving lines and checking peers.

Matrix rowXYZ bits mean stage all outputs, coefficient first, and swap the first two addends. Direct stores can alter alias behavior. Floating temporary changes may alter rounding. These are diagnostic experiments without equivalence claims. ENDLEV_Init_ removed both missing items but increased cost. No trial warrants publication. The remaining major uncertainties are sibling disambiguation, older DOS-only paths and whether the 10.5-pck/10.6 and CPU ties can be separated by additional unchanged functions.
