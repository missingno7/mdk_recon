0041a304 tfire_gun_ 600 -> 46 UNRESOLVED. First difference 0041a343. Only origin and centre slots exchanged (-a0/-94), 26 bytes.
Fixed the spurious floating health write and empty pass, removed mid_x. Radius and centre scopes, triangle and HP temporaries, globals gave no further gain in rounds 3-5.
Try separate point lifetimes across whole-object and part scans while preserving the address-taken origin throughout.
004174d0 calc_camera_ 109, first difference 004175f5 pitch at -24 vs -28. Only stack offsets differ.
Expanded vector operations and repeated translation dot products fixed the x87 spills. Tested scoped trig locals, dz/angle reuse, clamp bounds, doubles, PS1 components and member reads.
Compare lifetime of sy across sincosd (-1c vs -78) and angle (-18 vs -24) against the pitch adjustment.
0041c550 check_connect_ 846 -> 342 UNRESOLVED. First difference 0041c556 frame a4 vs a8. Extra float shifts slots past -54, changing jump sizes.
Expanded all macros. Separating last y offset and signed product fixes the XOR differences. Tested direction caching, separate exits, nested tests and nz reuse.
Find a single-float expression for the last diagonal that keeps the param 3 low-Z XOR in eax. Reusing nz directly regresses that and both Y tests.
0040bddc BSP_PlaceObjects_ UNRESOLVED. First difference 0040bdeb count and nodeid slots reversed. Use r2_1 (968). Reject 888, 880 and 952 as they index a negative child before the leaf check.
Expanded all macros. Duplicating box descent fixed the multiply. Inline line cases, delayed exits, separate leaf labels and split temporaries still place the leaf calls after the endpoint tests.
Try keeping the rear descent in the longer-endpoint arm to place both leaf calls before the second comparison at +220 (first branch displacement differs at 0040bfb1).
00463a94 damage_area_ UNRESOLVED. Seed 1055, first difference 00463aa1 origin at -6c vs -20. At 00463f67 caching triangle flags replaces a memory test with load and test al.
Direct flags reads restored the test. Shared counters, separate damage and distance, alternate triangle traversals and local vertices failed to improve the seed in three rounds. Reject r3_0 (1544) because it truncates ntris to a byte.
Trace the loop back edge at 00463f6d and establish the group range. The seed can shift by -1 for a zero high byte. Bounding the shift count adds instructions.
