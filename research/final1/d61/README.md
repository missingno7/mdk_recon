# D61 (proposal, needs the owner's decision): tr_damp.c was compiled with `-on`

**Result if approved:** DAMP_ControlSnowBoard_ (0046ac4c, 4,684 bytes) STRICT and closed, with every other function of
tr_damp.c unchanged; 1,167 game C functions. Found by lane f1_damp3 (research/f1_damp3/REPORT.md, evidence.json).

**The change:** a profile `base-on` in config/toolchain.json (the `base` flags plus `-on`, Watcom's "allow
numerically unstable optimizations") mapped to `src/main/tr_damp.c` in `tu_profiles`, as tr_alcmd.c has `base-d2`
(D23). Plus one source line: src/share/winkeys.c includes the existing win_types.h (below).

**Evidence**
- The function's last residue (90 bytes, all stack displacements) was one missing compiler temporary. It is Watcom's
  shared reciprocal: with `-on`, `oldx /= DT; oldy /= DT;` becomes one division into a reciprocal and two multiplies;
  without it, two divisions remain whatever the spelling (`-om` and 219 spellings tried). The original multiplies.
- The same source on other platforms divides twice: the Mac code (`fdivs` with the same register twice, +f50/+f54) and
  PS1 (two calls of the division helper with the same divisor). So the PC difference is the compiler option, not the
  text; the body uses the natural `/= DT` and `/ 30.0` of the Mac and PS1.
- Under `-on` every other function of tr_damp.c compiles to the same bytes (the unit has no other affected construct).
- Across the whole game, `-on` leaves 106 of 107 Watcom units identical; only optperf.c's draw_bar changes (it would
  turn `/ 125` into a multiply, and the original divides). So the option is per unit, not global: optperf.c was built
  without it, tr_damp.c with it, the other 105 units cannot tell (research/final1/cleanup/flagsweep.py).
- Both builds stable in 120 runs each. Paired dry run: 1,264 STRICT then, zero losses, D39 277 -> 278.

**Why winkeys.c changes too:** completing tr_damp.c closes the D39 order interval after its 40-byte BSS (ends
0057ff98); winkeys.c's BSS (keyboard_state) starts at 0057ffa0. The 8 bytes are winkeys.c's 16-byte BSS alignment,
which it gets when it sees a Windows 64-bit type, exactly as D47 found for the other DirectX units; MDK95 (0054cb28 to
0054cb30) and MDK3DFX (005453b8 to 005453c0) repeat the gap. winkeys.c uses DirectInput, so it saw windows.h.

**Files:** `tr_damp.c` here is today's src/main/tr_damp.c with only the function (and its comment) replaced by the
exact body; `winkeys.c` is today's src/share/winkeys.c plus the include.
