# What survived of the two tests in tcmd_alien

**Finding - original construct unresolved. Keep D25 provisional.** The PC and Mac independently support evaluating the mode against zero in 186. Only the PC family retains a comparison of the delta in 56. No second source identifies either predicate, a lost action, or a particular macro. The PS1 gap in 56 lies inside the death path. Moving it up to explain the earlier compare would put it on the wrong side of three live operations. The gap in 186 is well placed, but two nested scopes extend over the **live** speed assignment.

There is a concrete ambiguity even under full-function, peer and line-spacing constraints. `span_macro`, `span_empty`, `span_inv` and `span_discard` all pass. They model an erased diagnostic body, empty tests, reversed tests and discarded comparisons respectively. None is a source identification. No canonical change or commit was made.

## Ranked explanations

The ranks express judgment about the history, separate from the byte results below.

### Case 186

1. **186 - a mode test left from choosing how to obtain speed.** Best supported at the level of a test with no remaining observable effect. PC and PPC agree on the byte, comparison and unconditional speed load. PS1 retains the byte position and scopes around that load. An abandoned alternative or conditionally compiled calculation would fit. Against a specific reconstruction, neither a second calculation nor a branch survives. A guard around the live assignment, or identical live assignments in both arms, gives a branch on PC in the tested layouts. Even the sense of the condition is unknown.
2. **186 - an erased diagnostic inside a surviving condition.** Four available source lines and the actual omissions in cases 77 and 89 make this plausible. A four-line `if` containing a disabled print passes. But a simple block closing on 1526 does not explain the two scopes covering 1527. There is no matching message or diagnostic reference, and real logging survives elsewhere on both PC and Mac.
3. **186 - standalone expression, null statement or trivial loop.** `ival != 0;` and `if (ival);` work. An unused comparison offers no explanation for the scopes or the mode's purpose. A bare `ival;` removes the compare. The loop controls fare worse under peer checks.

### Case 56

1. **56 - a PC-side vestigial sign or zero test at operand read.** A signed adjustment could once have distinguished loss from gain. The sign extension is real on all three platforms. The sign predicate is speculative. Equality and the inverse inequality pass just as well, and neither other port needs any test here. A compact null conditional and a discarded comparison are indistinguishable by this evidence.
2. **56 - an erased diagnostic body on PC.** This works if folded into the read line, a macro expansion, or source that differs between ports. There is no separate PS1 line between read and threshold, no matching string, and no other confirmed game hit in the PC survey suggesting a widespread idiom. A three-line diagnostic on 1272-1274 could concern death, but would not account for the observed placement.
3. **56 - loop, jump or compiler accident.** A jump to the immediately following label passes, but has no positive source witness. The same source without a test loses the compare. The compiler does not need it for sign extension or the HP calculation.

A fully disabled `assert(condition)` or `DPRINTF(condition)` on its own is specifically disfavored in **both** cases. The preprocessor erases the condition too. A separate outer test is a materially different hypothesis.

## Verified PC evidence

[ports.json](ports.json), [pc.csv](pc.csv) and [scope.json](scope.json) reproduce the deadtests results byte for byte. The primary table at `00440d4c` indexes opcode minus one.

* 56 starts at `004422be`. The signed short becomes a dword local. After advancing two bytes, `004422d1` emits `83 7d e8 00`. MOV preserves flags, then `004422d8` compares HP to 65000 and kills them.
* 186 starts at `0044323b`. After the unsigned byte and scalar, `00443263` emits `83 bd 78 ff ff ff 00`. The arithmetic takes speed from +34 hex. Jump through `0044328a` and `0045a168` to `00440ccd`. INC preserves carry, then XOR at `00440cd9` replaces it. No flag reader intervenes.

