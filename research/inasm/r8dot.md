# r8dot | The repeated three-pointer vector operations

**The six sites are best explained by calls to `inasm_MAT_dot(Point3D *, Point3D *, float *)`.** The third argument receives a single-precision result. Port symbols identify the routine and its arguments. The PC code behaves like a fixed-register inline expansion whose implementation is opaque to the surrounding optimizer. A Watcom `#pragma aux` definition fits the evidence. The spelling of the PC definition remains unknown.

**All four primary functions remain UNRESOLVED.** WCC386 emits all 24 bytes from ordinary C in a three-pointer wrapper. I could not get that expansion inside any of the four functions. I rebuilt full TUs and kept the experiments in `build/r8dot/<va>/`. I left `ready/` empty because the forms that reproduce the bytes in a separate function introduce a call at each required site. No assembly, pragma implementation, code replacement or gate claim.

## Identification

[ports.csv](ports.csv) pairs each Mac direct branch-and-link with a primary site by owner and ordinal. I checked the extracted PowerPC code hash against `research/mac/pef.json` and decoded the relative branches. The target at code offset `000701ac` has the traceback name `.inasm_MAT_dot__FP7Point3DP7Point3DPf`. All six calls agree with PC owner and count. The PS1 symbol data independently names `inasm_MAT_dot` at `800881f4`. The Mac name encodes parameters. A void return suffices to model the observed stores.

| MDKD3D site | Function | Mac BL | EAX input | EDX input | EBX output |
|---|---|---|---|---|---|
| 004094b3 | cyl_bsp_coll | 000500d8 | origdir | origdir | maxslidedot |
| 004097eb | cyl_bsp_coll_node | 00050568 | dir | node normal | PnRd |
| 004098d8 | cyl_bsp_coll_node | 00050754 | origdir | node normal | dot |
| 0045e9b5 | tinertia_alien | 00041d1c | collision normal | motion | local at EBP-2c |
| 0045eaa4 | tinertia_alien | 00041e44 | collision normal | motion | local at EBP-28 |
| 00462991 | tmove_bullet | 00046e54 | plane normal | velocity | normal_speed |

The Mac also has seven calls to `inasm_MAT_planedist` at `000702a8` and ten to `inasm_MAT_cross` at `00070210`. Two additional D3D crosses belong to `set_test_camera`. The matrix names are supported separately by `research/helpers/ps1_symbols.csv`. The port names are evidence for shared interfaces. They cannot establish PC code generation.

## Corpus and accepted C

[sites.csv](sites.csv) lists every occurrence, owner, primary counterpart, acceptance and proposed operands. Addresses are hexadecimal and ends exclusive. Acceptance refers to the primary in `recovery.json`, including for sibling rows. **None of the 17 primary owners was accepted.** I rechecked all mapped rows in both tables after the shared accepted set grew to 1,144 functions. The acceptance flags stayed unchanged at SHA-256 `63940ea0971618061f6f378c895e20046a384560f83b36bbbfb4d345c3417bb1`.

| Operation | D3D seed | Bytes | MDKD3D | MDK95 | MDK3DFX | Total |
|---|---|---:|---:|---:|---:|---:|
| dot | 004094b3 | 24 | 6 | 6 | 6 | 18 |
| planedist | 004096c9 | 29 | 7 | 7 | 7 | 21 |
| cross | 00412415 | 50 | 12 | 10 | 10 | 32 |
| vecmult34 | 0046dcd7 | 91 | 11 | 11 | 11 | 33 |
| vecmult34_nt | 0046dd3b | 76 | 1 | 1 | 1 | 3 |
| **Total** | | | **37** | **35** | **35** | **107** |

I scanned AUTO in each pinned image from every possible `D9 /0` memory start. Matching retained x87 operations and operand widths, masking addressing registers, displacements, address forms and ST indices. An independent literal scan gave **the same 107 starts**. Even the offsets and exchange indices were invariant. All 121 / 113 / 113 starts with three consecutive FLD-FMUL pairs were inside these spans. I found no additional decoded runs from FLD ending in three consecutive single-precision memory FSTPs under the scan limits.

The primary inventory and `research/tumap/functions.csv` supplied the owners. Each family start decoded on an instruction boundary with no overlapping HIGHLOW. Sibling owner bytes and mask locations agreed after masking direct call fields and HIGHLOW. The resulting site/owner set agrees with `research/helpers/sites.csv`. Operand labels use `research/helpers/roles.csv` and the earlier r8ali and r8bul investigations.

