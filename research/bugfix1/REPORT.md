# Three semdiff source repairs

## Verified observations

Baseline fccdba269f4f0fd295f09d87d2ddc300f61a5d78. All three source hashes before editing agree with research/wcctrace1/probes.json. Fresh checked TU builds gave the following positional mismatch counts against MDKD3D.

| Function | Oracle / built body bytes | Body before -> after | Known body before -> after | With owned prefix before -> after | Result |
|---|---:|---:|---:|---:|---|
| event_loop_ | 1548 / 1544 | 961 -> 961 | 893 -> 893 | 974 -> 974 | DIFF |
| FALL3D_RenderAliens_ | 968 / 928 | 410 -> 410 | 398 -> 398 | 415 -> 415 | DIFF |
| do_bullet_camera_ | 436 / 436 | 229 -> 229 | 223 -> 223 | 229 -> 229 | DIFF |

Run `python -B build/bugfix1/count.py before` and `python -B build/bugfix1/count.py after` from the root. The first uses git show for baseline sources. The second uses the working tree. before.json and after.json record the measurements. The script uses tools/semdiff.py rebuild and resolves available fixups even for unequal extents. It compares bytes at equal offsets, counting missing trailing bytes. Body starts at the function VA. Known body excludes unresolved fields. The inclusive totals use the full comparison buffers including 56, 20 and 0 leading bytes respectively. For completeness, comparing gate buffers directly (raw for unequal sizes) gives 1144 -> 1145, 456 -> 456 and 229 -> 229. Unresolved fields and offsets limit all such counts to diagnostics.

Capstone operands in the rebuilds agree with the corresponding oracle operations documented in research/wcctrace1/probes.json.

* event_loop_ now tests and clears 00490638 at 0040211a and 0040217e (oracle 0040211d and 00402181). Both previously referenced 00573b60. ENDLEV_HandleDamp_ remains STRICT and stores 1 at 00490638 at instruction 0040b7da. Other units still reference level_over.
* FALL3D_RenderAliens_ case 2 loads ECX from +2c8 at 00411d8c (oracle 00411db6), replacing +2b0. The allocation using __LINE__ remains at line 2169.
* do_bullet_camera_ now has one call to 004339a0 at 00461ce5 (oracle 00461ce4), replacing 00433b28. The two source branches retain -1 and 1 and use the void set_eye(int) signature in state_scale.c.

## Interpretation and limitations

The operand evidence supports these source repairs. The instruction offsets still differ and no positional metric improved. No whole-function behavioural equivalence is inferred. No promotion or ledger change. The matching packed extern mirrors endlev.c because that TU is outside scope and tools/idata.py checks the full include digest. Keep these declarations synchronized until a shared header can be reviewed with the pinned inputs.

The causes of the remaining differences are open. Compare control flow and instruction selection around the first divergence in each function before attempting further changes. No speculation about the original C spelling is needed.

## Gate replay

Run the following from the root. run.py sets MDK_SCRATCH and redirects idata.BUILD_DIR into this lane, then invokes each unmodified tool through runpy. See the corresponding .log files.

```
python -B build/bugfix1/run.py tools/test_gate.py
python -B build/bugfix1/run.py tools/test_idata.py
python -B build/bugfix1/run.py tools/verify.py --objcert
python -B build/bugfix1/run.py tools/symbols.py check
python -B build/bugfix1/run.py tools/funcmap.py --check
python -B build/bugfix1/run.py tools/readme.py
```

Canonical results. test_gate passed 74 tests and test_idata passed 8. symbols check passed with 2,347 records and 1,086 matched. funcmap --check passed with 1,379 Ghidra and 1,878 inventory entries. git diff --check passed. The first PowerShell loop split nonempty arguments into characters, causing three usage errors. Corrected invocations above supersede those attempts.

verify.py --objcert and readme.py both failed D34 with source drift in src/main/main.c. tools/idata.py checks recovery.json source hashes before linking. All three edited TUs have accepted peers. None of the three target functions became STRICT, so no new claim qualifies for publication and the canonical recovery.json was left unchanged. This blocks canonical replay. README.md was not rewritten.

## Scratch-only replay

`python -B build/bugfix1/stage.py stage` runs promote.batch on copies of the ledger and symbol catalog, requesting only the existing 6 main, 24 fall_3d and 21 tr_bull claims. See manifest.json and staged.json. The proposal verified 1,086 STRICT functions covering 378,501 bytes. The scratch ledger differs from recovery.json in only three source and three preprocessed hashes (git diff --no-index). Scratch promotion also rewrote symbol provenance and evidence. Do not copy the scratch symbol catalog into config.

`python -B build/bugfix1/stage.py tools/verify.py --objcert` directs both ledger readers and the catalog to the staged copies. `python -B build/bugfix1/preview.py` calls readme.main with only the staged ledger, keeping the original symbol catalog and writing to a scratch README. Neither run changes the oracle, comparison rules or canonical state.

Both scratch checks exited 0. Staged verification covered 112 TUs, 1,086 STRICT (378,501 bytes), 4 RELOC_NORMALIZED, 22 OBJECT_STRICT, 3 SEGMENT_STRICT and 1 SECTION_STRICT (.idata, 3,584 bytes). See staged-verify.log and certificates.json. The preview with the original catalog reproduced README.md byte for byte. PowerShell formats the tools' stderr working-directory announcements as NativeCommandError in the logs even on success.

Next step for integration is to authorize a ledger-only refresh of the six hashes with the original symbol records preserved and rerun canonical verification. The scratch results do not constitute a publication.
