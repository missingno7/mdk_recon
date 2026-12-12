"""Replay the nine toolchain snippets in a single padding-bearing test object."""
import json
import shutil
import subprocess
import sys
from common import INFRA, ROOT, default_oracle, dump_json

PROBES = [
    ("relativeOffset_", "0042ebb0"), ("absoluteOffset_", "0042ebc8"),
    ("distanceSquared_", "00417480"), ("sameString_", "0043a040"),
    ("putBuffer_", "0042ed14"), ("applyIndex_", "004240a0"),
    ("selectScale_", "00433aec"), ("textWidth_", "004159d4"),
    ("smallTextWidth_", "00415b8c"),
]
# Addresses from the independent toolchain report. Names are invented probe labels.
FIXTURES = {
    "putByte_": "0042ec80", "stageOne_": "00424194", "stageTwo_": "00424224",
    "setEnabled_": "00431b00", "_scale": "00491cc4", "_font": "00574424",
    "_smallFont": "00574420",
}


def grouped_source(parts):
    if len(parts) != len(PROBES):
        raise ValueError("unexpected probe layout")
    # Keep the switch table at segment start, end with the aligned body.
    # No artificial functions or padding. Every snippet is used exactly once.
    order = [6, 2, 3, 4, 5, 7, 8, 0, 1]
    return "\n\n".join(parts[i] for i in order)+"\n"


def main():
    INFRA.mkdir(parents=True, exist_ok=True)
    source = INFRA / "probes.c"
    shutil.copyfile(ROOT / "research/toolchain/probes.c", source)
    parts = source.read_text().strip().split("\n\n")
    grouped = INFRA / "grouped.c"
    grouped.write_text(grouped_source(parts), encoding="ascii")
    fixture = INFRA / "symbols_proposed.json"
    dump_json(fixture, dict(oracle=default_oracle(), test_only=True, symbols={
        n: dict(va=v, status="unproven", kind="data" if n.startswith("_") else "func",
                evidence="Toolchain lane probe assumption only, no symbol identity")
        for n,v in FIXTURES.items()}))
    cmd = [sys.executable, "tools/try.py", str(grouped), "--profile", "base", "--json"]
    for n,v in PROBES:
        cmd.extend(["--at", n+"="+v])
    for trial in ("ordinary", "fixture"):
        args = cmd + (["--test-symbols", str(fixture)] if trial == "fixture" else [])
        run = subprocess.run(args,cwd=ROOT,stdout=subprocess.PIPE,text=True)
        result = json.loads(run.stdout)
        dump_json(INFRA / f"probes_{trial}.json", result)
        print(trial if trial == "ordinary" else "TEST ONLY, UNPROVEN external bindings")
        for row in result["rows"]:
            print(row["name"], f"{row['va']:08x}", row["size"], "table", row.get("leading_table",0),
                  row["status"], *row["missing"], *row["problems"])
        expected = {n:"STRICT" if trial == "fixture" or i < 4 else "RELOC_NORMALIZED"
                    for i,(n,_) in enumerate(PROBES)}
        if {r["name"]:r["status"] for r in result["rows"]} != expected:
            raise SystemExit("probe verdict changed")


if __name__ == "__main__":
    main()
