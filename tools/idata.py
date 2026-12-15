"""Rebuild MDKD3D's import section and transfer code. Research only.

python -B tools/idata.py          # fresh trace, clean link, then compare
python -B tools/idata.py --derive # stop before consulting the primary
"""
import argparse
import os
import re
import struct
import subprocess
import shutil
import sys
import tempfile
from itertools import zip_longest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asm
import cc
import coff
import omf
import pe
from common import (BUILD, CONFIG, ROOT, SRC, TOOLS_DIR, dump_json, load_json,
                    sha256_bytes, sha256_file)

BUILD_DIR = BUILD / "idata1"
RESEARCH = ROOT / "research/idata1"
DX_NAMES = {"src/main/optperf.c", "src/share/winsound.c", "src/main/ddraw.c"}
COUNT = 109
AUTO_START = 0x401000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def setup():
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    os.environ["MDK_SCRATCH"] = str(BUILD_DIR)
    inputs = load_json(RESEARCH / "inputs.json")
    _, w = cc.install("wc110")
    for path, digest in inputs["tools"].items():
        require(sha256_file(TOOLS_DIR / path) == digest, f"tool/library drift: {path}")
    # D34c: local headers change with accepted sources (recovery.json pins each TU's preprocessed text), so a
    # drift here is only reported; the derived order is still compared against research/idata1/order.json.
    for path, digest in inputs["local_headers"].items():
        if sha256_file(ROOT / path) != digest:
            print(f"note: local header differs from the idata1 pin (D34c): {path}")
    require(cc.include_digest(SRC / "include") == inputs["headers"], "header drift")
    return inputs, w, Path(tempfile.mkdtemp(prefix="r", dir=BUILD_DIR))


LEDGER = {}


def rebuild(inputs, work):
    global LEDGER
    LEDGER = load_json(ROOT / "recovery.json")["tus"]
    sources = inputs["sources"]
    ordered = sorted(sources, key=lambda tu: sources[tu]["first"])
    for i, tu in enumerate(ordered):
        info = sources[tu]
        # Sources follow the accepted ledger (recovery.json), so an accepted source change re-derives the order
        # instead of failing; the derived order is still compared against research/idata1/order.json.
        accepted = LEDGER.get(tu, {}).get("source_sha256", info["sha256"])
        require(sha256_file(ROOT / tu) == accepted, f"source drift: {tu}")
        prof = inputs["profiles"][info["profile"]]
        obj = work / f"u{i}.obj"
        if tu.endswith(".asm"):
            obj.write_bytes(asm.checked((ROOT / tu).read_bytes(), str(BUILD_DIR), prof)[0])
        else:
            flags = prof["flags"].copy()
            if tu in DX_NAMES:
                # Restore SDK spellings at the call sites, without an early ALIAS root.
                flags += ["-dDirectDrawEnumerateA_thunk=DirectDrawEnumerateA",
                          "-dDirectSoundCreate_thunk=DirectSoundCreate"]
            if prof["tool"] == "cl":
                flags.append("/Zl")  # omit MSVC's foreign default libraries
            rc, log = cc.compile_one(ROOT / tu, obj, flags, prof["install"],
                                     prof["tool"], as_name=tu[4:])
            require(not rc, f"{tu}: {log}")
    return ordered


def run(w, work, exe, args, label):
    env = dict(SYSTEMROOT=os.environ["SYSTEMROOT"], WATCOM=str(w),
               PATH=str(w / "binnt") + ";" + str(w / "binw"), TMP=str(work), TEMP=str(work))
    r = subprocess.run([w / "binnt" / exe, *args], env=env, cwd=work,
                       capture_output=True, timeout=60)
    log = (r.stdout + r.stderr).decode("latin-1").replace("\r\n", "\n")
    (work / f"{label}.log").write_text(log, encoding="latin-1")
    require(r.returncode == 0, f"{label} failed: {log[:400]}")
    return log


def link(w, work, label, commands, diagnostic=False):
    opts = "" if diagnostic else "nodefaultlibs,"
    lines = ["format windows nt", f"option {opts}quiet,map={label}.map,stack=80000",
             f"name {label}.exe", *commands]
    (work / f"{label}.lnk").write_text("\n".join(lines) + "\n", encoding="ascii")
    log = run(w, work, "wlink.exe", ["@" + label + ".lnk"], label)
    require(diagnostic or not log.strip(), f"unexpected linker output: {log[:400]}")
    report = (work / f"{label}.map").read_text(encoding="latin-1")
    require(report.startswith("WATCOM Linker Version 11.0"), "linker version")
    seq = re.findall(r"^(_\w+@\d+)[ \t]+(\w+\.dll)$", report, re.M)
    require(len(seq) == len(set(seq)) == COUNT, "MAP imports")
    return pe.PE((work / f"{label}.exe").read_bytes()), report, seq, log


