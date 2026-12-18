# Completion roadmap (living document)

Goal: a reproducible, byte-identical rebuild of MDKD3D.EXE from readable, maintainable, historically plausible source.
Numbers come from a fresh `tools/verify.py --objcert` and `tools/status.py` on 2026-12-18 (HEAD 7879c0a, then the commits below).
Rewrite this file when a number changes; history is in git.

## Where it stands

| Level | Today | Complete means |
|---|---|---|
| 1. Functions STRICT | 1,241 of 1,268 game functions (503,017 of 524,240 B, 96.0 %) | 1,268 |
| 2. References and bindings proven | 1,148 closed; 93 STRICT pending a binding (160,879 B) on 69 targets | 0 pending |
| 3. Objects | 21 OBJECT_STRICT of 112 units | every unit |
| 4. Segments and sections | 3 SEGMENT_STRICT; 1 of 4 file-backed sections (.idata, 3,584 B) | AUTO, DGROUP, .idata, .reloc and the headers |
| 5. Whole executable | never linked from today's source as a whole (lane image2 is building the first link) | equal file |
| 6. Source authenticity | 25 functions use the original's 12 inline routines (D45, D49); 0 masked classes counted | reviewed |
| 7. Clean-build reproducibility | verify rebuilds all 117 units fresh; WC11 runs from a 42-byte private path (D42) | one command from a clean checkout |

Runtime library: 306 entries STRICT (37,983 B, 153 members), 3 RELOC_NORMALIZED (262 B: three stricmp wrappers at 004793e0, atoi/atol at 004793f3,
and the _WinMain@16 field at 0047c380 without an independent target; D37). Import thunks: 109 verified (654 B).

## What separates this from a complete executable

1. **Code that no unit holds (about 1,300 B, 10 functions).** Nine functions that nothing calls sit between units, and a 5-byte jump stub. A
   whole-image link misses them, which shifts every later function. Lane `dead`. They also need a decision on how the gate proves the extent of a
   function nobody calls.
2. **Open functions in units (about 19,000 B).** Eight hard C functions (17,040 B), set_test_camera_ (672), the processor-detection pair and
   timer_now_ (785, probably inline assembly of the D49 kind; lane `inasm50`), three movie entries (86, D46). Fresh blind drafts are running
   (`tools/blind.py`): parse_command_line_ closed this way.
3. **Held by rule, code ready (660 B + WinMain).** ENDLEV_PlacePolys_ (shared return inside another function), init_direct_input_ (SDK data
   validator), WinMain (patched oracle; owner decided code-equivalent). Lane `held2` prepares the decisions.
4. **Bindings (160,879 B pending on 69 targets).** By sole-blocked bytes: object BSS placements 122,667 B (tr_alcmd.c's _BSS alone 103,868 for
   one reader), data identities 23,304, open functions 5,628. A complete link that reproduces DGROUP and .bss would prove placements for all
   readers at once, so this waits for level 5 evidence rather than one D39 case at a time.
5. **Layout: objects, segments, sections, headers, .reloc.** Unknown in bytes until the first whole link (lane `image2`). Known parts: link order
   derivation (D34, order.json, corrected 2026-12-17), .idata exact, BEGTEXT/_NULL/CONST2 segments exact.

## Dependencies and unlocks

- The whole link (5) needs every function present (1, 2) to stop shifting addresses, but its map already isolates per-symbol content and position,
  so it does not wait for them.
- Section equality of DGROUP and .bss settles most of (4) at once: every BSS placement and data identity becomes a fact of the map, not of readers.
- Each open function in a unit with pending readers closes them too: DAMP_ControlSnowBoard_ (3,184 B of readers), set_test_camera_ (1,260),
  set_palette_range_ (1,184).

## Lanes running (2026-12-18)

| Lane | Question | Brief |
|---|---|---|
| fresh | blind fresh draft, 30 counted tries, then search from the first try and the best text, for 9 open C functions | build/blind/fresh/BRIEF.md |
| image2 | first whole link from today's source; every differing byte by section and cause | build/lanes2/image2.md |
| dead | units, names and natural C for the 10 functions in no unit | build/lanes2/dead.md |
| inasm50 | are timer_now_ and the processor pair original inline assembly | build/lanes2/inasm50.md |
| held2 | decisions for ENDLEV_PlacePolys_, init_direct_input_, WinMain | build/lanes2/held2.md |
| bench2 | our search against matchkit on the same past fixes, same time | build/lanes2/bench2.md |

## Results by function (which start closed it)

| Function | Bytes | Before | Start that closed it |
|---|---:|---|---|
| parse_command_line_ | 92 | 2 B off for weeks, many bodies | fresh blind draft, try 9 of 30, no search |
