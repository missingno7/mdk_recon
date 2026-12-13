# Infra 6 | tcmd_alien_ at 00440bc8

**Verified outcome.** The proof change removes all nine DWARF references from image placement. With the integ5 diagnostic control, all three local contributions prove. The canonical interpreter is still **UNRESOLVED**, 103,860 bytes against 103,868. The ledger remains at **824 STRICT**. Independent Mac code supports a mode comparison in case 186. No independent source evidence found establishes a negative-delta condition in case 56. Neither original statement is established. No source, inventory, boundary, result class, accepted state or documentation change. No publication or commit.

## Suggested decision text for review

> For Watcom OMF contributions to the non-debug PE link, classify a SEGDEF as non-image debug metadata only for the exact class `DWARF` paired with one of `.debug_info`, `.debug_pubnames`, `.debug_aranges`, `.debug_line`, `.debug_loc`, `.debug_abbrev`, `.debug_macinfo` or `.WATCOM_references`. These segments cannot be image contributions. Omit their outgoing fixups from the image placement graph on both passes, even if a source address is supplied. They provide no placement evidence, conflict, dependency or excluded image site. Keep the records for object validation. No exemption follows from the target, content, spelling alone or absence of a mapping. All other fields retain the existing checks. Review additional class/name pairs or other link modes separately.

In `tools/object_data.py`, the existing contribution allowlist and section checks already exclude those segments as destinations. The change filters the source in `infer` before local-target and edge processing. OMF parsing, image HIGHLOW requirements, all-site agreement, independent evidence, initialized data checks and D15 exclusions are unchanged.

**Link probe.** `python -B build/infra6/link.py` compiled the fixture with debug information and linked it twice with Watcom 11. [link.json](link.json) gives the SEGDEFs, commands and PE observations. The plain map lists only _TEXT, CONST, CONST2, _DATA, _BSS and .idata. The debug-local marker is absent in the 3,072-byte plain file and present at file offset 3,851 in the 4,360-byte `debug dwarf all` file. Both have only the code HIGHLOWs at RVAs 100f and 1015. This checks the local toolchain behavior. It does not identify the historical link command. Neither binary was executed.

**Regression controls.** Before the change [red.log](red.log) records the positive fixture failing with RELOC_NORMALIZED. Afterward `Proof.test_dwarf_is_neither_witness_nor_veto` in `tools/test_gate.py` checks both observed source names. The getter proves STRICT from 00409678 alone. A name with class DATA and an unknown name with class DWARF both retain the unplaced-contributor failure. Giving debug metadata an apparent address at a different getter's real HIGHLOW (00421790 pointing to 0057ebb4) cannot veto the correct placement or rescue a conflicting _count binding. Removing the image field leaves no obligation with or without that binding.

## Reproduction and accepted state

Run at repository root in PowerShell. Import funcmap before redirecting the test scratch directory so the optional inventory test sees the existing map. The redirect confines generated fixtures to this lane.

```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
$env:MDK_SCRATCH="build/infra6"
python -c "import sys,runpy;sys.path.insert(0,'tools');import common,funcmap;common.INFRA=common.scratch();runpy.run_module('test_gate',run_name='__main__',alter_sys=True)"
python tools/verify.py
python build/infra6/link.py
python build/infra6/controls.py
python build/infra6/dry.py
python research/deadtests/ports.py
python research/deadtests/scan.py
```

[gate.log](gate.log) records 41 tests passed, including the inventory check. [verify.log](verify.log) records 98 TUs and 824 STRICT functions covering 187,342 bytes, comprising 224 closed (30,630 bytes) and 600 pending-binding (156,712 bytes). Separate counts are 28 RELOC_NORMALIZED, 29 held-boundary and zero STRICT_RESTORED. Both commands exited zero.

## Full TU diagnostics under base-d2

[controls.json](controls.json) records all 14 builds, source substitutions, stamps, disassembly samples, debug edges, site lists, exclusions, missing fields and row verdicts. The script uses checked compilation, ledger bindings and all 27 addresses in [reviewed.json](../integ5/reviewed.json). These are diagnostic placements. The braces control is checked against [views.c](../integ5/views.c). The primary image supplies expected bytes.

Six .debug_info and three .debug_aranges fixups referenced CONST once, _DATA four times and _BSS four times in total. With the braces control, all three contributions prove without exclusions.

