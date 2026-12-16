00438bfc STREAM_DrawBG_ remains 243. At +30c the last wrapped blit should load 360 into ECX first and store src.bottom late.
No gain from computing height or edges directly, saving offsets and surfaces, changing wrap branches, sharing rectangle setup or member probes.
Try tracing how the zero horizontal offset is propagated into src.left and whether the two Y-wrap blocks originally shared a blit.
00430cf0 setup_one_ob_ remains 168 at +14e. Real-file vertex stride uses two shifts instead of LEA, subtract, shift.
Tried typed ends, component counts, cached lengths, shifts, count cursor and member probes. Batch zeros failed the real file and lost setup_all_ob_.
Check what makes Watcom split 3*n into 4*n-n in isolation. obc2.c preserves the lines and correctly reads both counts.
0043daf4 trun_pickup_ | 318
0043ddbd loads healthIdle early. Idle and run exchange AH/BL and schedule the flags and frame stores differently.
Tried transition order, motion control flow, flag and clip locals, member reads. Check the original shared animation reset macro and aliasing of the clip pointers.
00409680 cyl_bsp_coll_node_ | 260 in round.py. At +ac batch renaming masks a recursive call to zero, also folds the epilogue.
Tail recursion, child loops, guards, masks and a src context all leave batch differences. verify1/cyl_coll.c passed B.confirm STRICT (1472 bytes), lost [] per cyl-confirm.log.
Check recursive call scoring separately. No round.py DONE, so excluded from the count.
00433b50 STREAM_init_ | 192. First real difference +7cb, layers 2 and 4 use EAX for i instead of ECX. At +8fc EBX loses the unit scale across actor setup, adding eight bytes.
Reversing the blue interpolation terms fixed +6bf. No further gain from layer address arithmetic, row pointers, alpha and ramp sharing, scale and flag locals, or member probes.
Trace why alternate transparency calls allocate i differently and whether the animation setup shares the diagonal value across both branches.