The bounded CMP/TEST scan of MDKD3D yielded 28 candidates in 11,046 starts. Twenty are embedded data, five are runtime code, one remains unknown at `00484ad0`, and the two confirmed game paths are these sites. No additional confirmed hit can be paired with another gap in TR_ALCMD or a neighboring unit. MDK95 and MDK3DFX repeat the pair. They are related builds. The scan stops on calls, conditional jumps and unsupported instructions, follows direct jumps and checks up to 100 instructions. This negative result is limited to that pattern. See [the prior scan method](../deadtests/REPORT.md).

## PS1 lines and controls for missing diagnostics

[survey.py](survey.py) re-parses the hash-checked MAIN.SYM. For each .CPP function it keeps events from the same unit, source path, function address range and source line bounds. Adjacent **distinct sorted** lines L and R have R minus L minus one missing lines. This avoids treating reordered code as a gap. It excludes inter-function spaces and header events. Missing means no separate recorded event. Optimization, blank lines, braces, macro calls and port differences are all possible.

| Source | Functions | Events | Intervals | Exactly 3 | Exactly 4 | At least 3 |
|---|---:|---:|---:|---:|---:|---:|
| TR_ALCMD.CPP | 37 | 3016 | 2970 | 166 | 81 | 446 |
| tcmd_alien alone | 1 | 2195 | 2190 | 123 | 61 | 347 |
| TR_ALOPS.CPP | 42 | 929 | 801 | 51 | 35 | 174 |
| TR_ALIEN.CPP | 45 | 1300 | 1090 | 75 | 56 | 245 |
| SETUPOB.CPP | 3 | 90 | 73 | 6 | 3 | 16 |

[Counts](counts.json), [all intervals](gaps.csv), [function coverage](functions.csv) and [events, dispatch neighborhoods and scope calibration](lines.json) retain the detail. The interpreter is a subset of TR_ALCMD. The SYM and disc revisions differ. For code references I used the local +180 decimal shift from [the PS1 study](../ps1/REPORT.md), restricted to functions with `jr $ra` at predicted end minus eight. This gives 37/37, 42/42, 31/45 and 3/3 for the four units respectively. The interpreter also matches frame size, epilogue, table slots and neighboring line starts. These checks support local alignment only.

**56.** Disc `80045954` on line 1268 reads and sign-extends the delta and advances. Line 1269 loads HP and implements HP below 65000, 1270 stores the sum, 1271 tests updated HP. Missing 1272-1274 precede line 1275, a jump to `8004993c` with HP cleared in its delay slot. The shared tail calls `80036600`, consistent with `destroy_alien1`, then exits. Five more lines lack events before 1281. There are zero block starts in this handler. No free intervening line separates 1268 and 1269.

**186.** Disc `80045e64` on 1521 skips the byte without loading it. Line 1522 calls the scalar reader. Missing 1523-1526 precede 1527 at `80045e7c`, a speed load and stack copy. Missing 1528-1529 precede 1530 fixed-point math and 1531 exit with a delay-slot store. Three more lines separate it from 1535. Nearby 1501 to 1505, 1506 to 1510, 1511 to 1515 and 1516 to 1521 already give gaps of 3, 3, 3 and 4.

**Block inference.** Of 34 starts in 186, blocks 778 and 779 are parent and child with identical code range `[80045e7c,80045e88)`, raw relative lines 655-660 and 656-660. Their children 780 and 781 have relative line 659. No named local is attached to these four. To calibrate the convention I compared same-start, single-source-line blocks to unambiguous events. In 1,366 of 2,119 records the event is `869 + relative - 1`. The mode remains minus one after deduplicating by address, event and difference (489 triples). In particular `868+659=1527` and `868+662=1530`. This favors **1523-1528 and 1524-1528** over simply adding 869. Both conventions include the speed copy. Ten nested pairs in this function have identical nonempty extents, consecutive starting lines and a common later ending line. Compiler-generated C++ scopes and reordered events preclude reading these as literal braces.

**Cross-checks against actual diagnostics.** [crosscheck.json](crosscheck.json) follows the PC table and checks relocated printable strings and direct `debug_error` calls up to the next physical case entry, excluding inventory switch data. [references.json](references.json) records PS1 JAL sites and candidate strings from LUI plus ADDIU within eight instructions, with adjacent missing-line counts. [symbols.json](symbols.json) includes the neighboring disassembly. Pairing upper and lower halves is heuristic. Addresses on the same line can include delay slots or shared code.

