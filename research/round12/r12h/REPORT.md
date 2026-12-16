004646a4 draw_damp_ - 0 RELOC_NORMALIZED, lost [], natural version a3.c (first body).
Fixed pitch temporary, jump transition order, surfj increment and landing frame count. No instruction differences remain.
Unproven targets from original relocation sites (all sites in agate.txt): _climb_height 00491f34/00491f38, _climb_offset 00491f74/00491f78, _jump_speeds 00492030, _jump_speeds_2 00492074, _muzzle_frame 00492028, _muzzle_sprite 0057ff88, _muzzle_x 0057ff7c, _muzzle_y 0057ff80, _player_sprite 0057ff84, _sprite_depth 004d0c08
0046ac4c DAMP_ControlSnowBoard_ - inherited 1207, unsafe. Best search with fallback 1276 (b3).
Stack allocation 0x140 vs 0x138. Branches +0882 and +0989 bypass the only heading store (+0a01), then +0ad4/+0b28 read it.
Tried local motion, slope and path scopes, shared distances, heading defaults and no-advance arms. Check whether a path invariant rules out both bypasses.
00467a70 damp_debug_keys_ - 59, no improvement in c1-c3.
00467c3e and 00467e54 require qword FMUL by 1.05 and its reciprocal. Float updates emit dword FMUL and FDIV.
Double values, width locals, symmetric clamps, toggles, separate resets and member probes missed. With both products right, investigate integer toggle code generation (160).
0046f6b8 present_indexed_frame_ - 1032 retained. Reject 1019 d3 search, which decrements column before both stores and underflows.
+008c uses -0x24 vs -0x1c for dest, then +00a1 loads the palette base and +00d0 uses SUB/JAE. C generates two end pointers.
Expanded REMAP_ROW, separated surface cursors, varied pair staging, bounds and pitch units. Check for original inline assembly at both row loops.
0046fa3c showBitmap_ - 986 valid e3.c body 19. Reject inherited 847 (uninitialized dest) and 750 search (359 rows of 151 groups, duplicated pixel).
+0008 reserves 8 vs 16 bytes, +0031 saves EBP again for use as palette base with counters at ESP. Watcom retains the frame pointer.
Expanded EXPAND_FOUR, tested staged pairs, byte and word skip, limits and grouped counters. Verify whether +0031 to +0091 was inline assembly.
004709d8 set_palette_range_ - 285 valid search lead r2_1. Reject 206 (uninitialized entry, saved and value, writes source), 241 (skips red), 269 (dirty count overwritten), 275 (redundant reset and mismatched pointers).
+0018 needs LEA EDX,[EAX+EAX] with the remap base loaded separately. The compiler doubles EAX in place. The blue argument also loads differently.
Tried cursor, component, grouped range and byte-offset variants, including nine sizeof probes scored separately. Investigate how the remap base was declared and addressed. Member probe 312 preserves argument loads.
