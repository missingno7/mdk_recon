004185f0 draw_arena_ 67 (typed r3_1/start.c). First +37 nverts uses ECX instead of EDX. Platform registers rotate at +5cf and line projections swap stack homes.
Expanded projections, typed owners, split platform arms, changed cursor lifetimes and probed members. The allocator local scored 57 in batch but 1704 alone. The 57 search body converts a bullet index to a pointer.
Try distinct Point3D2D locals per line block and tracing the lifetime of the platform visibility value across projection.
00463a94 damage_area_ 1176 bounded r3_1/best.c (1055 seed can shift by -1). First +d origin slot, +4d3 cached flags vs memory test in seed.
Rereading flags fixes the test. Group bounds, wrapped shifts, shared counters, back edges, collision locals and member probes did not recover the loop.
Verify whether every triangle passing bit 0x20 clear has group 1..16. Oracle +4f9 subtracts one with no range guard before SHL.
0040bddc BSP_PlaceObjects_ 16 (r7_0/best.c). All 685 instructions match except +a6 onward, split intersection address and radius swap [ebp-3c] and [ebp-38], 8 bytes.
Deferring same-side and second-end tests fixed the branches. Member probes, vector scopes, endpoint pointers, separate distances, radius lifetimes and a 57212-variant walk left no exact hit.
Try changing where the compiler forms the intersection address relative to the object loop. Search casts and centre.y temporary still need reduction.
00467a70 damp_debug_keys_ 128. r6_1/best.c differs only at +2e5 view_active toggle EAX vs EDX, cold xor and trailing padding. Tied r5_0/start.c also differs at +ca animation and +2fe view_reset.
Double zoom products and a 100-byte message recovered the zoom and stack. Tested member splits, chained resets, scalar timing, local flags and clamps without closing.
Try a shared pitch and zoom adjustment local against r6_1, keeping the lower offset comparison local. The first clamp batch failed C89 compilation and was rerun with scopes.
004352ac STREAM_action_ 87 (r5_0/start.c). +208 FSUBR vs FSUB, fade operand order and +569 intensity width. Search score 49 (r3_0/best.c) risks conversion of 256.0 to byte when the fade from 2 reaches 1.
Fixed scale, layer pretest and animation reloads with a Kurt local through flags and alien as the animation destination. Tested timing and fade aliases, per-arm snapshots, combined tests and integer intermediates.
Try deriving both fade updates from an earlier fade value across the outer condition. Keep a defined integer conversion before storing the low byte.
