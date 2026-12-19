# cleanup2 | final source review

Staged in `build/c`. Changes cover 42 Watcom C files, 19 headers and two port files.
No storage definitions, includes, accepted sources, catalogs or play files changed.
All 25 line-sensitive files retain their line counts and diagnostic line positions.

## Record fields

Tested all 294 FIELD calls in 40 units, grouping by unit and name, then splitting failures
down to single occurrences. Kept 116 direct references in 15 units, including 50 in traverse.c.
Retested the other 178 individually against the final tree. None passed. Mixed spellings
in the same function and even one expression reflect those individual results (D59).
Four separate aliases now have no users, including outside FIELD. Their externs remain.
- cutscene maps to damp_loc.muse_action
- debug_enabled maps to GAME_STATE.debug_enabled
- ledge_state maps to damp_loc.platlocked
- script_trigger maps to keys.f4

141 sites produced gate DIFFs. Some also left peers RELOC_NORMALIZED, which never counted.
Counts by unit, with the exact source line, name and failing function in log.csv (kind field).
- palette 8, chunks 2, ddraw 1, drawbsp 3, endlev 10, fall_3d 6, fan 1, intro 1, keys 1
- options 6, optload 2, savegame 6, stream 2, timer 2, tr_alien 7, tr_bull 6
- tr_damp 8, tr_pick 4, traverse 60, winvideo 1, blit_scale 2, drawobj 2

37 sites failed with E1011 because the needed declaration was outside the fixed includes.
- keys 23, keyinput 6, camera 3, scope_main_bitmap 2, level_dti 2, live_joystick 1
- 3d_sound 3, cdcheck 1, control 1, error 4, main 1, optdispl 1, options 6, optjoy 1
- optkey 2, optmenu 1, optmouse 1, optsound 1, optutil 9, password 2, stats 1, strikean 1, traverse 1

## Other cleanup

The audit files describe the same 214 findings. log.csv joins them by open_id, with edits
or documentation for 62 IDs. Prior decisions are marked separately. File and line refer
to the trial input or audit location. A grouped edit can cover repeated uses in one file.
- Signed ammo selection replaces the byte overlay and repeated casts. Pickup types are
  shared with the throw logic. The six old actor layouts in tr_pick.c could finally go.
- Direct key bindings, one help loop counter, named score columns, typed texture slots,
  true list sentinel addresses and indexed stream matrices make the data being used explicit.
- Shared RLE tags, BGRA layout, renderer flags, const name comparisons and duplicate
  prototype removal reduce parallel declarations. Native sprites read signed hotspot fields.
- Removed the obsolete Texture layout with its four unknown spans. Corrected stale movie,
  interpreter and WinMain comments. Unread state, heap, cursor and texture words remain
  documented. Original diagnostics, fallback values and resource names remain intact.
- tidy.run tested 907 proposals in 107 units, with GCC for all 87 native units.
  825 failed its checks. Of 82 survivors, retained explicit indexing of related elements,
  unsigned shifts, narrowing and interface casts. Replaced five list casts with typed
  sentinel addresses and used / 6.0 for the jump factor. The port now divides directly.
- Typed BSP lists and a model material-name union each broke the interpreter switch.
  Hoisting the script index check, merging thumbnail writes or bitmap branches, simplifying
  stats loops and removing the texture output temporary also changed accepted code.
  Explicit multiplication by (1.0 / 6.0) left tr_damp RELOC_NORMALIZED. Division passed.
- Link names, cross-toolchain ABIs and declaration moves requiring new includes stay.
  The log distinguishes review decisions from builds. No new assembly or MSVC claims.

## Verification

The untouched starting tree already differed from build/keep/base in 11 storage units.
Final `python -B tools/keep.py check --tree build/c --jobs 8` line
`83 of 107 units kept`
The 15 member-converted units overlap those 11 in fall_3d and tr_alien. The union is exactly
the 24 changed objects. `keep.py gate` reported every accepted function STRICT for all 24.
The existing WinMain patch exception is unchanged. No ledger publication or image claim.

STREAM_Draw varied even with original headers and source. Preincrement in its first
projection loop stabilized it. Final fresh staged builds gave one keep.signature per unit
across 4,520 builds, 120 each for stream, tr_pick and tr_alcmd and 40 for each other unit.
This includes fixups and symbols and excludes nonloaded debug records as in keep.py.
The MinGW RelWithDebInfo overlay at build/cleanup2/ov built with MDK_WERROR=ON.
CTest passed 4/4 (game_native, core, settings, platform). Overlay sources checked against staging.
