"""Decode the SN Systems/Psy-Q MND v1 dialect on the Japanese MDK disc."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import re
import struct

CLASSES = {1: "auto", 2: "external", 3: "static", 4: "register", 6: "label",
           8: "member", 9: "arg", 10: "struct", 11: "union_member", 12: "union",
           13: "typedef", 15: "enum", 16: "enumerator", 17: "reg_arg",
           18: "bitfield", 102: "eos"}
BASE = ("null", "void", "char", "short", "int", "long", "float", "double",
        "struct", "union", "enum", "enum_member", "unsigned char",
        "unsigned short", "unsigned int", "unsigned long")


class Reader:
    def __init__(self, data):
        if data[:8] != b'MND\1\0\0\0\0':
            raise ValueError(f"unsupported header {data[:8].hex()}")
        self.data = data
        self.pos = 8
        self.counts = Counter()
        self.unknown = Counter()

    def unpack(self, fmt):
        result = struct.unpack_from("<"+fmt, self.data, self.pos)
        self.pos += struct.calcsize("<"+fmt)
        return result

    def string(self):
        n, = self.unpack("B")
        return self.unpack(f"{n}s")[0].decode("ascii")

    def __iter__(self):
        while self.pos < len(self.data):
            start = self.pos
            value, k = self.unpack("IB")
            self.counts[f"0x{k:02x}"] += 1
            r = dict(offset=start, kind=k, value=value)
            if k in (1, 2, 5, 6):
                r["name"] = self.string()
            elif k in (0x80, 0x8a, 0x9a):
                pass  # no payload
            elif k in (0x82, 0x84):
                r["delta"], = self.unpack("B" if k == 0x82 else "H")
            elif k in (0x86, 0x88, 0x8e, 0x90, 0x92):
                r["line"], = self.unpack("I")
                if k == 0x88:
                    r["file"] = self.string()
            elif k == 0x8c:
                (r["frame_register"], r["frame_size"], r["return_register"],
                 r["mask"], r["mask_offset"], r["line"]) = self.unpack("HIHIiI")
                r["file"], r["name"] = self.string(), self.string()
            elif k in (0x94, 0x96):
                r["class"], r["code"], r["size"] = self.unpack("HHI")
                if k == 0x96:
                    rank, = self.unpack("H")
                    r["dimensions"] = list(self.unpack(f"{rank}I"))
                    r["tag"] = self.string()
                r["name"] = self.string()
            elif k == 0x98:
                r["length"], r["id"] = self.unpack("II")
            else:
                self.unknown[f"0x{k:02x}"] += 1
                raise ValueError(f"unknown record(s) {dict(self.unknown)} at {start:#x}, "
                                 "cannot safely resynchronize")
            yield r


def signed(v):
    return v - (1 << 32) if v >= 1 << 31 else v


def declarator(t, name="", skip_function=False):
    """COFF derived pairs, outermost first. Preserve pointer/array precedence."""
    code = t["code"]
    base = BASE[code & 15]
    if "type_id" in t:
        base += " " + t["type_id"]
    derived = code >> 4
    if skip_function:
        if derived & 3 != 2:
            raise ValueError("not a function")
        derived >>= 2
    dims = iter(t.get("dimensions", []))
    pointer = False
    while derived:
        op = derived & 3
        derived >>= 2
        if not op:
            raise ValueError(f"invalid type {code:#x}")
        if op == 1:
            name = "*" + name
        else:
            if pointer:
                name = "(" + name + ")"
            name += "()" if op == 2 else f"[{next(dims)}]"
        pointer = op == 1
    if next(dims, None) is not None:
        raise ValueError(f"extra dimensions {t}")
    return (base + " " + name).strip()


def storage_size(t, sizes):
    """PS1 ABI object size. SYM size may instead describe the pointee."""
    base = t["code"] & 15
    width = sizes[t["type_id"]] if "type_id" in t else (
        None, None, 1, 2, 4, 4, 4, 8, None, None, None, None, 1, 2, 4, 4)[base]
    dims = iter(t.get("dimensions", []))
    copies = 1
    derived = t["code"] >> 4
    while derived:
        op = derived & 3
        if op == 1:
            return copies * 4
        if op == 2:
            return None
        copies *= next(dims)
        derived >>= 2
    return copies * width if width is not None else None


def normalize(tags, aliases):
    """Resolve forward references before merging repeated layouts across units.

    Refine equivalence classes until referenced tag variants also agree.
    Local ._N numbers are not stable names. Include direct typedef names
    for anonymous tags to distinguish unrelated but isomorphic layouts.
    """
    names = defaultdict(set)
    for t in aliases:
        if t["code"] in (8, 9, 10):
            names[t["unit"], t["tag"]].add(t["name"])
    keys, edges = {}, {}
    for key, t in tags.items():
        unit, name = key
        anon = name.startswith(".")
        t["stem"] = name if not anon else "anon_" + min(names[key], default=str(t["offset"]))
        keys[key] = (t["kind"], t["size"], name if not anon else tuple(sorted(names[key])),
                     tuple((m["name"], m["class"], m["value"], m["code"], m["size"],
                            tuple(m.get("dimensions", ()))) for m in t["members"]))
        edges[key] = [(unit, m["tag"]) for m in t["members"] if m.get("tag")]
    groups = dict.fromkeys(tags, 0)
    while True:
        ids = {}
        refined = {}
        for key in tags:
            sig = (keys[key], tuple(groups[k] for k in edges[key]))
            refined[key] = ids.setdefault(sig, len(ids))
        if groups == refined:
            break
        groups = refined

    layouts, used = {}, Counter()
    for key, group in groups.items():
        t = tags[key]
        if group not in layouts:
            stem = t["stem"]
            used[stem] += 1
            label = stem if used[stem] == 1 else f"{stem}_v{used[stem]}"
            layouts[group] = dict(kind=t["kind"], name=label, size=t["size"],
                                  members=[], origins=[])
        layout = layouts[group]
        t["id"] = layout["name"]
        layout["origins"].append(dict(unit=key[0], tag=key[1], offset=t["offset"],
                                      end_offset=t["end_offset"]))

    sizes = {t["name"]: t["size"] for t in layouts.values()}

    def resolve(t, unit):
        if t.get("tag"):
            t["type_id"] = tags[unit, t["tag"]]["id"]
        t["type"] = declarator(t)
        t["storage_size"] = storage_size(t, sizes)
        return t

    for group, layout in layouts.items():
        first = layout["origins"][0]
        u = first["unit"]
        for m in tags[u, first["tag"]]["members"]:
            c, val = m["class"], m["value"]
            field = dict(name=m["name"], code=m["code"], debug_size=m["size"])
            if c == 16:
                field.update(value=signed(val), raw_value=val)
            else:
                if c == 18:
                    field.update(bit_offset=val, bit_width=m["size"], offset=val//8)
                else:
                    field.update(offset=val)
                if m.get("dimensions"):
                    field["dimensions"] = m["dimensions"]
                if m.get("tag"):
                    field["type_id"] = tags[u, m["tag"]]["id"]
                field["type"] = declarator(field)
                if c != 18:
                    field["size"] = storage_size(field, sizes)
            layout["members"].append(field)
    typedefs = {}
    for t in aliases:
        resolve(t, t["unit"])
        key = (t["name"], t["type"], t["size"])
        if key not in typedefs:
            typedefs[key] = dict(kind="typedef", origins=[], **{
                k: t[k] for k in ("name", "code", "type", "size", "storage_size", "dimensions", "type_id")
                if k in t})
        typedefs[key]["origins"].append(dict(unit=t["unit"], offset=t["offset"],
                                             tag=t.get("tag")))
    return list(layouts.values()) + list(typedefs.values()), resolve


def render(types):
    lines = ["/* MAIN.SYM | PS1 layouts for reading. Sizes and offsets in bytes.",
             " * anon_* and _vN tags are synthetic. () has unknown parameters.",
             " * Different units may reuse identifiers. No implied host ABI. */", ""]
    for t in types:
        if t["kind"] in ("struct", "union"):
            lines.append(f'{t["kind"]} {t["name"]};')
    for t in types:
        if t["kind"] == "typedef":
            lines.append("typedef " + declarator(t, t["name"]) + ";")
            continue
        lines.append(f'\n{t["kind"]} {t["name"]} {{ /* size 0x{t["size"]:x} */')
        for m in t["members"]:
            if "value" in m:
                lines.append(f'    {m["name"]} = {m["value"]},')
                continue
            desc = declarator(m, m["name"])
            offset = f'0x{m["offset"]:04x}'
            if "bit_width" in m:
                desc += f' : {m["bit_width"]}'
                offset += f' bit {m["bit_offset"]%8}'
            lines.append(f'    /* {offset} */ {desc};')
        lines.append("};\n")
    return "\n".join(lines)+"\n"


def require(condition, r):
    if not condition:
        raise ValueError(f"unexpected record or context at {r['offset']:#x}: {r}")


def parse(data):
    reader = Reader(data)
    symbols, overlays, switches, functions, variables = [], [], [], [], []
    lines, units, paths, tags, aliases, declarations = [], [], {}, {}, [], {}
    classes = Counter()
    overlay = unit = 0
    scope = []
    fn = aggregate = file = None
    pending = []
    for r in reader:
        k, v, off = r["kind"], r["value"], r["offset"]
        if k == 0x98:
            overlays.append(dict(offset=off, id=r["id"], base=v, size=r["length"]))
        elif k == 0x9a:
            overlay = v
            require(v == 0 or any(o["id"] == v for o in overlays), r)
            switches.append(dict(offset=off, overlay=v))
        elif k < 0x80:
            symbols.append(dict(offset=off, kind=k, overlay=overlay, value=v, name=r["name"]))
        elif k == 0x8a:
            unit += 1
            units.append(dict(unit=unit, overlay=overlay, files=list(dict.fromkeys(pending)),
                              end=v, offset=off))
            pending = []
            file = None
        elif k <= 0x88:
            if k == 0x88:
                file = r["file"]
                pending.append(file)
                paths.setdefault(file, dict(path=file, functions=[], line_count=0))
            require(file is not None, r)
            if k in (0x86, 0x88):
                line = r["line"]
            else:
                line += r.get("delta", 1)
            paths[file]["line_count"] += 1
            lines.append(dict(offset=off, kind=k, overlay=overlay, unit=unit+1,
                              address=v, file=file, line=line))
        elif k == 0x8c:
            require(fn is None and not scope and not aggregate, r)
            key = (overlay, v, r["name"])
            decl = declarations.pop(key)
            require(decl["unit"] == unit, r)
            fn = dict(name=r["name"], address=v, overlay=overlay, unit=unit,
                      source_file=r["file"], start_line=r["line"], offset=off,
                      declaration=decl, params=[], locals=[], labels=[], blocks=[])
            for field in ("frame_register", "frame_size", "return_register", "mask", "mask_offset"):
                fn[field] = r[field]
            paths.setdefault(r["file"], dict(path=r["file"], functions=[], line_count=0))[
                "functions"].append(dict(name=r["name"], address=v, overlay=overlay))
        elif k == 0x8e:
            require(fn and not scope and v > fn["address"], r)
            fn.update(end=v, end_line=r["line"], size=v-fn["address"], end_offset=off)
            functions.append(fn)
            fn = None
        elif k == 0x90:
            require(fn, r)
            blocks = fn["blocks"]
            blocks.append(dict(parent=scope[-1] if scope else None, start=v,
                               start_line_relative=r["line"], offset=off))
            scope.append(len(blocks)-1)
        elif k == 0x92:
            require(fn and scope, r)
            fn["blocks"][scope.pop()].update(end=v, end_line_relative=r["line"], end_offset=off)
        else:
            require(k in (0x94, 0x96), r)
            c = r["class"]
            classes[c] += 1
            if c not in CLASSES:
                raise ValueError(f"unknown class {c} at {off:#x}, counts {classes}")
            if c in (10, 12, 15):
                require(not fn and not aggregate and (unit, r["name"]) not in tags, r)
                aggregate = dict(kind=CLASSES[c], offset=off, size=r["size"], members=[])
                tags[unit, r["name"]] = aggregate
            elif c == 102:
                require(aggregate and tags[unit, r["tag"]] is aggregate
                        and aggregate["size"] == v == r["size"], r)
                aggregate["end_offset"] = off
                aggregate = None
            elif c in (8, 11, 16, 18):
                require(aggregate, r)
                aggregate["members"].append(r)
            elif c == 13:
                r["unit"] = unit
                aliases.append(r)
            else:
                t = dict(name=r["name"], offset=off, storage=CLASSES[c], code=r["code"],
                         size=r["size"], unit=unit, overlay=overlay)
                if r.get("tag"):
                    t["tag"] = r["tag"]
                if r.get("dimensions"):
                    t["dimensions"] = r["dimensions"]
                if c in (1, 9):
                    t["stack_offset"] = signed(v)
                elif c in (4, 17):
                    t["register"] = v
                else:
                    t["address"] = v
                if fn:
                    t["block"] = scope[-1] if scope else None
                    if c in (9, 17):
                        fn["params"].append(t)
                    elif c == 6:
                        fn["labels"].append(t)
                    else:
                        require(c in (1, 3, 4), r)
                        if c == 4 and not scope:
                            # Do not discard either record or infer a location lifetime.
                            for index, param in enumerate(fn["params"]):
                                if param["name"] == t["name"] and param["storage"] == "arg":
                                    t["same_name_param"] = index
                                    break
                        fn["locals"].append(t)
                else:
                    require(c in (2, 3), r)
                    if (t["code"] >> 4) & 3 == 2:
                        key = (overlay, v, r["name"])
                        require(key not in declarations, r)
                        declarations[key] = t
                    else:
                        variables.append(t)

    if fn or scope or aggregate or declarations or pending:
        raise ValueError("unclosed debug records")
    types, resolve = normalize(tags, aliases)
    for t in variables:
        resolve(t, t["unit"])
    for f in functions:
        decl = resolve(f["declaration"], f["unit"])
        f["return_type"] = declarator(decl, skip_function=True)
        for t in f["params"] + f["locals"]:
            resolve(t, t["unit"])
    stats = dict(version=data[3], bytes=reader.pos, sha256=sha256(data).hexdigest(),
                 records=sum(reader.counts.values()), counts=reader.counts,
                 unknown=reader.unknown, classes={CLASSES[c]: n for c, n in classes.items()},
                 normalized_types={k: sum(t["kind"] == k for t in types)
                                   for k in ("struct", "union", "enum", "typedef")},
                 functions=len(functions),
                 params=sum(len(f["params"]) for f in functions),
                 locals=sum(len(f["locals"]) for f in functions),
                 blocks=sum(len(f["blocks"]) for f in functions),
                 zero_length_blocks=sum(b["start"] == b["end"]
                                        for f in functions for b in f["blocks"]),
                 globals=len(variables), files=len(paths), lines=len(lines))
    return dict(summary=stats, symbols=symbols, overlays=dict(definitions=overlays, switches=switches),
                functions=functions, globals=variables, types=types, sourcefiles=list(paths.values()),
                units=units, lines=lines)


def probes(body, f):
    """Diagnostics only. Use little-endian MIPS words and the debug .frame/.mask."""
    words = [v for v, in struct.iter_unpack("<I", body)]
    frame = f["frame_size"]
    alloc = 0x27bd0000 | (-frame & 0xffff)
    regs = [i for i in reversed(range(32)) if f["mask"] & (1 << i)]
    stores = [0xafa00000 | reg << 16 | ((frame+f["mask_offset"]-4*i) & 0xffff)
              for i, reg in enumerate(regs)]
    return dict(jr_ra=words[-2] == 0x03e00008,
                frame_ok=alloc in words[:5] if frame else None,
                saves_ok=all(v in words[:32] for v in stores) if stores else None)


def audit(results, disc):
    """Optional MDK comparison, kept separate from decoding and symbol attribution."""
    exe = (disc/"SCPS_100.52").read_bytes()
    pc, gp, base, size = struct.unpack_from("<4I", exe, 16)
    image = exe[2048:]
    if len(image) != size:
        raise ValueError("load size mismatch")
    # Both load sites use lw a1, -0x4900(a1) after lui a1,0x800c.
    for site, filename in ((0x800112c4, b"movies.bin"), (0x80011738, b"overlay.bin")):
        words = struct.unpack_from("<5I", image, site-base-4)
        if words[:4] != (0x3c04800b, 0x3c05800c, 0x8ca5b700, 0x0c022aea):
            raise ValueError("unexpected loader call")
        ptr = 0x800b0000 + (words[4] & 65535)
        if not image.startswith(filename+b"\0", ptr-base):
            raise ValueError("unexpected loader filename")
    destination, = struct.unpack_from("<I", image, 0x800bb700-base)
    images = {0: (base, image)}
    for o in results["overlays"]["definitions"]:
        raw = (disc/"wad"/{7: "overlay.bin", 8: "movies.bin"}[o["id"]]).read_bytes()
        if len(raw) != o["size"] or int.from_bytes(raw[:4], "little") != o["id"]:
            raise ValueError("overlay mismatch")
        images[o["id"]] = (o["base"], raw)

    public = {s["name"]: s["value"] for s in results["symbols"] if s["kind"] in (1, 2)}
    tail = (disc/"TEST.MAP").read_text("ascii").split("Names in address order")[-1]
    mapped = {n: int(a, 16) for a, n in re.findall(r"^ ([0-9A-F]{8})  (\S+)", tail, re.M)}
    comparison = [dict(name=n, sym=public.get(n), map=mapped.get(n),
                       sym_minus_map=public[n]-mapped[n] if n in public and n in mapped else None)
                  for n in sorted(public.keys() | mapped.keys())]
    checks, totals = [], {}
    for overlay, (origin, buf) in images.items():
        subset = [f for f in results["functions"] if f["overlay"] == overlay]
        rows = []
        calls = Counter()
        for f in subset:
            a, b = f["address"]-origin, f["end"]-origin
            if not (0 <= a < b <= len(buf)):
                raise ValueError(f["name"])
            body = buf[a:b]
            row = dict(name=f["name"], overlay=overlay, address=f["address"], end=f["end"],
                       file_offset=a if overlay else a+2048, **probes(body, f))
            if overlay:
                row["disc_address"] = destination+a
                for word, in struct.iter_unpack("<I", body):
                    if word >> 26 == 3:
                        calls[0x80000000 | ((word & 0x3ffffff) << 2)] += 1
            rows.append(row)
        checks.extend(rows)
        counts = dict(functions=len(rows))
        for test in ("jr_ra", "frame_ok", "saves_ok"):
            counts[test] = dict(tested=sum(r[test] is not None for r in rows),
                                passed=sum(r[test] is True for r in rows))
        if overlay:
            counts.update(sym_base=origin, disc_base=destination,
                          jal_to_sym_starts=sum(calls[r["address"]] for r in rows),
                          jal_to_disc_starts=sum(calls[r["disc_address"]] for r in rows))
        else:
            # Search only for statistical evidence of shifts. Never adjust a function.
            hits = Counter()
            runs = []
            for delta in range(-256, 257, 4):
                run = []
                for f in sorted(subset, key=lambda x: x["address"]):
                    i = f["end"]-origin+delta-8
                    if i >= 0 and buf[i:i+4] == b"\x08\0\xe0\x03":
                        hits[delta] += 1
                        run.append(f)
                    else:
                        run = []
                    if len(run) == 5:
                        runs.append(dict(delta=delta, start=run[0]["address"], count=5))
                    elif len(run) > 5:
                        runs[-1]["count"] += 1
            counts.update(jr_hits_by_shift=dict(hits), consecutive_runs=runs)
        totals[overlay] = counts

    pc_exe = Path("assets/gog/MDKD3D.EXE").read_bytes()
    embedded = Counter(s.decode("ascii") for s in re.findall(
        rb"(?i)\.\.\\mdksrc\\[\w.-]+\\[\w.-]+\.c\b", pc_exe))
    cpp = {PureWindowsPath(s["path"]).stem.lower(): s["path"] for s in results["sourcefiles"]
           if s["path"].lower().endswith(".cpp")}
    paths = [dict(pc=name, occurrences=n, ps1=cpp.get(PureWindowsPath(name).stem.lower()))
             for name, n in sorted(embedded.items())]
    summary = dict(pc=pc, sym_entry=public["__SN_ENTRY_POINT"], map_entry=mapped["__SN_ENTRY_POINT"],
                   groups=totals, map_symbols=len(mapped), sym_public=len(public),
                   common_names=len(mapped.keys() & public.keys()),
                   equal_values=sum(r["sym_minus_map"] == 0 for r in comparison),
                   pc_sha256=sha256(pc_exe).hexdigest(), pc_paths=len(paths),
                   common_stems=sum(bool(r["ps1"]) for r in paths))
    return dict(checks=checks, evidence=summary, map_comparison=comparison, pc_paths=paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sym", type=Path, nargs="?", default=Path("extracted/ps1/MAIN.SYM"))
    parser.add_argument("--out", type=Path, default=Path("research/ps1"))
    parser.add_argument("--audit", action="store_true", help="compare Japanese disc files and PC paths")
    args = parser.parse_args()
    outputs = parse(args.sym.read_bytes())
    if args.audit:
        outputs.update(audit(outputs, args.sym.parent))
    args.out.mkdir(parents=True, exist_ok=True)
    for name, result in outputs.items():
        # One row per line for large tables, including the scope-heavy function records.
        if isinstance(result, list):
            body = "[\n" + ",\n".join(json.dumps(t, separators=(",", ":")) for t in result) + "\n]"
        else:
            body = json.dumps(result, indent=2)
        (args.out/(name+".json")).write_text(body+"\n", encoding="utf-8")
    (args.out/"types_render.h").write_text(render(outputs["types"]), encoding="utf-8")
    print(json.dumps(outputs["summary"], indent=2))


if __name__ == "__main__":
    main()

