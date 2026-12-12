"""Terse try.py worker comparison. Diagnostic receipts only, never promotion."""
import argparse
from collections import Counter
import difflib
import os
from pathlib import Path
import re
import sys

import capsule
import cc
from common import dump_json, scratch
import compare
import gate
import parked
import show
import symbols


def first_difference(row):
    """Focus on the first known mismatch, then unresolved fields, then extent."""
    want, got = row["want"], row["got"]
    unknown = set(row.get("unknown", row.get("fields", []) if row.get("raw") else []))
    for i, (a, b) in enumerate(zip(want, got)):
        if a != b and i not in unknown:
            return i
    if len(want) != len(got):
        return min(len(want), len(got))
    return min(unknown, default=0)


def annotated(data, base, names, row=None):
    missing = {}
    if row:
        for item in row["missing"]:
            site, label = item.split(" ", 1)
            missing[int(site, 16)] = label
    pc = base
    for raw, line in show.instructions(data, base):
        asm = line[30:].rstrip()
        # Raw OMF fields are not addresses. Do not assign them oracle targets.
        unresolved = [missing[i] for i in range(pc, pc+len(raw)) if i in missing]
        if unresolved:
            asm += " ?" + ",".join(unresolved)
        elif row and row.get("raw"):
            if any(i-base in row["fields"] for i in range(pc, pc+len(raw))):
                asm += " ?raw"
        else:
            def resolve(m):
                va = int(m[0], 16)
                name = names(va)
                return m[0] + ("=" + name if name else "")
            asm = re.sub(r"\b0x[0-9a-f]{6,8}\b", resolve, asm)
        yield raw, f"+{pc-base:04x} {asm}", pc-base
        pc += len(raw)


def window(row, names, count):
    base = row.get("diff_base", row["va"])
    offset = first_difference(row)
    left = list(annotated(row["want"], base, names))
    right = list(annotated(row["got"], base, names, row))
    # Restrict alignment to a neighborhood, so repeated blocks cannot move the focus.
    def around(side):
        i = sum(off + len(raw) <= offset for raw, _, off in side)
        return side[max(0, i-count):i+count]

    left, right = around(left), around(right)
    matcher = difflib.SequenceMatcher(None, [i[0] for i in left], [i[0] for i in right], autojunk=False)
    pairs, focus = [], None
    for tag, a, b, c, d in matcher.get_opcodes():
        for i in range(max(b-a, d-c)):
            l = left[a+i] if a+i < b else None
            r = right[c+i] if c+i < d else None
            hit = any(off <= offset < off + len(raw) for raw, _, off in filter(None, (l, r)))
            if hit and focus is None:
                focus = len(pairs)
            mark = ">" if hit else " " if tag == "equal" else "|"
            pairs.append(f"{l[1] if l else '':55} {mark} {r[1] if r else ''}".rstrip())
    start = max(0, min((focus or 0) - count//2, len(pairs)-count))
    kind = "raw object" if row.get("raw") else "resolved, ? unbound"
    yield f"{row['name']} {base:08x}+{offset:x}  oracle | candidate ({kind})"
    yield from pairs[start:start+count]


def summary(rows, report, names, args, folder):
    records = report["rows"]
    lines = ["try.py comparison via gate.rebuild + compare.receipt | diagnostics only",
             f"{folder / 'try.json'}  {dict(Counter(r['status'] for r in records))}",
             "VA       bytes verdict          parked        public / issue"]
    different = []
    trace = False
    for row, rec in zip(rows, records):
        residue = parked.classify(rec)
        trace |= residue in ("HOMES", "STACK-SLOTS")
        issues = list(rec["problems"][:1])
        if rec["missing"]:
            issues.append(f"{len(rec['missing'])} unknown, first {rec['missing'][0]}")
        if rec.get("closure") == "pending-binding":
            issues.append("pending-binding")
        if rec.get("provisional_placements"):
            issues.append("provisional")
        if rec.get("held"):
            issues.append("HELD")
        va = f"{rec['va']:08x}" if rec["va"] is not None else "????????"
        lines.append(f"{va} {rec['size']:5} {rec['status']:16} {residue or '-':13} {rec['name']} "
                     + ", ".join(issues)[:120])
        if residue and "want" in row:
            different.append(row)
    if len(lines) > 47:
        lines = lines[:46] + ["Remaining verdicts in try.json"]
    if trace:
        lines.append(f'Allocator (base, fresh directory) python -B research/stackslots/trace.py "{args.src}" '
                     f'--as-name "{args.tu[4:]}" --out "{folder / "trace"}"')
    if not records:
        lines.append("No code publics.")
    n = min(args.first, len(different), (60 - len(lines)) // 3)
    height = min(9, (60-len(lines))//max(n, 1) - 1)
    for row in different[:n]:
        lines.extend(window(row, names, height))
    return "\n".join(s.rstrip() for s in lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", type=Path)
    parser.add_argument("--tu", required=True, help="src/dir/file.c")
    parser.add_argument("--placements", type=Path)
    parser.add_argument("--at", action="append", default=[], metavar="PUBLIC=HEXVA")
    parser.add_argument("--profile")
    parser.add_argument("--find", action="store_true")
    parser.add_argument("--scratch")
    parser.add_argument("--first", type=int, default=3, help="maximum difference windows (default 3)")
    args = parser.parse_args()
    if args.first < 0:
        parser.error("--first must be nonnegative")
    if args.scratch:
        os.environ["MDK_SCRATCH"] = args.scratch
    folder = scratch()
    try:
        # Keep the same placement, compilation, comparison and receipt path as try.py --json --segments.
        profile = args.profile or cc.default_profile(args.tu)
        gate.tu_path(args.tu)
        db = symbols.load()
        ctx = gate.context(symbols.ledger(), catalog=db)
        at = compare.placements(args.at, args.placements, args.tu)
        rows, stamp = gate.rebuild(args.src, args.tu, profile, ctx, at, args.find or not at, True)
        report = dict(test_only=False, tu=args.tu, **stamp, rows=compare.receipt(rows))
        dump_json(folder / "try.json", report)
        names = capsule.Names(ctx[0], db)
        mac = capsule.indexed("mac/pc_names.csv")
        def display_name(va):
            return names.lookup(va)[0] or mac.get(va, {}).get("mac_name", "") + ("?" if va in mac else "")
        print(summary(rows, report, display_name, args, folder))
        return 0 if rows and all(r["status"] == "STRICT" for r in rows) else 1
    except (ValueError, OSError, KeyError) as exc:
        path = folder / "loop-error.txt"
        path.write_text(str(exc), encoding="utf-8")
        print(f"Loop failed, ignore any previous receipt. See {path}", file=sys.stderr)
        print("\n".join(str(exc).splitlines()[:12]), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
