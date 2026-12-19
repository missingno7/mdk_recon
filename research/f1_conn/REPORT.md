# f1_conn | check_connect (0041c550, 3444 bytes) | near, not exact

Owner file: **src/main/traverse.c** (the function lies between calc_camera 004174d0 and traversal_action 0041d4d8, both
traverse.c; `tr_alops.c` only declares and calls it; the catalog entry is the binding made by a caller there).

## Result

No exact body. `candidates/f1_conn/near/0041c550.c` is today's traverse.c (4333 lines kept, 58 neighbours STRICT in
`tools/try.py`) with a body written from the evidence: score **862**, 3451 bytes, frame 0xa4. It is the documented best,
now on today's source (rebase needed only the names; no declaration or header differs), in the form the PS1 symbols and
the demo give. What is new is that the residue is now a single, exactly stated fact about the compiler's input:

> **The original has 148 register conflicts where our body has 147: one more single-block conflict, and the same 180
> temporary names.** With that one conflict added, a replay of the allocator gives all 36 predicate registers, all 39
> stack homes and all 8 `imul` registers of the original.

## How the code decides (slot table: `slots.csv`, 39 homes, each with one value)

- Each of the 18 spans has two XORs; each XOR has an end predicate E and a start predicate S, both 0/1 temporaries set
  in two blocks. E can only live in EDI (EAX dies in `fnstsw ax`), S in EAX or EDI. Whichever of the two the allocator
  visits first gets the register, the other gets a home: E first gives `xor edi,[S]`, S first gives `xor eax,[E]`.
  The "mixed S/E pattern" is therefore 36 bits of visiting order, not 36 different source texts.
- All 72 predicates have the same savings (60 + 1461 = 1521). Watcom 11 sorts conflicts with an unstable Shell sort
  (gaps from the list length), so their order is a function of the list length and of every position in the list.
- Conflict list = single-block conflicts (newest first; blocks in IR order, instructions backwards) followed by the
  block-crossing ones in reverse order of the rough sort of the temp names. Homes come from a second Shell sort (by size)
  over the names. `probes/sim2.py` replays both from a trace and reproduces the compiled 862 body exactly.
- -a0 is the home of `nz` (never touched), -a8/-b0 the hoisted `(double)min.z - 0.5` of params 7 and 6 (compiler
  common expressions, not locals). MDK95 and MDK3DFX hold the same 3444 bytes, so they add no second observation.

## Hypotheses (compiler evidence, outcome)

| # | Hypothesis | Evidence | Outcome |
|---|---|---|---|
| H1 | the 18 spans differ textually | PS1 line table: every span is its own `if` statement of 4 to 6 lines, Z ifs laid out differently per arm; but all 36 XORs have one instruction shape and the 862 body gets 34 of 36 with identical text | text differs in layout only; not the cause |
| H2 | edits of the conflict list | `probes/explore*.py`: one extra single-block conflict at list index 38 (savings 1464..1503), 42 (>=1521) or 48..54 gives flags, homes and imuls exact. No other single or double edit does: savings changes, deletions, moves, one or two extra or missing names, an extra constant, a temp changed from block-crossing to local, name+conflict pairs (about 400,000 replays) | **kept: this is the residue** |
| H3 | the extra conflict is a third use of `nz` | `(nz = end->z) < lo` in the else arm (old diag208): 148 conflicts, same names, everything agrees, but 12 extra bytes. Every float copy costs bytes (`mov eax,[..]; mov [nz],eax`); `nz = lo` gives `fld; fadd; fld x; fcompp` (+2) and removes a name. The original has `fcompp` only in the two determinants | rejected for any float use |
| H4 | a dead store or a declared but unused local | `nz = 0` at five places, extra declarations: identical object | rejected; costs nothing |
| H5 | determinant spelling | 81 pairs of forms: `nz = B; if (A - nz > 0)` and `if ((nz = A - B) > 0)` equal the base; two-step forms remove a name; no `nz` in one arm removes both conflicts and the home | rejected |
| H6 | PS1/demo statement forms | demo function 000444d0 is the 1996 ancestor and compiles back (below); retail body in that form (hot, nhot, nz; `for (nhot = .., hot = ..; nhot > 0; nhot--, hot++)`; `if (!span) continue;`) | same object as the macro body (862) |
| H7 | constants (`0`/`0.0`, `5`/`5.0f`, `.5`) | `0.0` or `0.5f` change code size; the others are equal | rejected |
| H8 | reuse of the dead parameter: `arena = &arena_list[hot->id]; return arena;` in one arm | adds exactly one conflict with no code: all 36 registers right in every arm but the else arm, size 3444 for arms 1, 3, 6, 7, 5; homes still shuffled (33) and at least one imul wrong, because the conflict has savings 1463 and its helper temp is created early. All 256 subsets of arms tested | closest natural construct; not exact |

## Compiler rules found (reproductions in `probes/variants/`, harness `probes/t.py`, `probes/probe.py`)

1. **Predicate pairs.** Trigger: `(a < k) ^ (b < k)` on floats. Effect and tie as above. Counterexample to "different
   slots mean different text": 34 of 36 come out with one macro.
2. **A float local on the x87 stack still owns a conflict and a home** when it is assigned and compared in two or more
   blocks (one conflict per block, home never touched). Used in one block only it has neither (v9 `5 none`: both
   conflicts and the -a0 slot disappear, frame 0xa0).
3. **Dead stores and unused declarations leave no trace** in the allocator (v4).
4. **A dead parameter assigned and used inside one later block gets a second, separate conflict** (v12), with no code.
5. **Length parity.** With 147 conflicts the body is 3451 bytes and two XORs are wrong; nine of the ten bodies with 148 that were
   compiled have all 36 right. Size 3444 is a quick test for the right count.

## Demo and PS1 (independent evidence)

`probes/demo/demo_v2.c` compiled by Watcom 10.6 `-bt=dos -s -5r -d2 -of -fpi87` equals MDKDEMO.EXE 000444d0 in every
instruction and slot (`probes/demo/h.py`, only the trailing nop differs). It fixes: `hotspot *hot; int nhot;` in that
order (36 instructions differ otherwise), init in the `for`, `nhot--, hot++`, one `if (...) continue;` per test,
`Y < hot->lo` operand order. It has four params, `-5`/`+25` on a single z, and no crossing tests yet.
PS1 TRAVERSE.CPP lines 3886..4049: locals hot, nhot, nz only; per arm one `if` per span ending in a one-line body, then
the edge test; in params 5 and else `nz = ...; if (nz ...) return`. The PS1 determinant is `X*H - Y*W` in one expression.

## Semantic doubts

None in the near body. H8 and H3 are not proposed: neither is exact and both lack source evidence.

## Remaining difference and next step

Near body against original: p0 Y-low and p1 Y-high use `xor eax,[E]` instead of `xor edi,[S]`; four homes
(-24, -34, -38, -3c) rotate; param 5 scales the id in EAX instead of EDX; 7 bytes too long.
Next: find the statement that adds one single-block conflict with benefit 1 or 2 at loop depth (or 3 to 6 outside the
loop) in the else arm before its determinant, in the blocks before that arm (loop control, type test, param chain), or
in param 5's determinant block, without a new temp name. `probes/probe.py FILE` prints names, conflicts and the list
difference for a body in 4 s; `sim2.py` predicts the outcome of a hypothetical list. Integer reuse of `arena` (H8)
is the only zero-cost mechanism seen so far; a use with savings above 1463 or in the else arm before `nz` would be exact.
