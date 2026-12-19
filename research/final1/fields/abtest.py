"""Per record and per unit: do the accepted functions match with every field as a member (A), with every field as
its own symbol (B), both, or neither?

  python -B research/final1/fields/abtest.py [--records g_timing,GAME_STATE,...] [TU ...] [--out build/fv/ab]

Today's source mixes the two spellings, sometimes inside one function (`g_timing.g_frame_dt` and `FIELD(g_frame_dt)`
in FAN_CheckFan). Watcom allocates differently when two references name the same symbol with offsets than when they
name two symbols, so the spelling decides matches. This test rewrites one unit both ways for one record at a time:

  A  every use is `RECORD.member` (the fields.h names are replaced by their member expression)
  B  every use names a symbol of its own: `RECORD.member...` becomes `RECORD__member...`, where
     `extern MEMBERTYPE RECORD__member;` is declared from the record's own member declaration: what the compiler sees
     when each first-level member is a separately defined global. (A second symbol of the whole record type with the
     member selected is not the same to Watcom: FAN_CheckFan matches with `extern float g_frame_dt` and not with
     `extern Timing x; x.g_frame_dt`.)
     Uses of the whole record (`memset(&RECORD, ...)`, a structure copy) stay as they are.

Criterion: code bytes of every accepted function equal with relocation fields masked (the B symbols have no address in
the catalog, so the gate reports RELOC_NORMALIZED where it reported STRICT; a DIFF is a failure).
Result per (record, unit, function): A, B, both, neither. Diagnostic only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
sys.path.insert(0, str(Path(__file__).parent))
import cc          # noqa: E402
import keep        # noqa: E402
import membertest  # noqa: E402
import symbols     # noqa: E402
import tidy        # noqa: E402


def record_types():
    """{record symbol: type name} from `extern TYPE NAME;` in the shared headers."""
    out = {}
    for p in sorted((ROOT/"src/include").glob("*.h")):
        for typ, name in re.findall(r"^extern\s+((?:struct\s+)?\w+)\s+(\w+)\s*;", p.read_text("latin-1"), re.M):
            out.setdefault(name, typ)
    return out


def struct_body(typ):
    """Text between the braces of `typedef struct ... { ... } typ;` in the shared headers."""
    for p in sorted((ROOT/"src/include").glob("*.h")):
        text = re.sub(r"/\*.*?\*/", lambda m: " "*len(m.group()), p.read_text("latin-1"), flags=re.S)
        for m in re.finditer(r"\}\s*"+re.escape(typ)+r"\s*;", text):
            depth, k = 0, m.start()
            while True:
                if text[k] == "}":
                    depth += 1
                elif text[k] == "{":
                    depth -= 1
                    if not depth:
                        return text[k+1:m.start()]
                k -= 1
    return None


def members(body):
    """{member name: C declaration of a variable `@` of the member's type}; anonymous unions and structs are flattened."""
    out = {}
    toks = tidy.lex(body)
    pair = tidy.match_pairs(toks)
    i = 0
    while i < len(toks):
        j = i
        while j < len(toks) and toks[j].text != ";":                   # one declaration up to its `;`, braces skipped
            j = pair[j] if toks[j].text in "{([" and j in pair else j
            j += 1
        decl = toks[i:j]
        i = j+1
        if not decl:
            continue
        if decl[0].text in ("union", "struct") and len(decl) > 1 and decl[1].text == "{":
            close = pair[toks.index(decl[1])]
            inner = body[decl[1].end:toks[close].start]
            rest = toks[close+1:j]
            if not rest:                                               # anonymous: its members are ours
                out.update(members(inner))
                continue
            spec = body[decl[0].start:toks[close].end]
        else:
            k = 0                                                      # specifier words, then declarators
            while k < len(decl) and decl[k].kind == "id" and (k+1 < len(decl) and decl[k+1].kind == "id" or
                                                              decl[k].text in tidy.KEYWORD_TYPES and k+1 < len(decl) and decl[k+1].text in ("*", "(")
                                                              or k+1 < len(decl) and decl[k+1].text in ("*", "(") ):
                k += 1
            if k == 0:
                continue
            spec = body[decl[0].start:decl[k-1].end]
            rest = decl[k:]
        part, depth = [], 0                                            # split the declarators at top-level commas
        parts = []
        for x in rest:
            if x.text in "([":
                depth += 1
            elif x.text in ")]":
                depth -= 1
            if x.text == "," and not depth:
                parts.append(part)
                part = []
            else:
                part.append(x)
        parts.append(part)
        for part in parts:
            names = [x for x in part if x.kind == "id"]
            if not names:
                continue
            name = names[0]                                            # `*name[3]`, `(*name)(args)`: the first identifier
            d = body[part[0].start:name.start]+"@"+body[name.end:part[-1].end]
            out[name.text] = spec+" "+d
    return out


def variant(text, record, typ, fields, mode):
    """Rewrite the uses of one record. fields: {separate name: member expression} of this record."""
    toks = tidy.lex(text)
    edits, aliases = [], set()
    i = 0
    while i < len(toks):
        t = toks[i]
        prev = toks[i-1] if i else None
        member_of = prev is not None and prev.kind == "op" and prev.text in (".", "->")
        name = None
        span = None
        if t.kind == "id" and t.text == "FIELD" and i+3 < len(toks) and toks[i+1].text == "(" and toks[i+3].text == ")" \
                and toks[i+2].text in fields:
            name, span = toks[i+2].text, (t.start, toks[i+3].end)
            i += 3
        elif t.kind == "id" and t.text in fields and not member_of:
            name, span = t.text, (t.start, t.end)
        if name:
            expr = fields[name]                                        # RECORD.member or RECORD.a.b
            first = expr.split(".")[1].split("[")[0]
            if mode == "A":
                edits.append((*span, expr))
            else:
                aliases.add(first)
                edits.append((*span, f"{record}__{first}"+expr[len(record)+1+len(first):]))
        elif mode == "B" and t.kind == "id" and t.text == record and not member_of and i+2 < len(toks) \
                and toks[i+1].text == "." and toks[i+2].kind == "id":
            first = toks[i+2].text
            aliases.add(first)
            edits.append((t.start, toks[i+2].end, f"{record}__{first}"))
            i += 2
        i += 1
    if not edits:
        return None
    for a, b, new in sorted(edits, reverse=True):
        text = text[:a]+new+text[b:]
    if mode == "B" and aliases:
        mem = members(struct_body(typ) or "")
        if any(m not in mem for m in aliases):
            return "#error no declaration for "+", ".join(sorted(m for m in aliases if m not in mem))
        decl = "".join(" extern "+mem[m].replace("@", f"{record}__{m}")+";" for m in sorted(aliases))
        toks = tidy.lex(text)
        pair = tidy.match_pairs(toks)
        bodies = tidy.bodies(toks, pair)
        # after the last file-level `;` or `}` before the first function that follows the record's declaration
        seen = [k for k, x in enumerate(toks) if x.kind == "id" and x.text.startswith(record+"__")]
        first_use = seen[0]
        lo = next(b for b in bodies if b[1] > first_use)[0]
        k = lo
        depth_ok = None
        while k > 0:
            k -= 1
            if toks[k].kind == "op" and toks[k].text in (";", "}") and not any(a < k < b for a, b in bodies):
                depth_ok = k
                break
        if depth_ok is None:
            return None
        at = toks[depth_ok].end
        text = text[:at]+decl+text[at:]
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tus", nargs="*")
    ap.add_argument("--records", default="")
    ap.add_argument("--out", default=str(ROOT/"build/fv/ab"))
    a = ap.parse_args()
    fields = membertest.mapping()
    known = membertest.declared("")
    fields = {n: e for n, e in fields.items() if n in known}
    types = record_types()
    by_record = {}
    for n, e in fields.items():
        m = re.match(r"(\w+)\.", e)                         # plain RECORD.member paths only (no casts, no arithmetic)
        if m and m[1] in types and re.fullmatch(r"[\w.\[\]]+", e):
            by_record.setdefault(m[1], {})[n] = e
    records = [r for r in (a.records.split(",") if a.records else sorted(by_record)) if r in types]
    state = symbols.ledger()
    tus = a.tus or [tu for tu, e in state["tus"].items() if tu.endswith(".c") and cc.profile(e["profile"])["tool"] == "wcc386"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cc.install(cc.profile()["install"])
    table = []
    for record in records:
        for tu in tus:
            text = (ROOT/tu).read_bytes().decode("latin-1")
            if not re.search(r"\b"+record+r"\b", text) and not any(re.search(r"\b"+n+r"\b", text) for n in by_record[record]):
                continue
            row = dict(record=record, tu=tu, functions={})
            base = keep.gate_rows(tu)
            for mode in "AB":
                new = variant(text, record, types[record], by_record[record], mode)
                if new is None or new == text:
                    res = {n: "same" for n in base}
                else:
                    work = out/"w"/f"{record}_{mode}"/Path(tu).stem
                    work.mkdir(parents=True, exist_ok=True)
                    cand = work/Path(tu).name
                    cand.write_bytes(new.encode("latin-1"))
                    try:
                        got = keep.gate_rows(tu, cand)
                        res = {n: ("ok" if got[n][0] in ("STRICT", "RELOC_NORMALIZED") and base[n][0] == "STRICT" else
                                   "open" if base[n][0] != "STRICT" else "fail") for n in base}
                        # a function that only moved (an earlier one changed size) is reported RELOC_NORMALIZED or DIFF by
                        # address; keep the per-function verdict but note the unit
                    except Exception as e:
                        res = {n: "nobuild" for n in base}
                        row.setdefault("errors", {})[mode] = str(e).strip().splitlines()[-1][:200]
                row[mode] = res
            for n in base:
                x, y = row["A"][n], row["B"][n]
                row["functions"][n] = x+"/"+y
            fails = {n: v for n, v in row["functions"].items() if "fail" in v}
            verdict = ("both" if not fails and "nobuild" not in str(row["A"])+str(row["B"]) else
                       "A only" if all("fail" not in v.split("/")[0] for v in row["functions"].values()) and "nobuild" not in str(row["A"]) else
                       "B only" if all("fail" not in v.split("/")[1] for v in row["functions"].values()) and "nobuild" not in str(row["B"]) else
                       "neither")
            row["verdict"] = verdict
            del row["A"], row["B"]
            row["functions"] = fails
            table.append(row)
            print(f"{record:16s} {tu:28s} {verdict:8s}", (list(fails.items())[:4] if fails else ""), row.get("errors", ""), flush=True)
            (out/"table.json").write_text(json.dumps(table, indent=1))


if __name__ == "__main__":
    main()
