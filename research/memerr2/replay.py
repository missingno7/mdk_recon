"""Whole-ledger verification in memory. Run lane.py baseline first on the same ledger."""
import sys
from unittest.mock import patch
from lane import common, work, dest, copies
from common import load_json,dump_json,sha256_file,sha256_bytes
import objcert, object_data, gate, symbols, promote, baseline, verify, idata, runtime
from pathlib import Path
control="--message-only" in sys.argv
assert Path(object_data.__file__).resolve().parent==(dest/"tools").resolve()
assert Path(objcert.__file__).resolve().parent==(work/"control" if control else (dest/"tools").resolve())
assert gate.object_data is object_data
frozen=promote.baseline()
before=load_json(work/"before.json")
assert all(before[k]==v for k,v in symbols.hashes().items())
state,cat=symbols.ledger(),symbols.load()
ctx=gate.context(state,cat)
old=state["D39"]
sources={}
for p in sorted(copies.glob("*.c")):
    tu="src/main/"+p.name
    sources[tu]=p
    entry=state["tus"][tu]
    build=gate.compile_checked(p,tu,entry["profile"])
    at={n:int(r["va"],16) for n,r in entry["functions"].items()}
    if p.name=="mem.c":
        at["MemError_"]=0x424540
    state,rows,cat=promote.prepare(state,tu,build,at,ctx,cat)
    ctx=(*ctx[:2],symbols.bindings(*ctx[:2],state,catalog=cat))
    print("prepared",tu,len(at),flush=True)

# Append only the new independently specified reviewed extent to the staged ledger.
# The primary .bss is unbacked. Use the reviewed +0 operands alone as certificate anchors.
img=ctx[0]
sites=sorted(p for p in img.reloc_sites() if img.u32_va(p)==0x57ec90)
assert set(sites)==object_data.MSG_STARTS
assert img.read_va(0x57ec90,144)==bytes(144)
new=dict(segment="_BSS",va=0x57ec90,size=144,alignment=4,fill_before=0,
         highlow=[],sha256=sha256_bytes(bytes(144)),data_anchors=[f"{v:08x}" for v in sites])
new["binding_peers"]={}
for reader,name,site,offset in (
    (0x425400,"_msg",0x4254dd,0), (0x425474,"_msg",0x425410,92),
    (0x42587c,"_msg",0x4254dd,0), (0x425940,"_display_row",0x425b1e,0),
    (0x425b08,"_display_row",0x425964,0), (0x425e70,"_previous_mode",0x425eb0,0),
    (0x425eac,"_previous_mode",0x425e9c,0)):
    assert site in img.reloc_sites() and img.u32_va(site)==ctx[2][name]+offset
    assert not reader<=site<reader+ctx[1][reader]["size"]
    new["binding_peers"][f"{reader:08x}"]=dict(symbol=name,site=f"{site:08x}",offset=offset)
cert=state["certificates"]["OBJECT_STRICT"][object_data.MESSAGE]
assert [p["segment"] for p in cert["contributions"]]==["_TEXT","CONST"]
cert["contributions"].append(new)
if not control:
    dump_json(dest/"message_certificate.json",cert)
previous=symbols.ledger()
assert all(cert["contributions"][i]==previous["certificates"]["OBJECT_STRICT"][object_data.MESSAGE]["contributions"][i] for i in [0,1])
print("starting whole gate",flush=True)
funcs,strict,normalized=promote.verify_proposal(state,sources,cat)
assert old==strict.d39["records"]
print("whole gate passed",len(strict),len(strict.pending),flush=True)
# D34 must read the staged rows and the same four copied inputs. Keep its
# frozen manifest, tools, complete fresh rebuild, link and comparisons.
class Sources:
    def __truediv__(self,key):
        return sources.get(key,common.ROOT/key)
def staged(path):
    if path==symbols.LEDGER:
        return state
    return load_json(path)
rebuild=idata.rebuild
def staged_build(inputs,folder):
    with patch.object(idata,"ROOT",Sources()),patch.object(idata,"load_json",staged):
        return rebuild(inputs,folder)
with patch.object(idata,"rebuild",staged_build):
    coverage=verify.section_certificate()
coverage["certificates"].update(strict.certificates)
coverage["runtime-library"]=runtime.subtotal(strict.runtime)
d=strict.d39
coverage["D39"]=dict(placements=d["passed"],discharged=d["discharged"],closed=len(d["newly_closed"]),
                     pending=d["discharged"]-len(d["newly_closed"]))
# Feed the real proposal replay into the shared snapshot formatter.
with patch.object(verify,"replay",return_value=(state,cat,funcs,strict,normalized,coverage)):
    after=baseline.snapshot()
dump_json(work/("control.json" if control else "after.json"),after)
lost,gained=baseline.compare(before,after)
def totals(s):
    rows=[r for r in s["functions"].values() if r["kind"] in ("function","asm") and r["status"]=="STRICT"]
    return dict(strict=len(rows),size=sum(r["size"] for r in rows),
                closed=sum(r["closure"]=="closed" for r in rows),
                pending=sum(r["closure"]!="closed" for r in rows),**s["coverage"])
vas=(0x424540,0x425400,0x425474,0x42587c,0x425940,0x425b08,0x425e70,0x425eac)
walk={tu:{k:v for k,v in r.items() if k not in ("fields","users","span")}
      for tu,r in d["placements"].items() if tu in sources or tu=="src/main/options.c"}
summary=dict(**symbols.hashes(),sources={tu:sha256_file(p) for tu,p in sources.items()},
    before=totals(before),after=totals(after),lost=lost,gained=gained,unchanged_D39=old==d["records"],
    unchanged_runtime=previous["runtime-library"]==strict.runtime,normalized=sorted(normalized),
    rows={f"{v:08x}":after["functions"][f"{v:08x}"] for v in vas},
    mem_fixups=strict.rows[0x424540][1]["resolved"],walk=walk,
    message_audit=strict.audit["objects"][object_data.MESSAGE])
assert frozen==promote.baseline()
print(summary["before"],summary["after"],"lost",lost,"gained",gained,flush=True)
if control:
    assert [s.split()[0] for s in lost]==["00425940","00425b08","00425e70","00425eac"]
    dump_json(dest/"control.json",summary)
    raise SystemExit(0)
assert not lost and not normalized and all(r["closure"]=="closed" for r in summary["rows"].values())
assert all(r["excess"]==0 and not r["open_interval"] for tu,r in walk.items() if tu!="src/main/mem.c")
dump_json(dest/"replay.json",summary)
