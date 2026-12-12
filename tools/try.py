"""Worker loop. Compile one C source and show aligned differences."""
import argparse
from pathlib import Path

import cc
import compare
import gate
import symbols

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("src", type=Path)
parser.add_argument("--profile", default=cc.default_profile())
compare.options(parser)
args = parser.parse_args()
if args.tu:
    gate.tu_path(args.tu)
rows, _ = gate.rebuild(args.src,args.tu,args.profile,gate.context(symbols.ledger()),
                       compare.placements(args.at),args.find or not args.at)
raise SystemExit(compare.display(rows,True))
