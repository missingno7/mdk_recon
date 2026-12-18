"""Oracle-free build. Run python -B research/image3/rebuild.py. Returns WLINK status."""
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import asm, cc, dx3sdk, idata
from common import ROOT, SRC, CONFIG, BUILD, TOOLS_DIR, load_json, dump_json, sha256_file
from idata import require

LANE = BUILD / "image3"
DX = {"ddraw.lib": "d76faea02fcd6ff491254a8413f63dda2e6a67a81115200150d84f46e0fe5db8",
      "dinput.lib": dx3sdk.PINS["dinput.lib"],
      "dsound.lib": "d08752225301c5a563a4c8234e63d94110649c3361052074bfd88c79d9235349",
      "dxguid.lib": dx3sdk.PINS["dxguid.lib"]}


def snapshot():
    return {p.relative_to(ROOT).as_posix(): sha256_file(p)
            for p in [*sorted(SRC.rglob("*")), ROOT/"recovery.json", *sorted(CONFIG.glob("*.json")),
                      idata.RESEARCH/"inputs.json", idata.RESEARCH/"order.json"] if p.is_file()}


def configure():
    # D42, as in image2. The one-character longer lane replaces the temp prefix.
    os.environ["MDK_SCRATCH"] = str(LANE)
    cc.INFRA = LANE
    cc.tempfile = SimpleNamespace(TemporaryDirectory=lambda prefix, dir:
                                  tempfile.TemporaryDirectory(prefix="", dir=dir))


def build():
    LANE.mkdir(exist_ok=True, parents=True)
    work = Path(tempfile.mkdtemp(prefix="r", dir=LANE))
    print(work, flush=True)
    configure()
    tracked = snapshot()
    state = load_json(ROOT/"recovery.json")
    inputs = load_json(idata.RESEARCH/"inputs.json")
    cfg, w = cc.install("wc110")
    for path, digest in inputs["tools"].items():
        if Path(path).name.lower() not in DX:
            require(sha256_file(TOOLS_DIR/path) == digest, path)
    for name, digest in DX.items():
        require(sha256_file(dx3sdk.LIB/name) == digest, name)
    for public in dx3sdk.FORMATS:
        dx3sdk.build(public)
    frozen = sorted(inputs["sources"], key=lambda k: inputs["sources"][k]["first"])
    paths = {p for p in tracked if p.startswith("src/") and Path(p).suffix.lower() in (".c", ".asm")}
    require(set(frozen) <= paths, "missing D34 source")
    order = frozen + sorted(paths-set(frozen))
    meta = dict(head=subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, text=True).strip(),
                tracked=tracked, dx3=DX, ranks=len(frozen), units={})
    files, archive = [], []
    for i, tu in enumerate(order):
        record = state["tus"].get(tu, {})
        name = record.get("profile", cc.default_profile(tu))
        prof = cc.profile(name)
        require(record.get("options", prof) == prof, f"profile drift {tu}")
        obj,flags = compile_unit(work,i,tu,prof)
        if tu.startswith("src/movie/"):
            archive.append("+"+obj.name)
        else:
            files.append("file "+obj.name)
        meta["units"][tu] = dict(index=i, profile=name, flags=flags, object=sha256_file(obj),
                                 ledger_source=record.get("source_sha256")==tracked[tu])
    dump_json(work/"inputs.json",meta)
    r = link(w, work, cfg, files, archive)
    log = (work/"image.log").read_text(encoding="latin-1")
    meta["wlink"] = r.returncode
    meta["exe"] = (work/"image.exe").exists()
    dump_json(work/"inputs.json",meta)
    require(snapshot() == tracked, "tree changed, rerun")
    print("Units",len(order),"WLINK",r.returncode,"PE",meta["exe"],Counter(re.findall(r"[EW]\d{4}:",log)))
    return work


def compile_unit(work, i, tu, prof, root=ROOT, includes=()):
    obj = work/f"u{i}.obj"
    flags = list(prof["flags"])
    if tu.endswith(".asm"):
        obj.write_bytes(asm.checked((root/tu).read_bytes(), str(LANE), prof)[0])
    else:
        if tu in idata.DX_NAMES:
            flags += ["-dDirectDrawEnumerateA_thunk=DirectDrawEnumerateA",
                      "-dDirectSoundCreate_thunk=DirectSoundCreate"]
        if prof["tool"] == "cl":
            flags.append("/Zl")
        rc, log = cc.compile_one(root/tu, obj, flags, prof["install"], prof["tool"], extra_include=includes, as_name=tu[4:])
        if log:
            (work/f"u{i}.log").write_text(log, encoding="utf-8")
        require(rc == 0, f"{tu}: {log}")
    return obj,flags


def link(w,work,cfg,files,archive):
    idata.run(w, work, "wlib.exe", ["-q", "-n", "movie.lib", *archive], "archive")
    commands = ["format windows nt", "option quiet,map=image.map,stack=80000,verbose",
                "name image.exe", f"libpath {w/'lib386/nt'};{w/'lib386'}",
                *files, *[f"library {dx3sdk.LIB/p}" for p in DX], "library movie.lib",
                "reference _movie_open_context"]
    (work/"image.lnk").write_text("\n".join(commands)+"\n", encoding="ascii")
    env = dict(SYSTEMROOT=os.environ["SYSTEMROOT"], WATCOM=str(w),
               PATH=str(w/"binnt")+";"+str(w/"binw"), TMP=str(work), TEMP=str(work))
    r = subprocess.run([w/cfg["tools"]["wlink"], "@image.lnk"], cwd=work, env=env,
                       capture_output=True, timeout=90)
    log = (r.stdout+r.stderr).decode("latin-1").replace("\r\n","\n")
    (work/"image.log").write_text(log, encoding="latin-1")
    return r


if __name__ == "__main__":
    sys.exit(load_json(build()/"inputs.json")["wlink"])
