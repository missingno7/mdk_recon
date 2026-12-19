# Artefacts lane

Staged in `build/r` against 70016c5. Overlay and native build in `build/rf`.
No edits to the live source, storage definitions, catalogs or verifier. No commits.
`log.csv` records 48 changes across 36 files. `review.csv` indexes all 214 findings in input order, starting at 1.
The audit guided selection. Deferred items were not all compiled. The 70 earlier rejections include many
scope exclusions. On review, 11 were applied, one explained in place, one failed compilation equivalence,
one was superseded by D61, seven retained, eight reserved for memerr2 and 41 deferred.

## Changes

- Six actor byte overlays became ordinary members. Only the first transform word doubles as the save ID.
  Replaced duplicate motion, transform, kind, contact and screen layouts and byte-offset free-fall accessors.
  The missile and radar comments describe the different uses of homein, origin and timeout.
- The script interpreter uses short timers and a detached-parts mask. The movement code names the stuck
  counters and displacement. Kept the SCRIPT, STUCK and ID accessors where simpler forms broke the match.
- Native save offsets now start at the typed members. The record test checks the fixed PC offsets of
  minsx, the fifth timer, both counters and detached_parts, plus a round trip through the 814-byte record.
- New fan.h shares all 16 prototypes, including three Fan * constructors and int FAN_CheckConveyors.
  In muse5.c the header follows the camera data. The earlier include moved BSS and lost STRICT in
  muse_calc_camera, muse5_command and five peers. Kept FanState local with its existing size check.
- Removed duplicate actor, audio and enemy declarations. Corrected save_heading's return type in optload.
  draw_effect now gets its clip flags and prototypes from draw_tri.h. Dropped redundant function-name aliases.
- Software glyph loops run only when needed, then share the highlight path. Three native-only jumps
  and labels disappeared. MDK_NATIVE guards across src fell from 32 to 29.
- Two BSP line leaf exits now break. Removed two unused bounds macros and simplified three fade loops.
  All pinned files retain their line counts and SOURCE and __LINE__ locations.

## Rejected experiments

- Direct script/stuck fields, dropping the first no assignment and reading id directly disturbed
  tcmd_alien. A typed Fan payload also shifted its switch. Some intermediate header combinations
  changed toper_alien, Alien_CheckTouchDamage, special_130 or edge_intersection_parameter.
- Dropping the old motion types alone perturbed detecttriggerframe and draw_sniper_bullets.
  Including the existing actor API in traverse.c and removing local declarations restored both.
- Removing the first exit XY stores shortened GenerateBonesAirstrike by 20 bytes. Removing the
  next-pointer clear changed FALL3D_LoseAlien, F3Dcompare and FALL3D_RenderAliens.
- Negating the song guard shortened play_arena_song by 12 bytes. A side variable or inline leaves
  grew BSP_PlaceObjects. Early return and both if/else orders changed mouse_key_read.
- Negating the title-slide guard changed options_action. Combining the palette read shortened
  unrle_pic. A direct selected-row comparison with a save index grew optload_action by one byte.
- Dropping the float conversion grew gf_text_bigleft_zoom by four bytes. Sharing a sequenced
  column write changed profile_display. Both spellings remain as required.

## Verification

`python -B tools/keep.py check --tree build/r --jobs 8` final line
`106 of 107 units kept`

The unedited tree gave the same exception against build/keep/base. DAMP_ControlSnowBoard was 4,684
bytes versus the snapshot's 4,632. The staged tr_damp object signature equals a fresh live-source build.
`keep.py gate` reported every accepted function STRICT for tr_damp, tr_pick, stream, tr_alcmd, traverse
and optload. Fresh live and staged object signatures also agreed for those six. This is staging evidence,
not a new publication of the ledger.

Watcom varied across runs (D42). Earlier checks also flagged DAMP_SelectPickup and STREAM_Draw.
In a 16-build control the live tr_alcmd varied once in toper_alien and a prior stage once in tcmd_alien.
With fan.h included directly by tr_alcmd.c and near the top of tr_damp.h, 32 plus 48 staged interpreter
builds agreed with the snapshot. Sampling cannot rule out further variation.

MinGW RelWithDebInfo with MDK_WERROR=ON built the overlay successfully.
CTest passed 4/4 (game_native, core, settings, platform), including the added save checks.