* Case 77 has **27** missing lines from 3446 to 3472. PS1 advances over a byte, calls `CmdGetStr` and exits. PC formats position and script text at reference `00450a07` and conditionally calls `0040a2d0` at `00450a28`. The demo also logs script text.
* Case 89 has **10** missing from 1362 to 1371, precisely between the apparent lookup and the mode mask 0x80. PC has a live `debug_enabled && !sample` path, a missing-sound format reference at `00442634` and call at `0044264e`. Neither this format nor 77's was found in the PS1 executable. These are positive analogies for port-specific omissions. Neither leaves a dead PC compare.
* Case 29 keeps `CreateChain %s not found` on both sides, with the PC call at `00447d81` and PS1 format and log on 2097-2098. The PS1 default format follows five missing lines on 5696, with a call on 5697. In TR_ALIEN, `Bones tooth not found` is live on 3131 after four missing lines. TR_ALOPS has `No Aliens` on 1807 after one. SETUPOB has `Overflowed enemy table` on 162 after one. Of ten direct calls to the inferred `debug_error` at `800733c8` in the covered functions, only 3131 immediately follows a gap of at least three. The routine forwards its argument to likely printf with format `de %s ` and newline. No candidate string or diagnostic call at either target.



## August 1996 demo

[demo.json](demo.json) gives both branch paths instruction by instruction, every byte value's dispatch target, the full common body, logger, strings, candidate predecessors and call windows. Addresses here are LE linear addresses after fixups. [demo2](../demo2/REPORT.md) favors Watcom 10.6 `-bt=dos -mf -s -5r -d2 -of -fpi87` among tied profiles. Its correspondence for `00047f6c` is medium confidence. The actual fetch, opcode comparisons, shared diagnostics and callees corroborate the identification.

**Neither numeric handler exists.** The decode covers the frame through RET at `0004df3c` with no skipped bytes. The cursor is advanced at `47ff0`, AL loaded at `47ff8` after clearing EAX, and the opcode stored in `[ebp-b0h]`. Evaluating only the unsigned dispatch decisions from `48000` for all 256 values gives 94 distinct destinations. There are 94 nondefault values including the terminator, with 47 and 48 sharing one destination. The other 162 reach `4ded1`. For 56 the last equality check is against 54, then `4831b` jumps there. For 186 the below-240 branch goes to `480cb` and jumps there. No case-specific operand fetch, live condition or print exists for either.

The shared body at `4ded1` computes advanced cursor minus `[e23d8]`, pushes that offset, the opcode, `888c8` (`Unknown command opcode %d %lx`, relocation `4dee6`) and destination `[ebp-2c4h]`. It calls sprintf at `4def2`, drops 16 argument bytes, passes that buffer to `15690` at `4df00`, zeroes dwords +f4 and +12c hex on the object, then jumps to `4df33` to restore registers and return. The receiver has the pattern of opening `debug.err` in `at` mode, skipping a null stream, writing with `%s\n`, closing, then incrementing `[80474]`. Library roles here are inferred from arguments and control flow.

The scan includes raw and relocation-based strings for %d variants, alien, cmd, op, debug, assert and error. The interpreter has five printable pointer references, including the short `%s_%d` in 74 and `bolt` in 61. The other three are two `Enemy %s not found` references and the default format. All four direct `debug_error` calls are accounted for at `4b327` (29), `4d7a8` (77, script-supplied text), `4dc92` (86) and `4df00` (default). There are four direct sprintf sites (29, 74, 86, default) and 58 calls to the distinct `gosub_error` helper at `47b20`. No direct call to the logger's stream writer was found in the interpreter.

