# Scoped choice files for permuter v3 (reasoning proposes, the tool enumerates; one medium lane)

Permuter v3 is committed: tools/permute*.py, usage in docs/permuter_draft.md (scoped choice sidecar format and a
worked example). Its 60-minute run classed 48 of 58 near-misses as insert/delete (structural), so random search
can't reach them. Results: research/permtool3/rows.csv. In LameDuke, scoped, agent-written choices solved 5/5
historical cases against 2/5 automatic (research/permsurvey/REPORT.md).

Ownership:
- write: candidates/choice1/ (sidecars, REPORT.md, results.csv) and build/choice1/ (scratch, short paths; clean
  it with `tools/permute.py --clean` at the end);
- canonical sources are read-only. A proof/certificate lane (mdk-objcert1) edits tools/verify.py, gate.py and
  object_data.py. Don't touch those or the permute tools; report tool bugs instead.

**Targets**, in this order (best score after v3 first): alien_target_fire_, restoreWorld_, gf_text_bigleft_,
draw_text_, muse5_plane_, CHUNK_GetBlit_, arena_parse_world_, draw_color_test_, convert_palette_rgb565_,
STREAMER_Update_, then the next ones in rows.csv by score_after.

**For each target:**
- Read the instruction diff. Locate the source statements behind the first differing region; Watcom -d1 line info
  is fine as a diagnostic.
- Write one sidecar with 2-6 named spans and 2-4 natural C alternatives each. Typical ones: the missing or extra
  computation expressed another way, the loop or condition form, a temporary, macro vs inline, struct-copy vs
  field, cast placement. Then run the tool's product enumeration with the pool.
- At most 3 sidecar iterations per target; never resubmit an identical one. Stop after about 20 minutes per
  target.

For any exact match, keep the minimal diff and the tool's replay receipt. Natural C only, no steering
(docs/decisions.md, source-authenticity rules).

Final answer: `STATUS:` plus ≤12 lines: per target the score before → after, and
`YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
