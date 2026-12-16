0043a58c profile_display_ 71 valid. Discarded search 54, which overwrote pitch with end.
0043a59f drawn slot -18 vs -14, then end and other slots plus row pointer registers. No member or single slot fix.
Tried endpoint lifetime, label and geometry scopes, grouped stores. Try a palette cursor and independent background column grouping.
004352ac STREAM_action_ 38 valid stream38.c. 00435815/1a need AL/DL instead of EAX/EDX. Widened fade math fixed both x87 orders.
No gain with masks, staged narrowing, channel scopes, loop and low byte views. Try an original fixed-point conversion macro. Rejected r6 zero because search removed the safe integer conversion at fade=1.
That unsafe RELOC_NORMALIZED result lacked _stream_frame 00491cf4, _stream_stereo_view 00574314, stream_left_view_ 00433940, stream_eye_offset_ 004339a0, stream_right_view_ 00433970.
00467a70 damp_debug_keys_ 128. 00467d55 view_active true arm uses EAX instead of EDX. The shorter store shifts earlier branch destinations.
Shared movement adjustments, shared toggles, separate switch arms, member combinations and direct clamps did not improve.
Try grouping the debug keys by access to GAME_STATE or sharing the active arena across the angle and stats code.
004185f0 draw_arena_ 57. First difference 00418627, nverts reload uses ECX instead of EDX. Platform test registers and line projection slots also differ.
No gain with paired or shared projections, platform visibility reuse, vertex count caching, separate input/output or shared indices. Typed version in arena.c.
Next check whether the projected line endpoints reuse earlier transform locals and whether the two platform passes have distinct object pointers.
00468db8 DAMP_HandleSliding_ 71. First difference 00468f3d, default 808 uses EBX instead of ECX. Camera and later animation registers also rotate.
Checked 71 against 83, same logic. No gain from sharing acceleration, changing selection or camera scope, heading and velocity snapshots, simplifying collision and tilt locals.
Try separate early return animation resets with the collision and normalization expressions from 71.
0041e128 draw_view_ 15. Only 0041e186..0041e190 differ, the second bg_time pointer uses ECX instead of ESI.
Using current call names and conditional airstrike still scores 15. Timers use the same unsigned declarations as traversal_action. Tested sampling order, overlay data, sky arguments and camera lifetimes.
Next check whether the end-of-background timer and scene setup shared a profiling block in other rendering paths.
