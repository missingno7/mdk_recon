# MDKD3D symbol label proposal

## Result

This is a non-binding **label** proposal, not evidence that any spelling is an original symbol. `symbols_labels.json` uses the documented schema with `status: label`; verifier binding remains limited to confirmed or matched symbols.

- Named candidate records: 792 (Godot ApplyNames/notes, SDL, and config-key-derived candidates).
- Unique VAs in `labels.csv`: 555; working symbols selected: 467.
- Godot ApplyNames function VAs: 95; canonical function starts with recorded extents: 95.
- ApplyNames disassemblies checked by `python tools/show.py VA`: 95; failures: 0.
- Embedded `..\mdksrc\` path strings referenced by ApplyNames bodies: 6.
- Config-key destination pointers added as guessed candidates: 95; they are not original debug names.
- Demo correspondence records mapped to retail VAs: 89. The CSV has no label/name field; mappings are retained as corroborating metadata, with no names invented from its evidence text.
- Named source records for other executables excluded: 8.

Address classes (one row per VA): {'code-interior': 8, 'data': 263, 'func': 278, 'synthetic-vm-case': 6}.

Conflict/exclusion rows by type: {'claim_contradiction': 3, 'excluded_noncanonical_address': 14, 'same_name_multiple_vas': 14, 'same_va_different_names': 37}.

## Evidence and rules

- Inputs read: `research/external/godot_functions.csv`, `godot_globals.csv`, `sdl_functions.csv`, `sdl_globals.csv`, `godot_config_keys.csv`, `claims.md`, `research/demo/correspondence.csv`, `config/functions.json`, and the MDKD3D ranges in `config/oracles.json`.
- Canonical function starts and half-open extents come only from `config/functions.json`. Section membership comes from the MDKD3D oracle lock: AUTO 00401000–0048f000, DGROUP 00490000–0049c000, .bss 0049c000–0059b000; ends are exclusive.
- `func` means exact inventory start. `data` means the VA lies in DGROUP or .bss. Other addresses are retained in `labels.csv` with an exclusion class and do not enter `symbols_labels.json`.
- Provenance is `reconstructed-label` when the source table marks it reconstructed, and `guessed` when the source is guessed or a config-key destination mapping. Each source row remains a separate candidate in `candidate_labels_json`.
- Selection order is Godot ApplyNames, Godot notes, SDL, then config-key-derived guesses; reconstructed labels precede guessed labels within a source tier. Ties use lexical source, normalized name, VA, then input row order. A global pass prevents duplicate C identifiers across VAs; if no unique candidate remains, the VA receives no working label. Names are lowercased and punctuation mechanically normalized; no semantic prefixes or collision suffixes are invented.
- Any non-start inside the `script_run` inventory extent 00440bc8–0045a184 is flagged `synthetic-vm-case`, including the switch table/case addresses from the notes, and excluded. Other function interiors and owned tails are also excluded.
- Claims were attached by VA. `str_equal_nocase` and `strn_equal_nocase` are directly contradicted by the byte-comparison claims; `palette_lut` is directly contradicted by the claim that the source paragraph mixed MDK95 and D3D addresses. Related behavioral claims are retained in candidates but do not invalidate otherwise unrelated labels.

## Verified facts

- The inventory contains each listed ApplyNames VA as a start or shows it is not a canonical start; exact end and byte size are recorded in `applynames_extents.csv`.
- The code interior/synthetic case classifications follow the inventory half-open owner extent and are additionally checked with disassembly. Example commands: `python tools/show.py 00401464` and `python tools/show.py 00440bc8`; the latter shows the dispatch table at 00440d4c, the indirect jump through it at 00441166, and internal handler blocks through 0045a181. `python tools/show.py 00440d4c` returns `KeyError`, confirming it is not an inventory start.
- The MDKD3D image was read via `pe.load('mdkd3d')`, which checks its configured lock. Scanning mapped sections found 25 literal `..\mdksrc\` path strings; references were assigned only when an ApplyNames function's `show.py` disassembly contains the relocated string VA.
- Exact candidate and conflict totals are in the CSV/JSON outputs; source claims remain provenance, not proof of original source symbol spelling.

## Supported hypotheses and speculation

- Godot ApplyNames spellings are the strongest working labels because the external research records tie them to `tools/ghidra/names.txt`; they remain reconstructed labels and are not confirmed original symbols.
- SDL associations and config-key destination names are weaker working labels. A config key may name a runtime variable without being the original C identifier.
- A source path reference establishes the TU path string referenced by that body; it does not prove complete function provenance or a strict match.

## Negative results and open questions

- The demo correspondence input has no label field, so it cannot supply a distinct candidate spelling. Its confidence/evidence is carried by VA in `labels.csv`.
- Some candidates are code interiors, synthetic VM case labels, non-symbol notation, contradicted spellings, or duplicate C names. Those are visible in `labels.csv` and `conflicts.csv`; they are not silently promoted.
- ApplyNames path scan only detects a relocated direct reference visible in the canonical disassembly. An indirect path flow or a string not encoded as a `..\mdksrc\` literal is not inferred.
- Disassembly failures: `[]`.

## Commands

```powershell
python tools/show.py 00401464
python tools/show.py 00404188
python tools/show.py 00440bc8
python tools/show.py 00440d4c
python -c "import sys; sys.path.insert(0,'tools'); import pe; pe.load('mdkd3d')"
python research/labels/build_labels.py
```

Suggested next step: review `conflicts.csv`, especially same-name cross-VA cases, then selectively promote only labels whose identity and scope are independently supported. Do not copy this proposal to `config/symbols.json` without review.
