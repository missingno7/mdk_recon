0041b0c0 traversal_load_ 97 | 0041b454 loads blue before alpha with EBX/EDX reversed. Hotspot name and enemy offset also swap at 0041b717.
Three rounds tested private colour blocks, shared debris/arena counters, expanded colour macros and direct or branch-local hotspot names. No gain.
Next isolate the lifetime of the decoded record pointer across the colour loop and the arena table setup.
00468db8 DAMP_HandleSliding_ 83 | 00468f3d loads animation 808 into EBX instead of ECX. Camera register and angle and direction stack offsets also differ.
Seven rounds corrected the frame size with scoped speed and acceleration. Shared turn, normalization, reset groups, push delta, tilt and animation snapshots did not close the gap.
Next examine animation selection and camera override across the velocity limit update, then check whether the heading is stored before and after the turn.
0042fb18 SAVE_ReadTravData_ 120
0042fd7f wants edx for numAliens and ecx for the arena offset, reversed here. Fan and bullet repair also use different registers.
No gain sharing allocation and palette indices, expanding load macros, changing repair cursors or scoping counts. Try separating load and repair arena pointers with counts saved across the bulk copy.
0043daf4 trun_pickup_ 318
0043ddbd loads healthIdle before clearing frameno. Idle and run updates use the opposite byte registers for flags.
No gain with paired frame resets, loop transitions, chute and motion locals, or random eligibility and early returns. Next test how the final range check shares flags with the running state.
00430cf0 setup_one_ob_ 0 RELOC_NORMALIZED only, full TU normalized/00430cf0.c and .json (728 bytes, setup_all_ob_ STRICT). _error_message at 00430eef and 00430efc targets diagnostic_buffer 004d1a50.
Using the allocated object pointer for memset and advancing by float coordinates fixed 00430e3e. Batch scored 1114 for this full-file hit and also produced false zeros. Declaring diagnostic_buffer changed code generation.
Diagnostic only. Inherited memcpy compacts names with overlapping ranges on the first two iterations. memmove and explicit forward copies differed. Resolve the name and overlap before acceptance.
00438bfc STREAM_DrawBG_ 243 | 00438f08 final wrapped blit loads 360 into EAX after the push instead of ECX before it and stores src.bottom too early.
Three rounds expanded STREAM_BLT, derived the zero and width from scroll, shared the vertical pass, separated the exits and rebuilt the edges from origins and heights. No gain.
Next compare the lifetime of the zero used for the last blit argument with the source surface reload across the Y test.
