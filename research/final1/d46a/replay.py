"""In-memory replay of the D46a proposal: nothing is written to config/, the ledger or src/.

  python -B research/final1/d46a/replay.py

Applies the proposed held reviews (entries.json) to a copy of the installed inventory with funcmap.apply_held_reviews
(the D46 check: held, uncalled, third-party, recorded `ret` end), then compares src/movie/mve_setup.c through the
gate with the unit's accepted placements plus the proposed ones, and prints the class of every function of the unit.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"tools"))
import funcmap  # noqa: E402
import gate     # noqa: E402
import symbols  # noqa: E402

TU = "src/movie/mve_setup.c"
proposal = json.loads((Path(__file__).parent/"entries.json").read_text())
state = symbols.ledger()
img, funcs, db = gate.context(state)
review = dict(decision="D46", evidence="research/mve_public/REPORT.md", source=proposal["source"], entries=proposal["entries"])
funcmap.apply_held_reviews(funcs, review)             # raises "stale held review" unless each entry qualifies
entry = state["tus"][TU]
at = {n: int(f["va"], 16) for n, f in entry["functions"].items()}
at.update({row["ours"]: int(va, 16) for va, row in proposal["entries"].items()})
rows, _ = gate.rebuild(gate.tu_path(TU), TU, entry["profile"], (img, funcs, db), at,
                       data_map={n: int(v, 16) for n, v in entry.get("data_map", {}).items()})
out = []
for r in rows:
    if r.get("va"):
        new = f"{r['va']:08x}" in proposal["entries"]
        out.append(dict(va=f"{r['va']:08x}", name=r["name"], size=r["size"], status=r["status"],
                        closure=r.get("closure"), proposed=new, problems=r.get("problems") or []))
        print(out[-1]["va"], f"{r['name']:32s}", r["size"], r["status"], r.get("closure") or "", "PROPOSED" if new else "",
              "; ".join(r.get("problems") or []))
(Path(__file__).parent/"replay.json").write_text(json.dumps(out, indent=1))