**Possible renumbering.** Case 16 at `48c64` zero-extends the short into HP, checks zero and calls `33684` on zero. It does not add a signed delta. Other word-memory instructions occur in 8, 14, 87 and 57. No MOVSX word load or immediate 65000/64999 was found. All three FDIV-family sites belong to 61. None gives a clear predecessor of the mode/stride calculation. This search cannot exclude a helper or substantially different algorithm.

## Mac and symbol evidence

The update's relocated slot +4c3c selects +1bfa4. The only nearby `bl` is the scalar conversion at +1bfb0 followed by a NOP at +1bfb4 **before** `cmpwi r24,0` at +1bfbc. After the compare come `addi r28,r28,4`, `lfs` from +34 hex, `lfd` of 30.0, `fmul`, `fdiv`, `frsp`, `stfs` to +e0 and an unconditional `b` at +1bfdc to +1a754. There `cmplwi r28,0` overwrites CR0. No condition reader, branch to the next statement, call or NOP intervenes. A call eliminated before emission would leave no necessary trace. The CD sequence is four bytes earlier. In 56, +1b548 reads and sign-extends the short. Both integer comparisons use HP. See [both PEF traces](ports.json).

[names.py](names.py) compares traceback names and PS1 records with the accepted PC ledger after removing PS1 parameter suffixes and trailing underscores and folding case. This only tests names. A missing match cannot establish absence of code under another label.

* Among 889 update tracebacks are `debug_error` +12390, `show_error` +123fc, `debug_init` +12468 and `debug_finit` +12490 (both just `blr`), and `debug_fatal` +125e4. The last three lack same-name accepted PC functions. The imports include DebugStr and DSpSetDebugMode. In each PEF, scanning relative direct BLs in the interpreter finds nine to `debug_error`, 235 to `gosub_error`, and none to the other matched traceback names. The two Mac builds are related evidence.
* PS1 has `debug_error` and `debug_fatal` in DUMMY.CPP, an eight-byte `DEBUGGO` in FALL_3D.CPP, `CEDEBUG` as an int in unit 11 and AssertString, AssertChar and AssertLine as data in unit 39. There is no matching DPRINTF, debug_printf or ShowMessage routine in these records. The accepted PC `debug_error` is live at `0040a2d0`. Neither `DEBUGGO` nor `debug_fatal` has a same-name ledger entry.
* [Header and port search](headers.json) includes 76 own header/include files, 129 Godot files including the opcode document, three recomp source/header files and 1,979 SDL files. It checks debug, printf-style diagnostic names such as DPRINTF, dbg, assert, trace, ShowMessage, and related logging names. Own hits include `src/include/mdk.h` declaring `debug_error`, `config.h` declaring `debug_enabled` and `menu.h` declaring `showMessage`. No matching macro definition in these headers or first-party port sources. All 642 matched SDL definition lines were under `third_party/`. Non-vendored SDL has an NDEBUG guard in Renderer.h. Godot `docs/script_opcodes.md` lines 64 and 193 and SDL `src/formats/scripts/ScriptOpcodes.g.cpp` lines 60 and 189 label 56 and 186 `add_health` and `anim_fps_from_speed`. These reconstructed names and descriptions add no independent source witness.

## Watcom controls and proof boundary

[trials.csv](trials.csv) records all 62 runs, including baselines and repeats. [controls.json](controls.json), [shape.json](shape.json) and [span.json](span.json) include exact substitutions, macro definitions, build stamps, next six instructions, per-function statuses and data checks. Run names below refer to these files. The tests cover the requested forms and several negative controls. They cannot exhaust equivalent C spellings.

Each compile uses the full `src/main/tr_alcmd.c` TU with Watcom 11.0 wcc386 `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi -d2` (base-d2). The unedited source and ledger hash agree. `gate.GateComparison` uses the pinned oracle, existing context and accepted data map. The two local windows are the original 14 and 13 bytes beginning at the compare VAs, located after the original operand-read sequences. A matching CMP followed by a branch fails this local check. A local match alone says nothing about the rest of the function.

