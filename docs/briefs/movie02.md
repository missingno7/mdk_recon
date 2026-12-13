# Movie library (MSVC 4.2, COFF): gate support plus integration (one high lane, canonical write access)

Q8 (docs/questions.md): [00485b80,00487c29) is a third-party MVE player library compiled with MSVC 4.2
`/O2 /Ob0 /G4 /Gy`. 49 of 63 bodies are equal with relocation fields substituted (candidates/movie01). It is
COFF linked by WLINK. mve_decode next to it is now STRICT (D30), and its externals are resolved.

You are the designated integrator for this range (no other writer runs).

**Tasks:**
1. Gate support for an MSVC 4.2 COFF unit, analogous to the assembly support (D28/integ6):
   - an `msvc42` profile pinned to C:\tools\msvc42 (cl.exe hash; read-only);
   - tools/cc.py producing COFF; the comparator and object_data reading COFF relocations (DIR32 and REL32) and
     sections (.text, .data, .rdata, .bss);
   - promotion, rebuild stamps and verify.py, with tests (one positive control and one negative control).
   Keep every Watcom rule unchanged.
2. Inventory class: propose decision text (D31) for classifying the range as a third-party library, either in
   the game total or separately (your recommendation, with reasons), applied through funcmap only after I accept
   it. Put the proposal in build/movie02/D31.md and don't apply that part.
3. Matching: continue from candidates/movie01 at medium-style economy:
   - finish the 14 differing bodies;
   - recover the original object membership from the COFF and section order evidence (/Gy gives one COMDAT per
     function);
   - name functions where evidence exists (MVE format strings, the Interplay library, if strings support it).
4. A dry-run publication of the STRICT bodies under the new profile. If D31 is pending, stop at the dry run and
   report.

Run test_gate and verify.py (1008 STRICT, unchanged unless you publish). No commits. Report:
build/movie02/REPORT.md with the YIELD line for the range.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
