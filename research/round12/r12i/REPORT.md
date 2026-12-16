0043731c STREAM_DrawClippedTri_ remains 9381. At 00437327 the vertex slots differ, then at 00437336 two tint inputs are missing. The inherited body loses colour_c.
Independent indices, expanded clipping and interpolation, in-place colours and shared counters gave no hit. Search improvements overwrote live values. 1c.c has a three-index version at 14585.
Next compare the lifetimes of the point and colour cursors across the four side planes with separate material and tint values.
0043a58c profile_display_ reached 71 at 585 bytes. First mismatch at 0043a59f is drawn at -18 instead of -14. Three column address calculations also use different registers.
Expanded both columns and corrected the background colour load. Splitting widths, saving each sample and retaining a pointer to the last two stores helped. The search cast on i+1 is mechanical.
Try giving the clamped end a shorter lifetime than the converted sample position and keeping a distinct label baseline. The index, drawn, palette, baseline and end occupy permuted slots.
00425f60 opthelp_action_ has score 105 for correct rows in help.c. At 00425fe1 sprintf gets the key address in EAX instead of EDX. The second LEA moves before the call.
Key storage and pointer lifetimes, header and footer sharing, index derivation and increment positions did not help. Reject the search's 96 at 00425fe5 because it passes i after increment instead of row.
Check how other callers keep a formatted buffer address separate across sprintf and a two-argument drawing call.
004026d0 parse_command_line_ remains 10. Only the next-byte load at 00402709 and test at 0040270d use CL instead of BH.
Tried capturing both isspace operands, separating the restored delimiter, switching scan cursors, and testing ahead. Repeated the corrected saved-start case in 5c.
Compare the lifetime of the initial nonspace byte against the inner ctype index in a caller with the same nested scans.
0042b468 draw_diagnostic_lines_ remains 10. The delimiter reload at 0042b4b8 and test at 0042b4bd use BL instead of DH.
Separate copy and delimiter reads, changed cursor lifetimes, delayed line updates, row and gap locals and stop conditions failed. Rechecked two key variants after fixing declaration placement.
Compare the lifetime of the buffer argument with the saved character in similar text loops. The inherited floating-point cast is mechanical.
