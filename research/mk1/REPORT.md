# MDK open functions, matchkit 8853e41

1,771,293 versions across 18 starts. No matchkit confirmation or zero MDK score. All eight remain UNRESOLVED. No gate run.
The 206 to 197 gain on set_palette_range uses invalid pointer arithmetic.
The strongest lead is [set_test_camera](00476804/C/best.c) at 18. Six differing bytes are all stack offsets. See the [listing](00476804/C/residue.txt) and [full scratch TU](../../build/mk/00476804/C/best.c).
A is the named TU. B uses the lowest scored attempts.jsonl row across fresh and simp, ties by arm then first row. The number is the 1-based row.
C adds build/best/00433b50.c because src/main/stream.c measured 752, while that saved TU reproduced the requested 22.
Camera C repeats blind row 5 with the pinned inasm.h in an existing blank line. The image contains both cross sequences at +0x81 and +0xc6. The header alone takes 1659 to 60. See [context diff](00476804/C/context.diff).

The three MDK numbers are the start, the version selected by relay and the lowest verified score including the start.
The separate grade is matchkit's own batch score. Lower is better on each scale. Time includes worker startup, shutdown and report generation.
See [edit review](EDITS.md) for natural and mechanical changes. Each row links to the matchkit report. Raw phase logs, starts and rankings are in build/mk/VA/arm/raw. Verified TU copies are one directory above raw.

| Function | Start | MDK start / relay / best | Grade before / after | Seconds | Versions | check() | Edits |
|---|---|---:|---:|---:|---:|---|---|
| [write_palette_](0047070c/A/report.txt) | A | 12 / 12 / **12** | 4.5004 / 4.5004 | 118.89 | 195,290 | clear | local swap, tie |
| [write_palette_](0047070c/B/report.txt) | B fresh:1 | 412 / 341 / **341** | 198.5129 / 112.5114 | 113.91 | 190,265 | clear | wrong RGB stores and arguments |
| [STREAM_init_](00433b50/A/report.txt) | A | 752 / 414 / **392** | 237.6095 / 120.6438 | 314.67 | 23,549 | stereo, clears, textures, LUTs | declarations, LUT sum, stores, short depth cast |
| [STREAM_init_](00433b50/C/report.txt) | C | 22 / 22 / **22** | 18.5006 / 18.5006 | 317.77 | 23,230 | clear | declarations and initialization, tie |
| [STREAM_init_](00433b50/B/report.txt) | B fresh:30 | 136 / 84 / **84** | 66.5016 / 22.5012 | 322.8 | 23,635 | four asset names | a-j temporary |
| [calc_camera_](004174d0/A/report.txt) | A | 90 / 120 / **90** | 12.5046 / 8.506 | 203.81 | 74,666 | clear | pitch steps and local swaps, worse |
| [calc_camera_](004174d0/B/report.txt) | B fresh:26 | 163 / 156 / **156** | 44.5067 / 10.5076 | 203.78 | 72,253 | -20 as double instead of float | local swaps and incorrect char cast |
| [traversal_load_](0041b0c0/A/report.txt) | A | 97 / 264 / **97** | 129.5013 / 79.622 | 319.98 | 25,161 | sky stores, globals, path | wrong fan index, worse |
| [traversal_load_](0041b0c0/B/report.txt) | B simp:30 | 165 / 135 / **135** | 88.5037 / 47.5031 | 323.36 | 28,270 | sky stores, globals, path | declarations, callback cast and hard-coded line |
| [set_palette_range_](004709d8/A/report.txt) | A | 206 / 197 / **197** | 180.5026 / 172.5029 | 112.44 | 226,278 | palette_remap absent | invalid pointer arithmetic |
| [set_palette_range_](004709d8/B/report.txt) | B fresh:2 | 374 / 236 / **228** | 274.509 / 74.512 | 106.34 | 217,296 | clear | wrong offset and channels |
| [DAMP_ControlSnowBoard_](0046ac4c/A/report.txt) | A | 235 / 3458 / **235** | 32.5127 / 20.517 | 249.66 | 32,767 | airtime, zero literals | steering variable swap, worse |
| [DAMP_ControlSnowBoard_](0046ac4c/B/report.txt) | B fresh:7 | 2232 / 3936 / **2136** | 412.8776 / 190.6999 | 250.42 | 27,562 | airtime, constants, sample | distance reuse and store order |
| [check_connect_](0041c550/A/report.txt) | A | 342 / 342 / **342** | 12.6957 / 12.6957 | 206.08 | 72,210 | clear | Z comparison and temporary, tie |
| [check_connect_](0041c550/B/report.txt) | B simp:7 | 862 / 1288 / **862** | 304.7946 / 216.8195 | 210.25 | 52,664 | clear | incorrect bounds and arguments |
| [set_test_camera_](00476804/A/report.txt) | A | 3454 / 3199 / **2971** | 2565.5518 / 1694.5531 | 152.11 | 167,054 | normalize calls, up vector, literals | chains and store order |
| [set_test_camera_](00476804/C/report.txt) | C | 60 / 18 / **18** | 2.502 / 2.5006 | 185.59 | 163,624 | up vector, literals | reordered declarations |
| [set_test_camera_](00476804/B/report.txt) | B fresh:5 | 1659 / 1659 / **1659** | 962.5459 / 962.5459 | 186.09 | 155,519 | external crosses, up vector, literals | wrong callee, tie |

