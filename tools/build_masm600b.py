"""Install DOS MASM 6.00B from the local 6.0b archive without running setup."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from build_masm611d import DOSBOX, MEDIA, check, dos
from common import CONFIG, ROOT, load_json, scratch

DEST = "extracted/toolchain/masm-6.00b"
ARCHIVE = ROOT / "extracted/masm600b/dl/masm600b.7z"
SEVEN = Path("C:/Program Files/7-Zip/7z.exe")
DECOMP = MEDIA / "DECOMP.EXE"
INPUTS = {
    ARCHIVE: "6bc0b896578903cca5d3257632309ca2e704f4b180c1b3ea79f6e426227f43c9",
    SEVEN: "254cf6411d38903b2440819f7e0a847f0cfee7f8096cfad9e90fea62f42b0c23",
    DECOMP: "7b7dde3bc19d4ffe7b7d166e718daa063c9879ce9f4006543a97840a24d1bf01",
    DOSBOX: "b028a4d328302ea270722dec69f3ec3a10ebf76beba72a51970db33a88df2bf6",
}
DISK = r"Microsoft Macro Assembler 6.0b (3.5-1.44m)\MS-DOS Utilities (016-045-057).img"
COMPRESSED = {
    "ML.EX$": "033dc33db8a36055cff3af4d46d5b39271ec62ac90a1b81042e8ab71931cb8db",
    "ML.ER$": "a940bfdc06a6f24317bf287ae955747be1d78aaffe80e382b90ecb944016ffe7",
}
PAIR = {
    "BIN/ML.EXE": "048648e507679ff490bf5c7b699407ac22ef0c9b5657eed9fea7c9f8e8327a75",
    "BIN/ML.ERR": "911328396f01249a05851fc7e298d4cc7b40ee3a6576251e287cae65edef1263",
}


def validate(ent):
    if (ent["dir"] != DEST or not ent.get("project_local") or
            ent["tools"]["ml"] != "BIN/ML.EXE" or ent["key_files"] != PAIR):
        raise ValueError("unlocked DOS ML installation")


def member(src, name, dest):
    dest.write_bytes(subprocess.check_output([SEVEN, "e", "-so", src, name], timeout=30))


def main():
    validate(load_json(CONFIG / "toolchain.json")["installs"]["masm600b"])
    dest = ROOT / DEST
    check(ROOT, INPUTS)
    with tempfile.TemporaryDirectory(dir=scratch()) as tmp:
        work = Path(tmp)
        image = work / "dos.img"
        member(ARCHIVE, DISK, image)
        check(work, {"dos.img": "fe1e2031c32b4f5eda01bbabfbc834b202531bd97350e9915a9cb0cb079ccaef"})
        for name in COMPRESSED:
            member(image, name, work / name)
        check(work, COMPRESSED)
        shutil.copyfile(DECOMP, work / "decomp.exe")
        (work / "BIN").mkdir()
        dos(work, r"decomp ml.ex$ bin\ml.exe" + "\n" + r"decomp ml.er$ bin\ml.err")
        check(work, PAIR)
        if dest.exists():
            check(dest, PAIR)
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
            pair = Path(stage) / dest.name
            (pair / "BIN").mkdir(parents=True)
            for name in PAIR:
                shutil.copyfile(work / name, pair / name)
            check(pair, PAIR)
            pair.rename(dest)


if __name__ == "__main__":
    main()
