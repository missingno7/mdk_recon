"""Whole proposal dry run from the root, after lane.py baseline."""
from unittest.mock import patch
from lane import common, work, dest, proposed
from common import load_json, dump_json, sha256_file
import baseline, gate, idata, promote, runtime, symbols, verify

frozen = promote.baseline()
before = load_json(work/"before.json")
assert all(before[k]==v for k,v in symbols.hashes().items())
state = symbols.ledger()
original = symbols.load()
img,funcs,_ = gate.context(state,original)
changes = load_json(dest/"proposal.json")
catalog = symbols.amend(original,changes,img,funcs,state)
symbols.save(catalog,work/"symbols.json")
sources = proposed()
assert len(sources)==5 and all(sha256_file(tu)==state["tus"][tu]["source_sha256"] for tu in sources)
d39 = state["D39"]
items = []
for tu,src in sorted(sources.items()):
    old = state["tus"][tu]
    at = {n:int(r["va"],16) for n,r in old["functions"].items()}
    items.append(dict(tu=tu,at={k:f"{v:08x}" for k,v in at.items()},profile=old["profile"]))
    build = gate.compile_checked(src,tu,old["profile"])
    ctx = img,funcs,symbols.bindings(img,funcs,state,catalog=catalog)
    state,rows,catalog = promote.prepare(state,tu,build,at,ctx,catalog)
    print("prepared",tu,len(at),flush=True)
assert catalog==symbols.load(work/"symbols.json")
dump_json(dest/"tus.json",items)
assert frozen == promote.baseline()
print("whole ledger",flush=True)
funcs,strict,normalized = promote.verify_proposal(state,sources,catalog)
assert not normalized and strict.runtime==state["runtime-library"]
assert set(d39) <= set(strict.d39["records"])
# D34 takes paths relative to ROOT and reads the source hashes from the ledger.
# Only substitute these inputs for its rebuild. Use its real links and comparison.
class Stage:
    def __truediv__(self,key):
        return sources.get(key,common.ROOT/key)

def load_staged(path):
    return state if path==symbols.LEDGER else load_json(path)

rebuild = idata.rebuild
def staged(inputs,folder):
    with patch.object(idata,"ROOT",Stage()), patch.object(idata,"load_json",load_staged):
        return rebuild(inputs,folder)

with patch.object(idata,"rebuild",staged):
    coverage = verify.section_certificate()
coverage["certificates"].update(strict.certificates)
coverage["runtime-library"] = runtime.subtotal(strict.runtime)
d = strict.d39
coverage["D39"] = dict(placements=d["passed"],discharged=d["discharged"],closed=len(d["newly_closed"]),
                       pending=d["discharged"]-len(d["newly_closed"]))
# Use the snapshot formatter on the actual results above, without loading the live state again.
with patch.object(verify,"replay",return_value=(state,catalog,funcs,strict,normalized,coverage)):
    after = baseline.snapshot()
dump_json(work/"after.json",after)
lost,gained = baseline.compare(before,after)
print("lost",lost,"gained",gained,flush=True)
assert not lost and frozen==promote.baseline()

def totals(snapshot):
    rows = [r for r in snapshot["functions"].values() if r["kind"] in ("function","asm") and r["status"]=="STRICT"]
    return dict(strict=len(rows),size=sum(r["size"] for r in rows),
                closed=sum(r["closure"]=="closed" for r in rows),
                pending=sum(r["closure"]!="closed" for r in rows),**snapshot["coverage"])

names = list(gate.data_tables.TABLES)+["fall_intro_view","fall_world_up"]
uses = [dict(tu=tu,reader=row["name"],entry=f"{v:08x}",site=f"{site:08x}",symbol=label,target=f"{target:08x}")
        for v,(tu,row) in sorted(strict.rows.items()) for site,label,target in row["resolved"]
        if label in {"_"+n for n in names}]
assert len(uses)==11
for change in changes:
    old = original[change["name"]]
    witness = old["witness"]
    entry = int(state["tus"][old["tu"]]["functions"][witness["public"]]["va"],16)
    assert entry not in strict.pending
    assert (witness["site"],"_"+change["name"],witness["target"]) in strict.rows[entry][1]["resolved"]
for tu,p in sources.items():
    assert sha256_file(p)==state["tus"][tu]["source_sha256"]
for k,r in d39.items():
    fresh = d["records"][k]
    assert all(v==fresh[field] for field,v in r.items() if field!="source_sha256")
result = dict(**symbols.hashes(),staged_catalog=sha256_file(work/"symbols.json"),
              sources={tu:sha256_file(p) for tu,p in sources.items()},
              verifier={p.name:sha256_file(p) for p in (dest/"tools").glob("*.py")},
              before=totals(before),after=totals(after),lost=lost,gained=gained,
              changed_d39_source_only=[k for k,r in d39.items() if r!=d["records"][k]],
              runtime_unchanged=True,game_normalized=sorted(normalized),uses=uses,
              data={tu:state["tus"][tu]["data"]["_DATA"] for tu in sources})
dump_json(dest/"replay.json",result)
print(result["before"],result["after"])
