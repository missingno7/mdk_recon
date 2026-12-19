# Fields written as members or as symbols of their own (2026-12-19)

## Question

`src/include/fields.h` declares about a hundred `extern` names for values that are fields of records (damp_loc, GAME_STATE,
g_timing, config, keys, ...). `port/include/fields.h` maps each back to its member and `play/views.c` checks the offsets.
Some units read the same field both ways, sometimes in one file. Is that fragmentation ours, and can it go?

## Results

1. **The two spellings give different code in many functions, and not at the reference itself.**
   FAN_CheckFan_ reads the frame time once (`vel->z += (motion.speed + 64.0) * FIELD(g_frame_dt)`). With
   `g_timing.g_frame_dt` there the FMUL is identical, but two places elsewhere in the function swap
   `mov edi,1` and `mov eax,1 / mov edi,eax` and a shared tail is merged differently (648 against 652 bytes).
   The reference only perturbs an unrelated tie in the optimiser.
2. **It is not the name and not the place of the declaration.** Sixteen names for the record (`g_timing`, `frate`, `a`,
   `zz`, ...) give the same 648 bytes with the member spelling; moving `extern float g_frame_dt;` to the top, the end or
   before its neighbours in fields.h keeps the 652. What matters is the kind of symbol: a scalar global of its own
   against an offset into a structure symbol. A second symbol of the whole structure type with the member selected
   (`extern Timing x; x.g_frame_dt`) behaves like the member, not like the scalar.
3. **Neither spelling is right everywhere.** For the three timing values: every use as a member fails FAN_CheckFan_,
   do_bullet_camera_ and functions of tr_alien.c; every use as a scalar of its own fails ENDLEV_HandleDamp_ and five
   functions of fall_3d.c. Both spellings existed in the tree before the storage lanes (commit 1480ab0 has
   `g_timing.` in endlev.c and `extern float g_frame_dt` in two headers), so the mix is as old as the matches.
4. **Scale.** Replacing every fields.h name by its member, unit by unit: 23 of 164 (unit, name) pairs keep every
   function STRICT, 111 change code, 30 do not compile because the record's type is not visible in that unit
   (`membertest.py`, build/fv/out/table.json). With all names of a unit at once, 30 functions change code in the
   units that compile, among them tcmd_alien_ (103,868 B) and toper_alien_ (`allmember.py`); 22 units do not compile
   that way, so 30 is a lower bound.
5. **Five functions close a binding when a passing name becomes a member:** ENDLEV_HandleDamp_ (movement_or_cursor),
   input_read_axes_ (damp_jumping), trun_ws_nuke_ (nukeBlast), HandleAirstrikeTargetGFX_ (scope_scale_x, _y),
   traversal_setdefaults_ (enable_control, previous_anim). The reference then resolves through the record, which has a
   confirmed address, instead of through a name known only from that reference.

## What the records are (independent of code generation)

- damp_loc is one object of 724 bytes on the PC: traverse.c clears it with one memset and savegame.c copies it with one
  structure assignment (both accepted code). The PS1 symbols have about 140 separate `damp_*` globals, and `damp_loc`
  there is a Point3D, the position, which is the first member here. The simplest reading: the PC source had one
  structure variable `damp` with members `loc`, `arena`, `vpn`, ... and the PS1 port split it into `damp_loc`,
  `damp_arena`, `damp_vpn` (the member names with the record's name as prefix).
- g_timing is a structure on the PC: timer.c has two 24-byte instances with one initialiser and its functions take a
  pointer to one (PS1 name `frate`).
- So where a function needs a field as a scalar of its own, that is a constraint of this compiler on our text, not
  evidence of a separate original variable: such a name has no storage of its own and cannot be linked without the
  alias table in play/views.c.

## Reading

Watcom 11.0's choice between equal alternatives depends on state that an unrelated reference changes (most likely the
order or addresses of its internal name records; Q11 documents two other reads of stale state in the same back end).
Each matched function matched under one such state. The two spellings of a field are therefore a steering knob of
the same kind as a declaration order, with the difference that one of the two spellings needs a symbol that the
program does not define. A source without them needs each affected function matched again with members only; with
at least 30 functions including the script interpreter that is a campaign of its own.

## Consequences taken

- Names that pass become members (closes five functions, removes entries from both fields.h files).
- The uses that must stay are the documented exception: `FIELD(name)` marks them in the text, fields.h says why.
- tools/members.py and AGENTS.md already tell matchers to try both spellings; this report gives the cause and the
  cost (a name that cannot link) so that a member match is preferred whenever both are reachable.

## For other projects (ai_decomp)

Trigger: Watcom C 11.0 `-oaxt`, a global read through `struct.member` against the same storage read through an `extern`
scalar. Effect: unrelated register and tail-merge ties elsewhere in the function flip. Not caused by the symbol's name
or declaration position. Test both spellings early (`tools/members.py`), but treat a match that needs the scalar
spelling for a structure field as steering: it leaves an undefined symbol. Counterexample to "member access is free":
30 of roughly 1,170 functions here.

Files: `membertest.py` (name by name), `abtest.py` (record by record, both directions), `allmember.py` (per function).
