"""Reproduce the project-local ML 6.11d pair. See Q12 in docs/questions.md.

Run python -B tools/build_masm611d.py with the 6.11 media in C:/tools and
Microsoft's ML611D.EXE in extracted/masm_patches/dl. No downloads or SFX execution.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

from common import CONFIG, ROOT, TOOLS_DIR, load_json, scratch, sha256_file

MEDIA = TOOLS_DIR / "microsoft-masm-6.11"
DOSBOX = TOOLS_DIR / "dosbox-x/dosbox-x.exe"
PATCH = ROOT / "extracted/masm_patches/dl/ML611D.EXE"
INPUTS = {
    DOSBOX: "b028a4d328302ea270722dec69f3ec3a10ebf76beba72a51970db33a88df2bf6",
    PATCH: "113a225465971a28f8c0fe1fbecd9ef4df937cdceb9b856d0007ee206241bd22",
    MEDIA / "DECOMP.EXE": "7b7dde3bc19d4ffe7b7d166e718daa063c9879ce9f4006543a97840a24d1bf01",
    MEDIA / "BIN/ML.EX$": "cdf9ae61b9f073f80c22643958f15f3b301396ceefdb1b46f84f50117e0e2835",
    MEDIA / "BIN/ML.ER$": "106926dc0546e9d38a97ca156316419af4ee21bc24924b6d803891571d397582",
}
EXPANDED = {
    "BIN/ML.EXE": "94595b9ccc09dbcaf6b877aa11a35576f78de2ab0eb39546abfde430b79dce2f",
    "BIN/ML.ERR": "092755d3a488767da3de277c141be7c8144110a156cdbd8ae1391eba64697cee",
}


def check(directory, pins):
    for name, digest in pins.items():
        path = directory / name
        if sha256_file(path) != digest:
            raise ValueError(f"{path} hash mismatch")
        print(digest, name)


def dos(work, commands):
    (work / "go.bat").write_text("@echo off\n" + commands + "\nexit\n", encoding="ascii", newline="\r\n")
    subprocess.run([DOSBOX, "-fastlaunch", "-silent", "-noautoexec", "-defaultconf",
                    "-set", "cycles=max", "-c", "mount c .", "-c", "c:", "-c", "go.bat"],
                   cwd=work, check=True, timeout=30, creationflags=subprocess.CREATE_NO_WINDOW,
                   env=dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                            TMP=str(work), TEMP=str(work)), capture_output=True)


def main():
    ent = load_json(CONFIG / "toolchain.json")["installs"]["masm611d"]
    dest = ROOT / "extracted/toolchain/masm-6.11d"
    if ROOT / ent["dir"] != dest or set(ent["key_files"]) != set(EXPANDED):
        raise ValueError("unexpected ML installation layout")
    check(ROOT, INPUTS)
    with tempfile.TemporaryDirectory(dir=scratch()) as tmp:
        work = Path(tmp)
        (work / "BIN").mkdir()
        for src in INPUTS:
            if src.is_relative_to(MEDIA):
                shutil.copyfile(src, work / src.name)
        dos(work, "decomp ml.ex$ bin\\ml.exe\ndecomp ml.er$ bin\\ml.err")
        check(work, EXPANDED)
        with zipfile.ZipFile(PATCH) as archive:
            for name in ("PATCH.EXE", "PATCH.RTD", "PATCH.RTP"):
                member, = [m for m in archive.namelist() if m.upper() == name]
                (work / name).write_bytes(archive.read(member))
        dos(work, "patch > patch.log")
        check(work, ent["key_files"])
        if dest.exists():
            check(dest, ent["key_files"])
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
                pair = Path(stage) / dest.name
                (pair / "BIN").mkdir(parents=True)
                for name in EXPANDED:
                    shutil.copyfile(work / name, pair / name)
                check(pair, ent["key_files"])
                pair.rename(dest)


if __name__ == "__main__":
    main()
