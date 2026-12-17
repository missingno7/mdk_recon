# Round 2 — 0043daf4 trun_pickup_

- Stored best 318, round 1 plain.c 334, exact.c 0 in bsearch_try (952/952, no differing bytes after masking). The old control flow was logically right. Its temporary copies are unnecessary.
- Frame after four saved registers is 28 bytes. The target uses -14 for sine/y, -18 for angle, -1c for cosine/x, -2c for the angle spill (hex). The only hole is 8 bytes at -24 through -1d. The trace shows four 8-byte temporaries sharing it. Use the first homes.py column plus 0x10 for this prologue.
- ordplain tested 5,629,886 orders with two homes still wrong. Reordering function-level floats alone did not fix the frame.
- The byte-register trace explains the coupled store differences. Watcom rotates through AH, DL, DH, BL. The old body gave AH to random idle and BL to starting the run. Running first with a direct OR fixed the assignments but pulled the random check ahead of the run test, 944 bytes.
- Separate forward branches for null animation at 0043dc67 and non-paused animation at 0043dc7b preserve the late threshold at 0043dd8b and the flag stores at dd35/dd7c/dde4/de35. This scored 16, just eight references to the exchanged y and angle homes from 0043dc97.
- Local float angle, dx, dy in PS1 block 80 order plus the straight else-if for starting the run closed the gap. dx and dy are both the sincosd outputs and subsequent differences. No push temporaries needed.
- The original writes no independent globals. compare.txt confirms calls, constants, g_frame_dt, g_frame_ticks and damp_loc. Replaced unbound healthSound with traverse_sounds.runner_sample (+74 hex), resolving 0043de49 to 005744b4. The APPLE health_sound would be wrong.
- compare.py reports RELOC_NORMALIZED. Only _healthIdle (0043dd5a, 0043ddc8) and _healthRun (0043dc83, 0043de3c) lack bindings. globals.txt verifies the original loader fields 0041b896 for H150_I → 00574b14 and 0041b8a5 for H150_R → 00574b20. Retained the typed TU names as neither slot has a config entry. No publication or STRICT claim.

- Server wide1 sampled 100,800 variants, including all 720 orders at each six-store transition. Its best scored 370 in bsearch_try (62 bytes, first at 0043ddbd). Double push intermediates and setting flags before TurnToAngle both scored worse than direct updates in the per-choice log.
- Server wide2 independently found a zero in 60 trials with the two forward branches. The delivered PS1-style scopes avoid its additional turn and spin variables. Rechecked both versions with bsearch_try. No instruction difference remains.

# 0043daf4 trun_pickup_ — RIGHT WITH TRICKS

The packet and build/best agree. I found no wrong branch, call argument, missing access or uninitialized read.
See derivation.md for the independent access trace and plain.txt for the first body.

- 0043db00 tests the masked unsigned flags. The best draft adds a scope and copies the whole field to signed int. The source and plain body test it directly.
- 0043db1d–dbec support the clamp, positive enemy ID and repeated chute lookups. The compiler hoists the chute load over the clamp store and interleaves the three landing writes at db45. My initial flooroff-first spelling scheduled differently.
- 0043dbed–dc60 confirm the scale crossing test, clear after destruction, H150 floor reset before the chute return and model re-reads at de64/de79.
- 0043dc60–dc81 and dd8b–dda4 support the draft's negated conjunction and signed tick limit before rand. My direct short circuit was logically equivalent. I retained the limit and the inverted run test for code generation.
- 0043dc93–dd53 give distinct angle, sine/y and cosine/x homes. Reusing the trig outputs for differences is supported. The best draft isolates only the y product in a float. Both axes have the same x87 computation without a rounded intermediate, so plain.c uses direct updates.
- 0043dd59, ddaa and de0f are three different transitions. Only the last two reset speed and pause. The different frame/animation/flags orders in src and best involve independent stores. Only run start plays the sound. The source tests run equality first and lacks both extra copies.
- 0043de8e excludes SEAL and SBONE. The original uses double constants for spin, push, turn, scale and distance comparisons but single precision for adding 180 at dce1. I corrected my initial integer spellings.

## Measurements
bsearch_try scores were 318 (66 unequal bytes) for best, 387 for src, 1760 for initial.c and 334 (74 unequal of 952) for plain.c. UNRESOLVED.
First difference at 0043dc97 is the sine address, EBP-18 instead of EBP-14 hex. Angle and y trade homes. The idle pointer load precedes the frame clear at ddbd and AH/BL trade roles in the two flag updates around ddcc and de22.
Six forms runs tested 12,060 versions using serial dispatch after Windows denied the worker pipe. Store orders, reversed run tests, reversed random gate, local animation pointers, shared push calculations, local scopes and declaration order did not converge. Caching full flags widened the byte update at de22 and was rejected. members found no improvement on initial, src or plain.
No instruction appears impossible in C. The existing missing report covers all 250 individually. Next try sharing the two idle resets through one control-flow join while keeping the speed/pause stores conditional, then check whether Watcom duplicates the tail with the right register lifetimes.
