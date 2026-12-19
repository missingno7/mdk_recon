# f1_cam | calc_camera (004174d0, src/main/traverse.c)

## Result

**Exact.** `candidates/f1_cam/ready/004174d0.c` (SHA-256 3276e955...22db5d9f) is a full copy of today's `src/main/traverse.c`
with only the body of `calc_camera` replaced (120 lines for 120 lines, 119 newlines kept) and the one-line comment
above it (`UNRESOLVED: shape`) replaced by a source note. No declaration, header or other function differs.

| Check | Outcome |
|---|---|
| `tools/round.py 004174d0 --lane f1_cam --context READY --minutes 0` | score 0, "in the real file: STRICT, lost []", DONE |
| `tools/try.py READY --tu src/main/traverse.c` | `004174d0 STRICT calc_camera_ 2584 B`, closure closed; 58 STRICT + 1 DIFF (check_connect, open before) against 57 + 2 for today's src |
| `tools/promote.py READY --tu src/main/traverse.c` (no --publish) | `matched calc_camera ... full extent 2584`, `dry run OK` |
| `tools/stable.py src/main/traverse.c READY --runs 120` | one object variant in 120 runs |

The body was written from evidence, not found by a search: no search hit had to be reduced. It is the first version in
which the function-level locals have the order of the PS1 symbols. The inherited candidate (score 39, rebased to today's
source at 39 with `scope_view` -> `GAME_STATE.scope_view` as the only edit) had a searched declaration order and searched spellings.

## What was different this time

1. **Mac frame = PS1 order.** Disassembling `.calc_camera__Fv` (update PEF, 0xf44) gives the address-taken locals at
   r1+0x84 costa, 0x80 sinta, 0x7c cosra, 0x78 sinra, 0x74 cosza, 0x70 sinza, 0x6c sinla, 0x68 cosla, two unreferenced
   12-byte gaps, 0x44 n, 0x38 startpos. That is the PS1 order `costa, sinta, cosra, sinra, cosza, sinza, nx, ny, nz, zdiff,
   zang, hgt, sinla, cosla, lookval, u, v, n` with startpos in a later block. Two independent ports agree, so the PC order is known.
2. **The demo has the function, and it compiles back.** MDKDEMO.EXE 000413d8 (449 instructions, frame 0x6c) is calc_camera,
   unoptimised. `probes/demo/demo_calc_camera.c` compiled by Watcom 10.6 `-bt=dos -s -5r -d2 -of -fpi87` reproduces
   every instruction and every stack slot (`probes/demo/h.py`; only the trailing nop is not ours). It needs
   `float costa, sinta, cosra, sinra, cosza, sinza, nx, ny, nz, zdiff, zang, hgt, lookval; Point3D u, v, n;` and
   `umag, vmag, nmag` in an inner block. `probes/demo/sens.py` shows what the unoptimised code decides: declaration
   order (23 to 144 instructions differ), block scope of the magnitudes (302), `component * scale` in the matrix rows (3),
   `u.x*vrp.x + ...` term order (7), `climb +=` (5), statement order (5). Not decided there: `a + b` operand order, `-1` against `-1.0f`.
   In 1996 nx, ny, nz were the three scale factors (locals); retail stores them in `camera.scale[]`.
3. **Stored values are not variables.** With `VIEW.width * 0.5f` written inline in both arms of the scope test Watcom
   emits the same instructions as with a named local assigned before the `if` (it hoists the common expression and
   stores it at -3c). The same holds for both clamp bounds and for `lookval + VIEW.vpn_zang`. All 672 structures of
   the first grid (clamp x width x pivot x magnitudes x startpos scope) gave the identical instruction stream; they
   differ only in frame size (0xac/0xb0/0xb4) and homes. So the earlier variable set (`upper`, `lower`, `halfWidth`,
   `height`, `lookval`/`distance` reused in the pivot arms) could not be told from the truth by the code.

Putting 1 to 3 together: PS1 order, PS1 block locals (`d2` | `d2, cd` | `umag, vmag, nmag` | `startpos, cama`), demo
spellings, no invented temporaries. That body is exact.

## Slot table (`slots.csv`)

Every original slot now has one source value. Declared locals: zang -18, sinta -1c, zdiff -20, lookval -24, cd -28, nmag -2c,
d2 (negative arm, 0) -40, hgt -48, sinra -64, cosra -68, cosla -70, sinza -74, costa -7c, cosza -80, sinla -84, u -a0, n -ac,
startpos -b8, v -c4. Compiler temporaries: `90.0f - normalzang` -30, `-60.0f - normalzang` -34, `-DOT(n, vrp)` -38,
`VIEW.width * 0.5f` -3c, `lookval + vpn_zang` -44, three products of the n projection -4c/-50/-54, `(double)fall_pitch` -94.
The six holes without any access are homes of values that live on the x87 stack: an interval slot -58, vmag -5c, umag -60,
`-DOT(u, vrp)` -6c, the positive arm's `d2` -78, double comparison temporaries -8c. `upper`, `lower`, `halfWidth`, `height`
are not locals; `sinta`/`costa` are two plain address-taken floats.

