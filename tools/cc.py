"""python tools/cc.py [--profile NAME] [--scratch DIR] [--as RELATIVE] SRC [-flags] -fo=OUT.obj"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import scratch, ASSETS, CONFIG, INFRA, ROOT, SRC, TOOLS_DIR, load_json, sha256_bytes, sha256_file  # noqa: E402




def include_digest(directory):
    """Cover both header search order inputs by path and contents (recursive)."""
    entries = sorted((p.relative_to(directory).as_posix().lower(), sha256_file(p))
                     for p in directory.rglob("*") if p.is_file())
    if not entries:
        raise ValueError(f"empty include directory {directory}")
    return sha256_bytes("".join(f"{n} {h}\n" for n,h in entries).encode("utf-8"))


def install(name):
    ent = load_json(CONFIG / "toolchain.json")["installs"][name]
    base = (ROOT if ent.get("project_local") else TOOLS_DIR) / ent["dir"]
    for rel, want in ent["key_files"].items():
        if sha256_file(base / rel) != want:
            raise ValueError(f"{name}: {rel} hash mismatch")
    for subdir, digest in ent.get("include_sha256", {}).items():
        if include_digest(base / subdir) != digest:
            raise ValueError(f"{name}: {subdir} header tree mismatch")
    return ent, base


def default_profile(tu=""):
    cfg = load_json(CONFIG / "toolchain.json")
    if tu in cfg.get("tu_profiles", {}):
        return cfg["tu_profiles"][tu]
    if Path(tu).suffix.lower() == ".asm":
        if not cfg.get("asm_default"):
            raise ValueError("no reviewed default assembly profile")
        return cfg["asm_default"]
    return cfg["default"]


def profile(name=None):
    return load_json(CONFIG / "toolchain.json")["profiles"][name or default_profile()]


def compile_one(src, out, flags=None, inst=None, tool=None, extra_include=(), as_name=None):
    """Return (returncode, compiler text). `as_name` = relative path to present to the compiler
    (e.g. 'dir\\file.c'); directories are recreated inside the private scratch dir."""
    tu = "src/" + Path(as_name).as_posix() if as_name else ""
    prof = profile(default_profile(tu))
    flags = prof["flags"] if flags is None else flags
    tool = tool or prof["tool"]
    ent, base = install(inst or prof["install"])
    if ent["tools"][tool] not in ent["key_files"]:
        raise ValueError("unlocked tool")
    # Q11. The WC11 backend allocates absolute source paths before codegen.
    # Keep compiler-private paths independent of the output scratch directory.
    pinned = (inst or prof["install"]) == "wc110" and tool == "wcc386"
    work = scratch(INFRA if pinned else None) / "cc"
    work.mkdir(parents=True, exist_ok=True)
    src = Path(src).resolve()
    out = Path(out).resolve()
    if (out.is_relative_to(ASSETS) or out.is_relative_to(ROOT / "refs") or out.is_relative_to(TOOLS_DIR)
            or out == src):
        raise ValueError("protected output path")
    inc = [str(base / p) for p in ent.get("include", [])] + [str(Path(p).resolve()) for p in extra_include]
    inc.insert(0,str(src.parent))
    inc.append(str(SRC / "include"))
    with tempfile.TemporaryDirectory(prefix="c", dir=work) as td:
        td = Path(td)
        if pinned and (len(str(td)) != 42 or not str(td).isascii()):
            raise ValueError("Q11 requires a 42-byte ASCII compiler cwd. Check checkout path and temp naming.")
        rel = Path(as_name.replace("\\", "/")) if as_name else Path(src.name)
        if rel.anchor or ".." in rel.parts or rel.suffix.lower() != ".c" or str(rel).startswith(("-", "@")):
            raise ValueError("expected relative C source path")
        (td / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, td / rel)
        obj = td / "unit.obj"
        env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "C:\\Windows"), "WATCOM": str(base),
               "INCLUDE": ";".join(inc), "PATH": str(base / "BINNT"), "TMP": str(td), "TEMP": str(td)}
        exe = base / ent["tools"][tool]
        cmd = [str(exe), *flags, str(rel).replace("/", "\\"), "-fo=unit.obj"]
        if tool == "cl":
            del env["WATCOM"]
            env["PATH"] = str(exe.parent) + ";" + str(base / "MSDEV/REDIST")
            cmd = [str(exe), *flags, str(rel), "/Founit.obj"]
            if "/EP" in flags:
                # CL emits preprocessed C on stdout. Preserve byte encoding.
                r = subprocess.run(cmd, env=env, cwd=td, capture_output=True, timeout=int(os.environ.get('CC_TIMEOUT', 120)))
                if not r.returncode and r.stdout:
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(r.stdout)
                return r.returncode or int(not r.stdout), r.stderr.decode("latin-1")
        r = subprocess.run(cmd, env=env, cwd=td, capture_output=True, text=True, timeout=int(os.environ.get('CC_TIMEOUT', 120)))
        text = r.stdout + r.stderr
        if r.returncode == 0 and obj.is_file() and obj.stat().st_size:
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(obj, out)
            return 0, text
        return r.returncode or 1, text + "\n(no object produced)"


def main(argv):
    argv = list(argv[1:])
    if "--scratch" in argv:
        i = argv.index("--scratch")
        os.environ["MDK_SCRATCH"] = argv.pop(i+1)
        argv.pop(i)
    as_name = None
    if "--as" in argv:
        i = argv.index("--as")
        as_name = argv.pop(i + 1)
        argv.pop(i)
    name = None
    if "--profile" in argv:
        i = argv.index("--profile")
        name = argv.pop(i + 1)
        argv.pop(i)
    p = profile(name or default_profile("src/" + Path(as_name).as_posix() if as_name else ""))
    inst, tool, flags = p["install"], p["tool"], list(p["flags"])
    out = [a for a in argv if a.startswith("-fo=")]
    srcs = [a for a in argv if not a.startswith("-")]
    flags += [a for a in argv if a.startswith("-") and not a.startswith("-fo=")]
    if len(srcs) != 1 or len(out) != 1:
        print(__doc__)
        return 2
    rc, text = compile_one(srcs[0], out[0][4:], flags, inst, tool, as_name=as_name)
    print(text, end="")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
