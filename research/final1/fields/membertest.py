"""Which separately declared field names can be written as members of their record without losing a match?

  python -B research/final1/fields/membertest.py [TU ...] [--out build/fv/out] [--jobs 6]

src/include/fields.h declares about a hundred `extern` names for fields of damp_loc, GAME_STATE, config, keys and other
records, and port/include/fields.h maps each back to its member. For every Watcom C unit and every such name it uses,
this replaces the name by the member expression and lets the gate compare the unit (tools/keep.py gate_check): a name
passes when every accepted function of the unit is still STRICT and no function gains an open dependency.
Names are tried one by one, then all passing names together (split on failure). Writes the rewritten unit and a
result table; never writes to src/.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import cc       # noqa: E402
import keep     # noqa: E402
import symbols  # noqa: E402
import tidy     # noqa: E402


def mapping():
    """{name: [(member expression, units or None)]} from the port's header."""
    text = (ROOT/"port/include/fields.h").read_text("latin-1")
    out, cond = {}, [None]
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#if"):
            units = set(re.findall(r"defined\(MDK_UNIT_(\w+)\)", s))
            neg = "!defined" in s
            cond.append(("not", units) if neg else ("in", units) if units else None)
            while s.endswith("\\"):
                break
        elif s.startswith("#endif"):
            if len(cond) > 1:
                cond.pop()
        m = re.match(r"#define\s+(?:MDK_FIELD_)?(\w+)\s+\((.+)\)\s*$", s)
        if m and not m.group(2).startswith("MDK_"):
            out.setdefault(m.group(1), m.group(2))
        m = re.match(r"#define\s+(\w+)\s+MDK_FIELD_(\w+)", s)
    return out


def declared(text):
    """Field names of fields.h that this file does not redeclare as something else at file level."""
    return set(re.findall(r"^extern\s[^;(]*?\b(\w+)\s*(?:\[[^\]]*\])?;", (ROOT/"src/include/fields.h").read_text(), re.M))


def rewrite(text, names, fields):
    """Replace uses of the names (and FIELD(name)) by their member expressions; declarations are left to fail."""
    toks = tidy.lex(text)
    edits = []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t.kind == "id" and t.text == "FIELD" and i+3 < len(toks) and toks[i+1].text == "(" and toks[i+3].text == ")" \
                and toks[i+2].text in names:
            edits.append((t.start, toks[i+3].end, fields[toks[i+2].text]))
            i += 4
            continue
        if t.kind == "id" and t.text in names and not (i and toks[i-1].kind == "op" and toks[i-1].text in (".", "->")):
            edits.append((t.start, t.end, fields[t.text]))
        i += 1
    for a, b, new in sorted(edits, reverse=True):
        text = text[:a]+new+text[b:]
    return text, len(edits)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tus", nargs="*")
    ap.add_argument("--out", default=str(ROOT/"build/fv/out"))
    a = ap.parse_args()
    fields = mapping()
    known = declared("")
    fields = {n: e for n, e in fields.items() if n in known}
    state = symbols.ledger()
    tus = a.tus or [tu for tu, e in state["tus"].items() if tu.endswith(".c") and cc.profile(e["profile"])["tool"] == "wcc386"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cc.install(cc.profile()["install"])
    table = []
    for tu in tus:
        text = (ROOT/tu).read_bytes().decode("latin-1")
        used = sorted(n for n in fields if re.search(r"\b"+re.escape(n)+r"\b", text))
        if not used:
            continue
        work = out/"w"/Path(tu).stem
        work.mkdir(parents=True, exist_ok=True)
        cand = work/Path(tu).name

        def test(names):
            new, n = rewrite(text, set(names), fields)
            if not n:
                return None, [], 0
            cand.write_bytes(new.encode("latin-1"))
            try:
                lost, notes = keep.gate_check(tu, cand)
            except Exception as e:
                return False, [f"does not build: {str(e).strip().splitlines()[-1][:160]}"], n
            return not lost, lost or notes, n
        good, rows = [], {}
        for name in used:
            ok, detail, n = test([name])
            if ok is None:
                continue
            rows[name] = dict(uses=n, ok=ok, detail=detail)
            if ok:
                good.append(name)

        def largest(batch, have):
            if not batch:
                return []
            if test(have+batch)[0]:
                return batch
            if len(batch) == 1:
                rows[batch[0]]["ok"] = False
                rows[batch[0]]["detail"] = ["fails together with the others"]
                return []
            half = len(batch)//2
            left = largest(batch[:half], have)
            return left+largest(batch[half:], have+left)
        good = largest(good, [])
        ok, detail, n = test(good) if good else (None, [], 0)
        if good:
            (out/Path(tu).name).write_bytes(rewrite(text, set(good), fields)[0].encode("latin-1"))
        closed = [d for d in detail if "closed" in d] if good else []
        table.append(dict(tu=tu, names=rows, kept=good, closed=closed))
        bad = [n for n in rows if not rows[n]["ok"]]
        print(f"{tu}: {len(good)} of {len(rows)} names as members" + (f"; stay separate: {bad}" if bad else "")
              + (f"; closes {len(closed)} functions" if closed else ""), flush=True)
    (out/"table.json").write_text(json.dumps(table, indent=1))


if __name__ == "__main__":
    main()