[controls.csv](controls.csv) gives **685** broader pattern windows, including add, subtract, scale, multiply-add, squared length, square root, dot, plane distance, cross and matrix rows. Counts were 225 / 238 / 222, of which 166 per image mapped to accepted primary functions. The explicit three squared differences pattern gave zero. These controls can overlap and include unrelated arithmetic. Sixteen MDK95 add windows have only a frame owner at `0046daac` and unknown primary acceptance. Inferred mappings are flagged.

[counts.csv](counts.csv) gives every pattern and count. The tokens `l m a s r S` represent single-precision memory FLD, FMUL, FADD, FSUB, FSUBR, FSTP. `u H + - ~ X q` denote register FMUL, FMULP, FADDP, FSUBP, FSUBRP, FXCH, FSQRT. The scan stops on an unrecognized or non-x87 operation, three stores or 52 instructions. Rescheduled arithmetic can fall outside these patterns.

[accepted.csv](accepted.csv) records 36 accepted functions in 21 TUs and their source ranges. I recompiled with the project compiler and verified all 166 primary control windows at their offsets with fixup fields masked. The fast search input path initially shifted a `tr_alcmd` window by one byte. Rebuilding the original files with `cc.compile_one` resolved that discrepancy.

- `src/include/plane.h` lines 6-7 supplies DOT and DIST, used in `src/share/findhit.c` lines 20-22 and `src/main/interbsp.c` line 66. The conventional dot adds the first two products early. The repeated helper loads all three before reducing.
- `src/share/xform3d.c` lines 60-63 and 120 onward use direct row expressions in `matmult` and `matmult3x3`. Each row has its own output store.
- `src/main/drawbsp.c` lines 597-600 uses DIFFERENCE, CROSS_PRODUCT and LENGTH_SQUARED. `src/main/chunks.c` lines 585-587 stores individual cross components. The repeated cross delays all three stores.
- `src/main/chunks.c` lines 893-901 has subtract, scale and add operations. `src/main/tr_alops.c` lines 415 and 423 uses PROJECT. None supplies the five repeated instruction streams. There is no reason to replace the shared DOT or DIST macros.

## What WCC386 can produce

The base profile was Watcom 11.0 `wcc386 -zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`. This C reproduces the exact dot body with independent pointer parameters.

```c
static void mat_dot(Point3D *a, Point3D *b, float *r)
{
    float x = a->x * b->x;
    float y = a->y * b->y;
    float z = a->z * b->z;
    *r = (y + x) + z;
}
```

The x87 stack after the products is Z, Y, X from the top. `fxch st(1)`, `faddp st(2)` and `faddp st(1)` precede `fstp [ebx]`. For plane distance the second pointer is a plane. Use A, B and C for its components and `(z + x) + (y + b->D)`. The extra FADD of D and second FXCH change the reduction order. A merged consumer may lose the PC's intervening float rounding.

[probes.csv](probes.csv) includes disassembly for 1,480 contexts. The tests covered macros, `static __inline`, `__inline`, ordinary static and external definitions in the same TU, struct and float pointers, argument and product orders, direct expressions, value helpers, a temporary struct, float, register float and double temporaries.

| Context | Trials | Masked shape | Literal body |
|---|---:|---:|---:|
| dot, three incoming pointers | 370 | 114 | 60 |
| dot, local output passed on by address | 370 | 0 | 0 |
| dot, same global twice and global output | 370 | 0 | 0 |
| plane distance, three incoming pointers | 185 | 51 | 21 |
| plane distance, local output | 185 | 0 | 0 |

All literal dot wrappers reserved 8, 12, 16 or 24 bytes of stack. All literal plane wrappers reserved 12. In the local case WCC can interleave LEA and store directly into the frame. In the self-dot case WCC can square ST(0) and address globals directly. At `004094b3` the PC explicitly copies EDX to EAX, then loads and multiplies through the two pointers even though both designate `origdir`. This is stronger evidence for an opaque boundary than FXCH alone.

## Full translation units and the call boundary

[seeds.csv](seeds.csv) identifies the newest eligible file per VA at test time by path and SHA-256. [callers.csv](callers.csv) covers 412 builds, 103 per function. These include two baselines, 95 C variants and six declaration-only call controls per function. [context_probe.csv](context_probe.csv) adds 60 trials including adjusted initialization order, a separate collision time and volatile pointees. No target function contained a literal dot or plane-distance body. `tmove_bullet` could produce both masked shapes, with different operands.

