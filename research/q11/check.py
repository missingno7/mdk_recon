"""Audit the recorded round 6 observations offline. These counts describe the saved runs."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json

R=Path("research/q11")
C=Path("candidates/r6q11")
def read(name,root=R):
    return json.loads((root/(name+".json")).read_text())

def table(name,root=R):
    with (root/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

base=read("canonical")
pin=read("pinned")
assert all(base[k]==pin[k] for k in ("strict","size","tus","normalized","ledger","catalog"))
assert pin["same_rows"] and pin["patch"]==sha(R/"cc.diff")
assert len(base["rows"])==base["strict"]==1133 and base["tus"]==115
assert sum(r[1] for r in base["rows"].values())==base["size"]==399267
assert pin["certificates"]==dict(base["certificates"],SECTION_STRICT=1,SECTION_STRICT_file_bytes=3584)
g=read("gate_paths")
assert [(r["n"],len(r["strict"])) for r in g]==[(40,2),(41,0),(42,0),(44,0),(42,27),(47,24),(54,24),(77,26),(80,24)]
for rows in g[:4],g[4:]:
    assert len({r["stamp"]["preprocessed_sha256"] for r in rows})==1
assert not g[0]["protect"] and not g[4]["protect"]
assert g[0]["stamp"]["source_sha256"]==sha(C/"setupob.c")
scale=table("scale")
assert [int(r["n"]) for r in scale]==list(range(31,101))
for r in scale:
    n=int(r["n"])
    k=40 if n<=77 else 140 if n<=83 else 244
    low=(k-((n+3)&~3))&255
    assert low==int(r["low"])==int(r["alias"],16)&255
    assert (low==0)==(37<=n<=40)==(r["check"]=="True")== (r["changed"]=="True")
    assert int(r["size"])==(728 if low==0 else 712) and r["control"]=="True"
order=table("order")
assert len(order)==231 and sum(r["second_lower"]=="True" for r in order)==221
assert sum(r["omf_equal"]=="False" for r in order)==14
assert sum(r["n"]=="42" and r["text"].startswith("851bcd1") and r["omf_equal"]=="True" for r in order)==48
for r in order:
    if r["second_lower"]=="True":
        n=int(r["n"])
        h=("851bcd1" if n<=46 or n==53 or 61<=n<=76 or 84<=n<=87 else
           "bfa7f80" if n<=60 else "38b3413" if n==77 else "9c8c84a")
        assert r["text"].startswith(h)
a=table("arena54")
assert len(a)==60 and sum(r["equal"]=="False" for r in a)==12
assert Counter((r["lower"],r["old"],r["text"][:7]) for r in a)=={
    ("True","0xffffffff","bfa7f80"):53,("False","0x0","851bcd1"):7}
v=read("variants")
assert Counter(r["size"] for r in v)=={712:22,688:1,700:1}
assert all(r["ops"][2][1]==2 and r["ops"][2][2] and not r["ops"][2][3] and r["control"] for r in v)
assert read("pin.try",C)==read("real.try",C)==read("cursor",C)
p=read("real.promote",C)
assert p==read("pin.promote",C) and p["published"] is False
assert p["rows"][1]["missing"]==["0043105d seg:CONST"]
m=read("measurements",C)["rows"]
for i,r in enumerate(table("results",C)):
    for label,offset in [("before",0),("after",2)]:
        row=m[i+offset]
        assert row["name"]==r["name"] and row["diff_bytes"]==int(r[label+"_diff_bytes"])
        assert row["size"]==int(r[label+"_size"])
    assert r["result_class"]=={"DIFF":"UNRESOLVED","RELOC_NORMALIZED":"RELOC_NORMALIZED"}[p["rows"][i]["status"]]
print("OK: ledger, patch, gate matrix, 70 path lengths, 291 order traces, 24 cursor trials, both proposals")
