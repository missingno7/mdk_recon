# Apply the three semdiff source-bug fixes (designated integrator, medium)

research/wcctrace1/REPORT.md ("Three probable source bugs") and probes.json: each fix reproduces the original
operand at the corresponding instruction, but the functions stay DIFF elsewhere. They are behaviour fixes: the
source should do what the original does.

1. **main.c, event_loop_:** test and clear `endlev.finished` (00490638), not `level_over` (00573b60).
   ENDLEV_HandleDamp_ (STRICT) sets it.
   - endlev.c defines the packed ENDLEV type locally. Make it visible to main.c the least intrusive way: a
     shared header if no accepted function's bytes change, otherwise a matching extern declaration.
   - Watch `__LINE__`: don't change line counts in files with asserts.
   - Keep `level_over` if other code still uses it.
2. **fall_3d.c, FALL3D_RenderAliens_:** pass `objhideflags` (+0x2c8) to DRAW_objects instead of `standface`
   (+0x2b0), in case 2 at line ~931.
3. **tr_bull.c, do_bullet_camera_:** the original's shared call targets set_eye (004339a0, state_scale.c) and not
   set_stereo_eye. Both branches reach one call; restore it (e.g. `set_eye(stereo_eye ? 1 : -1)` or the shape
   probes.json used) with the right declaration.

**Rules:**
- No accepted STRICT claim may be lost. All three functions stay unclaimed unless one happens to become STRICT;
  if so, publish it through promote with `--scratch build/p4`.
- Record each function's differing-byte count before and after in build/bugfix1/REPORT.md.
- Run test_gate, test_idata, verify.py --objcert, symbols.py check, funcmap --check and readme.py.

You may edit src/main/main.c, src/main/fall_3d.c, src/main/tr_bull.c, a header in src/include if needed,
recovery.json (only if a claim is published) and README.md. No commits.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