| Primary | Oracle bytes | Seed bytes | Staged static inline bytes | Ordinary static bytes | Calls in ordinary static case |
|---|---:|---:|---:|---:|---:|
| 004093e0 | 660 | 660 | 644 | 640 | 1 |
| 00409680 | 1472 | 1476 | 1540 | 1388 | 4 |
| 0045e810 | 1032 | 1000 | 1016 | 988 | 2 |
| 00462708 | 1964 | 1964 | 2028 | 1928 | 2 |

For each VA, `000.c` is the seed text, `001.c` the cleaned baseline, `002.c` the macro, `021.c` the staged inline and `059.c` the static function variant. [out_of_line.csv](out_of_line.csv) verifies **all six separate definitions** in the latter contain the literal body, each with a 12-byte frame. The callers have nine real E8 calls. Reversing the products in `0045e810/029.c` improved the search score from 1411 to 1120 but increased differing bytes from 599 to 832 and missed both bodies. The scores are exploratory.

**Seed hazard.** In `00409680-9206db/best.c` the first `eflags |= 1` reads an uninitialized local and `eflags = 0` then discards that bit. The cleaned tests initialize before the first condition. Restoring a separate `float t` for collision time also recovers the 0x58 frame in the call control. The original seed and shared search were left alone.

### Why test ordinary calls?

If the optimizer sees an opaque three-pointer operation, the code on both sides should resemble an ordinary call with the same argument order. [call_controls.csv](call_controls.csv) and [abi.csv](abi.csv) cover the six parameter orders. `abr` means first input, second input, result. I used typed plane fields where a normal occupies the first three floats. Declaration-only controls are diagnostics and cannot link as delivered.

[intervals.csv](intervals.csv) tests the complete caller through RET. Each helper or corresponding call is treated as one label and excluded from the count. I compared instructions by position with fixup and direct call fields ignored, branch mnemonic and destination instruction index retained. The final column allows one consistent one-to-one mapping of negative EBP offsets across the whole function. The frame sizes agree in these four controls. No bytes were inserted into object code.

| Function | Helper sites | PC / control instructions outside sites | Same positions before slot mapping | After mapping |
|---|---:|---:|---:|---:|
| cyl_bsp_coll | 1 | 170 / 170 | 164 | 164 |
| cyl_bsp_coll_node | 4 | 425 / 425 | 392 | 425 |
| tinertia_alien | 2 | 300 / 300 | 273 | 300 |
| tmove_bullet | 2 | 602 / 604 | 124 | 134 |

All 46 branches in the node and 19 in the alien align under those rules. For `cyl_bsp_coll` I used the r8bul setup order as a starting point, copied the cylinder before setting `slid` and initialized the callback before the dot. Six scheduling differences remain. In `tmove_bullet` the two extra instructions make the positional count sensitive to drift. Locally, 90 instructions before and 134 after the dot agree with a per-site slot mapping and branch destinations ignored. Each scratch `outside.c` and `comparison.txt` records the whole-function control. These are structural comparisons only. Relocation targets, byte extents and actual helper expansion remain unproved.

## How strong is the pragma hypothesis?

**For.** The five operations share an invariant EAX, EDX, EBX interface, including local outputs and aliased inputs. Even the mask that permits unrelated displacements found no altered version. The ports name a family of `inasm_MAT_*` functions. Call controls recover the surrounding code exceptionally well in two owners. The prior [helper investigation](../../research/helpers/REPORT.md) also found the matrix sequences inside thin wrappers without the extra temporary space required by its closest C probes.

**Limits.** The ordinary Watcom register convention already explains the three registers, and WCC itself emits every instruction of the dot and plane bodies in isolation. [headers.csv](headers.csv) covers 3,714 source and header files under Watcom 11.0 H, SAMPLES and SRC. No `inasm_MAT_` name or whole-word FXCH appeared. `H/MMINTRIN.H` lines 148-170 shows the compiler's fixed-parameter auxiliary routine mechanism for MMX. It supplies no matching vector implementation. No surviving PC definition was identified. The project can treat the interface as well supported while keeping the implementation undecided.

## Reproduction

Run `python -B build/r8dot/<script>.py` from the repository root in order with `MDK_SCRATCH=build/r8dot`. The scripts are `census`, `accepted`, `probe`, `callers`, `abi`, `intervals`, `context_probe` and `evidence`. They use local project readers and compiler interfaces. The caller run reselects the newest seeds, so compare [seeds.csv](seeds.csv) before rerunning against a live search. The scanner derives the five signatures from the pinned primary image. No candidate supplied expected bytes.

