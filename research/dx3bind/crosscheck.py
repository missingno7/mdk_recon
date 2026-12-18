"""python -I -B research/dx3bind/crosscheck.py from the repository root."""
from collections import Counter
import hashlib
from pathlib import Path
import re
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay
from replay import idata, ROOT, sha256_bytes
import sdk
from sdk import require
import pe

DX5 = Path("C:/tools/dx5sdk/LIB")
PINS = {
    "dx3": {**sdk.PINS,
            "ddraw.lib": "d76faea02fcd6ff491254a8413f63dda2e6a67a81115200150d84f46e0fe5db8",
            "dsound.lib": "d08752225301c5a563a4c8234e63d94110649c3361052074bfd88c79d9235349"},
    "dx5": {"ddraw.lib": "ff9b53803b300dfec1e9c3403acdc4614474bbb82c256d1a9c930c6d84ab783a",
            "dsound.lib": "d3fa26193425aa6f8036803b9b3d54844de0e818d3cd5127a4e82270eb076c82",
            "dinput.lib": "4164d8a8f4f866d0826f24a2a1a80819836c08e5a5b1fa07614c286f2285d211",
            "dxguid.lib": "1f41db9101614d4ac19a681d399c074e6166b566315ac62c4d913556582aef85"},
}


def member(path, offset):
    blob = path.read_bytes()
    size = int(blob[offset+48:offset+58])
    obj = blob[offset+60:offset+60+size]
    arch, count = struct.unpack_from("<HH", obj)
    require(arch == 0x14c and len(obj) == size, "member")
    sections = {}
    for i in range(count):
        name, _, _, length, raw = struct.unpack_from("<8sIIII", obj, 20+40*i)
        sections[name.rstrip(b"\0")] = obj[raw:raw+length]
    return blob[offset:offset+16].rstrip(b" /").decode(), sections


def imports(libs, rows):
    for row in rows[:4]:
        path = next(p for p in libs if p.name == row["library"])
        sym = row["symbol"]
        index = idata.member_index(path)
        offset = index[sym]
        dll, sections = member(path, offset)
        hint_name = sections[b".idata$6"]
        name = sym[1:].split("@")[0]
        require(index["__imp_"+sym] == offset and dll == row["dll"]
                and hint_name[2:].rstrip(b"\0").decode() == name
                and sections[b".idata$4"] == sections[b".idata$5"] == bytes(4), sym)
        print(dll, sym, offset, "hint", int.from_bytes(hint_name[:2],"little"), "->", row["hint"])


def check_link(label, image, order):
    result = idata.verify(image, order)
    print(label, result["idata_equal"], result["thunks_equal"], result["targets_verified"],
          result["actual_sha256"], flush=True)
    require(result["match"], label+" failed primary comparison")


def variants(work, baseline, order):
    _, w = idata.cc.install("wc110")
    rows = order["resolution"]
    seq = [(r["symbol"], r["dll"]) for r in rows]
    original = [idata.TOOLS_DIR/p for p in order["libraries"]]
    require(idata.reviewed_order(work), "D34 order")
    check_link("D34", baseline, order)
    imports(original, rows)
    # Reuse the same objects, library search paths and movie archive.
    commands = (work/"trace.lnk").read_text().splitlines()[3:]
    require(commands[-4:-1] == ["library "+str(p) for p in idata.dx_libraries(w)], "D34 commands")
    def warnings(log):
        return Counter(s for s in log.splitlines() if s.startswith("Warning!"))
    expected = warnings((work/"trace.log").read_text(encoding="latin-1"))
    sources = idata.load_json(idata.RESEARCH/"inputs.json")["sources"]
    ordered = sorted(sources, key=lambda tu: sources[tu]["first"])
    runtime = [w/"lib386"/lib for lib in ("math387r.lib","nt/emu387.lib","nt/clib3r.lib")]
    for label, src in (("dx3", sdk.LIB), ("dx5", DX5)):
        dest = work/label
        dest.mkdir()
        for lib, pin in PINS[label].items():
            b = (src/lib).read_bytes()
            require(sha256_bytes(b) == pin, label+" "+lib)
            (dest/lib).write_bytes(b)
        libs = [dest/p.name for p in original[:3]] + original[3:]
        args = commands[:-4]+["library "+str(p) for p in libs[:3]]+commands[-1:]
        trace, report, live, log = idata.link(w, work, label+"trace", args, diagnostic=True)
        extra = Counter("Warning! W1008: cannot open "+n+".lib : No such file or directory"
                        for n in ("LIBC","OLDNAMES")) if label == "dx3" else Counter()
        require(warnings(log) == expected + extra, label+" trace warnings")
        print(label, "extra diagnostic warnings", list(extra))
        require(live == seq, label+" resolution order")
        used = [Path(p) for p in re.findall(r"^(.+\.lib)$", report.split("|   Libraries Used   |")[1], re.M)]
        require(used == libs[:3]+[Path("movie.lib")]+runtime+libs[3:], "unexpected library")
        defaults, evidence = idata.first_uses(work, ordered, report, live, runtime, libs)
        require(defaults == order["default_libraries"], "changed default libraries")
        for item, ref in zip(evidence, rows, strict=True):
            require(all(item[k] == ref[k] for k in item if k != "member_offset"),
                    "changed first use "+ref["symbol"])
        idata.inspect_link(trace, live, idata.transfer(report))
        candidate = idata.clean_link(w, work, live, libs, order["transfer"], label+"clean")
        idata.inspect_link(candidate, live, order["transfer"])
        check_link(label, candidate, order)
        imports(libs, rows)
        require(candidate.section_bytes(".idata") == baseline.section_bytes(".idata"), "D34 bytes")
        scan(dest)


