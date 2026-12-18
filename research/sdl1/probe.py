"""From repo root: python -B research/sdl1/probe.py (VS 2022 x64).
Only compile port library files and a local client. Read six CMIs and two movies as data.
"""
import json
import os
from pathlib import Path
import struct
import subprocess

client = r"""
#include "game/collision/Bsp.h"
#include "formats/Cmi.h"
#include "formats/Flc.h"
#include "formats/Mve.h"
#include <cstdio>
using namespace Mdk;
int main() {
    for (int test = 0; test < 3; ++test) {
        auto a = std::make_shared<Formats::Arena>();
        // The root's positive child has an actual hit at y=.5.
        // Root controls: unreachable plane, reachable plane with distant face, close face.
        float x = test ? 0.f : -8.f;
        a->Nodes = {{Vector3::UnitX(),-x,-1,1,1,1,0,0}, {Vector3::UnitY(),0,-1,-1,0,1,0,0}};
        float y = test == 2 ? .75f : 20.f;
        a->Vertices = {{.25f,0,0},{.25f,0,1},{1,0,0},{x,y,0},{x,y+1,0},{x,y,1}};
        a->TriangleIndices = {0,1,2,3,4,5};
        a->TriangleFlags = {0,0};
        Vector3 end, callback;
        int node;
        Game::Collision::Bsp b(a);
        int tri = b.SweepBox({3,3.25f,0},{-5,-4.75f,0},Vector3(.5f),0,0,end,node,
            [&](auto c){ callback = c.Point; });
        std::printf("%d %d %g %g %g %g\n",node,tri,end.X,end.Y,callback.X,callback.Y);
    }
    using namespace Formats;
    for (int level=3; level<=8; ++level) {
        auto cmi = Cmi::Load(std::format("../../assets/gog/TRAVERSE/LEVEL{0}/LEVEL{0}.CMI",level));
        Scripts::ScriptDecoder decoder(cmi->Bytes());
        int seen = decoder.Preload(cmi->EntryPoints());
        auto decoded = decoder.Decoded();
        int visits = 0, valid = 0;
        for (auto start : cmi->EntryPoints()) {
            Scripts::ScriptDecoder single(cmi->Bytes());
            visits += single.Preload({start});
            valid += int(single.Decoded().size());
        }
        std::printf("level %d %d %d %d %d\n",level,seen,int(decoded.size()),valid,visits-valid);
        for (auto& i : decoded) {
            std::printf("op %d %d",i->Opcode,i->Pc);
            if (i->Opcode==14 || i->Opcode==57)
                std::printf(" %d %d",std::get<int>(i->Operands[0]),std::get<int>(i->Operands[1]));
            if (i->Opcode==5 || i->Opcode==199 || i->Opcode==210) {
                auto v = std::get_if<float>(&i->Operands[0]);
                if (v) std::printf(" %g",*v);
            }
            std::puts("");
        }
    }
    auto flc = Flc::Load("../../assets/gog/MISC/FLIC/MDKEND.FLC");
    while (flc->NextFrame()) {}
    std::printf("flc %d %d %d %d\n",flc->Width(),flc->Height(),flc->Frame(),flc->Speed());
    auto mve = Mve::Load("../../assets/gog/MISC/FLIC/MDKBZK.MVE");
    int audio = 0;
    while (mve->NextFrame()) audio += int(mve->Audio.size());
    std::printf("mve %d %d %d %d %d %d %d\n",mve->Width(),mve->Height(),mve->Frame(),
                mve->FrameTime(),mve->SampleRate(),mve->Channels(),audio);
}
"""

work = Path("build/sdl1").resolve()
work.mkdir(exist_ok=True, parents=True)
src = Path("build/ext/mdk-sdl/src").resolve()
env = dict(os.environ, TEMP=str(work), TMP=str(work))
(work / "probe.cpp").write_text(client, encoding="ascii")
dev = r"C:\Program Files\Microsoft Visual Studio\2022\Community\Common7\Tools\VsDevCmd.bat"
units = "game/collision/Bsp core/Files core/DotNet formats/BinReader formats/Cmi formats/Cmi.Beta formats/scripts/ScriptDecoder formats/scripts/ScriptDecoder.Beta formats/scripts/ScriptOpcodes.g formats/Flc formats/Mve"
units += " formats/Model formats/ModelAnimation"
files = " ".join(f'"{src / name}.cpp"' for name in units.split())
cmd = f'call "{dev}" -arch=x64 -no_logo && cl /nologo /MP3 /std:c++20 /EHsc /utf-8 /O2 /Gy /fp:precise /DNOMINMAX /I"{src}" /Fe:probe.exe probe.cpp {files} /link /OPT:REF'
subprocess.run(cmd, shell=True, cwd=work, env=env, check=True)
rows = subprocess.check_output([work / "probe.exe"], cwd=work, env=env, text=True).splitlines()
data = []
for label, row in zip(("unreachable", "miss", "hit"), rows[:3], strict=True):
    node, tri, x, y, cx, cy = map(float, row.split())
    # Geometric contacts for this fixture. Independent of port output.
    expected = [.5, .75] if label == "hit" else [.25, .5]
    data.append(dict(root=label, node=int(node), triangle=int(tri), end_xy=[x, y],
                     callback_xy=[cx, cy], geometric_xy=expected))
result = {"bsp": data, "cmi": {}}
for row in rows[3:]:
    kind, *args = row.split()
    a = list(map(int, args[:2] if kind == "op" else args))
    if kind == "level":
        entry = result["cmi"][a[0]] = dict(seen=a[1], decoded=a[2], per_entry_valid=a[3],
            per_entry_invalid=a[4], opcodes={}, sight_examples={}, selected_sites={})
    elif kind == "op":
        op, pc = a
        params = args[2:]
        counts = entry["opcodes"]
        counts[op] = counts.get(op, 0) + 1
        if op in (5, 199, 210, 239):
            entry["selected_sites"][pc] = dict(op=op, literal=float(params[0]) if params else None)
        if op in (14, 57):
            key = ",".join(map(str, [op, *params]))
            entry["sight_examples"][key] = min(pc, entry["sight_examples"].get(key, pc))
    else:
        names = "width height frames " + ("ms" if kind=="flc" else "us hz channels audio_frames_on_shown_frames")
        result[kind] = dict(zip(names.split(), a, strict=True))
assert "mve" in result and len(result["cmi"]) == 6
assert sum(e["per_entry_valid"] for e in result["cmi"].values()) == 99063
assert sum(e["per_entry_invalid"] for e in result["cmi"].values()) == 1
# Cross-check the selected operand encodings independently at the reported offsets.
for level, entry in result["cmi"].items():
    raw = Path(f"assets/gog/TRAVERSE/LEVEL{level}/LEVEL{level}.CMI").read_bytes()
    for key, pc in entry["sight_examples"].items():
        assert struct.unpack_from("<BHB", raw, pc) == tuple(map(int, key.split(",")))
    for pc, site in entry["selected_sites"].items():
        op = site["op"]
        assert raw[pc] == op
        if site["literal"] is not None:
            assert op == 5 or raw[pc+1] == 3
            assert abs(struct.unpack_from("<f", raw, pc+1+(op != 5))[0] - site["literal"]) < 1e-6
Path("research/sdl1/probe.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n", encoding="ascii")