In the trace of the exact body the function has 265 names (the candidate had 278). The rough order of the conflict
names comes out as zdiff, zang, lookval, cd, nmag, upper bound, lower bound, n projection, half width, d2, sum, hgt, three
products: the original order except zang. The size sort then moves zang 83 -> 50 and sinta (second last of the list,
because it is the second declaration) 263 -> 64, in front of zdiff at 82. Nothing else is allocated before them.

## Hypotheses and outcomes

| # | Hypothesis | Evidence | Outcome |
|---|---|---|---|
| H1 | candidate set is right, order search missed | `order.py` on the rebased candidate: 1.14 M orders, best leaves 4 | rejected, as before |
| H2 | PS1 order plus the candidate's variables | 3,744 structures with the order fixed, direct compile: best 8 homes out of order, never fewer | rejected: something systematic missing |
| H3 | nx, ny, nz are the three `-DOT(., vrp)` projections | named projections change the code (617 against 622 instructions) | rejected; the demo shows they were the scales |
| H4 | bounds, half width, sum are common subexpressions, pivot values are PS1 block locals | rough order of the conflict names becomes the original one (first structure where upper/zero is right) | kept |
| H5 | spellings of the shared statements are those of the demo | `component * scale` in the three orth rows and `fall_pitch -=`: homes out of order 8 -> 0 | **exact** |

Single-change counterexamples from the exact body (`probes/variants.txt`, `probes/results.txt`): scale first in the orth
rows 30 wrong homes, in row 0 only 34, in column 3 only 34; `fall_pitch = fall_pitch - ...` 7; `climb = climb + ...` 36;
`float cd, d2` 3; sinta before costa 2; `Point3D n, v, u` 23; lookval before sinla 5; magnitudes at function level 29;
startpos at function level 36; a named half width 20; a named upper bound 2. Equal to the exact body: `zang = zang + fall_pitch`,
startpos members in x, z, y order (the candidate's), `d2 = 0.0f`, `VIEW.defwidth = 1`, `if (damp_loc.pitch && ...)`,
unused `nx, ny, nz` or `tmp` declarations, `cama` at function level, the lower bound as a named block local.

## Compiler rules found (for the shared notes)

- **Hoisted common expression.** Trigger: the same float expression in both arms of an `if`/`else` (or in a condition
  and its arm). Effect: computed once before the branch and stored in a stack home, exactly like a named local.
  Counterexample to "a home written before a branch is a variable": -3c, -30, -34, -44 here.
- **Operand order of a product of two memory operands.** `u.x * s` and `s * u.x` give the same instructions and a
  different list of names, hence different stack homes (0 against 30 wrong). The unoptimised demo code keeps the source
  order (`fld u.x; fmul nx`), so the demo decides it.
- **Compound assignment.** `x -= e` and `x = x - e` on a float global: same instructions, different homes (0 against 7).
- **Declarator order inside a block** counts like the order at function level (`d2, cd`).
- **The x87 stack does not save a home.** A float local (or temporary) that only ever lives in ST(i) still gets its
  home: block locals a dedicated one, temporaries a shared interval slot. Holes in a frame are such values.
- **-d2 frames follow the same unstable size sort**: the demo's scrambled slot order (ny, nx, sinza, hgt, lookval, zang,
  zdiff, nz, cosra, sinta, costa, cosza, sinra) is reproduced from the plain PS1 declaration order.

## Tools (`probes/`)

`homes.py VARIANTS` scores bodies and counts wrong homes and homes out of order also when the frame size differs
(byte score is useless there). `gen.py` builds bodies from structure options. `prep.py`/`sim.py`/`traj.py` trace one
body, replay the allocator (on `research/stackslots/predict.py`, any number of rough passes) with list edits and print
every home with its place before and after the sort. `demo/h.py SRC.c` compiles a demo-era function and compares it with
the demo listing; the same harness works for any function the demo has.

## Semantic notes

The body has the original's instruction stream, so nothing is added or missing. Two original quirks worth keeping in
mind: the norm rows are multiplied by the vector length (`u.x * umag`), not divided; and in the August 1996 demo all
three lengths were computed from `u` (fixed in retail). `ORTH_ROW` and `NORMAL_ROW` above the function are unused now.

## For the integrator

- Take the body of `candidates/f1_cam/ready/004174d0.c` (lines 135 to 256); the file is otherwise today's source.
- `damp_loc.pitch`, `camera.scale[]`, `VIEW.*` are today's member spellings; `tools/members.py` was not needed.
- The same method should be tried on the other open functions: is the function in the demo (compile it back first),
  what do PS1 and Mac say about order and blocks, which stored values are common subexpressions.
