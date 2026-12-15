# The inasm_ routines: evidence that the original used Watcom inline assembly

2026-12-15, round 8. Experiment by the supervisor in `build/inasm/`, site census by lane r8dot ([r8dot.md](r8dot.md)).
**Approved as D45 on 2026-12-15.** The text below is the evidence as proposed; see the addendum for the result.

## Finding

MDK contains six small fixed instruction sequences. They occur in 22 functions (19,048 B). **None of the 22 is
matched**, against about 63% of all eligible functions.

| Routine | Sites | Bytes | Evidence for the name |
|---|---:|---:|---|
| inasm_MAT_dot(Point3D *, Point3D *, float *) | 6 | 24 | Mac traceback symbol, PS1 symbol |
| inasm_MAT_planedist(Point3D *, Plane3D *, float *) | 7 | 29 | Mac traceback symbol |
| inasm_MAT_cross(Point3D *, Point3D *, Point3D *) | 12 | 50 | Mac traceback symbol |
| inasm_fistp(float) | 14 | 22 | Mac traceback symbol |
| 3x4 matrix times vector | 11 | 91 | only the family resemblance |
| the same without translation | 1 | 76 | only the family resemblance |

1. The names start with `inasm_`. On the Mac the named four sit together in DUMMY.CPP as ordinary functions, which is
   what a port does with x86 inline assembly.
2. Registers are the same at every site, also where the compiler had a shorter choice: 004094b3 copies EDX to EAX to
   pass the same pointer twice.
3. inasm_fistp goes through one global, 004d3a38 (mov, fld, fistp, mov). Elsewhere game code converts through
   `__CHP`. A conversion without `__CHP` occurs in exactly five game functions, all FALL3D_, all unmatched.
4. WCC386 emits the dot and planedist bytes from C in a separate function, but in 1,480 tested contexts never inside a
   caller with a local result. When the routine is declared as an opaque call, 425 of 425 surrounding instructions of
   cyl_bsp_coll_node_ and 300 of 300 of tinertia_alien_ line up (r8dot).
5. Below: with the routine declared inline, functions that resisted every earlier round become exact at once.

## Experiment

Each routine written as a Watcom `#pragma aux` with mnemonics and `parm [eax] [edx] [ebx]`
([experiment.h.txt](experiment.h.txt)). Scores from tools/bsearch_try.py, 0 = every byte equal with relocation
fields masked. The gate was not asked, so no STRICT claim: relocation targets and peers are unproven.

| Function | Bytes | Best without | With, unsearched | After at most 6 minutes of search |
|---|---:|---:|---:|---:|
| transformPoint_ | 100 | 239 | **0** | |
| mat3_mul_vec_ | 84 | 132 | **0** | |
| FALL3D_FadeToBlack_ | 152 | 225 | **0** | |
| FALL3D_Action_ | 1352 | 230 | **0** in a batch, 528 in place | **0** |
| FALL3D_FadeToWhite_ | 272 | 266 | 128 | **0** |
| cyl_bsp_coll_ | 660 | 818 | 161 | **0** (8 s) |
| tinertia_alien_ | 1032 | 1314 | 135 | **0** (74 s) |
| FALL3D_RenderAliens_ | 968 | 544 | 10 | 10 |
| FALL3D_RenderLandscape_ | 1166 | 2732 | 532 | 30 |
| project_point_ | 248 | 465 | 30 | 30 |
| cyl_bsp_coll_node_ | 1472 | 1925 | 1304 | 128 |
| los2mat_ | 384 | 1348 | 150 | 150 |
| STREAM_GetLookMatInStream_ | 308 | 1436 | 215 | 150 |

Seven functions, 3,652 B, are exact. Not yet tried: BSP_PlaceObjects_, camera_check_walls_, STREAM_AddLayer_,
STREAM_CreateCamera_, airstrike_camera_, anim_apply_matrix_track_, CalculateObjectTFBBOX_, set_test_camera_;
tmove_bullet_ was only compiled once, without structural work.

## Limits

- The original header text is lost. The pragma form is inferred from the registers, names and surrounding code.
- The two matrix routines have no surviving name. Their wrapper functions do.
- tinertia_alien_ and FadeToWhite_ hits still need natural spelling (D43).

## Addendum: result after approval (2026-12-15)

The PS1 symbol table also names `vecmult34` and `vecmult34_nt`, so all six names are original. Within a few hours
15 of the 22 functions became STRICT, all resistant in every earlier round:

transformPoint_, mat3_mul_vec_, project_point_, cyl_bsp_coll_, FALL3D_FadeToBlack_, FALL3D_FadeToWhite_,
FALL3D_Action_, FALL3D_RenderAliens_, los2mat_, tinertia_alien_, STREAM_AddLayer_, STREAM_CreateCamera_,
STREAM_GetLookMatInStream_, airstrike_camera_, anim_apply_matrix_track_.

What the rest of the C needed was ordinary: one swapped coordinate pair (RenderAliens), declaration orders, and
removal of temporaries that earlier drafts had added to imitate the routine. The cameras, the two normal builders and
the animation function came from lane r9ina ([r9ina.md](r9ina.md)).

Two side results:
- `project_point_` fixes the register declaration. The original saves ECX and uses it for the output pointer passed in
  EBX. That happens without a `modify` list and not with an empty one.
- `cyl_bsp_coll_` pins all 20 file variables of cyl_coll.c. Their order follows the documented rule (declaration
  count, then name hash) exactly, with the current names, if `inasm.h` is included after them.

Open: cyl_bsp_coll_node_ (best 128), FALL3D_RenderLandscape_ (30, six instructions), CalculateObjectTFBBOX_ (50),
set_test_camera_ (100, also blocked by the D44 boundary proposal), tmove_bullet_, camera_check_walls_, BSP_PlaceObjects_.
