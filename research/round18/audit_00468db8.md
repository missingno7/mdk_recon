# 00468db8 DAMP_HandleSliding_

**WRONG PROGRAM** by the required access trace. The stored best has the same gameplay logic for stable inputs.
- At 004692b5..92eb the oracle short-circuits slope X, slope Y, velocity X, velocity Y.
  The best tests velocity X before slope Y. Its object names damp_loc+230 at 92c3 and slide_slope_y at 92d3.
  A nonzero slope Y can therefore cause a velocity read which the oracle skips, and vice versa.
- At 0046930c/12/1a the oracle writes next=901, next priority=9, last=901. The best
  interchanges the latter two (last at relocation 9314, next priority at 931c).
  src gets the slope order right but also chains next and last before the priority store.
- 00468dc3..8e70, 91eb..9236 and the remaining slope math agree on exits, samples, timers,
  normal smoothing, destinations and values. The positive-first plane check in src changes layout.
- 00468e71..900b and 932f..9449 agree on heading, thresholds, caps, animation and sound.
  Repeated products and additions in branches are hoisted by Watcom (8f42/51,93ab).
  My initial explicit target speed and coast delta were unnecessary. The constant 807
  in the override is justified by 8fad..8fbb. Zero vs floating zero makes no difference here.
- At 0046900c..9141 and 944a..94bb the saved positions, push arguments, actual displacement,
  signed half-unit tests and averaging agree. The best widens only the X product explicitly,
  narrows the gravity product and reverses some equivalent comparisons. There is no separate
  rounding store to justify the asymmetry. The tilt block 9142..91ea uses extra scopes,
  a length copy and a double tilt result. The push block copies value to actual and temp to angle. src uses two components of a 3D vector.
- No wrong bounds, missing calls, uninitialized reads or further signedness errors found.
  See DERIVATION.md for the independent instruction and stack map.

I restored the traced access order, used symmetric displacement products, a single turn,
a shared acceleration step, direct saved-position deltas, double pushspeed and float tilt.
Verified compiled names at 92c3/d3 and 930e/14/1c in rfinal against the instruction map.
bsearch_try scores for 1796 bytes are 71 stored best (11 differing bytes), 14252 src,
4240 independent first pass and 13 plain.c (one differing byte). No strict claim.
Only 00468dc0 differs, sub esp,0x64 vs original 0x5c. Every referenced home lines up.
Eight searches varied declaration order/scope, step/target, scaling, precision, cross,
tilt, named velocity and reciprocal. Float pushspeed with inline turn can restore frame size
but shifts newvpn and sine by four bytes (f7). Try lifetimes of the two address-taken
sine/cosine outputs relative to the second angle next. No evidence of non-C instructions.
