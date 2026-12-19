"""python -B tools/playbuild.py   Build from source only, without running the result."""
import os
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import asm
import cc
import coff
import dx3sdk
import idata
import omf
from common import BUILD, ROOT, TOOLS_DIR, dump_json, load_json, sha256_file
from idata import require

OUT = BUILD / "play"
# In link order. The other two SDK hashes are from research/dx3/REPORT.md.
DX = {
    "ddraw.lib": "d76faea02fcd6ff491254a8413f63dda2e6a67a81115200150d84f46e0fe5db8",
    "dinput.lib": dx3sdk.PINS["dinput.lib"],
    "dsound.lib": "d08752225301c5a563a4c8234e63d94110649c3361052074bfd88c79d9235349",
    "dxguid.lib": dx3sdk.PINS["dxguid.lib"],
}


def compiler_directory(prefix, dir):
    # D42. In a nested build/wt checkout even build/play/cc is too long.
    # The checkout itself is already under build. Allow for the separator
    # and tempfile's eight random characters. cc checks the final length.
    if ROOT.parent.parts[-2:] == ("build", "wt"):
        return tempfile.TemporaryDirectory(prefix="c" * (42 - len(str(ROOT)) - 9), dir=ROOT)
    return tempfile.TemporaryDirectory(prefix="cc", dir=dir)


def setup(inputs):
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ["MDK_SCRATCH"] = str(OUT)
    cc.INFRA = OUT
    cc.tempfile = SimpleNamespace(TemporaryDirectory=compiler_directory)
    _, w = cc.install("wc110")  # includes the runtime and WLINK pins
    for path, digest in inputs["tools"].items():
        if Path(path).name.lower() not in DX:
            require(sha256_file(TOOLS_DIR / path) == digest, f"tool/library drift: {path}")
    for name, digest in DX.items():
        require(sha256_file(dx3sdk.LIB / name) == digest, f"DX3 drift: {name}")
    return w


def sources(root, ranks):
    frozen = sorted(ranks, key=lambda tu: ranks[tu]["first"])
    paths = {p.relative_to(root).as_posix() for p in (root / "src").rglob("*")
             if p.suffix.lower() in (".c", ".asm") and p.is_file()}
    require(paths.issuperset(frozen), f"missing D34 sources: {sorted(set(frozen) - paths)}")
    overlay = sorted(p.relative_to(root).as_posix() for p in (root / "play").glob("*")
                     if p.suffix.lower() in (".c", ".asm") and p.is_file())
    return frozen + sorted(paths.difference(frozen)) + overlay


def compile_unit(root, tu, obj, record):
    """Return whether the unit is new, changed or contains unaccepted C bodies."""
    src = root / tu
    prof = cc.profile(record.get("profile") or cc.default_profile(tu))
    require(record.get("options", prof) == prof, f"profile drift: {tu}")
    changed = sha256_file(src) != record.get("source_sha256")
    if src.suffix.lower() == ".asm":
        obj.write_bytes(asm.checked(src.read_bytes(), str(OUT), prof)[0])
        return changed

    flags = prof["flags"].copy()
    if tu == "src/main/main.c":
        # GOG's executable replaces WinMain's verify_cd call with a nonzero constant (Q1, 00402945). The playable
        # build takes the same branch: play/nocd.c answers "disc present". The historical source keeps the call.
        flags += ["-dverify_cd=play_disc_present"]
    if tu in idata.DX_NAMES:
        flags += ["-dDirectDrawEnumerateA_thunk=DirectDrawEnumerateA",
                  "-dDirectSoundCreate_thunk=DirectSoundCreate"]
    if prof["tool"] == "cl":
        flags.append("/Zl")
    rc, log = cc.compile_one(src, obj, flags, prof["install"], prof["tool"], as_name=tu.split("/", 1)[1])
    require(not rc, f"{tu}: {log}")
    if changed:
        return True
    # A ledger source hash also covers drafts sharing a file with accepted functions.
    mod = coff.parse(obj.read_bytes()) if prof["tool"] == "cl" else omf.load(obj)[0]
    return any(seg and mod.segments[seg].cls == "CODE" and name not in record["functions"]
               for name, seg, _, _ in mod.publics)


def field_views(table):
    """Read Watcom's &object.member fixups and check the independent reader offsets."""
    mod, = omf.load(table)
    fixups = {(f.seg, f.off): f for f in mod.fixups}
    require(len(fixups) == len(mod.fixups) == len(mod.publics) > 0, "invalid field view table")
    views = {}
    for name, seg, off, local in mod.publics:
        f = fixups.pop((seg, off), None)
        data = mod.segments[seg]
        require(not local and name.startswith("_view_") and data.name == "_DATA"
                and f and f.kind() == "off32" and not f.self_rel and f.target[0] & 3 == 2
                and off + 8 <= data.size, f"invalid field view: {name}")
        addend, expected = struct.unpack_from("<II", data.data, off)
        # expected 0 is a second name for a whole object (a reader still spells it the old way), not a field
        require(addend + f.disp == expected >= 0, f"field offset drift: {name}")
        views.setdefault(mod.target_name(f), []).append((name.removeprefix("_view"), expected))
    return views


