0046ac4c DAMP_ControlSnowBoard_ | 1207 inherited, unsafe. +8 frame 0x140 vs 0x138, then control flag in EBX vs ECX.
Paths skip the only heading store at +a01. Tried snapshots, explicit fallback arms (1416), steering and flags. Reject 1212 (fine overwrites start_x) and 1191 (separate globals, unsafe heading).
Check whether callers guarantee a changed path index on every heading read, or another value has the same home.
0041c550 check_connect_ 342 inherited, walk lead 312 only.
+6 frame 0xa4 vs 0xa8. Separate final diagonal product and offset shift the low slots and widen branches.
Tried combining diagonals, range guards, split nz lifetimes, members and walk (30332, no full layout). Check p lifetime at first Z interval and reuse a Y offset outside the final diagonal.
0043731c STREAM_DrawClippedTri_ 9381 inherited, invalid. +0xb vertex homes differ, +0x1a missing tint loads after overwriting index_c.
Expanded all planes. Tested shared and split colour and point cursors, saved side, vertex aliases, material and three tint indices, members. No exact hit.
Try r3_0/best.c (12785, material saved, three live colours) and check the per-edge Y tests for mixed precision. One comparison promoted to double changed allocation throughout.
00433b50 STREAM_init_ 192 -> 160. Removing the gunter alias fixes layer 4. At +7cb layer 2 still loads i into EAX instead of ECX.
At +8fc EBX loses the unit scale across the branch, adding eight bytes. Tried expanded macros, row snapshots, ramp intermediates, shared scale, actor scopes and members.
Check whether the two spawn branches share the depth calculation with an earlier local. Changing actor lifetimes also changed allocation in the preceding LUT calls.
