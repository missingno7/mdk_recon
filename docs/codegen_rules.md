# Watcom 11.0 codegen rules observed on MDK (profile `base`)

Context for every row: WCC386 11.0 base (`C:\tools\watcom-11.0`), `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`, full-TU
compiles. Status: **verified** = controlled A/B in a lane with the oracle deciding; **supported** = observed, not
isolated. Source: pilot lane reports `candidates/<lane>/REPORT.md` (2026-12-12). Cross-project hypotheses:
`docs/watcom_playbook_cyberstorm.md`.

## Toolchain-level
| Rule | Status | Evidence |
|---|---|---|
| No per-TU flag override was needed for any matched function in six pilot lanes (242 functions) | verified | all pilots |
| Struct packing is 1 byte: `chunk` = 0x1aa, player record 239 bytes, unaligned float at +199; `-zp1` and `#pragma pack(1)` give identical code | verified (2 structs) | palloc, prdb, crosswalk |
| `__FILE__` under `--tu src/main/x.c` is `main\x.c`; the original operand is `..\mdksrc\main\x.c`: write `"..\\mdksrc\\" __FILE__` (the original build compiled from a sibling directory); `__LINE__` immediates are real line numbers — keep diagnostic calls on their original lines | verified | pmem, pgif, prdb |
| `memcpy` with `<string.h>` inlines (`F2 A5`/`F2 A4`, count split); struct assignment emits `REP MOVSD`/`F3 A5`; `memset` stays a call | verified | pgif, palloc, prdb |
| Do not include `<dos.h>` (pulls `i86.h` `#pragma aux` bodies → gate failure); declare needed items locally | verified | pmem |

## Source shape → bytes
| Trigger | Effect | Status | Lane |
|---|---|---|---|
| `__inline` on an external helper | out-of-line public kept AND calls expanded; removing `__inline` shrinks/changes all callers. Explains uncalled helper bodies | verified | prdb |
| Unused parameter still passed by callers | caller keeps the register load; removing it breaks callers | verified | pmem |
| Comparison operand order (`a < b` vs `b > a`, `n != x` vs `x != n`) | swaps CMP operands / register saves | verified | pgif, prdb |
| Float compare against `0.0` vs integer `0` | `fld; fldz; fcompp` vs `fldz; fcomp [mem]` | verified | pmem, psnd |
| Ternary inside an assignment vs whole-assignment if/else | extra float temporaries and larger frame for the ternary | verified | palloc |
| `x = y = z = 0;` chain order | store order visible only through bound relocations (normalized bytes equal) — use as a binding negative control | verified | prdb |
| Reciprocal: `f = 1.0f / d;` then multiplies, vs three divisions | reproduces single divide; double literal `1.0` adds a load | verified | psnd |
| Evaluating a call result into a local before passing it vs inline argument | changes size and peers | verified | psnd |
| Pointer arithmetic spelling (`ptr -= sizeof(T); p = (T*)ptr;` vs `(T*)ptr - 1`) | changes scheduling/registers | verified | pmem |
| Declaration order of locals | can swap stack slots without changing instructions; sometimes only coupled changes act | verified | pgif, prdb |
| Duplicating calls in both branches | enables tail merging (vs shared call after branch) | verified | pmem, psnd |
| Explicit `return` after calls vs nested else-if/switch | different sizes; original used explicit returns | verified | prdb |

## Open residue families
- Stack-slot assignment of float temporaries (psnd `SOUND_ProcessConicSound`, prdb 0040B558): instructions equal,
  frame size/EBP offsets differ. Needs an allocator trace, not more declaration sweeps.
- Register choice in loops with induction variables (prdb 0040A9E0, palloc CHUNK_GetBlit).
- BSS/_DATA/CONST item order within a TU (research/datalayout in progress).

## Stack homes and frame size (WCC386 11.0; research/stackslots, verified by compiler tracing)
- Frame/home layout is decided by a rough sort (conflict savings, descending; ties unbroken) then a home sort
  (ascending size only — declaration order, type, loop count and first use do NOT enter the comparator), both via
  a gapped exchange sort; slots are reused newest-first when live intervals are disjoint; each new slot adds
  (size+3)&~3. So displacement residue is changed by what temporaries *exist* (names, lifetimes, single-use
  drops), not by reordering declarations alone.
- Moves that worked naturally: grouping two related floats into a small struct (split fields share an ID: +4 field
  placed above +0); `0` vs `0.0` in a float comparison adds/removes a temporary; distinct loop counters vs reuse.
- Diagnose with `python -B research/stackslots/trace.py <tu.c> --as-name <dir>/<file>.c --out build/<lane>/tr1`
  then `predict.py build/<lane>/tr1/trace.json` (compares traced homes and frame; read research/stackslots/REPORT.md).
- Never add dummy locals to steer homes. If the needed request set is not reachable by natural C, record it.
