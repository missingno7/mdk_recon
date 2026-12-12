"""Build a reviewed, non-binding label proposal from the pinned research inputs."""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "research" / "labels"


def read_csv(rel: str) -> list[dict[str, str]]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(rel: str, fields: list[str], rows: list[dict]) -> None:
    with (OUT / rel).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def hexva(value: str | int) -> int:
    if not isinstance(value, str):
        return value
    return int(value, 16) if not value.lower().startswith("0x") else int(value, 0)


def va_text(value: int | None) -> str:
    return f"{value:08x}" if value is not None else ""


def normalize_name(value: str) -> str:
    # Existing snake_case is retained. Punctuation/spacing is normalized mechanically;
    # no semantic prefix or suffix is added to repair a collision.
    name = re.sub(r"[^A-Za-z0-9_]", "_", value.strip()).lower()
    return re.sub(r"_+", "_", name).strip("_")


def is_c_identifier(value: str) -> bool:
    return bool(re.fullmatch(r"[a-z_][a-z0-9_]*", value))


def claim_rows() -> list[dict[str, str]]:
    result = []
    for line in (ROOT / "research" / "external" / "claims.md").read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("|"):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) < 5 or cols[2].lower() != "contradicted":
            continue
        result.append({"repo": cols[0], "source": cols[1], "status": cols[2], "claim": cols[3], "evidence": cols[4]})
    return result


def candidate_claims(candidate: dict, claims: list[dict[str, str]]) -> tuple[str, list[dict[str, str]]]:
    va = candidate["va_int"]
    name = candidate["normalized_name"]
    matched = []
    for claim in claims:
        # Claims address tokens are preferred-VAs in this report. Ignore constants that do not
        # fall within a mapped MDKD3D section.
        nums = [int(x, 16) for x in re.findall(r"(?<![0-9a-fA-F])(?:0x)?([0-9a-fA-F]{6,8})(?![0-9a-fA-F])", claim["claim"] + " " + claim["evidence"], re.I)]
        if va in nums:
            matched.append(claim)
    if not matched:
        return "none", []

    direct = False
    for claim in matched:
        text = (claim["claim"] + " " + claim["evidence"]).lower()
        # The claims explicitly disprove the ApplyNames "nocase" interpretation at these VAs.
        if "nocase" in name and ("without regard to case" in text or "a and a differ" in text or "masks bit 5" in text):
            direct = True
        # This prose label places a palette table at an address whose MDKD3D bytes are code;
        # claims.md specifically says the paragraph mixed MDK95 and D3D addresses.
        if name == "palette_lut" and "software exe function entry" in text:
            direct = True
    return ("label_contradicted" if direct else "related_behavior_contradicted"), matched


