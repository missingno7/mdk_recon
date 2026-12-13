# Trace WCC386 11.0's code generator; add semantic-diff and shape tools (tool and research lane, high)

User-approved direction after research/lemmings95/REPORT.md. The Lemmings 95 project traced its compiler
(MSVC 2.2 C2.EXE) under a debugger:
- it dumped every register-colouring decision, node degrees and neighbours, and the simplify and select order;
- from that it built a Python model reproducing the traced colours, which let it test graph changes before
  searching for source (docs/C2_REGALLOC.md and tools/msvc/c2dbg in refs/external/lemmings95, read-only).

Our research/regalloc1/model.py reproduces WCC386 decisions exactly *given compiler IR*. Lacking IR from C,
model-guided fixes flipped the target decision only 18% of the time (research/regalloc1/regmatch1/REPORT.md).

Ownership:
- write: research/wcctrace1/ (REPORT.md, scripts, traces), new tools tools/semdiff.py, tools/asmshapes.py and
  tools/wcctrace.py with tests tools/test_wcctrace.py, and build/wt1/ (scratch, short path, cleaned);
- research/regalloc1/model.py: read-only; import it.

Don't modify C:\tools: run debuggee copies under build/wt1/. No canonical source, config or recovery edits, and
no commits. Never run game assets. No background processes left running.

**Part A: semdiff (quick, do first).**
tools/semdiff.py: for every unmatched eligible C function, take the aligned instruction pairs with the same
mnemonic and blank out register names. Report what still differs:
- struct field offsets;
- immediates;
- different globals or call targets;
- separately, ebp/esp-relative offsets.

Reuse tools/try.py and compare.py alignment. Run it over all unmatched functions and write
research/wcctrace1/semdiff.csv. Any probable source bug is a lead: list them with a one-line explanation. A test
must show it flags an injected field-offset change and ignores a pure register swap.

**Part B: asmshapes.**
tools/asmshapes.py: compile every combination of a small construct spec (alternatives per marked slot) in the
full TU, group the variants by the exact instruction shape emitted between two markers or for one function, and
list the original's shape last. It shows whether the target shape is reachable and from which family. Include
an example on one structural near miss from research/strict5/small_targets.txt that the small1 lane is *not*
currently on. Check candidates/small1/results.csv if present.

**Part C: tracing WCC386 (main goal).**
WCC386.EXE (C:\tools\watcom-11.0\binnt) is a native Win32 console program. Use a scripted debugger:
- preferably a small Python debugger on the Win32 debug API via ctypes (CreateProcess with
  DEBUG_ONLY_THIS_PROCESS, software breakpoints, register and memory reads);
- or Watcom's own WD.EXE in batch mode if it scripts better.

Steps:
1. **Locate the allocator** in a copy of WCC386.EXE. Use the Open Watcom 1.x code generator source as a map
   (cg/c: regalloc.c, conflict.c, the "savings" logic, sched.c), Ghidra headless (C:\tools\ghidra_12.1_PUBLIC)
   on the copy, and the rules regalloc1 already established. Identify the routine that assigns a register to a
   conflict, the conflict/savings data structures, and the scheduler entry.
2. **Trace a known function:** compile one STRICT MDK function (e.g. find_jump_set_) and one tiny control. Dump,
   per decision: the conflict id, savings, candidate registers, the chosen register, and the scratch-rotation
   state. Show that the dump agrees with regalloc1's model on the same function. That's the validation.
3. **Tool:** tools/wcctrace.py `<src> <function>` prints the decision sequence with source-variable attribution
   where recoverable (temporary and symbol names from the compiler's symbol table, if accessible), and the first
   decision that diverges from the oracle (combine with model.trace_first).
4. **Application test:** on 3 register-allocation near misses not being worked by small1:
   - trace the original-like variant;
   - identify the exact conflict whose savings or tie decides the divergence;
   - use that to propose a natural C change;
   - report the prediction and the outcome.

Compare the prediction rate with regmatch1's 18%.

Final: `STATUS:` plus ≤12 lines:
- semdiff leads (count, top probable bugs);
- whether asmshapes works;
- the trace: allocator located, validation against the model, the tool;
- application results, `YIELD: <functions>, <bytes>` from any exact matches found along the way (keep diffs and
  receipts in research/wcctrace1/).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
