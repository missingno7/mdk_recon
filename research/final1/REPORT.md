# Completion and cleanup campaign, 2026-12-19: final report

Supervisor session; worker lanes on Claude (until the usage limit) and Codex GPT-6.3 Astra / GPT-6.2 Sol.
Every number below comes from a fresh `tools/verify.py` replay (`tools/baseline.py save`, build/final/base10.json),
compared function by function with the campaign baseline `research/final1/baseline0.json` (HEAD fc9332a).

## 1. Matching coverage against the baseline

| | Baseline | Now |
|---|---:|---:|
| Game C functions STRICT | 1,161 / 1,170 | **1,166 / 1,170** |
| of which closed (all bindings proven) | 1,068 | **1,091** |
| pending-binding | 93 | **75** |
| Game C STRICT bytes | 480,168 / 495,006 | **489,425 / 495,006 (98.9 %)** |
| Original code (C + assembly) | 509,397 / 524,235 (97.2 %) | **518,654 / 524,235 (98.9 %)** |
| Third-party MVE | 61 / 64 | **63 / 64** |
| Assembly | 97 / 97 | 97 / 97 |
| D39 BSS discharges | 272 over 40 placements | **277 over 41** |
| Hypothesis data bindings | 43 | **10** |
| STRICT_RESTORED (separate class, not counted) | 0 | 1 (WinMain, D58) |
| OBJECT / SEGMENT / SECTION certificates | 21 / 3 / 1 of 4 | 21 / 3 / 1 of 4 (unchanged) |
| Runtime library | 307 STRICT, 3 RELOC_NORMALIZED | unchanged |

`tools/baseline.py diff`: **62 gains, 0 losses** (no STRICT function, closure, certificate, runtime entry or D39 record
lost at any of the eleven publications of the campaign).

New STRICT: calc_camera_ (2,584 B: PS1 declaration order confirmed by the Mac frame, statement forms of the 1996 DOS
demo; research/f1_cam), STREAM_init_ (3,168 B: state and config values read as structure members; research/f1_stream),
check_connect_ (3,444 B: the arena table is a pointer, as in PS1; research/f1_conn, research/bind1), movie_io_buffer_
and movie_set_default_vga_timing_ (D46a, approved).

## 2. Remaining non-STRICT functions and exact blockers

| Function | Bytes | Blocker | Next step |
|---|---:|---|---|
| DAMP_ControlSnowBoard_ | 4,684 | **exact with `-on` for tr_damp.c** (shared reciprocal of `oldx /= DT; oldy /= DT`; Mac and PS1 divide twice) | owner decision D61 (research/final1/d61; dry run on today's ledger: 1,264 STRICT, 0 losses) |
| movie_timer_elapsed (00485ba0) | 25 | bytes exact, boundary has no independent evidence (no public counterpart) | owner decision D60 (research/final1/d60) |
| MemError_ | 16 | bytes exact; completing mem.c needs `msg`'s storage, whose one reader stores at msg-1 (Watcom's folded negative addend) | owner decision on D17a plus a D32 adjustment (research/memerr, research/d17a) |
| WinMain | 856 | one byte is GOG's no-CD patch of the distributed file; in the separate STRICT_RESTORED class (D58) | only an unpatched retail MDKD3D.EXE would make it STRICT |

With D61, D60 and the MemError decision: 1,169 of 1,170, WinMain alone in its separate class.

## 3. Binding, object, segment and image progress

- 25 data hypotheses proven by giving the owning units their definitions (lane bind1): traverse.c owns the 80 bytes
  after its BSS (arena_list, the level tables, animation slots, hole bitmap, sky pixels, command table), tr_damp.c its
  PS1 tables (jumprate, rjmprate, defaultcollcyl) and slide statics, tr_bull.c its overlay sizes, main.c fp_mode,
  mve_setup.c the movie player's .data. 8 more retired: their readers now name the record member (D59).
