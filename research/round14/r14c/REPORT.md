00433b50 STREAM_init_ 22, six bytes unequal. At 0043431b i and light_luts use EAX and ECX in reverse for the third LUT.
Earlier actor flags and literal scale fixed the tail. Depth snapshots, member probe, ramp rows, step reuse and layer offsets did not fix the LUT.
Next test whether taking the address of i in binfile_get_bmsz changes reloads across palette calls.
00420830 draw_hud_ 162, 18 bytes unequal. At 004208f9 shifted timer width added before right margin subtraction.
Player pointers, expanded BLIT calls, separate timer locals, bullet coordinates and members probe did not help.
Next check whether aliasing of indexed player.bullets with bullets_selected changes the earlier register choice.
00475b4c sky_draw_ 208, 36 bytes unequal. At 00475e7e the top color loads before the push and LEA doubles the palette index.
Index and pixel locals, clipping bounds, effect and surface pointers, flags and members did not improve it.
Next compare top and bottom calls with one shared remap table pointer spanning both fills.
00438bfc STREAM_DrawBG_ 243, 27 bytes unequal. At 00438f08 the last wrapped blit sets 360 in EAX after the push instead of ECX before it.
Expanded blits, local pointers, height and offset reuse, chained edges, matrix access and members did not improve it.
Next check whether the last wrapped block comes from a second horizontal pass with its own destination bounds.
0043daf4 trun_pickup_ 318, 66 bytes unequal. At 0043ddbd healthIdle loads before clearing frameno. AH and BL trade places for the idle and run flag updates.
Tried carrying flags across the distance check, paired frame resets, active run entry, random gate structure, scoped motion and members.
Next compare transition code with an accepted animation initializer that sets the loop flag before the clip pointer.
0041c550 check_connect_ 342. At 0041c556 the frame is 0xa8 instead of 0xa4. Stack inversion found an unused float slot at -0x58.
First portal pointers and offsets, asymmetric diagonal products, return temporaries and member probes did not improve it.
Next remove the extra float and try explicit integer locals for the first two Y crossing tests, whose XORs then use EAX instead of EDI.
