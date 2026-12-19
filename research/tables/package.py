"""Recreate patches with original line endings and check both against private copies."""
import difflib, shutil, subprocess, tempfile
from pathlib import Path
from lane import common, proposed, work, dest

r = common.load_json(dest/"replay.json")
tools = {f"tools/{name}":dest/"tools"/name for name in sorted(r["verifier"])}
for name,path in tools.items():
    assert common.sha256_file(path)==r["verifier"][path.name]
tools["config/symbols.json"] = work/"symbols.json"
assert common.sha256_file(work/"symbols.json")==r["staged_catalog"]
assert common.sha256_file("config/symbols.json")==r["symbols"]
assert common.sha256_file("recovery.json")==r["ledger"]
sources = proposed()
assert {t:common.sha256_file(p) for t,p in sources.items()}==r["sources"]

def pack(name,changes):
    path = dest/(name+".patch")
    with path.open("wb") as stream:
        for tu,p in sorted(changes.items()):
            old = Path(tu)
            a,b = "a/"+tu,"b/"+tu
            stream.write(f"diff --git {a} {b}\n".encode())
            if old.exists():
                before = old.read_bytes()
            else:
                before = b""
                a = "/dev/null"
                stream.write(b"new file mode 100644\n")
            stream.writelines(difflib.diff_bytes(difflib.unified_diff,before.splitlines(True),
                              p.read_bytes().splitlines(True),a.encode(),b.encode()))
    subprocess.run(["git","apply","--check",str(path)],check=True)
    with tempfile.TemporaryDirectory(dir=work) as td:
        root = Path(td)
        for tu in changes:
            (root/tu).parent.mkdir(exist_ok=True,parents=True)
            if Path(tu).exists():
                shutil.copyfile(tu,root/tu)
        subtree = root.relative_to(common.ROOT).as_posix()
        subprocess.run(["git","apply","--directory="+subtree,str(path)],check=True)
        for tu,p in changes.items():
            assert (root/tu).read_bytes()==p.read_bytes(),tu
    print(name,len(changes),common.sha256_file(path))

pack("tools",tools)
pack("sources",sources)