| Contribution | Base | Bytes | Image sites | From interpreter | Canonical surviving sites | Canonical proof |
|---|---|---:|---:|---:|---:|---|
| CONST | 00496c14 | 1348 | 194 | 130 | 64 | proven |
| _DATA | 00491eac | 56 | 13 | 10 | 3 | ambiguous |
| _BSS | 0057fc30 | 830 | 67 | 45 | 22 | proven |

The braces interpreter is RELOC_NORMALIZED. The 185 local fields account for the drop from 219 missing in [integ5](../integ5/REPORT.md) to 34 external fields. Of 26 peers, 23 are STRICT and three remain RELOC_NORMALIZED with one missing field each (`_damp_vars`, `thome_weak_`, `CHUNK_SetupTempDebris_`). On canonical source the extent failure triggers D15 exclusion of the interpreter's sites. The initialized _DATA contribution remains ambiguous, with 22 STRICT and four RELOC_NORMALIZED peers.

[dry.json](dry.json) records a separate in-memory `promote.prepare` with inference and all reviewed addresses. The control prepares 27 rows, including the interpreter as STRICT pending-binding **only in that hypothetical draft**. Canonical preparation stops at `get_var_ptr_ has unproven object or import references`. This was a preparation exercise only. No draft batch was verified for acceptance or written to the ledger.

## Which statements generate the comparisons?

At 004422d1 the oracle has `83 7d e8 00` comparing [ebp-18h] with zero. At 00443263 it has `83 bd 78 ff ff ff 00` comparing [ebp-88h] with zero. These instruction lengths do not directly predict the change in full extent. The following results refer to the full interpreter. DIFF in the raw log denotes an unresolved comparison.

| Control keys | Source experiment | Bytes | Verdict |
|---|---|---:|---|
| canonical, erased | Neither statement, or a CHECK macro that removes its argument | 103860 | UNRESOLVED |
| only56, only186 | Either empty conditional alone | 103864 | UNRESOLVED |
| braces, null, body | Both conditions with empty blocks, null statements or erased TRACE bodies | 103868 | RELOC_NORMALIZED |
| opposite, equal | Inverted conditions, or both tested for equality to zero | 103868 | RELOC_NORMALIZED |
| expr | Discarded `operand < 0` and bare `ival` | 103864 | UNRESOLVED |
| testexpr | Discarded `operand < 0` and `ival != 0` | 103864 | UNRESOLVED |
| expr56, expr186 | One discarded comparison and one null conditional | 103872 | UNRESOLVED |
| samearms | Empty case 56 test and identical speed assignments in both case 186 arms | 103880 | UNRESOLVED |

Specifically, `if (operand < 0) ;` and `if (ival) ;` together reproduce the local bytes and the full relocation-normalized extent. A macro erasing only the body leaves those same conditionals. Erasing the entire check removes both comparisons. The bare value produces no second comparison. Two explicit discarded comparisons reproduce the local instructions but fail the full comparison. Identical arms retain a branch. Multiple predicates compile identically here, so the comparisons cannot identify sign, polarity or purpose.

## Independent evidence and open questions

The [evidence report](../../research/deadtests/REPORT.md) gives dispatch paths, PS1 line alignment, flag consumers and scan limitations. [ports.json](../../research/deadtests/ports.json), [scope.json](../../research/deadtests/scope.json) and [pc.csv](../../research/deadtests/pc.csv) retain the observations.

* Both numeric opcodes reach the unknown-command handler in the 1996 demo. Different numbering remains possible.
* With the supported local PS1 symbol shift, case 56 goes directly from line 1268 to the HP test on 1269. Case 186 skips the mode byte, reads the scalar on 1522 and resumes at 1527. Nested block records allow intervening source but do not identify it.
* The Mac update compares the mode in r24 against zero at +1bfbc after reading the scalar. CR0 is overwritten without use. The CD build agrees at +1bfb8. Case 56 sign-extends the delta and tests HP only.
* The bounded primary sweep found 28 candidates among 11,046 decoded CMP/TEST starts, including data. The only two classified game-function hits were these sites. One hit remains unclassified. The other retail PC builds repeat the pair. No recurring assertion pattern was established.

**Interpretation.** A mode test in common source is supported. A particular predicate, a diagnostic macro, or an action removed in release remains speculative. Keep the interpreter withheld. Review the narrow proof change independently. A source listing or a version with a live branch after the same operand reads would be the most useful next evidence.
