# Worker brief: matching MDK functions

You reconstruct C source that Watcom C 11.0 (`wcc386`, profile `base` = `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`)
compiles to the exact bytes of `MDKD3D.EXE` (primary oracle). Read `docs/verification.md` (proof rules) first.
You own only the lane assigned to you.

## Rules
- Write only in `candidates/<lane>/` and `build/<lane>/`. Never edit `src/`, `tools/`, `config/`, `docs/`,
  `research/`, `recovery.json`; never commit; never run `promote.py --publish`; never touch `assets/`.
- Genuine source only: no inline asm, `_emit`, `#pragma aux` code bytes, byte arrays standing in for code, copied
  machine code, fabricated padding. Readable C with real types, structs, control flow. Only exception (D45): you may
  include `inasm.h` and call its six routines in the functions listed in `config/inline_routines.json`. Put the include
  after the file's variable definitions, since its declarations can move them. Never edit it.
- Only STRICT counts. RELOC_NORMALIZED (bytes equal except unbound relocation fields) is reported separately and
  is a valid intermediate result. Never claim STRICT for anything the tools did not print as STRICT.
- Stop a hypothesis family after ~8 tries without new evidence; record what you tried and why it failed.
- Do not start long-running or background processes.

## Search first (round 8)
Read "How to match a function" in AGENTS.md. Before any manual work on a function, look at its search state in
`build/bsearch/all/<va>*/report.json`. Deliver structural improvements as `candidates/<lane>/ready/<va>.c`
(a full TU copy). The register, stack-slot and permuter advice further down is for the few functions where the
search has stopped and the structure is proven right.

## Evidence sources (use all of them)
- `python tools/show.py VA` disassembly with relocations; `python tools/xref.py VA` callers/callees/data/strings/
  `..\mdksrc\` path references; `python tools/tumap.py` path-string TU anchors.
- `config/functions.json` canonical inventory (kinds: function, runtime-library, asm-candidate, import thunk...).
  Function boundaries are canonical. If you believe one is wrong, report it with evidence; do not work around it.
- `config/symbols.json` working labels (status `label`, from mdk-godot/mdk-sdl; reconstructed, not original).
  Before naming a callee/global, check whether it already has a label; use it.
- ORIGINAL names/types: `research/ps1/functions.json`, `globals.json`, `types.json`, `types_render.h` (PS1 port
  debug symbols; C++ files `C:\psx\mdk\X.CPP` that correspond to PC `..\mdksrc\{main,share}\x.c`; names are
  C++-mangled, e.g. `tcmd_alien__FP10alien_data` = `tcmd_alien(alien_data *)`; PC is C so use the base name).
  PS1 struct layouts differ from PC in places (verify offsets against the PC code). `research/crosswalk/` (when
  present) maps PS1 names to PC addresses — prefer its high-confidence rows.
- Unoptimized Aug-1996 DOS demo: `research/demo/correspondence.csv` (demo VA ↔ MDKD3D VA), `MDKDEMO.asm.txt`
  (its disassembly) — shows statement order, locals, expression grouping without optimization; `lines.csv`.
- Assert/diagnostic calls carry `__FILE__` (`..\mdksrc\dir\file.c`) and `__LINE__`: compile with
  `--tu src/<dir>/<file>.c` and keep such calls on their original line numbers (the line is an immediate).
- `docs/watcom_playbook_cyberstorm.md`: symptom → what-to-try table from two Watcom projects (Rayman was C with
  `-oaxt -5r`, very close to this target). Rows are hypotheses here.
- Secondary oracles MDK95.EXE and MDK3DFX.EXE contain most of the same code at other addresses: a function that
  is STRICT in D3D is usually present there too (useful corroboration, report it if you check).

## Tools added in infra round 3 (use them)
- Set `$env:MDK_SCRATCH = 'build/<lane>'` so all tool scratch goes to your lane.
- `--placements candidates/<lane>/<file>.placements.json` (list of public=VA) instead of long `--at` lists.
- `python tools/symbols.py show NAME|VA`: the DB name for a VA. Use it (status original-candidate = PS1/diagnostic
  original name; label = working name). Do not invent another name for a VA that has one.
- `python tools/notes.py show VA` before working on a function someone tried before; record each finished
  hypothesis family with `python tools/notes.py add ...` (lane log under your scratch).
- `python tools/parked.py` classifies non-STRICT residue (SHAPE / SAME-SIZE / HOMES / STACK-SLOTS / RELOC ...).
- Data order: `research/datalayout/REPORT.md`, `layout_model.py`, `solve.py` predict/solve BSS/_DATA/CONST
  placement from declaration order (Watcom 11.0 BSS: size rank, declaration group of 25, PJW hash % 241). Use them
  instead of trial and error; never add fake variables.
- Shared headers: `src/include/*.h` (being created in integration round 1). Include them when present instead of
  re-declaring shared types; put lane-local declarations in `candidates/<lane>/` headers. Game structs are 1-byte
  packed (`#pragma pack(1)`; docs/decisions.md D10).
- TU map: `research/tumap/tus.csv` / `functions.csv` give proposed TU boundaries and names (confidence column).

## Loop
1. Determine your TU: functions in address order between the boundaries you were given; use path strings,
   alignment/fill between objects, data references, and the H-LINKORDER hypothesis (objects appear to be linked
   in roughly alphabetical order of file name). One original object = one file; function order = address order.
2. Write the whole TU into `candidates/<lane>/<file>.c` (shared declarations in `candidates/<lane>/*.h`).
3. `python tools/try.py candidates/<lane>/<file>.c --tu src/<dir>/<file>.c [--at name_=VA] --diff` — compile +
   compare + aligned instruction diff. Watcom register-convention C names get a trailing underscore
   (`foo` → public `foo_`). `--find` searches placement for functions you cannot place by address.
   For calls/data whose binding is not yet accepted, you may supply an UNPROVEN fixture DB with
   `--test-symbols candidates/<lane>/bindings.json` (schema as config/symbols.json) to show STRICT-conditional
   results; list every such binding in your report with its evidence.
4. `python tools/promote.py candidates/<lane>/<file>.c --tu src/<dir>/<file>.c [--at ...]` (dry run) at the end;
   include its output in the report.

## Report (`candidates/<lane>/REPORT.md` + final message)
TU(s) and extents; per function: VA, name (+ provenance: original/label/new), result (STRICT / STRICT with
fixture bindings / RELOC_NORMALIZED / DIFF with residue description); fixture bindings needed; new Watcom 11.0
codegen facts with evidence (trigger → effect, a minimal example); boundary or inventory doubts; what you tried
for each non-STRICT function; next steps.

## Register/stack-slot residue (new)
Before more permutation, trace the allocator: see docs/codegen_rules.md "Stack homes and frame size" and
research/stackslots/REPORT.md ("How to trace a lane"). Report the trace evidence with any residue you leave.

## Mac PowerPC names (new, strongest name source)
`research/mac/pc_names.csv` maps 804 PC functions to original Mac 1.0.1 names with C++ argument types
(643 high confidence; validated by recovering 332/339 PS1 crosswalk names blind), `research/mac/types.csv` and
`pc_types.csv` give struct names. Prefer high-confidence Mac names (with PS1 agreement best) for functions you
write; record the DB name you replace in your report (the integrator renames in the DB). Mac argument types
(e.g. `alien_data *`, `bsp_object *`, `Point3D *`) are evidence for prototypes, not for PC field layouts.