def dx_libraries(w):
    nt = w / "lib386/nt"
    return [nt / "ddraw.lib", TOOLS_DIR / "dx5sdk/lib/dinput.lib", nt / "dsound.lib"]


def trace(w, work, ordered):
    files, archive = [], []
    for i, tu in enumerate(ordered):
        if tu.startswith("src/movie/"):
            archive.append(f"+u{i}.obj")
        else:
            files.append(f"file u{i}.obj")
    run(w, work, "wlib.exe", ["-q", "-n", "movie.lib", *archive], "archive")
    commands = [f"libpath {w / 'lib386/nt'};{w / 'lib386'}", "option verbose,undefsok",
                *files, *[f"library {p}" for p in dx_libraries(w)], "library movie.lib"]
    img, report, seq, log = link(w, work, "trace", commands, True)
    errors = re.findall(r"^Warning! W1028: (.+?) is an undefined reference", log, re.M)
    require(not any(re.search(r"^__imp_|@\d+$", s) for s in errors), "unresolved import")
    require(log.count("Warning!") == len(errors), f"unexpected trace warning: {log[:400]}")
    libs = [Path(p) for p in re.findall(r"^(.+\.lib)$", report.split("|   Libraries Used   |")[1], re.M)]
    runtime = [w / "lib386/math387r.lib", w / "lib386/nt/emu387.lib", w / "lib386/nt/clib3r.lib"]
    default = [w / f"lib386/nt/{s}.lib" for s in ("gdi32", "kernel32", "user32", "winmm")]
    require(libs == dx_libraries(w) + [Path("movie.lib")] + runtime + default, f"libraries: {libs}")
    return img, report, seq, len(errors), runtime, dx_libraries(w) + default


def reserve(size):
    """Empty USE32 _TEXT extent and an entry label. No LEDATA, LIDATA or fixups."""
    def record(kind, payload):
        body = struct.pack("<BH", kind, len(payload) + 1) + payload
        return body + bytes([-sum(body) % 256])

    return (record(0x80, b"\x05space") + record(0x96, b"\0\x05_TEXT\x04CODE") +
            record(0x99, struct.pack("<BIBBB", 0x69, size, 2, 3, 1)) +
            record(0x91, b"\0\1\x05space" + bytes(5)) + record(0x8a, b"\0"))


def clean_link(w, work, seq, libraries, start, label="section"):
    (work / "space.obj").write_bytes(reserve(start - AUTO_START))
    # A real DGROUP and relocation outside the scope give WLINK its five section headers.
    source = work / "data.c"
    source.write_text("int uninitialized; int *initialized = &uninitialized;\n", encoding="ascii")
    rc, log = cc.compile_one(source, work / "data.obj", ["-bt=nt", "-zq", "-s", "-5r", "-mf", "-fpi"],
                             "wc110", "wcc386")
    require(not rc, log)
    commands = ["option start=space", "file space.obj", *[f"reference '{s}'" for s, _ in seq],
                *[f"library {p}" for p in libraries], "file data.obj"]
    img, report, resolved, _ = link(w, work, label, commands)
    require(resolved == seq, "REFERENCE replay changed the resolution sequence")
    require(transfer(report) == start, "unexpected transfer position")
    section = img.section(".idata")
    require(re.search(rf"^\.idata\s+\.idata\s+\.idata\s+{img.image_base+section.rva:08x}"
                      rf"\s+{img.dirs[1][1]:08x}$", report, re.M), "MAP vs PE placement")
    return img


def transfer(report):
    rows = re.findall(r"^TRANSFER CODE\s+CODE\s+AUTO\s+(\w+)\s+(\w+)$", report, re.M)
    require(len(rows) == 1 and int(rows[0][1], 16) == COUNT * 6, "transfer extent")
    return int(rows[0][0], 16)