def scan(dest):
    image = pe.load()
    path = dest/"dxguid.lib"
    index = idata.member_index(path)
    hits = {}
    for name, pos in index.items():
        raw = member(path, pos)[1][b".rdata"]
        require(len(raw) == 16, name)
        if raw in image.data:
            off = image.section_bytes("DGROUP").find(raw)
            require(image.data.count(raw) == 1 and off >= 0, name)
            hits[image.image_base+image.section("DGROUP").rva+off] = name
    print(dest.name, len(index), "GUIDs", [(hex(p),hits[p]) for p in sorted(hits)])
    require(len(hits) == 9, "GUID count")
    path = dest/"dinput.lib"
    for name, pos in idata.member_index(path).items():
        if name.startswith("_c_df"):
            raw = member(path, pos)[1][b".text"]
            print(name, "DIDATAFORMAT", struct.unpack("<5I",raw[-24:-4]),
                  "header hits", image.data.count(raw[-24:-4]))
    require(image.data.count(struct.pack("<II", 24, 16)) == 2, "other static format?")
    require(image.read_va(0x46ea17, 5) == b"\x68\x00\x03\x00\x00", "DirectInput version")
    for va in (0x472e8f,0x472eb4):
        require(image.read_va(va,5) == b"\xb9\x2b\x00\x00\x00", "device copy")
    for va in (0x473e05,0x473e16,0x473e36,0x473f66):
        require(image.u32_va(va+1) == 316, "DDCAPS size")


def headers():
    archive = sdk.LIB.parent/"dl30/DIRECTX3.rar"
    require(hashlib.sha1(archive.read_bytes()).hexdigest() ==
            "11b777e71afaba9cdad6e3f90c6959dd1fe15c9a", "DX3 archive")
    for h in ("DINPUT.H", "DDRAW.H", "D3DCAPS.H", "DSOUND.H"):
        b = subprocess.check_output(["C:/Program Files/7-Zip/7z.exe", "e", "-so",
                                     str(archive), "DIRECTX3\\SDK\\INC\\"+h])
        if h == "DINPUT.H":
            require(b == (sdk.LIB/h).read_bytes(), "DX3 header")
        for version, data in [(3,b), (5,(DX5.parent/"include"/h).read_bytes())]:
            print(version, h, sha256_bytes(data))
            for no, line in enumerate(data.decode("latin-1").splitlines(),1):
                if re.search(r"^#define\s+(DIRECT(INPUT|DRAW)_VERSION|DIDFT_ANYINSTANCE)\s"
                             r"|dwMaxVertexCount;|dwMinTextureWidth,|dwNLVBRops\[|} DSBUFFERDESC,",line):
                    print(no, line.strip())


if __name__ == "__main__":
    replay.setup()
    variants(*idata.derive())
    headers()
