# Infrastructure round 3: bindings, symbol DB v2, lane isolation, diagnostics

Six pilot lanes matched with the base profile (`candidates/{pmem,pgif,palloc,psnd,popt,prdb}/REPORT.md` — read
the "Workflow friction" sections and their binding fixtures `candidates/*/bindings.json`). Typical lane result:
few plain STRICT, most RELOC_NORMALIZED, nearly all STRICT with unproven test bindings. The infrastructure must
now turn that into principled, reviewable acceptance. Ownership: `tools/` (except psxsym/psxiso), `config/`
EXCEPT `config/functions.json` (inventory corrections are proposals: `build/infra/inventory_changes3.md`),
`docs/verification.md`, scratch `build/infra/`. Read-only: `candidates/`, `research/`. Keep `test_gate.py` green and
add a test (with a known-failing control) for each new rule. Keep existing CLI arguments working.

1. Symbol DB v2 (`config/symbols.json`): key = C identifier; fields: va, kind (func/data), status, provenance,
   evidence, aliases, optional `scope` (TU-static `src/dir/file.c`), optional `type`/`size`. Statuses:
   `label` (working, from research/labels), `original-candidate` (PS1/diagnostic name, research/crosswalk
   high rows), `hypothesis` (implied by an accepted byte-equal reference), `lib` (Watcom runtime public identified
   by libscan exact+sites, e.g. fread_, memset_, sprintf_), `import`, `matched` (written by promote),
   `confirmed`. Tools derive the Watcom external spelling from the C name and kind (register convention:
   functions `name_`, data `_name`; record evidence for exceptions, e.g. `__cdecl`/varargs/WinMain/`__stdcall`
   callbacks). Migrate the 467 labels and merge `research/crosswalk/symbols_proposed.json` (159 high rows):
   for a VA with both, the original-candidate name wins and the label becomes an alias; list conflicts in
   `build/infra/symbols_merge.md`. Provide `tools/symbols.py show NAME|VA`, `add`, `check`.
2. Binding rule (document precisely in docs/verification.md): a relocation field resolves via same-object
   symbols, `import`, `lib`, `matched`, `confirmed`, or `hypothesis`. `promote.py --imply` may create hypothesis
   bindings from the candidate being promoted ONLY when: every byte outside the unbound fields is equal; the
   target VA is an inventory function start (calls) or lies in DGROUP/.bss (data); the name↔VA pair is unique and
   does not contradict any existing binding (any status, including labels/original-candidates of another name —
   then the candidate must use the DB name); the binding is recorded with the promoting TU as evidence. A
   hypothesis becomes `matched` when the target's own bytes are accepted. Progress and verify must report
   STRICT split into `closed` (all fields bound by same-object/import/lib/matched/confirmed) and
   `pending-binding` (at least one hypothesis). Never let a hypothesis bind a VA inside another function.
3. Held inventory entries (eligible=False) such as no-caller functions after a terminal instruction: define a
   rule under which a candidate may be accepted at a held start (the extent and start/end evidence come from the
   inventory, never from the candidate; e.g. start follows a terminal instruction + fill, or is address-taken by a
   relocation; end equals the inventory end). Accepted held entries are marked `held-boundary` for review.
4. Data owned by code objects: leading/embedded const aggregates in `_TEXT` (palloc found a genuine 48-byte
   tetrahedron table at 00404B00 inside spans classified padding/unknown; switch tables). Support comparing and
   owning such object-internal data when it is part of the object's `_TEXT` segment, with relocations. Propose the
   inventory correction for 00404B00 in inventory_changes3.md with evidence.
5. Lane isolation and ergonomics: `--scratch DIR` (or env `MDK_SCRATCH`) for cc/try/promote/tumap/xref outputs;
   candidate file's directory on the include path; `--placements FILE.json` (per-TU list of public=VA) for
   try/promote; a dependency report: which placements/bindings a verdict relies on; diff display options that
   hide unresolved-only fields and summarize stack-displacement-only differences (diagnostic only, verdicts
   unchanged); `--json` including segment bytes on request.
6. Attempt memory: port cyberstorm's `tools/notes.py` (per-function hypothesis/attempt ledger, `docs/attempts.jsonl`
   append-only) and a residue classifier like its `parked.py` (SHAPE / SAME-SIZE / HOMES / STACK-SLOTS / RELOC /
   UNPLACED / HELD) operating on try --json receipts.
7. `-zp1` question: compile every pilot candidate TU (read-only copies) under base and base+`-zp1`; report for
   each TU whether code bytes change and which verdicts change. Do not change the base profile; report.
9. Interior switch tables (popt: six functions whose jump tables sit inside the function after code, `-oaxt`):
   support them as owned data inside the function's extent, with their relocations (each entry a HIGHLOW to a
   label inside the same function) resolved against the candidate's own fixups.
8. Publication helper for the integrator: `tools/promote.py --publish` must copy nothing implicitly; document the
   exact integrator sequence (copy reviewed candidate to src/, run promote --imply --publish, verify).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
