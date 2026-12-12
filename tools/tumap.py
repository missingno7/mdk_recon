r"""Propose contiguous TU runs from relocated ..\mdksrc\*.c references."""
import argparse
from collections import Counter
from common import scratch, dump_json
from funcmap import hx
from xref import Index


def group(idx):
    """No interpolation. A gap, missing path or ambiguity ends a run."""
    runs, conflicts = [], []
    for va,f in idx.funcs.items():
        refs = list(idx.paths(va))
        names = {r["text"].replace("\\","/").lower() for r in refs}
        if len(names) != 1:
            if refs:
                conflicts.append(dict(va=hx(va),refs=refs))
            continue
        tu = "src/" + names.pop()[len("../mdksrc/"):]
        if not runs or runs[-1]["path"] != tu or runs[-1]["end"] != hx(va):
            runs.append(dict(path=tu,start=hx(va),functions=[]))
        runs[-1]["functions"].append(dict(va=hx(va),end=f["end"],refs=refs))
        runs[-1]["end"] = f["end"]
    return dict(inventory=idx.inventory,oracle=idx.img.name,sha256=idx.data["sha256"],
                runs=runs, conflicts=conflicts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proposed",action="store_true")
    parser.add_argument("--scratch")
    args = parser.parse_args()
    result = group(Index(args.proposed))
    dest = scratch(args.scratch) / ("tumap_"+result["inventory"]+".json")
    dump_json(dest,result)
    counts = Counter()
    for r in result["runs"]:
        counts[r["path"]] += len(r["functions"])
        print(r["start"],r["end"],r["path"],len(r["functions"]))
    print(len(counts),"paths,",sum(counts.values()),"functions,",len(result["runs"]),
          "runs,",len(result["conflicts"]),"conflicts ->",dest)


if __name__ == "__main__":
    main()
