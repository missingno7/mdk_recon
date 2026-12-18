"""Create an isolated runtime folder for controlled runtime testing (D56).

    python tools/rundir.py NAME [--exe PATH]

Copies the GOG game data, MDK.CFG, GOG's DirectDraw wrapper (ddraw.dll, dxcfg.ini) and an executable into
build/rt/NAME, with empty Saves and Scratch folders. Every file taken from assets/ is checked against
config/asset_hashes.json before it is copied and the copy is checked again, so assets/ is never run, linked or
written. Without --exe the copy is the original MDKD3D.EXE; with --exe it is our build. An existing folder is
replaced only when it was made by this tool (marker file), so its configuration and saves never mix with another's.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

from common import CONFIG, ROOT, load_json

GOG = ROOT / "assets/gog"
FILES = ("MDK.CFG", "ddraw.dll", "dxcfg.ini")
DIRS = ("FALL3D", "MISC", "STREAM", "TRAVERSE")
MARK = "rundir.json"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("name")
    ap.add_argument("--exe", help="our executable to run instead of the original MDKD3D.EXE")
    args = ap.parse_args()
    pins = {r["path"]: r["sha256"] for r in load_json(CONFIG / "asset_hashes.json")}
    dest = ROOT / "build/rt" / args.name
    if dest.exists():
        if not (dest / MARK).exists():
            raise SystemExit(f"{dest} was not made by rundir.py; not replacing it")
        shutil.rmtree(dest)
    sources = [GOG / f for f in FILES] + sorted(p for d in DIRS for p in (GOG / d).rglob("*") if p.is_file())
    if not args.exe:
        sources.append(GOG / "MDKD3D.EXE")
    copied = {}
    for src in sources:
        key = src.relative_to(ROOT).as_posix()
        if pins.get(key) != sha256(src):
            raise SystemExit(f"unpinned or changed asset {key}")
        out = dest / src.relative_to(GOG)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, out)
        if sha256(out) != pins[key]:
            raise SystemExit(f"copy differs: {out}")
        copied[out.relative_to(dest).as_posix()] = pins[key]
    if args.exe:
        exe = Path(args.exe).resolve()
        shutil.copyfile(exe, dest / "MDKD3D.EXE")
        copied["MDKD3D.EXE"] = sha256(dest / "MDKD3D.EXE")
    for d in ("Saves", "Scratch"):
        (dest / d).mkdir(exist_ok=True)
    (dest / MARK).write_text(json.dumps(dict(exe=args.exe or "assets/gog/MDKD3D.EXE", files=copied), indent=1) + "\n")
    print(f"{dest}: {len(copied)} files, exe {copied['MDKD3D.EXE'][:12]}")


if __name__ == "__main__":
    main()