## Checks before search

These are differences reported by check(), with additional entries from its underlying differs() where the display truncates after six. An unbound symbol can appear as missing.
- Both write_palette and check_connect starts, the stored STREAM_init and the supplied calc_camera and blind set_palette_range passed without flags.
- STREAM_init A lacks set_stereo_distance, two clear_frame_color and two setup_material_textures calls by name. It uses stream_set_detail, clear_stream_view and texture_mode. The light_luts store and seven references differ, as do seven 7f7f7f00 literals.
- STREAM_init B uses PL_HVR, PL_WAVE, PWH150 and PWHANM where the image has FL_HVR, FL_WAVE, SWH150 and SWHANM.
- calc_camera B has -20.0 as double. The image uses float.
- traversal_load A and B have unpaired HUD globals and stores to sky_texture_offset, sky_texture_shifted, 0x5991f4 and 0x599204. Both have two unmatched NULs. The wrapper compiles traverse.c by basename, so SOURCE lacks the main directory.
- set_palette_range A lacks palette_remap. The start already reads uninitialized locals. Both supplied palette starts triggered the unset-local filter on value throughout the population phase. The climbs evaluated variants.
- Snowboard A and B lack a bound reference and store to 0x4920d4 opposite board_airtime and two zero literals. B also has DANT_2 for CMEAT_1 and multiple differing floating constants.
- set_test_camera A uses normalize_vector twice for matvec_normalise. B emits two external inasm_MAT_cross calls because the header is absent. This blind row compiles but cannot link as supplied.
- Both camera-test starts leave 0x4923c4/c8/cc unpaired against test_up and have unmatched zero and -1 literals.

## Reproduction and limits

- Pinned MDKD3D.EXE via tools/pe.py check. Canonical extents and PE references via bsearch.Unit, matchkit original(), project symbols and TU data_map. Matchkit excludes trailing alignment. MDK scoring retains canonical extents.
- Watcom 11.0 with build/bench2/tools.json, TU directory first. Copied profile and adapted scratch shim in build/mk. Python subprocess pipes handle 12 jobs per start. No CPU pinning. Starts ran sequentially.
- build/mk/lane.py runs blind.splice and bsearch_try.py, then run.py calls solve.check and solve.solve. No expanded helper families. Default seed, three nominal minutes per start with a 50,000-version population limit, plus batch drain and diagnostics. All runs stayed under 20 wall minutes.
- check_connect B initially stopped at an unexpected <= token after one baseline, about 3 s extra (initial-climb.txt). build/mk/spans.py treats the final SPANS operator as an opaque token in the parser, preserving its spelling. retry.py ran that start again, then camera C. Only the completed searches are counted.
- verify.py rebuilds the top five distinct versions from each phase in place with bsearch.inplace. It runs bsearch_try.py and matchkit confirm on relay and best. Line-sensitive TUs retain their starting line count by whitespace adjustment.
- [Results](results.json) give starting paths or blind rows and check output. Per VA and arm, base.c and best.c are the start and lowest MDK bodies, matchkit.c is raw relay text, and *.diff files show changes from the start. Raw matchkit text is a search result. No version passed matchkit confirmation.
