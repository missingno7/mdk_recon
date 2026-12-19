"""Run after dry_run.py to hold the compiler output of unchanged stream.c fixed."""
import os
import shutil
import sys

os.environ["MDK_SCRATCH"] = "build/layout"
sys.path.insert(0,"tools")
import cc
import idata
import omf
import playbuild
import stable
from common import ROOT, dump_json, load_json, scratch, sha256_file
from check_link import measure


def main():
    work = scratch()
    tree = work/"tree"
    before, after = work/"before-link", work/"after-link"
    assert measure(before) == load_json(work/"before-image.json")
    assert measure(after)["sha256"] == load_json(work/"after-image.json")["sha256"]
    tu = "src/main/stream.c"
    assert sha256_file(ROOT/tu) == sha256_file(tree/tu)
    def read(root,d):
        order = playbuild.sources(root,load_json(root/"research/idata1/inputs.json")["sources"])
        path = d/f"u{order.index(tu)}.obj"
        assert ("file "+path.name) in (d/"play.lnk").read_text().splitlines()
        mod, = omf.load(path)
        return path,dict(stable.functions(mod))
    old, f = read(ROOT,before)
    new, g = read(tree,after)
    name = "STREAM_Draw_"
    size = load_json(ROOT/"recovery.json")["tus"][tu]["functions"][name]["size"]
    assert f.keys()==g.keys() and all(f[k]==g[k] for k in f if k!=name)
    assert g[name][1]==size
    # Compare only. This extra link never feeds the ledger or either build.
    shutil.copyfile(new,before/"same.obj")
    lines = ["option verbose",*(before/"play.lnk").read_text().splitlines()[3:]]
    lines[lines.index("file "+old.name)] = "file same.obj"
    w = cc.install("wc110")[1]
    result,report,imports,log = idata.link(w,before,"same",lines,diagnostic=True)
    idata.inspect_link(result,imports,idata.transfer(report))
    measured = measure(before,"same.exe","same.log")
    changes = {k:[f[k],g[k]] for k in f if f[k]!=g[k]}
    result = dict(unchanged_source=sha256_file(ROOT/tu),changed_functions=changes,
                  accepted_size=size, baseline_with_same_object=measured["differing"],
                  regions=measured["regions"], highlow=measured["highlow"], W1027=log.count("W1027"))
    dump_json(work/"stream-control.json",result)
    print(result)


if __name__=="__main__":
    main()
