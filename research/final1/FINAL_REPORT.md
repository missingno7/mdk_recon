# MDK reconstruction: final report (2026-12-20)

Supervisor session; worker lanes on Claude and Codex GPT-6.3 Astra / GPT-6.2 Sol. Every number below comes from a fresh
`tools/verify.py` replay at HEAD f786a3c (`tools/baseline.py save`, build/final/base19.json), compared function by
function with the campaign baseline `research/final1/baseline0.json` (fc9332a). Decisions: docs/decisions.md D58-D65.

## 1. Function coverage

| | Campaign start (fc9332a) | Now (f786a3c) |
|---|---:|---:|
| Game C functions STRICT | 1,161 / 1,170 | **1,169 / 1,170** |
| Game C STRICT bytes | 480,168 / 495,006 | **494,150 / 495,006** (99.83 %) |
| of which closed (every data binding proven) | 1,068 | **1,130** |
| pending a data binding (bytes STRICT, a target unproven) | 93 | **39** |
| Assembly modules / functions | 97 / 97 | 97 / 97 |
| Runtime library (rebuilt from the original 11.0 library) | 307 STRICT, 3 RELOC_NORMALIZED | unchanged |
| STRICT_RESTORED (separate class, not counted) | 0 | 1: WinMain (D58) |

`tools/baseline.py diff`: **141 gains, 0 losses**. No STRICT function, closure, certificate, runtime entry or D39 record
was lost at any of the campaign's publications.

WinMain (856 bytes) is STRICT except one byte at 00402945: GOG's no-CD patch of the distributed file (B8 where the
compiled call is E8). That byte comes from the distribution, not from the reconstruction. Only an unpatched retail
MDKD3D.EXE would make WinMain STRICT. Nothing was done to manufacture it.

New STRICT this campaign:
- calc_camera_, STREAM_init_ and check_connect_ (research/f1_*).
- movie_io_buffer_ and movie_set_default_vga_timing_ (D46a).
- DAMP_ControlSnowBoard_: `-on` for tr_damp.c (D61).
- movie_timer_elapsed: named boundary review (D60).
- MemError_: msg's storage plus the D17 site (D62).

## 2. Data ownership and bindings

| | Start | Now |
|---|---:|---:|
| D39 BSS placement discharges | 272 over 40 placements | **311 over 47** |
| Hypothesis data symbols | 43 | **4** |
| OBJECT / SEGMENT / SECTION certificates | 21 / 3 / 1 of 4 | 21 / 3 / 1 of 4 (.idata exact) |

The main ownership work:
- **Shared storage.** One storage set serves the matching, playable and port builds. src/main/gamevars.c holds the 20
  shared objects at [00501474, 00574413). Their starts, sizes and order are proven in three builds. That they formed
  one unit, named after PS1 GAMEVARS.CPP, is inferred (D64). The port compiles the same file.
- **Link order.** Seven inputs were inserted into the frozen link order at evidenced positions (D64).
- **Storage with its readers.**
  - Traverse's level tables and the PS1 tables in tr_damp.c (bind1).
  - msg in message.c, display_row and previous_mode (D62).
  - The reviewed tables: level_order, haze_blend, mortar_frames and ten more (D63, D65).
  - Storage moved to its readers in D65: main prefix, fall parts, radar ring, keyboard tables, save buffer, strike
    cylinder, window names, scan codes and remap bias.
- **Narrow verifier extensions, each with tests.**
  - Initialized tables need the reviewed source and preprocessed form, the complete compiled bytes and a named STRICT
    reader (D63, D65).
  - Watcom's folded negative addend is admitted at two pinned sites, msg-1 and save_name-1 (D62, D65).
  - The bounded D39 witness covers six pinned intervals. It needs exactly one aligned fit between proven neighbours and
    three independent STRICT readers (D65).

Open, with reasons (research/image5/bindings.csv):
- **The 36 remaining D39 cases** lack one of:
  - an independent start (13);
  - a second start or a complete span (8);
  - an independent reader (4);
  - a single site (2);
  - a direct STRICT field (2).

  The d3d_device/d3d_init order veto blocks another 7.
- **Four hypotheses** remain: collide_aliens and three movie COFF COMMON symbols. Their 58 tentative definitions
  allocate after the CRT instead of before it, and the historical mechanism is not established.
- **Gaps with no evidenced producer.** Neither has an owner, and no filler was added.
  - Four zero ranges in DGROUP: 00491190, 00491e94, 004922f4 and 00499f20.
  - Four bytes of BSS at 00581e94, before d3d_init.

## 3. Whole-executable identity

The executable is not identical. The playable build links today's source plus the historical overlay. It differs from
the original in **74,456 of 671,232 bytes**, down from 592,033 before D64.

The historical control build reuses every object, restores WinMain as compiled and omits the play helper. It differs in
**41,352 bytes**. Every paired code and data byte agrees after relocation masking. The rest is placement.

| Region | Before D64 | Playable now | Historical control |
|---|---:|---:|---:|
| PE headers | 220 | 5 | 4 (COFF timestamp only) |
| AUTO (code) | 96,874 (after D64) | 39,469 | 7,721 |
| .idata | 0 | 0 | 0 |
| DGROUP | 40,477 | 32,959 | 32,957 |
| .reloc | 5,124 | 2,023 | 670 |

All runs have the same 18,937 HIGHLOW fixups, identical imports and zero extra file bytes.

Remaining differences by class (research/image5/REPORT.md):
- **Missing reconstruction.**
  - The four DGROUP zero gaps and the d3d_device tail word. Each shifts every later address by 4 to 36 bytes, which
    accounts for most of the 32,957 DGROUP bytes and the 6,774 address bytes in code.
  - The 00581e94 BSS word.
