# Infrastructure round 5: convert near-matches to proof (designated tools owner)

Ownership: `tools/` (except the new capsule.py, loop.py and test_capsule.py, which another worker owns),
`docs/verification.md`, scratch `build/infra/`. Use `config/symbols.json` only through tools/symbols.py
commands. No src/, recovery.json, config/functions.json or candidates/ edits. No commits.

Every rule change needs:
- written justification in docs/verification.md;
- a passing test and a known-failing control in tools/test_gate.py;
- a proposed decision entry text in your report (the supervisor records decisions).

Accepted state: 434 STRICT / 75 TUs (`python tools/verify.py`).

Read `research/process/proposals/infra5.md` (a ranked queue with byte ceilings and rejection tests),
`research/process/siblings/LESSONS.md` (items 2 and 4), `docs/briefs/infra5_pending.md`, and the lane reports
named below.

## P0: segment placement when a DIFF peer shares the segment
The biggest current blocker. Large gameplay TUs now have whole CONST pools byte-identical to the oracle, but
placement fails because one DIFF function's fixups disagree. Examples:
- candidates/core27/REPORT.md (traverse: 1,788 B CONST, `draw_sniper_bullets` at 0041ee07; 13 RELOC_NORMALIZED)
- candidates/core28 (tr_damp: 1,584 B, 188 incoming fields; 8 RELOC_NORMALIZED)
- candidates/core26 (fall_3d: 1,712 B; 18 RELOC_NORMALIZED)
- candidates/core29 (stream: 856 B; 10 RELOC_NORMALIZED)
- candidates/render07 (5 RELOC_NORMALIZED, 4,412 B)
- candidates/core21 muse5 (19 sites)

Evaluate and, if sound, implement: the segment base may be implied by the agreeing fixups of the candidate
functions being claimed. Requirements:
- complete segment content equals the oracle at that base;
- at least two independent agreeing sites, or a named anchor;
- non-overlap with other accepted segments.

The DIFF peers' disagreeing sites are reported and never accepted. They do not veto a placement proved
independently of them. Write a counterexample analysis: can a wrong base pass? Add controls. Then dry-replay the
lanes above and report the functions and bytes that would become STRICT (closed vs pending).

## P1: initialized self-pointer, keys.c
The keys history cursor 00491174 points into its own `_DATA` (0–3,909 B; candidates/core11/REPORT.md,
object_refs.csv). Propose a reviewed single-contribution rule, or reject it with reasons.

## P2: small, well-specified classes
Use the tests and rejection conditions in proposals/infra5.md:
- indexed negative displacements (-1 in gifwrite at 00420130, -4 in stats at 00431dbb);
- the five-cell pre-scaled switch (core16 00432de0);
- the shared-tail boundary (core09 004153d2) and the other held boundaries;
- callback decoration and ABI (finish callbacks, play_end_movie).

## P3: process and protection
1. **Hermetic gate controls.** The two test_gate controls that silently skip without untracked pilot files must
   use small committed fixtures and must assert that they ran.
2. **Group publication.** `promote.py --batch <manifest>`, one writer:
   - recheck the base hashes under the lock;
   - build all proposed and prior TUs fresh from reviewed sources;
   - verify once;
   - publish atomically or fail the whole group intact, with a recovery journal.

   Test interruption, stale input, conflicting placements and a failing last TU.
3. **Oracle patch class (D14 proposal; docs/questions.md Q1).**
   - Add a reviewed `config/oracle_patches.json` format (site, patched bytes, original bytes with evidence that
     does not come from a candidate).
   - Add a separate verifier class STRICT_RESTORED, never counted as STRICT.
   - Scan all three GOG exes for other crack-style patches (call to mov with a displacement-equal imm, jcc
     converted to jmp/nop at check sites, cdcheck xrefs).
   - Report the sites only. Do not install the config file; the supervisor decides.
4. **Status dashboard** (`tools/status.py`): accepted totals (closed/pending), per-lane dry versus published bytes,
   pending-binding closure targets ranked by sole-blocker bytes (as in research/process/closure.csv and
   targets.csv), held boundaries, and cost per session from research/efficiency (deduplicated by session UUID).

Exit: before/after by VA, fresh verify, symbols check, progress and test_gate on empty and populated state.
Report in `build/infra/REPORT5.md`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
