# DAMP_ControlSnowBoard_ 0046ac4c, f1_damp3

**Exact, STRICT and closed in a paired dry run.** No publication. Two integration requirements apply.

1. Use `candidates/f1_damp3/ready/0046ac4c.c` for `src/main/tr_damp.c` with proposed Watcom 11.0
   profile `base-on` (copy `base`, append `-on`, map this TU only). This reproduces the bytes.
   The historical command line is unknown. Today's unit with only this function and its comment replaced.
2. Stage `candidates/f1_damp3/companion/winkeys.c` for `src/share/winkeys.c` at unchanged `base`
   in the same batch. Its sole change is including the existing `win_types.h` before `platform_input.h`.

## Verification

- `round.py` round 1 scored 0, bytes 0, distance 0, size 4684/4684, STRICT, lost [].
- `try.py` returned 34/34 STRICT, 288 resolved target fixups, zero missing, no test bindings.
  Resolved and oracle SHA-256 both 7f05e1bc9c02e6fe14e50874915dcfcd306773bc2c2f3445cd6f2506a5e8549c.
- The paired `promote.prepare` / `promote.verify_proposal` replay passed 1,264 STRICT, D39 277 to 278,
  no losses. The target moves from pending-binding in try to closed via 004663a0 and 00466386.
  Both keyboard functions stay STRICT. 120 builds each gave one variant each, cff83582c783 and 1d1a1ef33081.
- `evidence.json` records hashes, tool output and controls. Full try receipt in `build/f1_damp3/try.json`.
  Today's source gives 33 STRICT and one DIFF under either profile. The ready TU under unchanged base
  gives 15 STRICT, 18 RELOC_NORMALIZED (CONST) and a DIFF for snowboard. The rebased prior near stays
  at 90 EBP byte differences even with -on. No edits to the repository configuration, verifier or ledger.

## The missing name

Start from the prior PS1 body on today's source. Use `oldx /= DT` and `oldy /= DT` after the two subtractions.
Mac +f50/+f54 uses fdivs with f1 twice. PS1 +1e80/+1e94 calls 800bc5fc with the same divisor twice.
Mac +1a4/+270 and +1004/+1038/+106c/+1094 divide by one double at TOC -6410. Write all six as / 30.0.
Keep the sample beyond the minimum and back up t only. PC +882 and +989 can skip the +a01 store.
The original possible uninitialized read of newvpn remains, as on Mac and PS1.

With -on Watcom makes a shared reciprocal and multiplies twice. Without it, even with -om, two
divides remain. -on also converts five emitted / 30.0 instructions to multiplies. The first sort shows

| Rough | Name | Compiler return RVA | Meaning | Size | Savings |
|---|---|---|---|---|---|
|22|t467|87c2c|fine-loop .2|8|21|
|23|t466|789f9|reciprocal|4|none|
|24|t465|7885b|SECONDS * 90.f|4|3|

The compiler creates t466 between the other two. It has flags 0 and no conflict. Compared with explicit
dx = 1.f / DT, only rough #23 is added, with all 125 late names retained. 349 early + 7 net splits + 125
gives 481. All 51 visible homes agree across 274 local references. An independent compile with explicit
flags agrees on segment bytes, publics and fixup sites/targets. See `explain.py`, `birth.py` and `mathcheck.py`.

The reduced probe puts the same three events at #3/4/5. In 26 controls, repeated reciprocal adds at #12,
expanded roll subtraction at #5, expanded t increment at #22. A ternary adds a conflict at #12, another
hoisted product one at #4. Short pause loses #13 and adds three late names. Captures around calls or loops
and float/double comparisons change other names or savings. A 219-case full-body spelling scan missed at base.

## Demo and BSS checks

- No snowboard predecessor found in the August DOS demo. 3813c dispatches to 3887c, stopped handling
  or 397c8. Only 36cf4 and 397c8 call push_damp (37d88). No board/path refinement loop there.
  39d1a..39d9e has the shared forward then side movement. `demo.py` uses the camera probe's disassembler.
  Watcom 10.6 reproduces all 97 instructions of the 39f68 inertia helper. Reversing friction * dt misses
  eight. Expanded subtraction and 0.f versus 0.0 are indistinguishable here.
- Solo promotion fails D39 for 11 existing readers, first 004646a4. Completing tr_damp closes the order
  interval. Its 40-byte BSS ends at 0057ff98, keyboard_state starts at 0057ffa0 via 004921f8.
  MDK3DFX repeats 005453b8 to 005453c0, MDK95 0054cb28 to 0054cb30. Each pointer has 40 references.
  Watcom windows.h with DirectInput 3 and D47's win_types.h both give alignment 16 instead of 4.
  This accounts for +8 with identical bytes, publics and fixups. Historical inclusion is inferred.
  winkeys still lacks a direct code witness for its own BSS and claims no D39 discharge.

## Replay from root in PowerShell

```powershell
$env:MDK_SCRATCH='build/f1_damp3'
$env:PYTHONDONTWRITEBYTECODE='1'
$d='research/f1_damp3'
$f='candidates/f1_damp3/ready/0046ac4c.c'
python $d/on.py $d/lane.py 0046ac4c --context $f --lane f1_damp3 --minutes 0 --jobs 3 --lines 2
python $d/on.py tools/try.py $f --tu src/main/tr_damp.c --stack-summary
python $d/stable_on.py
python $d/dry.py --pair
python $d/local.py tools/stable.py src/share/winkeys.c candidates/f1_damp3/companion/winkeys.c --runs 120
foreach ($p in 'alignment','demo','mac','variants','mathcheck','explain') { python "$d/$p.py" }
```
