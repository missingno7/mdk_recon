# Lemmings for Windows 95 decompilation: what transfers to MDK

Source: https://github.com/NitrosGits/Lemmings-For-Windows-95 at ad29aa806811dca6cb3716a4f167ad52f6043ac6
(2026-11-09). Read-only clone in refs/external/lemmings95.

**Their result:** MSVC 2.2 `/Ox`, 696/696 functions byte-identical *per function* (`build.py --funcs`). The
linked files are not identical: headers, imports and some relocations still differ, and their proof level is
below our STRICT. The compiler is different from ours (VC 2.2 C2.EXE vs Watcom 11.0 WCC386), so the specific
facts don't transfer. The methods do.

## Transferable

1. **Debugging the compiler itself** (tools/msvc/c2dbg, docs/C2_REGALLOC.md). They ran C2.EXE under winedbg:
   - breakpoints on the allocator driver, one call per function;
   - dumped every colouring decision, node degrees and neighbours;
   - decoded simplify and select order;
   - built simplify_model.py, which reproduces the traced colours, so graph changes can be tried before looking
     for source.

   This closed functions blind search could not (CopyChanged). For us, research/regalloc1 has an exact model
   but needs the compiler IR as input, which is why prediction from C is only 18% (regmatch1). Tracing
   WCC386.EXE (native Win32) while it compiles a variant would give the real conflict graph, savings and ties
   directly.
2. **semdiff** (tools/msvc/semdiff.py): a register-blind instruction diff. What still differs (field offset,
   immediate, global) is a probable source *bug*, not allocation. One "3-byte near miss" was a wrong RECT field.
   That's cheap to run over our 167 unmatched functions.
3. **asmshapes** (tools/msvc/asmshapes.py): compile every combination of a construct spec and group the
   results by the exact instruction shape our compiler emits between two markers. That shows whether the
   original's shape is reachable at all, and from which construct family. It fits our "structural" residue
   (48 of 58 near misses, per permtool3).
4. **Per-function optimisation mode** (optmode.py): a few originals are size-mode functions inside a speed
   build. Signs: a missing schedule reorder, an unused push/pop. flags1 tested per-TU only. Watcom has
   per-function pragmas worth probing on the stubborn functions.
5. **Statement-order × lifetime search** (lifetimes.py, stmtmove.py, runperm.py): copy temporaries, swaps,
   hoisting a call into a temporary, moving initialised declarations. We already have most of this in permuter
   v3/v4.
6. **Process:** one handoff document per remaining function, with the exact diff, the mechanism category and
   what was tried. Ours are spread across blockers1 and lane reports.

## Not adopted (conflicts with our authenticity rules)

The padding and numbering-shift family (padshift, numshift, topsweep, hdrsweep, inlinepad, invis): unused
externs, dummy locals or invisible statements inserted to shift symbol ids or hash buckets until the allocator
ties break the right way. That is steering without evidence. AGENTS.md and the D25a precedent allow a construct
only when evidence supports it.

**Their own note** is worth keeping as a *diagnostic*: if a dummy local fixes a function, the original probably
has another *used* variable. So dummy pads may be used to localise a tie in scratch, never in canonical source.
