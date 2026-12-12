"""Dry run by default. Only the integrator publishes from an existing canonical source."""
import argparse
from copy import deepcopy
from pathlib import Path

import cc
import compare
import funcmap
import gate
import symbols
from common import INFRA, dump_json, sha256_file


def proposal(state, src, tu, profile, at):
    gate.tu_path(tu)
    old = state["tus"].get(tu, {})
    rows, stamp = gate.rebuild(src,tu,profile,gate.context(state),at)
    claims = gate.accepted(rows)
    gate.protect(old.get("functions", {}), claims)
    if not claims:
        raise ValueError("no STRICT claims")
    if at.keys() - claims.keys():
        raise ValueError("requested placement did not pass STRICT")
    proposed = deepcopy(state)
    proposed.setdefault("inventory_sha256", sha256_file(funcmap.SNAPSHOT))
    proposed["tus"][tu] = dict(**stamp, functions=claims)
    # No worker placements, searches or cached objects in this proof.
    gate.verify(proposed, {tu: src})
    return proposed, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src",type=Path)
    parser.add_argument("--tu", required=True, help="src/dir/file.c")
    parser.add_argument("--profile")
    parser.add_argument("--at",action="append",default=[])
    parser.add_argument("--publish",action="store_true")
    args = parser.parse_args()
    args.profile = args.profile or cc.default_profile(args.tu)
    if args.publish and args.src.resolve() != gate.tu_path(args.tu):
        parser.error("publish from the reviewed source already at --tu")
    lock = INFRA / "promote.lock"
    INFRA.mkdir(parents=True,exist_ok=True)
    if args.publish:
        lock.touch(exist_ok=False)
    try:
        proposed, rows = proposal(symbols.ledger(),args.src,args.tu,args.profile,compare.placements(args.at))
        compare.display(rows)
        if args.publish:
            dump_json(symbols.LEDGER, proposed)
            print("published",args.tu)
        else:
            print("dry run OK, no accepted state changed")
    finally:
        if args.publish:
            lock.unlink()


if __name__ == "__main__":
    main()
