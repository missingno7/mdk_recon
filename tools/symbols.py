"""Exact OMF names. Hypotheses and scan hits never resolve STRICT fixups."""
from common import CONFIG, ROOT, default_oracle, load_json

LEDGER = ROOT / "recovery.json"


def ledger():
    if not LEDGER.exists():
        return dict(version=1, oracle=default_oracle(), tus={})
    state = load_json(LEDGER)
    if state["version"] != 1 or state["oracle"] != default_oracle():
        raise ValueError("wrong ledger version or oracle")
    return state


def bind(db, name, va):
    if db.setdefault(name, va) != va:
        raise ValueError(f"conflicting binding for {name}")


def bindings(img, funcs, state=None, path=CONFIG / "symbols.json"):
    db = {}
    if path.exists():
        source = load_json(path)
        if source.get("oracle", img.name) != img.name:
            raise ValueError("wrong symbol DB oracle")
        for name, row in source["symbols"].items():
            if row["status"] not in ("confirmed", "matched") or not row.get("evidence"):
                continue
            va = int(row["va"], 16)
            sec = img.section_at_rva(va-img.image_base)
            if row["kind"] == "func":
                if va not in funcs:
                    raise ValueError(f"{name} outside function map")
            elif row["kind"] != "data" or not sec or sec.name not in ("DGROUP", ".bss"):
                raise ValueError(f"invalid data binding {name}")
            bind(db, name, va)
    for tu, entry in (state if state is not None else ledger())["tus"].items():
        for name, row in entry["functions"].items():
            key = tu + "::" + name if row["local"] else name
            bind(db, key, int(row["va"],16))
    return db


def import_va(img, name):
    if name.startswith("__imp_"):
        target = name[6:].removeprefix("_").split("@")[0]
        hits = [v for _, n, v in img.imports() if n == target]
        if len(hits) == 1:
            return hits[0]
    return None
