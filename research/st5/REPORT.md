# st5 | First playable source link on 249a66c

**LINKED.** `python -B tools/playbuild.py` returned 0 in build/wt/st5. WLINK 11.0 went from the exact
94 names in unresolved_start.txt to zero, without UNDEFSOK. The 671,232-byte PE and MAP are in build/play
there. W1008 for LIBC.lib and OLDNAMES.lib remains as on HEAD. No game or test image ran.

## Historical evidence

- PS1 globals.json units 2 and 36 declare state, camera, config, player, loading, keyinfo and keyinput
  as records. Unit 5 has separate damp_loc (12 bytes), damp_vpn and damp_arena at nonconsecutive addresses.
- data1/gamevars.csv gives the same camera and Damp strides (212 and 724) in D3D, 3DFX and 95.
  State spans 198 in all three. Config grows from 670 to 682. Mac traversal_setdefaults and calc_camera
  share TOC targets 10288 and 29d74 (data1/mac_toc.csv). The next target after 10288 is 724 bytes away.
- PC traverse.c:2001-2005 clears both. savegame.c writes a 724-byte DAMP copy and a 200-byte CAME
  prefix. main.c:354 clears state. timer.c copies 24 bytes including the remainder. The earlier demo
  copies 20 bytes from 833b0 to 833c4 (demo/MDKDEMO.asm.txt, 30e88-30e97).
- A WC11 base-profile probe split the State prefix into globals. game_state/menu_mode landed at +12/+13
  instead of +4/+5. Splitting the Damp prefix put bounds first and damp_loc last (datalayout/REPORT.md).
  The PC needs these shared spans. Separate PC declarations remain unproven. D39 order cannot assign
  open gaps to a reader, especially across the loading and streamer inversions. No owner changes.

## Experimental overlay

- play/views.c names 94 C members and cites readers. Watcom emits one address fixup per view. playbuild
  checks each addend against its reader offset and exports the name at the owner's existing PUBLIC plus
  that offset. Seven link-only OMF copies gain PUBDEF32 records before MODEND. The table stays out of
  the link. Compiler outputs, segment sizes, alignments, initializers, fixups and original publics remain intact.
- All apparent singles have owners. st1 supplies 40 Damp and 3 Camera views. st2 supplies 23 State,
  3 Config, 2 Player (bullets[0] and savedflags) and 4 LevelData views including scope_main and command_size.
- The other 19 use timer.c (3), palette.c (rgbReserved), loading.c (text and pict), traverse.c
  (nukeBlast = explosion_sound at +76) and input.c (12). script_trigger is keys.f4. function_keys[0..5]
  is the run from keyinput.item3 to item8. No duplicate storage or edits to src, headers or ledger.
- Nine identities remain catalog hypotheses. They are command_size, damp_fadedout, damp_jumping,
  enable_control, movement_or_cursor, nukeBlast, previous_anim and both scope_scale axes.

## Verification and limits

- Copied pinned extracted DX3 and MASM inputs locally. The nested checkout initially exceeded D42.
  A scratch adapter kept the HEAD cwd at 42 bytes. playbuild now does so directly under build/wt.
- Both tools/test_playbuild.py tests pass, including the bad-offset rejection and unresolved control.
  All 125 prior objects agree before/after on all loadable segments, fixups, externs and publics.
  Only tr_alcmd's .debug_info and .debug_line differed and they agree after removing the temporary path.
- Verified the read-only build/rt/orig copy against the primary size, SHA-256 and PE lock. MAP gives one
  definition at the catalog delta for each name. All 2,703 bytes across 14 records have the correct initial
  contents. Checked all 345 linked HIGHLOW operands in 41 units including indexed addends. The primary
  agrees at 343 function-relative sites (3 in draft STREAM_init). Two tcmd_alien sites are +4 in the
  primary, with matching targets and surrounding instructions at 45706f and 4594d4. All 3,584 .idata bytes agree.
- compare.Comparison on the original playbuild objects gives the same diagnostics on both builds.
  1,251 STRICT, 4 RELOC_NORMALIZED (three DX aliases and setup_all_ob), 3 DIFF (ENDLEV_PlacePolys,
  tcmd_alien and setup_one_ob). No publication, historical layout claim or new STRICT credit.
- [apply.patch](../../build/st5/apply.patch) includes the new file via git add -N in a private index.
  Reverse check and clean HEAD index application passed. All three files reproduced byte for byte.
