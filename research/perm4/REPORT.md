# Permuter queue 4

Canonical `src/` batch, seed `4404`, requested concurrency `4`, maximum `720 s` per function. The queue contains 34 eligible functions, sorted by initial differing-byte count; relocation-only cases were excluded. The foreground run completed 31 targets before the four-hour wall-time cap. Queue rows 32–34 remain unrun.

## Results

- Strict function extents found: 3 functions, 1,084 bytes total.
- Functions: `ALIEN_Strafe_` at `0045ec18` (476 bytes), `SndPlay_` at `0046f19c` (316 bytes), and `create_sample_buffer_` at `0046f078` (292 bytes).
- The 370 exact candidates are permuter variants for those three function matches (43, 233, and 94 respectively), not 370 distinct functions. Unified diffs for all exact candidates are saved beside this report.
- Reviewed mutations are natural C: local declaration splitting/reordering, expression operand reordering, and brace/condition spelling variations. No dummy locals, `volatile`, inline assembly, `_emit`, or `#pragma aux` appeared; none were rejected for mutation style.
- Whole-TU `promote.py` dry runs were attempted for all three matches and each was rejected because unrelated `src/main/tr_alcmd.c` CONST/_BSS data obligations changed. No result was published.

`results.csv` records each completed target and dry-run status. `queue.csv` records the full ordered queue. Individual run summaries and scratch state are under `build/perm/` and `build/perm4/`.
