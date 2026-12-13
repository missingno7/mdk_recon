# Integration round 8

## Verified outcome

Published 49 additional STRICT functions and 14,398 code bytes. All 882 previous records survive unchanged. The accepted total is 931 functions and 340,798 bytes in 108 TUs. No commits. No verifier, toolchain, asset or reference edits.

Of the 37 advertised functions, 36 passed source review. MixA adds 21 / 10,354 B. MixB adds 24 / 2,972 B including the advertised 12, eleven of nineteen relocation cases (991 B) and one additional recovery, SndLoad (88 B). MixD adds 3 / 852 B. The tr_damp review adds 1 / 220 B. Only STRICT code is counted. No EQUIVALENT or restored claims were made.

## Per-TU decisions

Sites are retained / excluded coordinates for placed data in each final batch entry, including previously proven sites. Zero sites can mean that the accepted code needs no local data. The separate CODE aggregate has no credit here. `results.json` also lists the lane survey TUs with no proposal. `verified.json` contains the final functions, addresses, hashes, closure and dependencies. `gains.json` records the staged assessment.

| Lane | TU | STRICT count | Added | Bytes | Sites | Review |
|---|---|---:|---:|---:|---:|---|
| core28d | tr_damp | 24 to 25 | 1 | 220 | 91 / 187 | sniper_forceout. D29 establishes separate ownership of the prefix. |
| mixA | gf_text | 6 to 10 | 4 | 575 | 20 / 5 | Resource lookup, string lookup, initialization and centering. Shared stereo offset. |
| mixA | hud | 2 to 5 | 3 | 1,084 | 41 / 30 | Number and both timer draws. Retained timer linkage. HUD load and main draw differ. |
| mixA | input | 0 to 3 | 3 | 531 | 0 / 0 | All three PC routines. Shared joystick and mouse layouts, including the unusual Y limit. |
| mixA | options | 17 to 18 | 1 | 2,116 | 41 / 0 | options_action. Four scalar key fields retained after testing the aggregate declaration. |
| mixA | optjoy | 4 to 7 | 3 | 2,087 | 14 / 2 | Test, cycle and menu. Axis and button row helpers still differ. |
| mixA | optmouse | 5 to 7 | 2 | 1,873 | 12 / 2 | Cycle and menu. Both display helpers still differ. |
| mixA | optperf | 1 to 6 | 5 | 2,088 | 47 / 9 | Five routines. Shared capabilities layout. Grid and diagnostic lines differ. |
| mixB | ddraw | 2 to 2 | 0 | 0 | 0 / 0 | Shared caps declaration and thunk only. Four held. |
| mixB | gfx_rect | 2 to 3 | 1 | 109 | 0 / 0 | draw_picture. Kept canonical peers and used base and row pointers. |
| mixB | timer | 2 to 8 | 6 | 1,076 | 44 / 10 | Six unclaimed functions already exact in the canonical control. No algorithm credit. |
| mixB | window | 5 to 7 | 2 | 332 | 17 / 0 | Both initialization functions. Button coordinates repaired in a differing peer. |
| mixB | wininput | 1 to 1 | 0 | 0 | 0 / 0 | Four held. No candidate installed. |
| mixB | winkeys | 1 to 2 | 1 | 300 | 5 / 0 | poll_keyboard. Moved the down flag before the index. |
| mixB | winsound | 6 to 20 | 14 | 1,155 | 37 / 0 | Four slot routines, nine proved sound operations and SndLoad. |
| mixD | cyl_coll | 2 to 4 | 2 | 184 | 3 / 131 | Plane getter and leaf test. The point test remains unclaimed. |
| mixD | endlev | 11 to 12 | 1 | 668 | 26 / 0 | Polygon split. Flat 32-bit member offsets and local float order. |
| mixD | savegame | 30 to 30 | 0 | 0 | 0 / 0 | Rejected duplicate-arm conditional in saveGame. Canonical source unchanged. |

## Review of code and bindings

**Verified evidence.** `audit.py` checked all 39 newly implied hypothesis records against PE HIGHLOW fields or direct E8/E9 displacements, their referring claim, target kind and base plus offset. `evidence.json` records the actual witness, related references and placed owners. `post.py` independently checked the cumulative catalog against publication. Names and types inferred from use remain hypotheses. A pending binding means that the target address is resolved but its identity still needs proof.

