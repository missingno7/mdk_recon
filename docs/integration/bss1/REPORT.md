# Object BSS · Phase 1 dry run

**108 of 157 BSS-only functions would close** under the proposed [D39](D39.md). The projection removes 121 of 189 BSS obligations. Thirteen of those readers still have hypothesis dependencies. Nothing was published, committed or added to the ledger. All counts below use the current pinned working tree, including 1,077 game STRICT functions.

## Verified results

| Measure | Accepted replay | With D39 projected |
| --- | ---: | ---: |
| Game STRICT functions / bytes | 1,077 / 374,673 | 1,077 / 374,673 |
| Closed functions / bytes | 771 / 165,946 | 879 / 190,308 |
| Pending functions / bytes | 306 / 208,727 | 198 / 184,365 |
| Pending with BSS alone | 157 | 49 |
| Pending with BSS and hypotheses | 32 | 19 |
| Pending with hypotheses alone | 117 | 130 |

The change is 24,362 bytes of **binding closure** on existing STRICT functions. Seven RELOC_NORMALIZED entries remain separate. This experiment grants no object, segment, section, runtime, EQUIVALENT or new function credit.

- 41 recorded contributions and 3 additional nonempty SEGDEFs reproduced. Before excluding the individual consumer, 23/41 satisfy the aggregate rule. **17/41 support at least one consumer after exclusion**, 11 support every BSS consumer and 6 support only some. No candidate passes (0/3).
- 1,521 direct STRICT fields were attributed, 75 external. Every recorded contribution passed the object shape, PE and site consistency checks. Order and independent positive evidence then limit credit.
- `3d_sound` discharges 19/20 and closes 19. `SOUND_Init_` is the only full-span witness. `soundset` discharges 13/13 and closes 12. At 00431914 `corridor_overlay_load_` still needs `arena_parse_world_`.
- There is no global closure bit for a TU. The full breakdown is in [placements.csv](placements.csv), with exact per-consumer outcomes, retained starts, unmet hypotheses and failure reasons in [users.csv](users.csv). [replay.json](replay.json) is the authoritative batch output with field provenance, site, object offset and reader. Integer VAs there are decimal except for user keys. CSV addresses are hexadecimal. The earlier exploratory `dry.json` used an aggregate pass count. Its list of 108 newly closed VAs agrees exactly with the final replay.

## Failures and negative results

The following groups exhaust the 24 recorded contributions that cannot discharge any current consumer. A failed earlier check can mask a second insufficiency. The CSV includes the observed start offsets even on order failures.

| First decisive failure | Contributions |
| --- | --- |
| Frozen order inversions, ranges still reserved | loading, streamer |
| Unexplained +12 bytes after alignment in a code-complete interval | abortcon, bni |
| Unexplained +4 bytes under the same test | d3d_device, d3d_init |
| Offset zero but no other witnessed PUBLIC start or reviewed span | col_lut, findhit, gfx_rle, intro, mem, state_scale, winsound |
| No witnessed PUBLIC at zero | cyl_coll, hud, keys, wininput |
| Only a data pointer at 004921f8, no direct STRICT code field | winkeys |
| All sufficient fields belong to the consumer itself | optutil, perfchec, readcfg, timer, window, d3d_execute |

Six more readers fail within usable placements. At 00402b40 `SOUND_Init_` loses the only span proof. At 00404e88 `CHUNK_InitBlits_`, 004200d0 `gif_flush_block_`, 004328a4 `stats_runstats_` and 00440bc8 `tcmd_alien_`, omission removes the offset-zero witness. At 004791e8 `find_cd_drive_` leaves a single site. In all, 68 readers retain BSS. The 13 with BSS discharged but hypotheses pending are individually named in `users.csv`.

### Three trial contributions

[probes.py](probes.py) recompiles the objects using the ledger profiles. It reuses the proof3 trial bases and diagnostic ddraw reader starts only to test the prior explanations. All three ranges fit independently in unbacked space and avoid recorded owners. None has a claiming record. The probes supply no evidence to the batch. See [probes.json](probes.json) for each field and oracle hit.

- `draw_tri` at 00501450, 4 bytes, has one agreeing field at 0040e7b0 in a DIFF reader. Single-site inference is insufficient.
- `fall_3d` at 00501460, 12 bytes, has four agreements in DIFF `FALL3D_Action_`. The last two object sites project to 00411693 and 004119d1. The corresponding HIGHLOWs are at 004116a4 and 004119e2, both 17 bytes later. This is a site-position failure. Shifting the BSS base cannot repair it.
- `ddraw` at 00582a90, 2,960 bytes, reproduces 38 field values under the diagnostic starts. The fields belong to DIFF (32) or RELOC_NORMALIZED (6) readers. Four additional in-range oracle words at 0042b27a, 0042b297, 0042b31d and 0047587a supply no proven external identity under D39. The probe also reports ambiguous initialized `_DATA`.

### Whole-layout experiment

The PE has `VirtualSize=0`, `PointerToRawData=0`, uninitialized flag set and `SizeOfRawData=SizeOfUninitializedData=1,043,968`. Use [0049c000,0059ae00). Exclude the further 512 bytes of mapped rounding. This is an upper bound on the logical run.

