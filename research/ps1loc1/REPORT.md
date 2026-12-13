# D33 PS1 locals, ranks 1 through 15

## Verified results

All 15 remain UNRESOLVED. No STRICT targets, incidental matches or yield. All 15 selected full-TU replays reproduced the control and trial records including STRICT peer counts and hashes. The 13 permuter v3 runs stopped on stagnation within their 600 second budgets (10,003 compiles). Two controls lack a PS1 mapping. No canonical integration.

Retail cost decreases are favorable. Demo normalized byte LCS similarity increases are favorable. The last column refers to the trial, including rejected experiments. Dash means no demo2 pair. The shape column isolates the initial PS1 edit. Each trial starts independently from canonical source.

|Target|Retail control / shape / trial|Demo control / trial|Disposition|
|---|---|---|---|
|draw_damp|18950 / 19082 / 15422|.579651 / .583411|review 1ifr|
|DAMP_ControlSnowBoard|16260 / 18660 / 18111|-|reject|
|tmove_damp|10387 / 10387 / 10054|.410116 / .411089|review 3b0|
|traversal_action|7565 / 7610 / 4934|.481741 / .481741|review 4b0|
|traversal_load|13800 / 13724 / 13692|.494596 / .495497|review 5b0|
|STREAM_init|2773 / 2773 / 2773|-|neutral|
|draw_tri|252 / - / 252|.764778 / .764778|control|
|calc_camera|16209 / 16659 / 15321|.612093 / .613917|review 8b0|
|draw_arena|12188 / - / 12188|.379169 / .379169|control|
|DAMP_HandleSliding|6749 / 7770 / 6354|-|diagnostic only|
|tfire_gun|13246 / 14269 / 11296|-|review 11b0|
|check_connect|26358 / 26358 / 26358|-|neutral|
|tmove_bullet|5768 / 5664 / 5323|.429241 / .435564|review 13d14|
|DAMP_ApplyGravity|5269 / 5044 / 4483|-|review 14b0|
|setup_alien_draw|4103 / 5102 / 5066|.570772 / .533224|reject|

## Evidence and interpretation

evidence.py joins evidence1/plan and matrix by VA, crosswalk/names and ps1/functions by symbol offset and checks the function's unit, address interval and source file against lines.json. All 13 names, local counts, line counts, distinct lines and recorded spans agreed. symbols.json preserves the unit, block tree, storage, types, field offsets and line sequence. results.csv includes raw local counts, storage totals and PC line/semicolon counts. MAIN.SYM gives no exact statement count. Semicolons include declarations and loop headers. Large differences can reflect macro expansion, PS1 fixed-point inlining and platform paths. No statements were invented to fill gaps.

PS1 flixed contains a signed int. Point3D has x/y/z at 0/4/8 and BoundBox has min/max at 0/12. Used field order and aggregate lifetimes while preserving PC float arithmetic, pointer types and shared layouts. Register records suggest short-lived scalars. Auto records include repeated compiler temporaries, so the raw totals are unsuitable as source declaration counts. The following mappings are hypotheses unless stated as symbol facts.

1. ifr and oldframe are ints. The PS1 frame pointer cannot simply replace player_sprite across stereo passes. Expanded RESET_FRAME's previous reference locally. Reusing ifr for the frame read plus two store swaps ties the extra temporary. Removing the capture costs 19039. Check alias assumptions before integration.
2. Scoped dvel, frnt/rear, wall and path groups. Reused d and lastd across distance loops. Kept the PC heading initializer. Both flags-first and direct dvel reuse regressed. Review path control flow separately.
3. Crosswalk points to tmove_damp1. Block 6 holds sind/cosd and 445 holds smackme and points. Shared tval and moved the priority store ahead of animation. PC save handling stays.
4. Used a1/a2, ix/iy and mess. Kept 120 bytes for PC formatting. PS1's 80 byte probe helped demo but lacks PC capacity proof. Operand reversal on the old arena check produced the largest retail gain. 4b1 improves both at 7152 and .482129.
5. Unsigned byte dtiptr with explicit integer advances accounts for three extra semicolons. Used templut[768]. Shape alone scores .497053 in DOS. Loop comparison reversal slightly favors retail.
6. Block 17 templut[1024] and nested indices replace the 2D palette. LOAD_STREAM macros capture data. Reversing the unsigned byte declarations also tied.
7 and 9. No applicable PS1 evidence. Stopped after full TU and demo controls. draw_tri has one missing reference.
8. Grouped u/v/n, startpos and trig scalars. Moving cama first won retail. 8b1 is an alternative at 15698 and .623691. Used demo2 address 0x413d8.
10. Preserved persistent slide state. Scoped facevpn and tried normal/movement subscopes (7011). The best requires a redundant oldx copy and increases bytes off by one. Symmetric oldx/oldy scored 7373. Keep the control.
11. Grouping points first lowered instruction cost but bytes off rose from 1638 to 1744. Kept PC floating scores. An earlier declaration expansion disturbed free_arena_. Restoring the original line count protected all 46 peers.
12. Reordered hotspot and nhot. Retained the macro-bound h and PC precision through axis tests. Forcing a new nz rounding point lacks evidence. 50 distinct PS1 lines versus 14 PC semicolons warrants macro inspection.
13. Blocks 53, 55 and 90 support local indices, triangle and bounce groups. Initial demo loss was tested because those scopes are explicit and DOS control length is 2275 against 926. Enumerating all 24 outer orders recovered the demo at equal best retail cost. Five unresolved references remain.
14. Block 2 groups be4gravloc and fanvel. Block 524 narrows dloc. Integer zero and priority store order improved cost further.
15. Tested pt[8] and tfmpt[8] because both arrays are explicit in PS1 symbols. PC projects one corner at a time. Both scores deteriorated, consistent with different batching. Single pt tied retail and still lost demo (.570198). Reject.

## Replay and next steps

Run from repository root with Python -B. replay.py reconstructs the selected independent patches in memory and checks both scores against trials.json. No checkout edits. Use the same canonical TU revisions and configured installations. searches.json contains all invocation arguments, protected sets, profiles, stops and best lists. The a patches are shaped inputs. The a-best diffs are relative to them. Other numbered patches are relative to canonical source.

    python -B candidates/ps1loc1/evidence.py
    python -B candidates/ps1loc1/replay.py

To repeat the search in a fresh lane, use the commands below. Wall time can affect the search frontier. Retail uses wc110 -bt=nt -mf -5r -s -oaxt -of+ -fpi. Demo uses Watcom 10.6 -bt=dos -mf -s -5r -d2 -of -fpi87. demo_local.py preserves demo2 base.py and scan.py comparison routines. The DOS-only ColourTree completion from col_lut.c handles E1044 equally for traverse.c controls and trials. Demo similarity uses twice normalized byte LCS length divided by summed lengths, with fixups and call operands masked. It provides structural evidence only. DOS checks cover controls, shapes and shortlisted trials. Intermediate search mutations use retail only.

    python -B -c "import sys;sys.path.insert(0,'candidates/ps1loc1');from edits import *;batch(*range(1,16))"
    python -B candidates/ps1loc1/review.py 1 2 3 4 5 6 8 10 11 12 13 14 15
    python -B candidates/ps1loc1/variants.py
    python -B candidates/ps1loc1/extra.py
    python -B candidates/ps1loc1/slide.py
    python -B candidates/ps1loc1/finish.py

Prioritize the draw_damp frame lifetime and traversal_action comparison in instruction-level review. Verify tmove_bullet bindings independently. No behavioral equivalence or byte match follows from a lower cost.