- **Input and menus.** Calls to sample_mouse at 0046e908 and sample_joystick at 0046e6a4 agree with wininput and the second joystick caller in optjoy. At 004212a8 the PC load and test of joyon leads to JE then JNE over a real axis and button clear. The nested guard preserves that dead block. The Y check compares against 600 and stores 359. optjoy and optmouse preserve distinct selected and unselected paths. The axis and row call sites resolve independently. The 00574310 check_speed and 004911cc slide_time addresses agree with the state and menu code. Debug F, S, D and right-once correspond to KeyInfo at 0057ea30 plus 34h, 50h, 30h and 04h. The named scalar views are a remaining source limitation. Shared keys.h and local order trials changed allocation near +686h or +66bh (`opt*.py`, `opt*.json`). optperf uses keys.h and control_data.h directly.
- **Performance and display.** The 56-byte texture record at 0057f260 ends at paused. Its interior references agree with matdef. The version string at 00490020 reads 1.1. The hardware capability reads at 005833a7 and 005833dc agree with DirectDraw GetCaps at base 005833a0, the high byte of dwCaps and dwVidMemTotal at +3ch. Checked DDCAPS_DX3 in the local DX5 SDK, INCLUDE/ddraw.h lines 213-228. Exposed the record layout in src/include/ddraw_pc.h. Defining the external variable declaration in the shared header initially reordered Watcom BSS and lost 15 usable peer sites. `layout.py` isolated the cause. Moving the extern to optperf restored the prior layout. The second batch changed only source and preprocessing hashes (`corrected-*.json`, `batch2.json`).
- **Imports.** 0048e3b8 and 0048e3c4 contain FF 25 with HIGHLOW operands pointing to the named DirectSoundCreate and DirectDrawEnumerateA imports at 0048f424 and 0048f438. The call targets are the thunks. `oracle.json` also records the matched branch pair on direct_sound at 0046eebe and 0046eec0.
- **Sound.** Indexed collectors skip unused slots. The 256 slots of 24 bytes cover [00580000,00581800). For SndLoad an early null guard alone displaced the ready flag to 0046f3bd. Storing bits before channels in argument order restored 0046f3be (`trial2.py`). All 22 references to the eight initialized bytes at 00492294 agree, including those from differing create_sample_buffer and SndPlay. This unblocks the nine normalized claims.
- **Window.** Standard low and high word extraction into int locals for the button messages restored five later coordinates. All nine _DATA references at base 004922ac now agree. window_proc still differs in the button block and quit_window is unresolved. The instance and HWND occupy 00581810 and 00581814. Cross-reads in sample_mouse and window give 00581800/04/08 for cursor state. The candidate placement after HWND would start at a font reference, 00581818. Retained the platform_input.h externs. Cursor storage ownership remains open. window_title refers to MDK at 004922c0. The debug_window / force_software interpretation at 004922b0 remains provisional. Keyboard acquisition accesses from winkeys at 0046e395 and 0046e482 agree with the window field at 004922b4.
- **Source conventions.** Reused shared declarations for input, timing, controls, materials, windows and drawing. Kept pack(1) around reconstructed packed records and restored packing afterward. Retained PC signatures and diagnostics, including line-sensitive source spacing. `aliases.json` maps 26 differing Mac spellings from the capsules to established PC linkage via source aliases. No Mac signature was imposed on mouse_key_read and no speculative optjoy names were introduced.

### Two specific mixD bindings

**cyl_pt_in_tri_**. The rel32 field at 00409ccc in the leaf routine at 00409c40 targets the inventory start 00409de0. The caller passes the three indexed vertices at 12-byte stride and tests EAX. The peer computes the projected triangle test and matches with relocations masked. Its CONST reference at 00409e07 lacks independent proof (`held-cyl_coll.json`). The call supports the binding. The callee gets no credit.

**_tumbleMatrices**. In the split code the HIGHLOW at 0040b1b0 supplies 004d51d0. A random index masked by 7 is multiplied by 48 as (4i - i) shifted left four. The separate initialization at 0040aa2e takes the end at base + 180h and advances by 30h at 0040aa9e. These uses support eight 12-float matrices. The name, exact type and storage owner remain provisional. The member copies in splitPoly use unsigned flat Win32 addresses to preserve the same offsets in the child. This is target-specific C.

### D29 and sniper_forceout

The original 220-byte function at 004645c8 already matched its oracle digest. The sole error was an unowned CODE prefix. Independently checked the round 7 finding with `prefix.py`, `prefix.json` and the original image. After RET at 004645a7 eight zero bytes remain padding. HIGHLOW fields 004668bf and 00469d99 load 004645b0 and 004645bc into ESI. Each sequence copies three dwords into a stack local using EDI. Those reads cover the two triples (0,0,0) and (0.5,0.5,2) exactly. No relocation overlaps the interval. The tr_damp OMF fixups in tmove_damp1 +540h and damp_ledge_grab +534h target those same two CODE offsets. Both readers remain DIFF.

Recorded the review in docs/decisions.md under D29 using the existing D9 object_prefix rule. Regeneration changed only gap spans, replacing 15 padding and 9 unknown bytes with 24 bytes of data-in-code. The complete functions array is unchanged. The repin replayed 882 claims and only updated the inventory hash. The first public proves [004645b0,004645c8) separately as owned_data. It earns exactly 220 code bytes.

