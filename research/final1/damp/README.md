# The player record (Damp): one definition, PS1 names

## Before

`Damp` (724 bytes at 005739c0) was defined four times over:
- traverse.h: the record, with ten byte ranges (`motion`, `cursor`, `view`, `camera`, `movement`, `angles`, `state`,
  `palettes`, `collision`, `inventory`) overlaid by anonymous structures;
- tr_damp.h: nine structures cast onto those ranges (`DAMP_AIR.zvel`, `DAMP_ANIM.frame`, `DAMP_SLIDE.vx`, ...: about
  850 uses in tr_damp.c and tr_alcmd.c) plus three single-word casts;
- pickup.h: three more (`DAMP_MOVE`, `DAMP_VIEW`, `DAMP_CAMERA`); muse5.c: two of its own.

One place had up to three names, and names collided: `jumping` was +0x84 in traverse.h and +0x8c in tr_damp.h.

## After (`rename.py`)

One structure of plain members; 1,803 access paths in 26 files renamed. Members are not symbols, so the objects
cannot change, and `tools/keep.py check --tree` confirms it: every Watcom C unit compiles to the identical object.
The port builds with `-Werror` and passes its 9 tests with the same change.

Two words are read as an int by one file and as a float by another (+0x148 `bullet_view`/`speed`, +0x1b4
`hurtlutlast`/`fade`) and +0x268 as float `targetvpn` or int `count`; those three keep a two-member union and are
the open questions of this layout. `standplane` stays `void *` with one cast macro (below).

## Names (`names.csv`, 132 members)

The PS1 port has the fields of this record as about 140 separate globals `damp_<name>`. Class per member:

| Class | Members | Meaning |
|---|---:|---|
| ps1-high | 20 | the crosswalk (research/crosswalk/globals.csv) places PS1 `damp_<member>` here with high confidence (shared users) |
| ps1-medium, ps1-low | 31 | the same with medium or low confidence; adopted where type, size and use agree |
| ps1-shape | 27 | a PS1 variable `damp_<member>` exists, the place is ours (from use, type or neighbours), no crosswalk row |
| ours | 54 | reconstructed name; a PS1 candidate that was not adopted is in the `ps1` column |

Three PS1 structures are members of their own: `collis` (PS1 `AlCol damp_collis`: flags, alplatheight,
platlockheight, alplat, alplatobj), `stats` (`dampy_stats`: num_cg_shots, num_cg_hits, num_sg_shots, num_sg_hits,
numheadkills, naliens, nkills) and `teleport` (`dampy_teleport`: newarena, x, y, z, vpn).

`damp_loc` is the PS1 name of the first member, the position. The regular correspondence `damp.X` -> `damp_X` over
the whole list suggests that the PC variable was called `damp`; that is an inference, no PC symbol survives, so the
catalog keeps `damp_loc` for the record's address and the first member is `pos`.

## damp_jumping, damp_chuting and the word at 00573a44 (+0x84)

- The crosswalk puts PS1 `damp_chuting` at +0x84 (medium). tr_damp.c had reached the same reading from the code
  (`DampAir.chute`: set while the parachute is open).
- traverse.h called the same word `jumping`, and fields.h declared a symbol `damp_jumping` for it, bound in the catalog
  as a hypothesis from its one reference in control.c (input_read_axes_: while it is set, backward movement is
  limited). PS1 `damp_jumping` is another variable; tr_damp.c uses the word at +0x8c for the jump state.
- Now: `chuting` at +0x84, `jumping` at +0x8c. control.c reads `damp_loc.chuting` as a member, which keeps
  input_read_axes_ STRICT and closes its binding (the reference resolves through the record). The catalog name
  `damp_jumping` for 00573a44 was a misnomer and has no reference any more.

## Constraints found (they apply to every header edit)

- **A new typedef, structure tag, extern or include in a shared header can move another unit's BSS.** Watcom 11.0
  orders a unit's uninitialised data by groups of 25 declarations, so one more declaration before a unit's variables
  changes their order. Three typedefs for the PS1 structures moved soundset.c; `#include "bsp.h"` (for Plane3D)
  moved soundset.c and optsave.c; moving the Plane3D typedef to geometry.h moved texture.c; a structure tag on
  Plane3D moved chunks.c and soundset.c. Hence the sub-structures are unnamed and `standplane` is untyped.
- **Removing a declaration does the same.** Dropping the 18 fields.h externs that no unit uses any more changed 31
  units. They stay, marked unused.
- **The same edits can flip code that depends on the compiler's heap** (setup_one_ob_, tcmd_alien_; Q11): with the
  three typedefs tcmd_alien_ grew by 4 bytes, with the moved typedef setup_one_ob_ lost 16.
Check every header change with `tools/keep.py check --tree` before it reaches `src/`.

Files: `layout.py` (member offsets as Watcom computes them), `rename.py`, `names.csv`.
