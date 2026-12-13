# Improve tools/permute.py: throughput and coverage (tool work, one lane)

Measured on permuter queue 5, which is running now with its own copy at build/perm5/permute.py; don't touch
that copy or that run:
- **Host underused.** The host has 32 logical CPUs, but the runs use `workers=4` and the load stays 0.05-0.4.
  That's about 3-5 trials per second per function.
- **Mutation coverage is thin.** 5 of 19 functions were "exhausted" in under 1 second, or after 1-104 trials
  (draw_color_test_, _window_proc@16, joy_axis_, mouse_axis_, password_shift_, CHUNK_GetBlit_): the
  generator found almost no applicable edits.
- **Wins so far:** all three of queue 4's matches were plain declaration reorders of locals. The census in
  research/blockers1 puts most residue in register choice and stack homes.

Ownership:
- write: tools/permute.py, tools/permute_*.py, tools/test_permute.py, docs/permuter_draft.md, and scratch
  build/pt2/ (short paths);
- read: everything.

Don't edit src/config/other tools. No commits. No background processes left running.

**Tasks:**
1. **Throughput.**
   - Add a queue mode: many target functions run concurrently, with a global worker pool sized from the CPU
     count (default about 75% of logical CPUs, capped by a load check), and a per-function time budget.
   - Cache the preprocessed TU once per function if cc.py allows it.
   - Measure trials per second before and after on the same function and seed.
2. **Opportunistic scoring.** Every compile already builds the whole TU. Score every unclaimed eligible function
   in that TU on each compile, and record any that become exact, even when it isn't the target. Peer protection
   stays as it is.
3. **Coverage.**
   - Add natural-C mutations for the cases above:
     - declaration splitting and merging (`int a, b;` ↔ two lines) and moving a declaration into the innermost
       block that uses it, or out of it;
     - swapping the order of independent statements;
     - `x += y` ↔ `x = x + y`;
     - pre- and post-increment in statement context;
     - comparison operand swap (`a < b` ↔ `b > a`);
     - `if` / `else` arm inversion with a negated condition;
     - temporary introduction for a repeated subexpression, and its removal;
     - parameter-local copy removal.

     Keep them natural: no dummy locals, volatile or asm.
   - Report the generator's applicable-edit count per function, so an exhaustion is visible up front.
4. **Validation.**
   - Benchmark: starting from the pre-fix sources (git show HEAD~N for queue 4's three wins: tr_alops.c
     ALIEN_Strafe_, winsound.c SndPlay_ and create_sample_buffer_; see research/perm4/*.diff), measure time to
     the match.
   - Show that the new mutations apply to the six functions above, with their edit counts.
   - tools/test_permute.py must pass.
   - Don't publish anything.

Report in build/pt2/REPORT.md. Final answer: `STATUS:` plus ≤10 lines including trials/sec before→after and the
benchmark time-to-match.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