## Rejected and open work

**Rejected steering.** The proposed 192-byte saveGame at 00430870 passes byte comparison. Both arms of its game_state == 3 condition perform exactly the same thumbnail write. The comparison at 004308b4 has no conditional consumer before the call at 004308c2. The duplicate arms serve only to emit that comparison. No independent evidence supports this source form. Kept the original TU and all 30 earlier claims. See `original-savegame.json`, `oracle.json` and `rejected.json`.

**Placement audit.** All 22 data placements and 398 retained HIGHLOW sites, including all 174 prior sites, are in `placements.json`. Checked 153 contributions across the ledger for overlap. `peers.json` records 40 unclaimed batch peers. `exclusions.json` covers 418 site exclusions on 19 DIFF peers, 345 by extent and 73 by HIGHLOW. Of these, 376 belong to placed contributions. The other 42 are diagnostic only (hud 12, cyl_coll 6, ddraw 24). Each coordinate was checked against the relocation table and original value. No claim uses an exclusion as evidence. `audit2.log` supersedes the first layout audit. The original 39 DirectDraw exclusions fell to 24 after the correction. Full-anchor controls in `held-*.json` are distinct from the ordinary batch peer comparison.

**Ranked shared blockers and next steps.**

1. Repeated initialized data plus displaced sites in differing peers. Eight mixB functions (1,697 B) remain RELOC_NORMALIZED in full-anchor tests. The existing unique-contribution rule fails for both objects. `proof.json` gives all 19 outcomes. First recover init_direct_input failure flow after SetCooperativeLevel and compare sample_joystick. Then recover GetPixelFormat argument setup in init_direct_draw. Recheck all sites before retrying either group.
2. Watcom allocation and branch layout. DirectInput guard, nested HRESULT and shared error variants reached 484 bytes from 480 with displaced fields. DirectDraw local scopes, declaration orders, split errors and COM status variants left the primary_surface field at 00474062 instead of 00474065, with ECX/EDX reversed. This leaves 28 repeated zero bytes ambiguous. Menu key and grid routines also show allocation sensitivity. See `trial*.py` and associated JSON. No forced placements or artificial register uses were accepted.
3. Independent ownership evidence. One reference cannot place the cylinder constant. Cursor globals need an owning TU. The remaining HUD, timer, display, collision and movement peers require independent fixes to their own code. Inspect other real references and original TU boundaries before adding definitions. A different original helper or macro structure is speculation only.

## Reproduction and checks

Run from the repository root with MDK_SCRATCH set to build/integ8. `checks.py before`, `checks.py after` and `checks.py final` ran each command below. The final pass follows the two-TU correction. The before, after and final logs and JSON are separate. Publication manifests are pinned to historical inputs and must be regenerated for another baseline.

| Command | Before | Final |
|---|---|---|
| python -B tools/test_gate.py | 48 passed | 48 passed |
| python -B tools/verify.py | 107 TUs, 882 STRICT, 326,400 B | 108 TUs, 931 STRICT, 340,798 B |
| python -B tools/symbols.py check | 2,049 entries | 2,103 entries |
| python -B tools/funcmap.py --check | 1,877 functions | 1,877 functions |
| python -B tools/status.py | Game C 870 STRICT, 323,037 B | Game C 919 STRICT, 337,435 B |

Assembly stays at 12 / 3,363 B. Overall closure moves from 242 closed and 640 pending-binding to 265 closed and 666 pending-binding. Of the 49 gains, 11 are closed at final replay. The verifier's held-boundary subset moves from 29 / 2,809 B to 31 / 3,573 B, adding splitPoly and dump_sound_buffers. Both are accepted with their existing boundary flags and no conflicts. Canonical RELOC_NORMALIZED moves from 24 / 4,437 B to 10 / 3,711 B. This is a whole-ledger result, separate from the trial population in proof.json.

- Reviewed the lane reports, results, capsules, candidate diffs and dry-run placements. Rebuilt with `python -B build/integ8/review.py final` on the staged baseline, plus `oracle.py`, `prefix.py` and `audit.py`. The scripts that stage or publish files are historical records.
- `python -B tools/funcmap.py` regenerated the snapshot. `python -B tools/promote.py --repin-inventory --publish` produced `repin.json`. `python -B tools/promote.py --batch build/integ8/manifest.json --publish` published 16 TUs. The same command with `manifest2.json` refreshed ddraw and optperf only. `batch.json` and `batch2.json` are the receipts.
- `python -B build/integ8/held.py`, `audit.py`, `post.py` and `closure.py` cross-check peer controls, exclusions, preserved claims and final function dependencies. `python -B tools/readme.py` regenerated progress after verification. `git -c core.whitespace=cr-at-eol diff --check` passed. The new src/main/input.c is untracked pending a future commit.