def member_index(path):
    """First linker member in a COFF archive, offsets to supplying member headers."""
    b = path.read_bytes()
    require(b[:8] == b"!<arch>\n", f"archive: {path}")
    count, = struct.unpack_from(">I", b, 68)
    names = b[72+4*count:].split(b"\0", count)
    return {names[i].decode("latin-1"): struct.unpack_from(">I", b, 72+4*i)[0]
            for i in range(count)}


def first_uses(work, ordered, report, seq, runtime, libraries):
    """Use MAP module order and object external indices, independent of PE layout."""
    modules = {}
    for i, tu in enumerate(ordered):
        obj = work / f"u{i}.obj"
        if tu.startswith("src/movie/"):
            m = coff.parse(obj.read_bytes())
            modules["movie.lib", m.name] = (tu, m)
        else:
            modules[obj.name, None] = (tu, omf.load(obj)[0])
    for lib in runtime:
        for m in omf.load(lib):
            key = (lib.name, m.name)
            require(key not in modules, f"ambiguous member {key}")
            modules[key] = (f"{lib.name}({m.name})", m)

    uses = {symbol: [] for symbol, _ in seq}
    defaults = {}
    for rank, (path, member) in enumerate(re.findall(r"^Module: (.+?)\((.+)\)$", report, re.M)):
        lib = Path(path).name
        if lib == "dinput.lib" and member in (r"..\dilib1.c", r"..\dilib2.c"):
            continue  # SDK data formats
        tu, m = modules[lib, None if lib.endswith(".obj") else member]
        if tu in ("src/main/main.c", "clib3r.lib(cinit)"):
            defaults[tu] = [c[5:] for c in m.comments if c.startswith("809f:")]
        for idx, name in enumerate(m.externs[1:], 1):
            symbol = name.removeprefix("__imp_")
            if symbol in uses:
                sites = [(m.segments[f.seg].name, f.off) for f in m.fixups
                         if f.target[0] & 3 == 2 and f.target[1] == idx]
                uses[symbol].append(dict(module=tu, module_rank=rank, external=name,
                                         index=idx, sites=sites))
    indices = {lib.stem: member_index(lib) for lib in libraries}
    evidence = []
    for rank, (symbol, dll) in enumerate(seq):
        lib = dll.split(".")[0].lower()
        require(uses[symbol] and uses[symbol][0]["sites"], f"no first fixup: {symbol}")
        evidence.append(dict(rank=rank, symbol=symbol, dll=dll, library=lib+".lib",
                             member_offset=indices[lib][symbol], first=uses[symbol][0],
                             later_modules=[u["module"] for u in uses[symbol][1:]]))
    # Empirical for this WLINK trace. Within each resolution run, first
    # requesting module and then external index predict the complete order.
    for lo, hi in ((0, 4), (4, 54), (54, COUNT)):
        keys = [(x["first"]["module_rank"], x["first"]["index"]) for x in evidence[lo:hi]]
        require(keys == sorted(keys), f"nonmonotone first uses in {lo}..{hi-1}")
    return defaults, evidence


def import_table(img):
    """Bound all reads by the directory. Check both tables, including terminators."""
    rva, size = img.dirs[1]
    raw = img.section_bytes(".idata")
    require(rva == img.section(".idata").rva and size <= len(raw), "directory outside .idata")
    raw = raw[:size]

    def read(fmt, off):
        require(0 <= off <= size - struct.calcsize(fmt), f"directory offset {off}")
        return struct.unpack_from(fmt, raw, off)

    def string(off):
        require(0 <= off < size, f"string offset {off}")
        return raw[off:raw.index(0, off)].decode("ascii")

    rows = {}
    dlls = []
    for pos in range(0, size, 20):
        ilt, stamp, chain, name, iat = read("<5I", pos)
        if not any((ilt, stamp, chain, name, iat)):
            break
        dll = string(name - rva)
        require(dll not in dlls and ilt != iat, f"bad descriptor {dll}")
        dlls.append(dll)
        for k in range(COUNT + 1):
            entry = read("<I", ilt - rva + k*4)[0]
            require(entry == read("<I", iat - rva + k*4)[0], f"ILT/IAT mismatch {dll} slot {k}")
            if not entry:
                break
            hint = read("<H", entry - rva)[0]
            key = dll, string(entry - rva + 2)
            require(key not in rows and hint == k+1, f"duplicate or wrong hint {key}")
            rows[key] = dict(iat_va=img.image_base+iat+k*4, hint=hint, name_rva=entry)
        else:
            raise ValueError("unterminated ILT")
    else:
        raise ValueError("unterminated descriptors")
    require(len(rows) == COUNT == len({x["iat_va"] for x in rows.values()}), "IAT count")
    return dlls, rows


