# setupob.c / r6q11

**Diagnostic only. Do not apply or publish.** At HEAD `61c20a5` the Point3D cursor loses the only STRICT peer. The real tree and the proposed wrapper agree. No function is offered for publication, so there is no pubmk manifest. [setupob.diff](setupob.diff) is the sole source patch. [setupob.c](setupob.c) retains the exact r5bind diagnostic input including the old comment about the 724-byte baseline. Its SHA-256 is `4b005da4c479fe051a285c27f6041e4236ac0e050107ac547c5cb4e2a3b95a86`.

| Function | Oracle | Accepted source at 42 | Cursor at 42, both wrappers | Cursor at 40, diagnostic only |
|---|---:|---|---|---|
| 00430cf0 setup_one_ob_ | 728 | 724 UNRESOLVED (115) | 712 UNRESOLVED (337) | 728 STRICT |
| 00430fc8 setup_all_ob_ | 192 | 192 STRICT (0) | 192 RELOC_NORMALIZED (0) | 192 STRICT |

Parentheses give the absolute length delta plus unequal common byte positions outside candidate fixup fields, from [measurements.json](measurements.json). This diagnostic score deliberately ignores relocation evidence. DIFF in the CLI corresponds to UNRESOLVED here.

## Source and residue

- D33 `research/evidence1/matrix.csv` identifies the signature on Mac and PS1. The PS1 eight locals agree with this source. The Mac multiply by 12 supports the Point3D stride. The exact C expression is a hypothesis from r5bind. The patch also advances over the triangle count separately. `SOURCE` retains the relative file spelling and `__LINE__` remains 48.
- The diagnostic buffer correction is supported independently. The oracle relocation fields 00430eef and 00430efc point to 004d1a50. So do 00421a45, 00421a52, 004747cf and 004747dc. The candidate uses `diagnostic_buffer` for both calls. No new symbol assignment was made.
- [before.semdiff.json](before.semdiff.json) records two stack differences. [cursor.semdiff.json](cursor.semdiff.json) pairs a +0xc load at 00430e5f with a +0 load at 00430e62. In `research/q11/compare.json` the +0xc load in the cursor is already at 00430e48 before MakeBBox. The +0 load after the call reads the next count and corresponds to 00430e73. Editing either field would change the source semantics.
- The decisive change is earlier than register allocation. As shown in `research/q11/REPORT.md` and `join.json`, WCC386 reads a temp alias byte when deciding whether to expand the third multiply. At 42 that byte is fc, so IMUL remains at 00430e3e. At 40 it is zero, so the compiler generates the oracle shift sequence. The first sort already differs by two entries. Only 37..40 of 31..100 produced the 728-byte shape. The separate 40-byte gate control passed both rows and old data checks. This path-dependent outcome earns no credit.
- At 42 the extent failure excludes independent sites for CONST 00496108. The old ledger cites 00430d9a, 00430da2, 00430eea, 00430f58, 00430fa0 and 0043105d. The last site cannot prove its own target. Restoring the first function's layout and its independent references is the next test. No evidence supports changing the accepted binding.

## Negative trials

`research/q11/variants.py` tested 23 natural alternatives plus the control at 42. A typed pivot, count or bounds step could change the temporary used by the multiply. Member-based sizeof expressions were expected to fold alike. The individual typed steps moved the decisive low byte to dc. The pivot assignment gave 8c and 688 bytes. Combining the name and pivot skip gave 700. The header controls, including the earlier unused-include case, measured 4c. In `variants.json` all 24 third operands remained class 2 with nonzero alias bytes. Twenty-two extents were 712. No variant reached 728.

The one-worker v4 model run exhausted its guided choices after four compiles including the baseline. The three comparison-order trials yielded no exact result. See [permute.json](permute.json) and [trials.jsonl](trials.jsonl). This run was diagnostic. Its initial cursor had already lost the peer, leaving its protected set empty. The two independent full-TU proposal runs below enforce the accepted peer.

## Reproduction from repository root

```powershell
python -B tools/try.py src/share/setupob.c --tu src/share/setupob.c --scratch build/r6q11 --at setup_one_ob_=00430cf0 --at setup_all_ob_=00430fc8 --json
python -B tools/try.py candidates/r6q11/setupob.c --tu src/share/setupob.c --scratch build/r6q11 --at setup_one_ob_=00430cf0 --at setup_all_ob_=00430fc8 --json
python -B research/q11/measure.py
python -B tools/permute.py candidates/r6q11/setupob.c setup_one_ob_ --tu src/share/setupob.c --placements candidates/r6q11/at.json --jobs 1 --iterations 96 --seconds 25 --model --root build/r6q11 --out v
python -B research/q11/pin.py
python -B build/r6q11/tools/try.py candidates/r6q11/setupob.c --tu src/share/setupob.c --scratch build/r6q11/nest --at setup_one_ob_=00430cf0 --at setup_all_ob_=00430fc8 --json
python -B build/r6q11/tools/promote.py candidates/r6q11/setupob.c --tu src/share/setupob.c --placements candidates/r6q11/at.json --reviewed-placements candidates/r6q11/reviewed.json --imply --scratch build/r6q11/nest --json
python -B tools/promote.py candidates/r6q11/setupob.c --tu src/share/setupob.c --placements candidates/r6q11/at.json --reviewed-placements candidates/r6q11/reviewed.json --imply --scratch build/r6q11 --json
```

Initial receipts are `before.json` and `cursor.json`. The last checks are [pin.try.json](pin.try.json), [pin.promote.json](pin.promote.json), [real.try.json](real.try.json) and [real.promote.json](real.promote.json). Both dry runs rejected the peer for `0043105d seg:CONST`. Neither published. The scratch copy changes only the proposed compiler handling and harness paths described in `research/q11/pin.py`. The full accepted-state replays there use unchanged accepted source.
