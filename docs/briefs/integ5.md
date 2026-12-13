# Integration round 5: tr_alcmd.c including the 104 KB interpreter (designated integrator)

Same authorization and constraints as round 4 (docs/briefs/integ4.md, build/integ4/REPORT.md). No tool edits,
no commits. Accepted state: 813 STRICT / 97 TUs. Use `promote.py --batch`.

Input:
- `candidates/vm02/tr_alcmd.c` (build 99) plus `research/align/action.diff`: expand TEST_STATE in cases 46,
  197, 221 and 229. Apply it in your own copy and validate with research/align/validate.py.
- Placements in candidates/vm02 and candidates/vm01a.
- Status: tcmd_alien (00440BC8, 103,868 B) is byte-equal modulo 270 relocation fields (RELOC_NORMALIZED); 10 peers
  STRICT, 16 RELOC_NORMALIZED.
- Profile base-d2 (D23) applies automatically.

Work:
1. Resolve the relocation fields and peer bindings as proof under D15-D20: the 32 external identities (script
   identity, target/slide/teleport/shatter globals, unbound calls), the three local data segments, CONST, and
   the debug-segment references the vm01a peers wait on (candidates/vm01a/REPORT.md, data-witnesses.csv). Use
   Mac and PS1 names where the evidence supports them. Record each identity decision with its evidence. Reject
   anything that steers. Anything that needs a rule change goes in the report as one line each, not as a
   workaround.
2. Source review:
   - authenticity: the macros are reconstructions; check they are ordinary C;
   - no placeholders or inserted padding;
   - shared headers in src/include, pack(1), and the inferred-path header comment.
3. Publish whatever is STRICT, in one batch for src/main/tr_alcmd.c, and then the remaining fields.

Report in `build/integ5/REPORT.md`, with per-function verdicts, the identities decided, the open proof items
and `python tools/status.py` before and after.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
