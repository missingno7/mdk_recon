# Working contract (mdk_recon)

Goal: readable C source (plus genuine assembly modules where the original was assembly) for MDK (Shiny
Entertainment, 1997) that the original Watcom toolchain compiles back to the original bytes of the primary
oracle. Proof is strict and per function first, then per object (TU), later per section and image.

## Hard rules
- `assets/` holds the original files. Read-only: never modify, patch, move or run them. Their hashes are in
  `config/asset_hashes.json`. Derived copies go to `extracted/` (regenerable, never committed). One exception (D56):
  `tools/rundir.py` makes hash-checked copies in `build/rt/<name>` for controlled runtime testing of the original and our builds.
- `refs/external/` holds third-party checkouts (mdk-godot, mdk-sdl, mdk-recomp). Read-only evidence; their
  names are reconstructed labels unless the evidence says they come from original symbols.
- Never derive expected bytes from a candidate. No inline asm, `_emit`, byte arrays or `#pragma aux` code bytes
  standing in for compiled C. Hand-written assembly is legitimate only for modules with evidence they were
  assembly in the original. One exception (D45, D49, D50): the original's eighteen `inasm_` routines in `src/include/inasm.h`,
  `src/include/inasm_pc.h` and `src/include/inasm_cpu.h`, pinned by hash. Each was admitted on its own evidence; none is a precedent.
  Call them where the original bytes contain them; never edit those headers or add another body. They are not a shortcut: instructions that a C spelling could give are compiled C, however hard they are to match.
- Keep these result classes separate, always: STRICT (every byte of the extent equal, relocations resolved to
  the right targets), RELOC_NORMALIZED (equal after masking relocation fields, targets unproven), EQUIVALENT
  (behaviourally equivalent, bytes differ), UNRESOLVED. Only STRICT counts as matched.
- Function boundaries, the function inventory and the verifier are canonical inputs. Changing them to improve a
  number is forbidden; a correction needs a written justification in `docs/decisions.md` and a review.
- Record negative results and unsuccessful experiments (`docs/` and `research/<topic>/`), not just successes.
- Use short scratch paths for Watcom (the 10.6 NT loader crashes on long paths).

## Layout
- `port/` the native SDL3 build (D57): its own CMake project; it compiles the game units of `src/` and adds
  platform code. It must build without Watcom, the original files or anything of the matching side. Edits to `src/`
  made for the port keep every accepted function STRICT.
- `config/` pins: asset hashes, oracles, toolchain, symbol database.
- `tools/` the only project tools (Python 3, run from repo root).
- `src/<dir>/<file>.c` one file per original TU, named after the embedded `..\mdksrc\<dir>\<file>.c` path.
- `research/<topic>/` research outputs (reports + machine-readable data). One owner per topic directory.
- `docs/` project knowledge base: status, findings, decisions, references, open questions.
- `build/`, `candidates/`, `extracted/`, `refs/` scratch or derived; not committed.

## Roles
The supervisor session is the single integrator: it owns `config/`, `docs/`, accepted state, commits and
publication. Workers get a disjoint directory (`research/<topic>/`, `build/<lane>/`, `candidates/<lane>/`, or
explicitly named tool files), and report results; they do not edit files outside their assignment, do not
commit, and never leave background processes running.

## How to match a function
Split the work by what each side is good at:
1. **Structure is for people and agents.** Every block, call, loop, branch, constant and memory access of the
   original, with the right types and the right repeated code. `tools/bsearch_try.py` scores a candidate in under a
   second and lists the regions that do not align.
2. **Spelling is for the search.** `tools/bsearch.py` tries hundreds of thousands of natural variants (declaration
   order, scopes, temporaries, casts, statement and loop forms) in minutes. `tools/bsearch_all.py` runs it over many
   functions and picks up `candidates/<lane>/ready/<va>.c`. Do not hand-tune registers, stack slots or scheduling.
   When the search stalls, run `tools/missing.py VA` (what no version ever produced, which versions complete each other) and, if only stack homes differ, `research/stackslots/reorder.py VA`. Then look for the cause of the first difference: `tools/like.py --at VA N` lists accepted functions whose
   original code has the same instruction pattern, so their source shows a spelling that produces it.
3. **Hits need judgement.** `tools/bsearch_min.py` reduces a hit to the edits that matter. Find out why the compiler
   needed them and write the natural equivalent (D43). Never publish the mechanical form.
   A version with corrected logic may score worse at first. Queue it anyway: the search recovers the spelling, not the logic.
   Keep the line count of files that pass `__LINE__`.
   When a function reads globals, run `tools/members.py` on it, also from the plain `src/` version: reading a global as a member of its
   structure (`damp_loc`, `GAME_STATE`) instead of a separate `extern` changes the code, and the search cannot try that.
4. **A session that reads itself again is the cost.** Agents use the short loop: `tools/packet.py VA` once (body, declarations, PS1 locals,
   original code, differences, causes already tried), then `tools/round.py VA VARIANTS --lane NAME` (tests 5 to 30 hand-written causes,
   searches from the best two, reports briefly). `tools/best_bodies.py` refreshes the starting points (`--deep` looks at every stored file). Brief: `docs/briefs/reason_then_search.md`.
   After a change of `tools/bsearch*.py` or `tools/forms.py` run `tools/test_bsearch.py` and `tools/test_forms.py --sabotage`. A low score can belong to a wrong program: read the code before you follow it.
5. **Only the gate proves a match.** `tools/pubmk.py`, then `tools/promote.py`. Search results are leads. First run `tools/stable.py TU` on every changed file: an added
   include can make an unrelated function of the file compile differently from run to run.

A near miss is almost always our own spelling, not missing context: about 900 accepted functions have identical code
in MDK3DFX, where everything around them differs.

## Toolchains available locally
`C:\tools\watcom-{9.5a-nt,9.5b,9.5c-nt,10.0,10.0a,10.5,10.5-pck,10.6,11.0}`, `C:\tools\openwatcom-1.4`,
`C:\tools\tasm-*`, `C:\tools\masm-*`, `C:\tools\dx5sdk` etc., Ghidra `C:\tools\ghidra_12.1_PUBLIC` (headless:
`support\analyzeHeadless.bat`), capstone in Python. See `C:\tools\CATALOG.md`. Do not modify `C:\tools`.

Sibling project with the closest target (Watcom 10.6, Win32 PE, WLINK 2.18): `D:\Prog\cyberstorm_recon`
(read-only; its `tools/` and `docs/watcom_playbook.md`, `docs/verification.md` are the reference design).
