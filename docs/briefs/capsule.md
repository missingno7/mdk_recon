# Token efficiency tools: TU context capsules, a terse match loop, a lean quickstart

**Measured problem.** About 95% of lane cost is cached context resent every turn. In an astra lane the context
grows from about 15K tokens to a median of 128K by turn 20 and stays there for about 100 turns. Roughly 75K tokens
of it are raw tool output. Per lane, the top contributors were:
- `docs/verification.md` (10-13K, every lane)
- reading `tools/gate.py` or `tools/compare.py` source to understand behaviour (3-6K)
- grepping `research/tumap/functions.csv` and `research/mac/*.csv` (4-8K)
- whole shared headers (3-4K each)
- raw disassembly, xref, decomp and demo dumps (5-12K each)
- full diffs (5-7K)

The goal is to cut the steady-state context and the search turns substantially without weakening proof.

Your ownership: NEW files only:
- `tools/capsule.py`
- `tools/loop.py`
- `docs/quickstart_draft.md`
- tests in `tools/test_capsule.py`
- scratch `build/capsule/`

Do not modify existing tools, docs, config, src or candidates (an integrator is running). Stdlib Python, run
from the repo root with the existing readers (tools/pe.py, omf.py, show.py, xref.py, symbols.py, tumap
data). No commits.

1. `python tools/capsule.py <tu_name|first_va> [--out candidates/<lane>/capsule.md]`: one generated Markdown
   capsule per TU (target 10-20K tokens for a 6 KB TU, scaling sensibly), containing exactly what a lane needs:
   - the TU range, function list (VA, size, DB name and status, Mac name and signature with confidence, PS1
     name), inventory class, holds and boundaries.
   - per function, compact annotated disassembly: labels, calls named, data references resolved to symbol plus
     offset with section, string literals inline, switch tables summarized, fixup sites marked. Not raw show.py
     dumps.
   - callers and callees (one line each), accepted-state status of callees and data (matched, pending,
     hypothesis).
   - data the TU references: CONST, _DATA and _BSS ranges with likely ownership (tumap / datalayout) and initial
     bytes for small items.
   - only the struct layouts and prototypes the TU actually touches (from src/include and PS1/Mac types),
     not whole headers.
   - prior attempts and notes (`tools/notes.py`) and the current ledger claims in the range.
   - demo (unoptimized 1996 build) correspondence if research/demo has a pair: the slice only.
   - the exact reproduction commands for this TU.
   Make it deterministic and hash-stamped (inputs' hashes in a header) so staleness is detectable.
2. `python tools/loop.py <candidate.c> --tu <path> [--placements ...]`: one call that compiles, compares and
   classifies, printing at most about 60 lines:
   - a per-function verdict table
   - for the first N differing functions, an aligned side-by-side window around each first difference
     (oracle vs candidate, symbols resolved)
   - the parked.py residue class
   - for stack or register residue, a pointer to the allocator tracer command
   Full receipts go to files. It must use the same comparison as tools/try.py (call it or its functions, no
   reimplemented proof) and say so.
3. `docs/quickstart_draft.md`: a 1-2 page lane quickstart replacing the need to read docs/verification.md during
   matching. Start from `research/process/proposals/quickstart.md` but use only commands and options that exist
   (check `promote.py --help`). Tested PowerShell snippets, no `rg` (not installed; use Select-String), explicit
   UTF-8. Link verification.md sections by symptom.
4. Validate. Generate capsules for 3 TUs already worked:
   - `tr_pick` (core06)
   - `keys` (core11)
   - `draw_tri` (render09)
   Compare against what those lanes actually read (their rollouts under
   `~/.codex/sessions/2026/12/12/`; sessions 01a26c26-033a…, 01a26c26-038a…, 01a26c3e-ccb4…). Report capsule
   size vs. tokens of raw reads and whether each fact the lane needed is present. Include test_capsule.py
   determinism and staleness tests.

Report: sizes, coverage check, estimated per-lane token saving, and the proposed integration (brief template
changes; where capsules live; who regenerates them).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
