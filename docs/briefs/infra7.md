# Infra round 7: CONST obligation transitions block real progress (shared blocker)

Four lanes reverted or couldn't promote genuine improvements because the change "lost or changed data obligation
CONST":
- candidates/core27d (fix_connect 0041c22c, a full STRICT body; REPORT.md has the isolated reproduction);
- candidates/core29c (Power150);
- candidates/core25c (two changes to CalculateObjectTFBBOX and peers);
- earlier, the vm01a peers.

When a function's source gains its real literals, the TU's CONST contribution changes (more or reordered
entries). The accepted ledger pins the earlier CONST obligation, so the promotion refuses although the new state
may prove better.

Goal: correct promotion semantics for data obligation transitions, without weakening proof.
- A new candidate state may replace a pinned CONST/CONST2/_DATA obligation when the whole contribution re-proves
  under the current rules (D15-D20, D24) in the new state: all incoming sites agree, initialised content is
  equal, non-overlap holds. Every previously accepted function in the TU must re-prove STRICT with the new
  contribution, and the old obligation must be shown superseded, not merely dropped.
- If the new contribution can't be proven, keep refusing; the error message must say which sites or bytes fail.

Validate on fix_connect (the expected result: it promotes and no accepted function is lost) and on the
core29c/core25c variants if their files are still present. Add regression controls: a transition that loses an
accepted function, and a contribution whose content differs, both still refuse. test_gate must pass and
verify.py must stay at 842 STRICT.

Your files: tools/promote.py, tools/object_data.py, tools/gate.py and their tests; `build/infra7/`. No commits; no
publication (dry runs only). Report: `build/infra7/REPORT.md` with suggested decision text and the dry-run
results for each blocked case.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