def thunk_bytes(img, start):
    auto = img.section("AUTO")
    delta = start - img.image_base - auto.rva
    require(0 <= delta <= auto.filesize-6*COUNT, "transfer outside file-backed AUTO")
    return img.section_bytes("AUTO")[delta:delta+6*COUNT]


def check_sites(img, start):
    lo = img.image_base + img.section(".idata").rva
    hi = lo + img.section(".idata").extent
    sites = [(va, t) for va, t in img.relocs() if t]
    require(not any(lo-4 < va < hi for va, _ in sites), "unexpected .idata relocation")
    actual = sorted((va, t) for va, t in sites if start-4 < va < start+6*COUNT)
    require(actual == [(start+6*i+2, 3) for i in range(COUNT)], "transfer HIGHLOW sites")


def inspect_link(img, seq, start):
    dlls, rows = import_table(img)
    require(dlls == list(dict.fromkeys(d for _, d in seq))[::-1], "DLL order")
    code = thunk_bytes(img, start)
    check_sites(img, start)
    layout = []
    for i, (sym, dll) in enumerate(seq):
        key = dll, sym[1:].split("@")[0]
        offset = 6 * (COUNT - 1 - i)
        entry = rows[key]
        require(code[offset:offset+6] == struct.pack("<HI", 0x25ff, entry["iat_va"]),
                f"transfer mismatch for {key}")
        layout.append(dict(thunk_va=start+offset, **entry))
    return dlls, layout


def derive():
    inputs, w, work = setup()
    print(f"Working in {work}", flush=True)
    ordered = rebuild(inputs, work)
    return link_objects(inputs, w, work, ordered)


def link_objects(inputs, w, work, ordered):
    img, report, seq, unresolved, runtime, libraries = trace(w, work, ordered)
    defaults, evidence = first_uses(work, ordered, report, seq, runtime, libraries)
    trace_dlls, trace_layout = inspect_link(img, seq, transfer(report))

    last = ordered[-1]
    decoder = omf.load(work / f"u{len(ordered)-1}.obj")[0]
    require(last == "src/asm/mve_decode.asm" and
            ("_movie_decode_dpcm_mono", 1, 0, False) in decoder.publics and
            decoder.segments[1].name == "_TEXT", "last AUTO anchor")
    start = int(inputs["sources"][last]["first"], 16) + decoder.segments[1].size
    candidate = clean_link(w, work, seq, libraries, start)
    dlls, layout = inspect_link(candidate, seq, start)
    require(dlls == trace_dlls and candidate.dirs[1][1] == img.dirs[1][1], "trace descriptors")
    for item, a, b in zip(evidence, trace_layout, layout):
        require(a["hint"] == b["hint"] and
                a["iat_va"] - img.dirs[1][0] == b["iat_va"] - candidate.dirs[1][0],
                f"trace slot drift: {item['symbol']}")
        item.update(b)
    order = dict(inputs=sha256_file(RESEARCH / "inputs.json"), default_libraries=defaults,
                 trace_undefined=unresolved, trace_transfer=transfer(report),
                 libraries=[p.relative_to(TOOLS_DIR).as_posix() for p in libraries],
                 dlls=dlls, transfer=start, resolution=evidence)
    dump_json(work / "order.json", order)
    return work, candidate, order


# The diagnostic (incomplete) trace link's transfer address depends on the sizes of unrelated objects and moves
# whenever an accepted source change alters them (D34a). The clean link's transfer, every first use, slot, hint
# and target stay frozen.
DIAGNOSTIC_ORDER_FIELDS = ("trace_transfer", "trace_undefined")  # D34a, D34b


def reviewed_order(work):
    """Compare the live derivation with the frozen D34 order, ignoring only diagnostic trace fields."""
    frozen = load_json(RESEARCH / "order.json")
    live = load_json(work / "order.json")
    def strip(d):
        d = {k: v for k, v in d.items() if k not in DIAGNOSTIC_ORDER_FIELDS}
        # D34d: offsets of the reference sites inside the first module's object move with that module's code;
        # the module, its rank, the external and its index (which decide the order) are still compared.
        d["resolution"] = [dict(r, first={k: v for k, v in r["first"].items() if k != "sites"})
                           for r in d.get("resolution", [])]
        return d
    return strip(live) == strip(frozen)


