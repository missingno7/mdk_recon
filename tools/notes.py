"""Record hypothesis families, including negative results. Merge by appending only."""
import argparse
import datetime
import json
from pathlib import Path
import re
from common import ROOT, scratch
import funcmap
import pe
import symbols

MAIN = ROOT/"docs"/"attempts.jsonl"
VERDICTS = ("open","invariant","dead-end","fixed")


def read(path):
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.strip():
                yield json.loads(line)


def append(path, rows):
    """Deduplicate without sorting, rewriting or repairing old entries."""
    def key(r):
        return json.dumps(r,sort_keys=True)
    seen = {key(r) for r in read(path)}
    lines = []
    for r in rows:
        if (not re.fullmatch("[0-9a-f]{8}",r["va"]) or r["verdict"] not in VERDICTS
                or not all(r[k].strip() for k in ("lane","date","hyp","result"))):
            raise ValueError("invalid attempt")
        if key(r) not in seen:
            lines.append(key(r)+"\n")
            seen.add(key(r))
    if lines:
        if path.exists() and path.stat().st_size and not path.read_bytes().endswith(b"\n"):
            raise ValueError("unterminated attempts ledger")
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("a",encoding="utf-8",newline="\n") as f:
            f.writelines(lines)
    return len(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action",required=True)
    add = sub.add_parser("add")
    for option in ("lane","va","hyp","result"):
        add.add_argument("--"+option,required=True)
    for option in ("before","after"):
        add.add_argument("--"+option,type=int)
    add.add_argument("--label",default="")
    add.add_argument("--verdict",choices=VERDICTS,default="open")
    add.add_argument("--scratch")
    merge = sub.add_parser("merge")
    merge.add_argument("files",type=Path,nargs="*")
    show = sub.add_parser("show")
    show.add_argument("query")
    show.add_argument("--scratch")
    a = p.parse_args()
    funcs = funcmap.inventory(pe.load())
    if a.action=="add":
        va = int(a.va,16)
        if va not in funcs:
            p.error("expected a function start")
        r = {k:v for k,v in vars(a).items() if k not in ("action","scratch") and v is not None}
        r.update(va=f"{va:08x}",date=datetime.date.today().isoformat())
        path = scratch(a.scratch)/"attempts.jsonl"
        print(append(path,[r]),"added to",path)
        return
    lanes = sorted(ROOT.glob("candidates/*/attempts.jsonl"))
    if a.action=="merge":
        files = a.files or lanes
        rows = [r for f in files for r in read(f)]
        if any(not f.is_file() for f in files) or any(int(r["va"],16) not in funcs for r in rows):
            p.error("missing ledger or unknown VA")
        print(append(MAIN,rows),"added to",MAIN)
        return
    query = a.query.lower().removeprefix("0x")
    keys = {query,query.zfill(8)}
    for n,r in symbols.load().items():
        labels = {s.lower() for s in [n,*r["aliases"],r["va"]]}
        if keys & labels:
            keys.update(labels)
    for file in [MAIN,*lanes,scratch(a.scratch)/"attempts.jsonl"]:
        for r in read(file):
            if r["va"] in keys or r.get("label","").lower() in keys:
                print(json.dumps(r))
    for report in sorted(ROOT.glob("candidates/*/REPORT.md")):
        for line in report.read_text(encoding="utf-8",errors="replace").splitlines():
            if any(k in line.lower() for k in keys if len(k)>=6):
                print(report.parent.name,line[:240])


if __name__=="__main__":
    main()
