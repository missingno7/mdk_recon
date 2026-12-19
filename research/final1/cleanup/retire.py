"""Catalog records of `hypothesis` bindings whose only references were rewritten as member accesses.

  python -B research/final1/cleanup/retire.py            preview
  python -B research/final1/cleanup/retire.py --apply    write config/symbols.json

A hypothesis binding exists because an accepted function referenced the name (promotion records the witness).
When the reference is rewritten as `record.member`, no accepted object references the name any more and the gate
refuses the record ("hypothesis without accepted reference"). The address stays known: the record becomes a `label`
(reserved name and address, not linked) and keeps its history under `previous`, as earlier integrations did.
A name that the record's member now carries under another spelling keeps that spelling as an alias.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import symbols  # noqa: E402

MEMBER_OF = {   # where the value lives now, for the evidence text
    "damp_jumping": ("damp_chuting", "damp_loc.chuting (+0x84): PS1 damp_chuting; the separate name was ours (research/final1/damp/README.md)"),
    "enable_control": (None, "damp_loc.enable_control (+0x74)"),
    "previous_anim": (None, "damp_loc.active (+0x138)"),
    "movement_or_cursor": (None, "damp_loc.forward (+0x14c)"),
    "scope_scale_x": (None, "damp_loc.scope_scale_x (+0x298)"),
    "scope_scale_y": (None, "damp_loc.scope_scale_y (+0x29c)"),
    "damp_fadedout": (None, "damp_loc.fadedout (+0x278)"),
    "command_size": (None, "LEVEL_DATA.command_size (arena_list + 16)"),
    "nukeBlast": (None, "traverse_sounds.explosion_sound"),
}


def referenced(name, tu):
    """Does any source or header (other than the declaration list fields.h) still name it as a symbol?"""
    # .c files, and the inline-assembly headers, whose routines name their storage in the assembly text
    # (member declarations in other headers carry the same words and are not references)
    for p in list((ROOT/"src").rglob("*.c"))+sorted((ROOT/"src/include").glob("inasm*.h")):
        text = re.sub(r"/\*.*?\*/", " ", p.read_bytes().decode("latin-1"), flags=re.S)
        if re.search(r"(?<![.>\w])"+re.escape(name)+r"\b", text):
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    doc = json.loads((ROOT/"config/symbols.json").read_text(encoding="utf-8"))
    rows = doc.get("symbols", doc)
    changes = []
    for name, r in list(rows.items()):
        if r["status"] != "hypothesis" or r["kind"] != "data":
            continue
        if referenced(name, r["tu"]):
            continue
        new, where = MEMBER_OF.get(name, (None, "a member of its record"))
        rec = {k: v for k, v in r.items() if k not in ("witness", "tu", "previous")}
        rec.update(status="label", provenance=r.get("provenance", "promote"),
                   evidence=f"No separate symbol: the accepted readers name {where} (2026-12-19, research/final1). "
                            f"Address from the former witness: {r.get('evidence', '')}",
                   previous=r)
        target = new or name
        if new:
            rec["aliases"] = sorted(set(r.get("aliases", [])) | {name})
            del rows[name]
        rows[target] = rec
        changes.append((name, target, r["va"], where))
    for c in changes:
        print("retire", *c)
    if a.apply:
        (ROOT/"config/symbols.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False)+"\n", encoding="utf-8")
        print("written")


if __name__ == "__main__":
    main()