def pubdef32(segment, name, offset):
    """One OMF PUBDEF32 for a Watcom DGROUP member, with a null type index."""
    payload = bytes([1, segment, len(name)]) + name.encode("ascii") + struct.pack("<IB", offset, 0)
    record = struct.pack("<BH", 0x91, len(payload) + 1) + payload
    return record + bytes([-sum(record) % 256])


def export_views(objects, table):
    """Add names only, in play-only copies. Keep every compiler output intact."""
    views = field_views(table)
    aliases = {alias for fields in views.values() for alias, _ in fields}
    require(len(aliases) == sum(map(len, views.values())), "duplicate field view")
    seen = set()
    files = []
    for obj in objects:
        raw = obj.read_bytes()
        mod, = omf.parse_object(raw)
        labels = []
        for name, seg, off, local in mod.publics:
            if local:
                continue
            require(name not in aliases, f"field already has storage: {name}")
            if name not in views:
                continue
            require(name not in seen, f"duplicate view owner: {name}")
            seen.add(name)
            data = mod.segments[seg]
            require(0 < seg < 128 and data.use32 and data.name in ("_BSS", "_DATA")
                    and len(mod.groups) > 1 and mod.groups[1][0] == "DGROUP" and data.name in mod.groups[1][1],
                    f"unexpected view segment: {name}")
            limit = min((o for _, s, o, _ in mod.publics if s == seg and o > off), default=data.size)
            for alias, delta in views[name]:
                require(off + delta < limit, f"view outside {name}: {alias}")
                labels.append((alias, seg, off + delta, False))
        if labels:
            # Insert before Watcom's short MODEND. PUBDEF adds no segment,
            # storage or fixup and cannot renumber existing external indices.
            require(raw[-5:-1] == b"\x8a\x02\0\0", f"unexpected MODEND: {obj}")
            records = b"".join(pubdef32(s, n, o) for n, s, o, _ in labels)
            output = raw[:-5] + records + raw[-5:]
            check, = omf.parse_object(output)
            require(check.publics == mod.publics + labels and check.segments == mod.segments
                    and check.fixups == mod.fixups and check.externs == mod.externs,
                    f"view export changed object contents: {obj}")
            obj = obj.with_suffix(".views.obj")
            obj.write_bytes(output)
        files.append(obj)
    require(seen == views.keys(), f"missing view owners: {sorted(views.keys() - seen)}")
    return files


def link(w, work, files, archive):
    idata.run(w, work, "wlib.exe", ["-q", "-n", "movie.lib", *archive], "archive")
    lines = ["format windows nt", "option quiet,map=MDKD3D.MAP,stack=80000,verbose",
             "name MDKD3D.EXE", f"libpath {w / 'lib386/nt'};{w / 'lib386'}",
             *files, *[f"library {dx3sdk.LIB / name}" for name in DX],
             "library movie.lib", "reference _movie_open_context"]
    (work / "play.lnk").write_text("\n".join(lines) + "\n", encoding="ascii")
    try:
        idata.run(w, work, "wlink.exe", ["@play.lnk"], "link")
    except ValueError:
        (work / "MDKD3D.EXE").unlink(missing_ok=True)
        log = (work / "link.log").read_text(encoding="latin-1")
        names = sorted(set(re.findall(r"^Error! E2028: (\S+)", log, re.M)))
        if not names:
            raise
        (work / "unresolved.txt").write_text("\n".join(names) + "\n", encoding="utf-8")
        print(f"{len(names)} unresolved symbols: {', '.join(names[:10])}")
        return 1
    require(all((work / f"MDKD3D.{ext}").is_file() for ext in ("EXE", "MAP")), "missing link output")
    print(f"Built {work / 'MDKD3D.EXE'}")
    return 0


def build(root, work, inputs):
    print("Experimental MDKD3D.EXE from current source including unaccepted drafts. "
          "Not an accepted or historical-identity result.", flush=True)
    work.mkdir(parents=True, exist_ok=True)
    for name in ("MDKD3D.EXE", "MDKD3D.MAP", "unresolved.txt", "build.json", "link.log", "movie.lib"):
        (work / name).unlink(missing_ok=True)
    w = setup(inputs)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    dirty = bool(subprocess.check_output(["git", "--no-optional-locks", "status", "--porcelain"], cwd=root))
    ledger = load_json(root / "recovery.json")["tus"]
    drafts, objects, archive = [], [], []
    table = None
    for i, tu in enumerate(sources(root, inputs["sources"])):
        obj = work / f"u{i}.obj"
        if compile_unit(root, tu, obj, ledger.get(tu, {})):
            drafts.append(tu)
        if tu == "play/views.c":
            table = obj
        elif tu.startswith("src/movie/"):
            archive.append("+" + obj.name)
        else:
            objects.append(obj)
    if table is not None:
        objects = export_views(objects, table)
    files = ["file " + obj.name for obj in objects]
    dump_json(work / "build.json", dict(revision=revision, dirty=dirty, draft_units=drafts))
    return link(w, work, files, archive)


if __name__ == "__main__":
    try:
        sys.exit(build(ROOT, OUT, load_json(idata.RESEARCH / "inputs.json")))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"playbuild: {error}")