- **Evidence limit.**
  - The movie COMMON allocation mechanism (872 code bytes).
  - The owner of the x87 scratch words (fp_control is four bytes off).
  - GOG's patch byte (D58).
  - The COFF timestamp.
- **Verifier limit.** The 36 D39 cases above. These affect proof, not bytes.
- **No behavioural significance.** WLINK's .reloc page and block order follows from the address shifts.

The playable build adds its overlay redirects (112 code bytes plus 3 redirect bytes).

The reproducing build of the movie library is not claimed as historical. It uses MSVC 4.2 LINK /LIB, OMF-to-COFF, with
the member order evidenced by the extraction sequence.

## 4. Inferred decisions (supported, not proven)

- **D61:** `-on` for tr_damp.c, from the shared reciprocal and the matching `oldx/oldy` pattern. The Mac and PS1 builds
  divide twice.
- **D60, D46a:** held function boundaries in the movie module, admitted on named review.
- **D64:** GAMEVARS as one unit; the stream light material grouped with the streamer data.
- **D65:**
  - main's 24-byte prefix, including an eight-byte version slot;
  - the movie archive recipe and member request order;
  - st3's release strings and pointers, which stay in play/ because no reader proves an owner.

## 5. Source quality and remaining artefacts

- **Cleanup done.** The player record is a single definition (no more byte overlays and cast views), and the arena
  list is a pointer. In the cleanup2 lane:
  - 116 FIELD() sites became plain members;
  - 62 deferred audit findings were applied;
  - the old actor layouts are gone;
  - signed ammo selection replaces the byte overlay, and direct key bindings are used;
  - typed texture slots, true list sentinels, shared RLE tags and renderer flags are in place;
  - stale comments were corrected;
  - 95 mechanical tidy edits were applied.

  docs/engine/ documents the game per subsystem. No TODO, FIXME or UNRESOLVED markers remain in src/ (65,616 lines).
- **Artefacts that matching still requires** (each recorded with the function it breaks):
  - **178 FIELD() sites.** They read a record field through a separate extern symbol. As members they change register
    allocation, or (in optperf.c and ddraw.c) move a frozen import index.
  - **Line-sensitive files.** 25 files must keep their line positions because they pass `__LINE__`.
  - **Local typedef placement.** Where a declaration sits can move other units' data through Watcom's stale-heap
    behaviour (D42).
  - **Mixed spellings** of the same field within one function.
- **Honest unknowns.** Unread state, heap, cursor and texture words are named as unknown and documented. Nothing was
  invented.
- **play/ overlay.** It shrank from 684 lines in 7 files to 335 lines in 9 smaller files. st1.c, st2.c and
  decoder_end.asm are gone. What remains:
  - release strings (st3);
  - x87 scratch (st4);
  - three split overlays with several readers (bsp_order, null_uv, raster_bias);
  - the movie library's provisional data member and requests;
  - views.c aliases.

## 6. Build reproducibility

- **Pinned inputs.** Toolchains, runtime library, oracles and the frozen link order are pinned by hash
  (config/toolchain.json, config/oracles.json, research/idata1).
- **Fresh replay.** Acceptance is a fresh replay: `tools/verify.py` rebuilds every unit with no cached objects.
- **Determinism.** Every changed unit was checked with `tools/stable.py`, one variant over 30 to 160 builds, and the
  cleanup checked 4,520 builds. The `-d2` debug sections of tr_alcmd.c vary between builds without effect.
- **Path quirk.** The compiler working directory must be 42 bytes long, and the include root 29 (Q11).

## 7. Functional confidence

- **Native SDL3 port** (port/, D57). It builds with zero warnings, and with `-DMDK_WERROR=ON`. CTest passes 9 of 9.
- **Soak build** (MDK_SOAK_FRAMES=5000). It passes 15 of 15. It loads each of the six campaign levels through the level
  select and plays 5,000 frames of seeded random input, failing on a wrong level, non-finite positions or a stuck mode.
  Other tests cover a new game, the settings file, movie playback, the game data and the original intro reaching the
  front menu headless. Save/load has no automated round trip.
- **Port floating point.** The `-on` reciprocal in tr_damp.c is recorded in port/docs/PROVENANCE.md. No global
  fast-math was used.
- **Playable historical build.** build/play/MDKD3D.EXE links from source, and tools/test_playbuild.py passes.
- **Original-versus-build runtime comparison (D56): not done.** tools/rundir.py refuses to stage
  `assets/gog/dxcfg.ini`. That file was modified outside the project on 2026-12-18: it now holds
  `display=3840x2160@240` and is 168 bytes, where the pinned original says `display=desktop` and is 162 bytes. Two
  older idle probes also exited before frame 1 in the worker sandbox (research/behave/REPORT.md).

## 8. Source and port relationship

port/ compiles the same src/ game units. It adds platform code, port/include/fields.h (FIELD names to members) and its
own level_data views. There is one storage set (gamevars.c). Every edit to src/ made for the port was proven to keep all
accepted functions STRICT.

## 9. Proposed completion milestone

**Reconstruction complete, v1.0.** Tagged `recon-v1.0.0` on dc02a5c. Reconstruction releases use `recon-v*` tags and port
releases use `port-v*` tags. All of the following are true at that commit:
- 1,169 of 1,170 game C functions are STRICT, with WinMain STRICT_RESTORED.
- All 97 assembly functions and the rebuilt runtime are STRICT.
- 1,130 game functions are closed and 39 are pending a binding, each with its reason.
- The playable whole-executable difference is 74,456 bytes, and every remaining difference has a cause and a class.
- The SDL3 port is green.
- The baseline shows 0 losses.

Open beyond the milestone: the four DGROUP gaps and 00581e94, movie COMMON, the 36 D39 cases, and the D56 runtime
comparison once dxcfg.ini is restored.
