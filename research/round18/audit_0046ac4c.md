# Round 2 - 0046ac4c DAMP_ControlSnowBoard_ - UNRESOLVED
* Stored draft RIGHT WITH TRICKS. bsearch_try scores 235 for build/best, 329 for
  round 1 and 167 for the new plain.c (95 bytes, distance 18, size 4684/4684).
  All 1133 instruction forms align. First difference at 0046ac67 stores onfloor
  at [ebp-34h] instead of [ebp-2ch]. No evidence that this requires assembly.
* Round 1 was wrong about 1.0 / 30. Watcom folded it one bit too high at b74e,
  b8a7, b956, bded and be25. The decimal literal from src fixes all five (288).
* All 15 PS1 outer names now appear. newvpn is heading. The two paths
  that skip b64d still leave it unset. See locals2.md for the full PS1 comparison.
* r23 plus o23 found double pitch and uphill_speed and an order after 617,160
  modeled orders and 13 compiles. The original gap covers offsets 81h..90h.
  Here dy and dx leave four bytes each at 84h and 88h and a double leaves
  eight at B0h. The machine code alone cannot prove the original subdivision.
* Across seven wide templates (80,000 versions), independent scopes, reuse,
  alternate steering and slope math, statement orders, loop forms and pointers
  gave no exact hit. The final four did not beat 167. Inlining the last-key
  index, using a ternary for rate, reversing the recovery scale or replacing
  do-while with a break scored poorly. Direct pathpause did not help.
* 177 mapped data references and 35 calls match in order. All 71 constants and
  strings agree by value. Five unbound _board_airtime references imply 004920d4
  with addend zero. No config entry exists. See targets_plain.txt.
* At af21 DAMP_AIR.jumping is 00573a4c. Plain damp_loc.jumping would read 00573a44.
* Next investigate the 0046b60b conversion. In clean23_replay.txt its temporary
  stays at list index 23 through the size sort and gets the first slot (-18h).
  The original uses -18h for t and shares -58h among conversion, y and lastd.

# Round 1 - 0046ac4c DAMP_ControlSnowBoard_ (original plain.c saved as round1.c)
Addresses below omit 0046. The block and memory map is in derivation.md.
## RIGHT WITH TRICKS - build/best (same body as packet)
* All 1,133 instruction forms agree after pairing stack addresses. No extra or missing
  gameplay access, call, branch, signedness change or loop-bound error found.
* ac5a..ad1f initializes state, clears CONTROLLED on death, gets three sounds and takes
  a ground snapshot. GAME_STATE.no_die and no_die denote the same read at 5742e0.
* ad1f..ae69 and the out-of-line steering cases reuse dy and dx for turn rates,
  then as forward motion (ae69/ae78), path deltas (b4e5..b5a7) and recovery (b6bc/b6cb).
  I split off the rates. The explicit double steering and partial side product at ad98
  are unnecessary. Double zero tests suffice. The extra control test at ba30 is real.
* ae69..affb really does save the push arguments separately and copy into dvel.
  Side push precedes the second read and accumulation. Plane flip and uphill dot agree.
* b000..b376 probes front then rear, using scene fallback only after a miss.
  The reversed order in the rear sum and y-first dot and square root look odd but
  agree with the arithmetic. The pitch limits test the current pitch, even after atan.
* b376..b4a4 jump, airtime, sound and gun transitions agree including signed limits.
* b4a4..b716 both do-while searches stop on the first failure to improve, without
  another end check. The failed fine sample is retained. The draft's extra fine
  variable and nesting are unnecessary. The same source d can occupy two homes.
  Reusing origin.z looks suspicious but b5db takes &origin at -120 and b69f/b6e2
  store to -118, reloaded at b6eb/b6f9. A scalar loses the stores.
* b64d is the sole write to heading (-64). Both b4ce (end) and b5d5 (unchanged)
  skip it to b716. b720 reads it on ground and b774 always reads it for b777.
  Preserved this original uninitialized read as requested, with no fallback.
* b716..b7ab and bdd0..be44 use four arms. The draft's cast in just one subtraction
  is redundant with BOARD_TURN already double. I used 1.0 / 30 throughout.
  The draft was right at be38. 3ecccccd means .4f, misread as .2f in plain.txt.
* b7ab..b885 and be44..be94 pose, view tilt, signed hit-point test and damage agree.
## WRONG PROGRAM - src/main/tr_damp.c
* The entry initializer reads BOARD_HEADING and supplies a fallback absent at
  ac5a..ad1f. It changes both paths around b64d. I removed it.
* src folds four steering arms into two, omits the ba30 retest and reverses the
  independent frame/priority assignments at b3dd..b3e2. I kept all four arms,
  the retest and the original stores. The folded test agrees for ordered angles.
* src reuses slope for dot and sine, subtracts the rear offset and expands DIST2_XY
  directly. I separated dot and sine and cached each planar difference once.
  Repeating the forward products in dvel and push_damp lets Watcom save both
  values itself. oldx/oldy track the motion and then the correction towards pos2.

## Measurements and remaining work - UNRESOLVED
* bsearch_try scores were 235 for build/best (127 bytes, dist 27), 7616 for src,
  7431 for start.c (first reading), 329 for plain.c (165 bytes, dist 41).
  Both best and plain.c are 4684 bytes. All 1133 instruction forms align in
  plain.c, with 20 differing stack homes by forms.grade versus 16 in best.
* First plain.c difference at 0046ac67 stores zero to onfloor at [ebp-34h]
  instead of [ebp-2ch]. At ac6a ucontrol moves from -34h to -38h.
* f1 sampled 1800 variants of order, scopes, motion and path calculations.
  f2 sampled 1650 after separating rate and simplifying the forward push.
  The stack model considered 42493 orders and compiled two, reaching 329.
* Three further tests gave no gain. Changing pause conversion kept or changed
  instructions without fixing placement. Separate sample locals added 16 bytes
  to the frame. Steering temporaries and grouped declaration orders also stalled.
* Next trace the lifetime and size of the first Watcom spill. In plain.c all 12
  uses of the shared y/fine distance/integer conversion slot move from -58h to
  -18h, displacing all 15 uses of t to -1ch. Check float versus double temporaries
  before trying more permutations. No instruction appears to require assembly.
  The two unset reads are the original's exception to defined C behavior.
