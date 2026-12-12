"""Worker loop. Compile one C source and show aligned differences."""
import argparse
import os
import json
from common import load_json, scratch, dump_json
from pathlib import Path

import cc
import compare
import gate
import symbols

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("src", type=Path)
parser.add_argument("--profile")
parser.add_argument("--test-symbols", type=Path, help="UNPROVEN fixture DB, worker only")
parser.add_argument("--json", action="store_true")
parser.add_argument("--segments","--segment-bytes",action="store_true")
parser.add_argument("--scratch")
compare.options(parser)
args = parser.parse_args()
if args.scratch:
    os.environ["MDK_SCRATCH"]=args.scratch
args.profile = args.profile or cc.default_profile(args.tu)
if args.tu:
    gate.tu_path(args.tu)
ctx = gate.context(symbols.ledger())
if args.test_symbols:
    fixture = load_json(args.test_symbols)
    if fixture.get("test_only") is not True or fixture["oracle"] != ctx[0].name:
        parser.error("expected a test-only fixture for this oracle")
    for name, rec in fixture["symbols"].items():
        if rec["status"] != "unproven":
            parser.error("test bindings must be marked unproven")
        symbols.bind(ctx[2],name,int(rec["va"],16))
        ctx[2].status.setdefault(name,"test-only")
at = compare.placements(args.at,args.placements,args.tu)
rows, stamp = gate.rebuild(args.src,args.tu,args.profile,ctx,
                           at,args.find or not at,args.segments)
report = dict(test_only=bool(args.test_symbols),tu=args.tu,**stamp,rows=compare.receipt(rows))
dump_json(scratch()/"try.json",report)
if args.json:
    print(json.dumps(report,indent=2))
    raise SystemExit(0 if rows and all(r["status"]=="STRICT" for r in rows) else 1)
if args.test_symbols:
    print("TEST ONLY - UNPROVEN bindings, ineligible for acceptance")
raise SystemExit(compare.display(rows,True,args.hide_unresolved,args.stack_summary))