def main() -> None:
    inventory = json.loads((ROOT / "config" / "functions.json").read_text(encoding="utf-8"))
    oracle = json.loads((ROOT / "config" / "oracles.json").read_text(encoding="utf-8"))
    lock = oracle["oracles"]["mdkd3d"]["lock"]
    image_base = lock["image_base"]
    sections = []
    for s in lock["sections"]:
        start = image_base + s["rva"]
        sections.append({"name": s["name"], "start": start, "end": start + s["extent"]})
    funcs = {va_text(hexva(f["va"])): f for f in inventory["functions"]}
    sorted_funcs = sorted(inventory["functions"], key=lambda f: hexva(f["va"]))
    text_start, text_end = (hexva(x) for x in inventory["text"])

    def section_at(va: int) -> str:
        for s in sections:
            if s["start"] <= va < s["end"]:
                return s["name"]
        return "outside-image"

    def owner_at(va: int) -> dict | None:
        for f in sorted_funcs:
            if hexva(f["va"]) <= va < hexva(f["end"]):
                return f
        return None

    # Candidate rows preserve each named source record, including same-name repeats.
    candidates: list[dict] = []

    def add_candidate(va: int, name: str, provenance: str, source_category: str,
                      source: str, source_kind: str, notes: str, signature: str = "") -> None:
        if not name.strip():
            return
        n = normalize_name(name)
        candidates.append({
            "va_int": va, "va": va_text(va), "name": name.strip(), "normalized_name": n,
            "provenance_class": provenance, "source_category": source_category,
            "source": source, "source_kind": source_kind, "notes": notes,
            "signature": signature,
        })

    source_sets = [
        ("research/external/godot_functions.csv", "godot_function"),
        ("research/external/godot_globals.csv", "godot_global"),
        ("research/external/sdl_functions.csv", "sdl_function"),
        ("research/external/sdl_globals.csv", "sdl_global"),
    ]
    excluded_other_exe = 0
    source_counts = defaultdict(int)
    apply_names_va = set()
    for rel, origin in source_sets:
        for row in read_csv(rel):
            if row.get("exe", "").upper() != "MDKD3D.EXE":
                if row.get("name", "").strip():
                    excluded_other_exe += 1
                continue
            name = row.get("name", "").strip()
            if not name:
                continue
            notes = row.get("notes", "")
            kind = row.get("kind", "")
            if "ApplyNames func" in notes:
                source_category = "godot_applynames"
                apply_names_va.add(hexva(row["address"]))
            elif "ApplyNames data" in notes:
                source_category = "godot_applynames"
            elif origin.startswith("godot_"):
                source_category = "godot_notes"
            else:
                source_category = "sdl"
            provenance = "guessed" if kind.strip().lower() == "guessed" else "reconstructed-label"
            add_candidate(hexva(row["address"]), name, provenance, source_category,
                          row.get("source", ""), kind, notes, row.get("signature", ""))
            source_counts[source_category] += 1

    # A config key maps a literal spelling to a destination VA. That is useful naming evidence,
    # but it is not an original debug symbol, so it remains guessed and lower priority.
    config_key_count = 0
    for row in read_csv("research/external/godot_config_keys.csv"):
        if not row.get("variable_va", "").strip() or not row.get("name", "").strip():
            continue
        add_candidate(hexva(row["variable_va"]), row["name"], "guessed", "godot_config_key",
                      f"research/external/godot_config_keys.csv:index={row['index']};record={row['record']};key_va={row['key_va']}",
                      "verified config key spelling and variable pointer; not a debug symbol", "")
        config_key_count += 1

    claims = claim_rows()
    # Attach claim results and deterministic rank to each candidate.
    source_rank = {"godot_applynames": 0, "godot_notes": 1, "sdl": 2, "godot_config_key": 3}
    for i, c in enumerate(candidates):
        c["candidate_id"] = i
        c["claim_assessment"], c["matched_claims"] = candidate_claims(c, claims)
        c["claim_refs"] = [{"source": q["source"], "claim": q["claim"], "evidence": q["evidence"]} for q in c["matched_claims"]]
        c["c_identifier"] = is_c_identifier(c["normalized_name"])
        c["not_symbol_note"] = "not a symbol" in c["notes"].lower()
        c["symbol_eligible"] = (c["claim_assessment"] != "label_contradicted" and c["c_identifier"] and not c["not_symbol_note"])
        c["rank"] = (source_rank.get(c["source_category"], 99),
                     0 if c["provenance_class"] == "reconstructed-label" else 1,
                     c["source"].lower(), c["normalized_name"], c["va"], c["candidate_id"])

    # Determine inventory/section classification for each address.
    def classify(va: int) -> tuple[str, dict | None]:
        f = funcs.get(va_text(va))
        sec = section_at(va)
        if f:
            return "func", f
        if sec in ("DGROUP", ".bss"):
            return "data", None
        owner = owner_at(va)
        if owner:
            owner_start = hexva(owner["va"])
            if owner_start == 0x00440BC8 and va != owner_start:
                return "synthetic-vm-case", owner
            if va < hexva(owner["code_end"]):
                return "code-interior", owner
            return "owned-tail", owner
        if text_start <= va < text_end:
            return "AUTO-unclaimed", None
        return ("non-code", None)

    # The locked PE is only read through pe.load; show.py provides canonical extent disassembly.
    sys.path.insert(0, str(ROOT / "tools"))
    import pe  # noqa: E402

    image = pe.load("mdkd3d")
    path_strings: dict[int, str] = {}
    needle = b"..\\mdksrc\\"
    for s in image.sections:
        data = image.read_va(image.image_base + s.rva, s.extent)
        low = data.lower()
        offset = 0
        while True:
            p = low.find(needle, offset)
            if p < 0:
                break
            end = data.find(b"\0", p)
            literal = data[p:end if end >= 0 else p + 200].decode("latin-1")
            path_strings[image.image_base + s.rva + p] = literal
            offset = p + len(needle)

    apply_extent_rows = []
    disasm_checks = 0
    disasm_failures = []
    apply_names_by_va = defaultdict(list)
    for c in candidates:
        if c["source_category"] == "godot_applynames" and c["va_int"] in apply_names_va:
            apply_names_by_va[c["va_int"]].append(c)
    for va in sorted(apply_names_va):
        f = funcs.get(va_text(va))
        rows = apply_names_by_va.get(va, [])
        names = sorted({c["normalized_name"] for c in rows})
        refs: list[str] = []
        checked = False
        result_code = "not_inventory_start"
        if f:
            command = [sys.executable, str(ROOT / "tools" / "show.py"), f"{va:08x}"]
            proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
            result_code = str(proc.returncode)
            disasm_checks += 1
            if proc.returncode == 0:
                checked = True
                out = proc.stdout.lower()
                for path_va, literal in path_strings.items():
                    key = f"0x{path_va:x}"
                    if key in out and "highlow@" in out:
                        # Confirm the target appears on a disassembly line carrying a relocation.
                        if any(key in line and "highlow@" in line for line in out.splitlines()):
                            refs.append(literal)
            else:
                disasm_failures.append({"va": va_text(va), "error": proc.stderr[-500:]})
        apply_extent_rows.append({
            "va": va_text(va), "names": ";".join(names), "inventory_start": bool(f),
            "extent_end_exclusive": va_text(hexva(f["end"]) if f else None),
            "size_bytes": f["size"] if f else "", "code_end_exclusive": va_text(hexva(f["code_end"]) if f else None),
            "inventory_eligible": f["eligible"] if f else "", "section": section_at(va),
            "path_string_referenced": bool(refs), "tu_paths": ";".join(sorted(set(refs))),
            "show_disassembly_checked": checked, "show_exit_code": result_code,
            "sources": " | ".join(sorted({c["source"] for c in rows})),
        })

    # Demo correspondence contains no label/name field. Retain all mapped evidence alongside the
    # label row without fabricating a candidate name.
    demo_by_va = defaultdict(list)
    for row in read_csv("research/demo/correspondence.csv"):
        target = row.get("retail_MDKD3D_address", "").strip()
        if not target:
            continue
        va = hexva(target)
        demo_by_va[va].append({"demo_address": row["demo_address"], "confidence": row["confidence"], "evidence": row["evidence"]})

    va_set = {c["va_int"] for c in candidates} | set(demo_by_va)
    candidates_by_va = defaultdict(list)
    for c in candidates:
        candidates_by_va[c["va_int"]].append(c)

    # Greedy global winner selection follows the documented rank and prevents duplicate C names.
    # If a preferred label conflicts across VAs, the later VA can use a distinct lower-ranked alias.
    working_by_va: dict[int, dict] = {}
    used_names: dict[str, int] = {}
    all_occurrences = sorted((c for c in candidates if c["symbol_eligible"]), key=lambda c: c["rank"])
    for c in all_occurrences:
        va, name = c["va_int"], c["normalized_name"]
        address_class, _ = classify(va)
        if address_class not in ("func", "data") or va in working_by_va:
            continue
        if name in used_names:
            continue
        working_by_va[va] = c
        used_names[name] = va

    # Add name outcome per candidate, useful when auditing source conflicts.
    for c in candidates:
        winner = working_by_va.get(c["va_int"])
        if winner and winner["candidate_id"] == c["candidate_id"]:
            c["selection"] = "working_label"
        elif winner:
            c["selection"] = "alternate_or_lower_priority"
        elif c["symbol_eligible"] and c["normalized_name"] in used_names and used_names[c["normalized_name"]] != c["va_int"]:
            c["selection"] = "suppressed_duplicate_name_at_other_va"
        elif not c["symbol_eligible"]:
            c["selection"] = "excluded_candidate"
        else:
            c["selection"] = "no_working_label"

    # Label table has one row per named candidate VA plus every mapped demo VA.
    label_rows = []
    for va in sorted(va_set):
        address_class, owner = classify(va)
        cs = sorted(candidates_by_va.get(va, []), key=lambda c: c["rank"])
        winner = working_by_va.get(va)
        exclusion = ""
        if address_class == "synthetic-vm-case":
            exclusion = "synthetic VM case/table address; not a canonical function entry"
        elif address_class == "code-interior":
            exclusion = "inside a canonical function body; not a canonical function start"
        elif address_class == "owned-tail":
            exclusion = "owned extent tail; not a canonical function start or data section"
        elif address_class == "AUTO-unclaimed":
            exclusion = "AUTO VA outside canonical function inventory ownership"
        elif address_class not in ("func", "data"):
            exclusion = "outside supported symbol sections"
        elif any(c["not_symbol_note"] for c in cs):
            exclusion = "source explicitly describes notation as not a symbol"
        elif any(c["claim_assessment"] == "label_contradicted" for c in cs) and not winner:
            exclusion = "candidate label directly contradicted by claims.md or has no non-contradicted replacement"
        elif not winner and any(c["symbol_eligible"] for c in cs):
            exclusion = "candidate name collision prevented a unique C identifier"
        elif not cs:
            exclusion = "demo correspondence only; no label/name field provided"
        label_rows.append({
            "va": va_text(va), "section": section_at(va), "address_class": address_class,
            "canonical_func_start": address_class == "func",
            "inventory_end_exclusive": va_text(hexva(owner["end"]) if address_class == "func" and owner else None),
            "inventory_size_bytes": owner["size"] if address_class == "func" and owner else "",
            "inventory_eligible": owner["eligible"] if address_class == "func" and owner else "",
            "owner_va": va_text(hexva(owner["va"]) if owner else None),
            "candidate_labels_json": json.dumps([
                {k: c[k] for k in ("name", "normalized_name", "provenance_class", "source_category", "source", "source_kind", "notes", "signature", "claim_assessment", "claim_refs", "selection")}
                for c in cs
            ], ensure_ascii=False, separators=(",", ":")),
            "working_label": winner["normalized_name"] if winner else "",
            "working_kind": ("func" if address_class == "func" else "data") if winner else "",
            "symbol_included": bool(winner), "exclusion_reason": exclusion,
            "demo_correspondence_json": json.dumps(demo_by_va.get(va, []), ensure_ascii=False, separators=(",", ":")),
        })

    # Conflicts: competing labels at one VA, repeated names across VAs, direct claim contradictions,
    # and labels attached to non-symbol address classes.
    conflict_rows = []
    for va, cs in sorted(candidates_by_va.items()):
        names = sorted({c["normalized_name"] for c in cs})
        if len(names) > 1:
            conflict_rows.append({
                "conflict_type": "same_va_different_names", "va": va_text(va), "name": "",
                "involved_vas": va_text(va), "candidate_names": ";".join(names),
                "selected_va": va_text(va) if va in working_by_va else "",
                "selected_name": working_by_va[va]["normalized_name"] if va in working_by_va else "",
                "resolution": "source/provenance priority with lexical source/name tie-break; non-symbol or contradicted candidates excluded",
                "evidence": " | ".join(sorted({f"{c['source_category']}:{c['source']}" for c in cs})),
            })
        address_class, _ = classify(va)
        if address_class not in ("func", "data"):
            conflict_rows.append({
                "conflict_type": "excluded_noncanonical_address", "va": va_text(va), "name": "",
                "involved_vas": va_text(va), "candidate_names": ";".join(names),
                "selected_va": "", "selected_name": "", "resolution": address_class + "; excluded from symbols_labels.json",
                "evidence": " | ".join(sorted({c["source"] for c in cs})),
            })
        for c in cs:
            if c["claim_assessment"] == "label_contradicted":
                conflict_rows.append({
                    "conflict_type": "claim_contradiction", "va": va_text(va), "name": c["normalized_name"],
                    "involved_vas": va_text(va), "candidate_names": c["name"], "selected_va": "",
                    "selected_name": "", "resolution": "directly contradicted; excluded from working symbols",
                    "evidence": " | ".join(f"{q['source']}: {q['claim']} — {q['evidence']}" for q in c["claim_refs"]),
                })

    by_name = defaultdict(list)
    for c in candidates:
        if c["c_identifier"]:
            by_name[c["normalized_name"]].append(c)
    for name, cs in sorted(by_name.items()):
        vas = sorted({c["va_int"] for c in cs})
        if len(vas) < 2:
            continue
        selected_va = used_names.get(name)
        conflict_rows.append({
            "conflict_type": "same_name_multiple_vas", "va": "", "name": name,
            "involved_vas": ";".join(va_text(v) for v in vas),
            "candidate_names": name, "selected_va": va_text(selected_va),
            "selected_name": name if selected_va is not None else "",
            "resolution": "highest-priority candidate occurrence owns the unique C identifier; other VAs may use a distinct candidate or remain unlabeled",
            "evidence": " | ".join(sorted({f"{c['va']}:{c['source_category']}:{c['source']}" for c in cs})),
        })

    # Human-readable, deterministic symbol proposal. A label status is deliberately non-binding.
    symbols = {}
    for va, c in sorted(working_by_va.items()):
        address_class, _ = classify(va)
        evidence = f"working label proposal; {c['provenance_class']} from {c['source_category']} ({c['source']})"
        alternatives = sorted({x["normalized_name"] for x in candidates_by_va[va] if x["normalized_name"] != c["normalized_name"]})
        if alternatives:
            evidence += "; alternatives=" + ",".join(alternatives)
        symbols[c["normalized_name"]] = {
            "va": va_text(va), "kind": "func" if address_class == "func" else "data",
            "status": "label", "evidence": evidence,
        }
    (OUT / "symbols_labels.json").write_text(json.dumps({"oracle": "mdkd3d", "symbols": symbols}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    write_csv("labels.csv", [
        "va", "section", "address_class", "canonical_func_start", "inventory_end_exclusive",
        "inventory_size_bytes", "inventory_eligible", "owner_va", "candidate_labels_json",
        "working_label", "working_kind", "symbol_included", "exclusion_reason", "demo_correspondence_json",
    ], label_rows)
    write_csv("conflicts.csv", [
        "conflict_type", "va", "name", "involved_vas", "candidate_names", "selected_va",
        "selected_name", "resolution", "evidence",
    ], conflict_rows)
    write_csv("applynames_extents.csv", [
        "va", "names", "inventory_start", "extent_end_exclusive", "size_bytes", "code_end_exclusive",
        "inventory_eligible", "section", "path_string_referenced", "tu_paths",
        "show_disassembly_checked", "show_exit_code", "sources",
    ], apply_extent_rows)

    class_counts = defaultdict(int)
    for row in label_rows:
        class_counts[row["address_class"]] += 1
    conflict_counts = defaultdict(int)
    for row in conflict_rows:
        conflict_counts[row["conflict_type"]] += 1
    label_count = sum(bool(r["working_label"]) for r in label_rows)
    direct_claim_candidates = sum(c["claim_assessment"] == "label_contradicted" for c in candidates)
    matched_claim_candidates = sum(c["claim_assessment"] == "related_behavior_contradicted" for c in candidates)
    mapped_demo_rows = sum(len(v) for v in demo_by_va.values())
    report = f"""# MDKD3D symbol label proposal

## Result

This is a non-binding **label** proposal, not evidence that any spelling is an original symbol. `symbols_labels.json` uses the documented schema with `status: label`; verifier binding remains limited to confirmed or matched symbols.

- Named candidate records: {len(candidates)} (Godot ApplyNames/notes, SDL, and config-key-derived candidates).
- Unique VAs in `labels.csv`: {len(label_rows)}; working symbols selected: {label_count}.
- Godot ApplyNames function VAs: {len(apply_names_va)}; canonical function starts with recorded extents: {sum(bool(r['inventory_start']) for r in apply_extent_rows)}.
- ApplyNames disassemblies checked by `python tools/show.py VA`: {disasm_checks}; failures: {len(disasm_failures)}.
- Embedded `..\\mdksrc\\` path strings referenced by ApplyNames bodies: {sum(bool(r['path_string_referenced']) for r in apply_extent_rows)}.
- Config-key destination pointers added as guessed candidates: {config_key_count}; they are not original debug names.
- Demo correspondence records mapped to retail VAs: {mapped_demo_rows}. The CSV has no label/name field; mappings are retained as corroborating metadata, with no names invented from its evidence text.
- Named source records for other executables excluded: {excluded_other_exe}.

Address classes (one row per VA): {dict(sorted(class_counts.items()))}.

Conflict/exclusion rows by type: {dict(sorted(conflict_counts.items()))}.

## Evidence and rules

- Inputs read: `research/external/godot_functions.csv`, `godot_globals.csv`, `sdl_functions.csv`, `sdl_globals.csv`, `godot_config_keys.csv`, `claims.md`, `research/demo/correspondence.csv`, `config/functions.json`, and the MDKD3D ranges in `config/oracles.json`.
- Canonical function starts and half-open extents come only from `config/functions.json`. Section membership comes from the MDKD3D oracle lock: AUTO {va_text(next(s['start'] for s in sections if s['name']=='AUTO'))}–{va_text(next(s['end'] for s in sections if s['name']=='AUTO'))}, DGROUP {va_text(next(s['start'] for s in sections if s['name']=='DGROUP'))}–{va_text(next(s['end'] for s in sections if s['name']=='DGROUP'))}, .bss {va_text(next(s['start'] for s in sections if s['name']=='.bss'))}–{va_text(next(s['end'] for s in sections if s['name']=='.bss'))}; ends are exclusive.
- `func` means exact inventory start. `data` means the VA lies in DGROUP or .bss. Other addresses are retained in `labels.csv` with an exclusion class and do not enter `symbols_labels.json`.
- Provenance is `reconstructed-label` when the source table marks it reconstructed, and `guessed` when the source is guessed or a config-key destination mapping. Each source row remains a separate candidate in `candidate_labels_json`.
- Selection order is Godot ApplyNames, Godot notes, SDL, then config-key-derived guesses; reconstructed labels precede guessed labels within a source tier. Ties use lexical source, normalized name, VA, then input row order. A global pass prevents duplicate C identifiers across VAs; if no unique candidate remains, the VA receives no working label. Names are lowercased and punctuation mechanically normalized; no semantic prefixes or collision suffixes are invented.
- Any non-start inside the `script_run` inventory extent {va_text(0x00440bc8)}–{va_text(hexva(funcs[va_text(0x00440bc8)]['end']))} is flagged `synthetic-vm-case`, including the switch table/case addresses from the notes, and excluded. Other function interiors and owned tails are also excluded.
- Claims were attached by VA. `str_equal_nocase` and `strn_equal_nocase` are directly contradicted by the byte-comparison claims; `palette_lut` is directly contradicted by the claim that the source paragraph mixed MDK95 and D3D addresses. Related behavioral claims are retained in candidates but do not invalidate otherwise unrelated labels.

## Verified facts

- The inventory contains each listed ApplyNames VA as a start or shows it is not a canonical start; exact end and byte size are recorded in `applynames_extents.csv`.
- The code interior/synthetic case classifications follow the inventory half-open owner extent and are additionally checked with disassembly. Example commands: `python tools/show.py 00401464` and `python tools/show.py 00440bc8`; the latter shows the dispatch table at 00440d4c, the indirect jump through it at 00441166, and internal handler blocks through 0045a181. `python tools/show.py 00440d4c` returns `KeyError`, confirming it is not an inventory start.
- The MDKD3D image was read via `pe.load('mdkd3d')`, which checks its configured lock. Scanning mapped sections found {len(path_strings)} literal `..\\mdksrc\\` path strings; references were assigned only when an ApplyNames function's `show.py` disassembly contains the relocated string VA.
- Exact candidate and conflict totals are in the CSV/JSON outputs; source claims remain provenance, not proof of original source symbol spelling.

## Supported hypotheses and speculation

- Godot ApplyNames spellings are the strongest working labels because the external research records tie them to `tools/ghidra/names.txt`; they remain reconstructed labels and are not confirmed original symbols.
- SDL associations and config-key destination names are weaker working labels. A config key may name a runtime variable without being the original C identifier.
- A source path reference establishes the TU path string referenced by that body; it does not prove complete function provenance or a strict match.

## Negative results and open questions

- The demo correspondence input has no label field, so it cannot supply a distinct candidate spelling. Its confidence/evidence is carried by VA in `labels.csv`.
- Some candidates are code interiors, synthetic VM case labels, non-symbol notation, contradicted spellings, or duplicate C names. Those are visible in `labels.csv` and `conflicts.csv`; they are not silently promoted.
- ApplyNames path scan only detects a relocated direct reference visible in the canonical disassembly. An indirect path flow or a string not encoded as a `..\\mdksrc\\` literal is not inferred.
- Disassembly failures: `{json.dumps(disasm_failures, ensure_ascii=False)}`.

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
"""
    (OUT / "REPORT.md").write_text(report, encoding="utf-8")

    print(json.dumps({
        "candidates": len(candidates), "vas": len(label_rows), "working_symbols": label_count,
        "applynames_functions": len(apply_names_va), "applynames_disassemblies": disasm_checks,
        "path_refs": sum(bool(r["path_string_referenced"]) for r in apply_extent_rows),
        "conflicts": dict(conflict_counts), "classes": dict(class_counts),
        "direct_claim_candidates": direct_claim_candidates,
        "related_claim_candidates": matched_claim_candidates,
        "disasm_failures": disasm_failures,
    }, indent=2))


if __name__ == "__main__":
    main()
