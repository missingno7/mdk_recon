0040d6c0 draw_effect_ 7. At 0040d796 the negative depth spill uses -1c instead of -10, also read twice.
Separate ratios, depth reuse, explicit deltas and divisors, color lifetimes and endpoint copies did not fix the slot.
Next compare the implicit float temporaries at the last two side tests with draw_line_3d.
004398f0 airstrike_anim_ 15. At 004398fe opt and old_textures swap -2c/-28. The score 5 seed writes via an uninitialized pointer and puts a pointer in an int.
Tried valid mask and object accesses, name pointers, splitting ticks from i, texture and point scopes, and eye counter reuse.
Next compare the lifetime of the saved option with the compiler-generated object offset across the animation loop.
0047070c write_palette_ 12 in mechanical seed. At 004707d5 bright-loop bound is -10 instead of -20, swapped with packed blue.
Tried independent channels and indices, byte captures, split adds, palette cursors, clamp branches and level snapshots.
Next isolate the blue argument lifetime in the pack call while preserving the original byte reload.
0041e128 draw_view_ 15. At 0041e186 the second bg_time load, dereference and store use ECX instead of ESI.
Tried timer and pointer lifetimes, sky branches and arguments, camera copies and overlay scopes.
Next compare timer_now and bg_time declarations with other timed rendering calls.
0045f588 hit_vec_bbox_2_noz_ 17. At 0045f593 inter is at -10 instead of -18, swapped with the second x face fraction.
Tried per-axis and per-face nt and i, division operands, point aliases, midpoint components and scopes.
Next test splitting the depth rejection from the vector setup to change when inter first overlaps a scratch value.