- Pending bindings 93 -> 75. Still open (research/bind1/REPORT.md): fp_control (owner unknown), fall_intro_view and
  fall_world_up (a 24-byte table between them is refused by the text scan as a "numeric array blob"), fans (shared pool
  outside both contributions), mortar_frames (same scan), collide_aliens, three movie COMMON symbols (COFF COMMON is
  unsupported by D39), and the large object-BSS placements (tr_alcmd.c's 103,868 B).
- Certificates unchanged (no new OBJECT_STRICT; none lost). D34 .idata still exact (header pin refreshed at each
  header change; one frozen external index would have moved with optperf.c's member spelling, so optperf.c keeps its
  separate names until the owner reviews the frozen order).
- The playable link (play/, experimental) builds again from source after the storage moves.

## 4. Source quality assessment

Before: the player record had four overlapping definitions (ten byte ranges plus 14 cast views), ~100 record fields
were also separate `extern` names with a conditional mapping table for the port, decompiler-era names and magic
numbers were common, 38 UNRESOLVED markers were stale, many algorithms and original bugs undocumented.
Now: one definition of `Damp` with PS1 member names (132 members, evidence class each), fields read as members
wherever the compiler allows (FIELD(name) marks the rest, with the reason in fields.h/D59), arena_list a pointer,
675 audit findings applied (names, constants, comments, bug notes), 95 lines of mechanical simplification, 32 stale
markers removed, subsystem documentation in docs/engine/. 214 findings remain open (research/final1/audit_apply/open.csv:
144 high-risk type, declaration and control-flow proposals, 70 judged wrong on review).

## 5. Implemented cleanup

| Commit | Content |
|---|---|
| cd4f0df | D59: Damp one definition, fields as members, arena_list pointer, retired hypotheses, markers |
| 4b406ab | bind1 storage definitions, check_connect_ |
| e85fdfa | 675 audit findings in 154 files |
| 3de0c8b | tidy.py mechanical cleanup |
| 6e16f6a | docs/engine |
Every step: `tools/keep.py check` (all 120 objects identical) before publication, republication of every affected
unit, full verify, `baseline.py diff`, gate self-tests, port build with no warnings and 9/9 tests.

## 6. Reusable tooling

- `tools/baseline.py`: per-function proof snapshot and identity-level comparison (catches any lost STRICT, closure,
  certificate, D39 record, runtime entry).
- `tools/keep.py`: object-identity check per unit (bytes, fixups, symbols), gate-level check (`gate`), staging trees
  (`--tree`) so header-wide edits are tested without touching src/.
- `tools/tidy.py`: the inverse of the matching search: proposes simplifying edits and keeps only those that leave the
  object identical and add no native warning. Project-independent apart from `build()` and `gcc_warnings()`.
- research/final1/envsweep.py (compiler path-length sweep), fields/{membertest,abtest,allmember}.py (spelling of record
  fields), cleanup/flagsweep.py (which units tolerate a compiler option), damp/layout.py (member offsets from Watcom),
  damp/rename.py, cleanup/{ids,retire,arena_list,markers}.py.

Compiler rules found (for ai_decomp): (1) every extern scalar a Watcom 11.0 function names is one entry in its
conflict list, a structure member none; the unstable sort of equal-savings temporaries depends on the count
(research/f1_stream); (2) a new or removed file-level declaration in a header moves other units' BSS (groups of 25);
(3) `-on` turns repeated division by one variable into one reciprocal and division by constants into multiplies; a
per-unit flag sweep tells which units were built with it (research/final1/cleanup/flagsweep.py).

## 7. Original bugs and quirks (kept; documented at the site and in docs/engine)

165 recorded in the audits; examples: keys.c `memset(&keys, sizeof(keys), 0)` clears nothing; the jump-rate loops read
one element past their 17-entry tables before the bound test; DAMP_ControlSnowBoard_ can read `newvpn` unset (Mac and
PS1 too); create_device stores dwMaxVertexCount as the execute-buffer size; project_divide's 180.4 lets sy reach 360.85
on 360 rows; the joystick loop reads 16 masks from a 12-entry table; optkey accepts row 10; message queue index wraps onto
the read cursor; demo.c can fclose a null stream; alien opcode 182 advances its cursor once whatever the loop count.

## 8. Native port

Builds from the shared src/ with GCC 12 -Wall -Wextra -pedantic and no warnings; 9/9 tests pass after every step.
Storage now owned by shared units was removed from port/game/storage.c; the port's fields.h is one unconditional table
for FIELD(name); its level_data.h declares the separate level tables. No gameplay or rendering behaviour changed.

## 9. Cleanup that matching constraints prevent

- Fields that must be read through their own symbol (FIELD(name), ~80 names): writing them as members changes code in
  at least 30 functions, among them the script interpreter (research/final1/fields/REPORT.md).
- New typedefs for the PS1 sub-records of Damp, a typed `standplane`, removing the 18 unused field externs: each moves
  another unit's BSS.
- optperf.c's five fields as members: moves a frozen D34 external index.
- savegame.c reads the arena table through a record view (findAlien_ is exact only that way).
- 144 high-risk audit proposals (types, declarations, control flow) need a matching campaign of their own.

## 10. Recommendations

1. Decide D61, D60 and the MemError storage rule (section 2).
2. Review the frozen D34 order record so optperf.c and similar units can use member spellings.
3. Rename the catalog's labels of the level tables to the layout-constrained names traverse.c defines
   (scope_main_bitmap, map_palette, level_dti, cmi_bytes) through the names1 procedure; the playable link aliases them now.
4. A matching campaign on the 144 high-risk audit rows and the FIELD() sites, one function at a time with the gate.
5. Whole-image work: the large object-BSS placements (tr_alcmd.c) and the remaining data owners are the gap between
   function matching and an equal executable.
6. Fold the compiler rules of section 6 into ai_decomp.

## Addendum, later on 2026-12-19: owner decisions integrated, emphasis shifted to the game

| | Campaign start | After the report above | Now |
|---|---:|---:|---:|
| Game C functions STRICT | 1,161 | 1,166 | **1,168 / 1,170** |
| closed | 1,068 | 1,091 | **1,096** |
| pending-binding | 93 | 75 | **72** |
| Game C STRICT bytes | 480,168 | 489,425 | **494,134 / 495,006 (99.8 %)** |
| D39 discharges | 272 | 277 | **278** |
| Hypothesis data bindings | 43 | 10 | **7** |
`tools/baseline.py diff` against the campaign baseline: **71 gains, 0 losses**. Certificates unchanged (21 / 3 / 1 of 4).

- **D61** (approved): tr_damp.c is built with `-on` (profile base-on), a strongly supported inference; DAMP_ControlSnowBoard_
  STRICT; winkeys.c's 16-byte BSS alignment. Port: no fast-math, last-bit differences documented (port/docs/PROVENANCE.md).
- **D60** (approved): named review of 00485ba0; movie_timer_elapsed STRICT; third-party MVE 64 of 64.
- **WinMain** stays STRICT_RESTORED (D58), as decided.
- **MemError_ held.** research/memerr2 meets the owner's conditions for msg (base and extent from the eleven +0
  references and the PS1/Mac 144-byte layout; the four bytes before msg are a placeholder static whose 4-byte step
  travels with the allocator in MDK95, MDK3DFX and the DOS demo; both sibling layouts agree) and passes the whole-ledger
  dry run with zero losses (1,266 STRICT, 74 pending). Remaining obstacle: keeping four menu readers closed needs the
  D32 extension to discharge two neighbouring cells (optdispl.c display_row, opthelp.c previous_mode) in addition to
  message.c's new storage; the approval named message.c, and publishing msg alone reopens those four closures.
- **Data ownership** (lane bind2): d3d_device.c's alignment, fans and fp_control identities. Open: a GAMEVARS-style
  shared unit reproduces all 20 shared storage offsets (470,943 B) but is not in the frozen link order; three genuine
  data tables (level_order, haze_blend, mortar_frames) are refused by the gate's "numeric array blob" text rule; three
  movie COMMON symbols; a four-byte gap at 00581e94 blocks six D39 closures.
- **Readability and artefacts** (lane artefacts): typed actor members instead of six byte overlays, fan.h, duplicate
  declarations removed, native conditionals 32 -> 29, 11 earlier audit rejections re-judged.
- **Gameplay** (lane soak): port/tests/test_soak.c plays all six levels through the real input path, 5,000 active
  frames each (walking, running, jumping, parachute, firing, sniper and zoom, menus, pause, death and resume), in release
  and UBSan builds; all pass. One port bug fixed. 433 misaligned packed-field accesses in shared code are harmless on
  x86-64; fixes for strict-alignment platforms are proposed in research/soak/src (they add native conditionals, so they
  were not merged).