def placement(img):
    return dict(base=img.image_base, section_alignment=img.sect_align, file_alignment=img.file_align,
                headers=img.size_headers, auto=vars(img.section("AUTO")), idata=vars(img.section(".idata")),
                directory=img.dirs[1], next_rva=img.section("DGROUP").rva)


def compare(candidate, primary, start):
    """Expected bytes and expected thunk identities come solely from the locked primary."""
    expected, got = primary.section_bytes(".idata"), candidate.section_bytes(".idata")
    require(len(expected) == 3584 and primary.dirs[1][1] == 3103, "unexpected primary scope")
    errors = []
    actual, wanted = placement(candidate), placement(primary)
    for field in wanted:
        if actual[field] != wanted[field]:
            errors.append(f"{field}: {actual[field]} expected {wanted[field]}")
    diffs = [dict(offset=i, expected=x, actual=y)
             for i, (x, y) in enumerate(zip_longest(expected, got)) if x != y]
    regions = {}
    lo = 0
    for name, end in [("descriptors", 160), ("ilt", 624), ("iat", 1088),
                      ("dll_names", 1163), ("hints_and_names", 3103), ("fill", 3584)]:
        misses = sum(lo <= d["offset"] < end for d in diffs)
        regions[name] = dict(offset=lo, size=end-lo, equal=end-lo-misses)
        lo = end
    check_sites(primary, start)
    _, reference = import_table(primary)
    target = {v["iat_va"]: key for key, v in reference.items()}
    try:
        _, rows = import_table(candidate)
    except ValueError as exc:
        errors.append(str(exc))
        rows = {}
    try:
        check_sites(candidate, start)
    except (ValueError, TypeError, struct.error) as exc:
        errors.append(f"relocations: {exc}")
    before = thunk_bytes(primary, start)
    after = thunk_bytes(candidate, start)
    bad = []
    targets = equal = 0
    seen = set()
    for i in range(COUNT):
        x, y = before[6*i:6*i+6], after[6*i:6*i+6]
        va = int.from_bytes(x[2:], "little")
        require(x[:2] == b"\xff\x25" and va in target and va not in seen, "primary transfer")
        seen.add(va)
        key = target[va]
        correct = x == y and rows.get(key, {}).get("iat_va") == va
        equal += int(x == y)
        targets += int(correct)
        if not correct:
            bad.append(dict(va=start+6*i, dll=key[0], name=key[1], expected=x.hex(), actual=y.hex()))
    return dict(match=not (errors or diffs or bad), placement=actual, primary=sha256_bytes(primary.data),
                expected_sha256=sha256_bytes(expected), actual_sha256=sha256_bytes(got),
                idata_equal=sum(a == b for a, b in zip(expected, got)), total=len(expected),
                regions=regions, byte_diffs=diffs, errors=errors,
                thunks_equal=equal, thunks_total=COUNT, targets_verified=targets,
                auto_equal=sum(a == b for a, b in zip(before, after)), auto_total=len(before),
                thunk_diffs=bad)


def verify(candidate, order):
    start = order["transfer"]
    spans = [(int(f["va"], 16), f["size"]) for f in load_json(CONFIG / "functions.json")["functions"]
             if f["kind"] == "import thunk"]
    require(sorted(spans) == [(start+6*i, 6) for i in range(COUNT)], "canonical thunk inventory")
    return compare(candidate, pe.load("mdkd3d"), start)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--derive", action="store_true", help="generate without reading either game PE")
    args = parser.parse_args()
    work, candidate, order = derive()
    print("order.json", sha256_file(work / "order.json"))
    if args.derive:
        return 0
    result = verify(candidate, order)
    if not reviewed_order(work):
        result["errors"].append("derivation differs from frozen order")
        result["match"] = False
    dump_json(work / "results.json", result)
    print(f".idata {result['idata_equal']}/{result['total']}, "
          f"thunks {result['thunks_equal']}/{COUNT}, IAT targets {result['targets_verified']}/{COUNT}")
    if result["match"]:
        shutil.rmtree(work, ignore_errors=True)
        return 0
    if not result["match"]:
        for key in ("errors", "byte_diffs", "thunk_diffs"):
            print(key, result[key][:3])
        print("Full differences in", work / "results.json")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

