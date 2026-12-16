004174d0 calc_camera_ 109 | 004175f5 stores pitch at -28 instead of -24. Only frame displacements differ.
Inversion found no single edit. Climb and pitch scopes, viewport and pivot lifetimes, component copies, dot products and member views failed.
Next compare pairs of temporary insertions and deletions against all 13 displaced homes, especially unused -18 and -1c.
0041b0c0 traversal_load_ 97 | 0041b454 loads blue before alpha. 0041b717 exchanges the hotspot name and enemy offset.
Tried record and colour cursor lifetimes, indexed and typed colour reads, hotspot and message scopes, shared indices and global views.
Next try the level number as the later enemy index and keep the RGB and transparency locals wholly separate.
0042fb18 SAVE_ReadTravData_ 120. At 0042fd7f the numAliens and arena offset registers are exchanged. Fan and bullet repairs also differ.
Tried cached and direct counts, separate arena repair pointers, allocation counters, fan next links and pointer-bounded bullet repair.
Next keep the initial arena index for bullet reads and a second one for repairs, sharing one size variable for both packet counts and camera data.
00415d8c gf_text_bigleft_zoom_ 110. At 00415e87 glyph reload uses ESI instead of EBX. Height and row registers follow.
Explicit fixed-point bounds, glyph scope, width timing, split destination pointers, row clipping and increment changes gave no gain.
Next index source and destination independently by scanline and reuse the glyph height as the vertical bound.
00425f60 opthelp_action_ 105. At 00425fe1 the key address uses EAX instead of EDX and the second LEA precedes sprintf.
Rejected 96 and 62 because they advance the displayed row early. Tried separate and linked counts, initialization timing, key aliases and buffer scopes.
Next split the header lookup from drawing and start the label counter between them. A separate row increment gets both LEAs in place but swaps counters.
0042e654 read_config_ 155. At 0042e760 the name scan loads DL instead of CL. A plain char comparison leaves 11 differing bytes at score 187.
Tried explicit character tables, whitespace loops, token exits, delimiter storage, expanded NAME and VALUE macros and alternative value processing.
Next keep a separate end pointer for the name and advance p only when consuming the delimiter. Check byte temporaries from selecting config_source.
