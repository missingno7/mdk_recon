# Task: build the core matching infrastructure (oracle lock, PE reader, function inventory, compile/compare)

Primary oracle (provisional): `assets\gog\MDKD3D.EXE` sha256 fabf7169eeb6bb23b813969350e240cec33b0c1f0407e5dd1fb8dbb9e1c787a5.
Secondary: `MDK95.EXE` (e57bd63b...), `MDK3DFX.EXE` (920292c1...). Watcom 10.x, WLINK 2.18 PE, sections AUTO
(code), .idata, DGROUP (data), .bss, .reloc. Base relocations exist (.reloc) — use them as ground truth for which
code bytes are absolute-address fixups.
Reference design to port (read-only, copy code, adapt, do not run in place): `D:\Prog\cyberstorm_recon\tools`
(pe.py, omf.py, cc.py, compare.py, funcmap.py, libscan.py, promote.py, verify.py, gate.py, test_gate.py,
try.py, show.py, common.py) and `docs/verification.md`. Read cyberstorm's docs/verification.md first.
Your files: `tools/` (all files except `tools/psxsym.py`, `tools/psxiso.py`), `config/oracles.json`,
`config/toolchain.json` (provisional, Watcom 10.6 at C:\tools\watcom-10.6 with hashes; a separate worker is
identifying the exact release/flags — make the profile a config entry, not hard-coded), `docs/verification.md`,
scratch `build/infra/`.

Deliver, with self-tests:
1. `tools/pe.py` PE reader + oracle lock (`config/oracles.json`: file hash, per-section hashes, base-relocation
   set hash; checked on every load; refuse to run on mismatch).
2. Function inventory `tools/funcmap.py` → `build/funcs.json` (+ committed snapshot `config/functions.json`):
   every code byte of AUTO accounted for as function / padding / data-in-code / runtime-library / import thunk /
   unknown. Combine evidence: call targets, relocation targets pointing into code, Watcom prologue/epilogue
   patterns, padding, and a headless Ghidra 12.1 analysis (`C:\tools\ghidra_12.1_PUBLIC\support\
   analyzeHeadless.bat`, project in `build/ghidra/`, export script in `tools/ghidra/`). Record the evidence for
   each boundary. Mark runtime library functions (Watcom CLIB/MATH signatures — port libscan.py, matching against
   C:\tools\watcom-10.6\LIB386\NT\CLIB3R.LIB/CLIB3S.LIB, MATH387R/S etc.).
3. `tools/cc.py` hashed Watcom wrapper (isolated short scratch dir, reduced environment, profile from config),
   `tools/omf.py` OMF object reader, `tools/compare.py` strict function comparator against the oracle: full
   extent incl. owned padding, relocations resolved against the oracle's base relocations and the object's
   fixups (target symbol → oracle address via the symbol DB), result classes STRICT / RELOC_NORMALIZED / DIFF
   with aligned instruction diff output; a `tools/try.py` worker loop.
4. Accepted-state ledger design (`recovery.json`, single writer via `tools/promote.py`), `tools/verify.py` fresh
   full rebuild of all accepted TUs re-proving every match, `tools/gate.py` source-authenticity checks (no inline
   asm/_emit/byte arrays), `tools/test_gate.py` with known-failing controls (a deliberately wrong byte, a wrong
   relocation target, a truncated extent must all fail).
5. `tools/progress.py`: metrics by function count and by bytes, split game vs library vs asm, STRICT vs
   RELOC_NORMALIZED vs other.
6. `docs/verification.md` stating the matching rules and proof levels precisely.
Validate end to end with one trivial real function if you can find one whose C is obvious (e.g. a tiny
leaf); if no match is found that is OK — the infrastructure and its negative controls are the deliverable.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