The 41 recorded game ranges occupy 565,667 bytes. D37 places 12 runtime ranges totalling 2,216 bytes from 00599974 to 0059a228 with gaps. That leaves 476,085 bytes unassigned. Including the three unproven ranges adds 2,976 bytes and leaves 473,109 bytes in 38 holes, including alignment. The largest hole is [0051a274,00573f90), 367,900 bytes. Even the runtime pair `mainwnt` → `heapmod` leaves four bytes beyond minimum alignment.

As a separate falsification test, pack all 44 fresh game contributions in D34 order from the section start, then the 12 D37 contributions in observed VA order, aligning each start from its object. Game storage takes 568,672 bytes including fill. The combined run takes 570,896 bytes including 37 bytes of fill, **473,072 bytes short**. Its very first base would be 0049c000 against recorded 0049c010. The trial deliberately ignores actual anchors and assumes a runtime order for comparison only. The known set cannot close the section. [layout.json](layout.json), [layout.csv](layout.csv) and [holes.csv](holes.csv) separate raw sums, actual/trial ranges and hypothetical packing.

## Interpretation and limits

**Supported hypotheses.** The 39 monotone records outside the two previously identified exceptions support using code order as a consistency check. They do not prove that WLINK emitted one complete run in that order. Keeping unexplained space open around partial inventory groups is a proposal. A projected placement rests on symbol observations, independently bounded space and order consistency. It cannot prove the absence of an unused suffix or identify a historical source declaration. Pending byte-STRICT readers supply observations without relying on their projected closure. A reviewer requiring fully binding-closed readers would be adopting a stronger rule.

**Sensitivity.** [sensitivity.json](sensitivity.json) records the effects of withdrawing supporting evidence with the original vetoes kept. Removing external support changes no projected closure. Removing the reviewed span reduces the result to 89 closures in 16 usable placements. Requiring exact alignment and full STRICT membership on both neighbouring intervals leaves only `optsound` with seven closures. The proposed 108 therefore depends substantially on permitting unresolved gaps. The span path is specific to the locked call and D37 member. [span.txt](span.txt) contains the Capstone disassembly of the initializer through the call and the three runtime routines through RET. [inspect.log](inspect.log) records the fresh PUBLIC census, including the sole `_sound_mode` at offset zero.

**Speculation and open questions.** The gaps could include missing objects, omitted static storage, additional library members, linker-reserved storage or multiple logical runs. None is assigned by this experiment. Review the two inversions and the small unexplained code-complete gaps with independent object/order evidence. Recover owners and logical endpoints before considering SEGMENT_STRICT. For phase 2, review the open-gap and span policies first, then design persistent per-consumer replay and regression protection before changing any accepted state.

## Implementation and reproduction

Only `tools/object_data.py`, `tools/gate.py`, `tools/promote.py` and `tools/test_gate.py` changed in tracked source. The opt-in batch accepts exactly `rule` and a pinned `base`, checks that baseline before and after the full gate, and refuses publication or a mixed manifest. It uses D32 membership and the fresh D37 replay without changing objcert or normal gate decisions. [batch.json](batch.json) pins the inputs. The ledger SHA-256 is `e27f49f86e9d831ba1263c16bde29852de34e29cbe442b47a05c99ae836dc409`.

Run from the repository root in PowerShell. The verification wrapper redirects only idata's otherwise fixed temporary directory to the assigned scratch area. It runs the unmodified verify entry point with the indicated flag.

```powershell
$env:PYTHONPATH='tools'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:MDK_SCRATCH='build/bss1'
python -B tools/promote.py --batch build/bss1/batch.json --json --scratch build/p4 | Set-Content -Encoding ascii build/bss1/replay.json
python -B build/bss1/probes.py
python -B build/bss1/tables.py
python -B build/bss1/sensitivity.py
python -B tools/test_gate.py
python -B -c "import idata,runpy,common; idata.BUILD_DIR=common.scratch(); runpy.run_path('tools/verify.py',run_name='__main__')" --objcert
python -B tools/symbols.py check
python -B tools/funcmap.py --check
git -c core.whitespace=cr-at-eol diff --check
```

All checks exited 0. [test_gate.log](test_gate.log) reports 72 tests OK including single site, aligned base shift, overlap, wrong alignment, wrong size, self-only, conflicting offset, file backing and wrong segment. Additional controls cover external identity and shadowing, duplicate sites, payload, span, order and the publication guard. [verify.log](verify.log) and [certificates.json](certificates.json) retain 22 OBJECT_STRICT, 3 SEGMENT_STRICT and one SECTION_STRICT (.idata, 3,584 bytes). Separate runtime results are 153 members, 306 STRICT entries / 37,983 bytes and three RELOC_NORMALIZED / 262 bytes. [symbols.log](symbols.log) reports 2,342 records including 1,077 matched. [funcmap.log](funcmap.log) reports 1,379 Ghidra and 1,878 inventory entries. The table generator rechecks baseline equality and asserts the exact closure list, byte count and layout arithmetic.