**44** runs match both windows. **33** have a STRICT interpreter. **32** pass everything including the baseline and repeats. Every full pass has 103,868 STRICT bytes for `tcmd_alien_`, 1,678 resolved fields, zero missing, all 26 peers STRICT and equal to the ledger, and unchanged recorded data obligations. This proves per-function identity across the TU, without claiming physical OMF or image identity. Raw DIFF is treated as UNRESOLVED. RELOC_NORMALIZED peers never count as matched. No behavioral equivalence is inferred from a failed check.

| Control at both sites unless specified | Local result | Full pass |
|---|---|---|
| `if (c) {}`, `if (c);`, `if (c) { (void)0; }` | both same | yes |
| `if (c) DPRINTF(c);` with empty NDEBUG definition or `do {} while (0)` | both same | yes |
| `assert(c);` under NDEBUG, erased print alone, empty do macro alone, both removed | neither CMP | no |
| `if (c) assert(0);` with actual Watcom header | both same | no |
| Same with local NDEBUG definition `((void)0)` | both same | yes |
| Four-line erased print block at both sites, original surrounding layout | both same | no |
| `c ? (void)0 : (void)0`, `while (c) {}` | branches at both | no |
| `while (c) break;`, `do { if (c) break; } while (0);` | both same | no |
| `if (c) {} else {}`, jump to next label | both same | yes |
| Equality to zero at both, or `operand >= 0` and `!ival` | both same | yes |
| `operand < 0;` and `ival != 0;` | both same | yes |
| `operand < 0;` and `ival;` | only 56 | no |

The actual `C:\tools\watcom-11.0\h\assert.h` defines `assert(__ignore)` as `((void)0)` under NDEBUG. Adding the same header even to empty braces (`assert_control`) also fails. This prevents blaming the assertion syntax for the difference. `multi_repeat` reproduces the four-line failure, while changing only 186 to the multiline form passes. In `shape_do` the interpreter passes but `move_home_stuck_fix_` differs and data checks fail. Source presentation can affect the wider result. The mechanism behind these nonlocal differences remains open.

**Line-spacing experiment.** `shape_` trials model spacing through the active lines. The stricter `span_` set also enforces 13 lines from 1268 to 1281 and 14 from 1521 to 1535, with every listed live statement at its relative offset. They deliberately put read, advance and test together on 1268, leaving three blank slots *after* the HP test. In 186, `span_macro` uses four lines for the condition, opening brace, disabled print and closing brace. `span_both` uses a single-line conditional print plus whitespace. `span_printscope` and `span_scopes` place two nested blocks over the speed copy with starts at relative 1523 and 1524 and both ends at 1528. These artificial layouts pass, as do `span_loop` (empty do macro body), `span_empty`, `span_inv`, `span_discard` and `span_bodyonly`. `span_assert` fails globally and `span_test` guarding the speed copy adds a branch. **Nine of eleven** pass. These PC controls test relative spacing with padding. They cannot establish GCC debug events or prove that two syntax blocks really existed. Neither source text nor a PS1 compiler round trip was available.

## Reproduction and next evidence

Run from the repository root. All decoding is static. No demo, Mac or PS1 code was run. The scripts use isolated Python, adding explicit project and installed dependency paths. Compiler scratch and generated sources stay in `build/deadroot/`. The evidence script reuses the prior two read-only analysis scripts with output paths redirected into this lane.

```powershell
python -I -B research/deadroot/evidence.py
python -I -B research/deadroot/survey.py
python -I -B research/deadroot/names.py
python -I -B research/deadroot/crosscheck.py
python -I -B research/deadroot/controls.py
python -I -B research/deadroot/controls.py shape
python -I -B research/deadroot/controls.py span
python -I -B research/deadroot/summary.py
```

Most useful next evidence would be a build **after** the introduction of both opcodes with live branching or original source/listing records. Check the handler operands and dispatch before treating a diagnostic string as relevant. For 186, the discriminating question is whether any mode selects another speed source. For 56, look between the signed read and the 65000 threshold. Without that evidence even a correct comparison to zero does not select a source operator.


