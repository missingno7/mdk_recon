"""Review the proposed AUTO map without changing the verifier snapshot."""
from collections import Counter
import re
import capstone
import funcmap
from funcmap import hx
from common import scratch, dump_json, load_json, sha256_file
from xref import Index


def dispatch(idx, start=0x440bc8):
    """Trace reachable blocks, allowing switch edges only from relocated tables."""
    image = idx.img
    end = int(idx.funcs[start]["end"],16)
    tables, insns = {}, {}
    md = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    for s in idx.data["spans"]:
        if s.get("owner") == hx(start) and s["kind"] == "data-in-code":
            a,b = int(s["va"],16),int(s["end"],16)
            if not all(p in idx.site_set for p in range(a,b,4)):
                raise ValueError("unrelocated table")
            tables[a] = [image.u32_va(p) for p in range(a,b,4)]
    for a,b in idx.spans[start]:
        for pc,n,m,op in md.disasm_lite(image.read_va(a,b-a),a):
            insns[pc] = (n,m,op)
        if pc+n != b:
            raise ValueError("incomplete dispatch decode")
    pending, visited, jumps, exits = [start],set(),{},set()
    while pending:
        pc = pending.pop()
        if pc in visited:
            continue
        if pc not in insns:
            exits.add(hx(pc))
            continue
        visited.add(pc)
        n,m,op = insns[pc]
        if m.startswith("j") or m.startswith("loop"):
            if op.startswith("0x"):
                pending.append(int(op,16))
            elif pc+n-4 in idx.site_set:
                table = image.u32_va(pc+n-4)
                jumps[hx(pc)] = hx(table)
                pending.extend(tables[table])
            else:
                raise ValueError("unresolved transfer")
        if m not in ("jmp","ret","retf","int3","hlt"):
            pending.append(pc+n)
    code = image.section_bytes("AUTO")
    lo,_ = funcmap.window(image)
    _, listing = funcmap.ghidra(image)
    raw = []
    for m in re.finditer(b"\xe8",code):
        site = lo+m.start()
        target = (site+5+int.from_bytes(code[m.start()+1:m.start()+5],"little")) & 0xffffffff
        if start < target < end:
            owner = next((p for p in range(site-14,site+1) if p in listing and p+listing[p]>site),None)
            raw.append(dict(site=hx(site), target=hx(target),
                            instruction=hx(owner) if owner else None, at_start=owner==site))
    return dict(start=hx(start),end=hx(end),instructions=len(insns),reachable=len(visited),
                remaining=[hx(pc) for pc in sorted(insns.keys()-visited)], exits=sorted(exits),
                frames=[hx(start+m.start()) for m in re.finditer(b"\x55\x89\xe5",code[start-lo:end-lo])],
                returns=[hx(pc) for pc,(_,m,_) in insns.items() if m.startswith("ret")],
                external_pointers=[hx(p) for p in idx.sites if not start<=p<end and start<image.u32_va(p)<end],
                raw_interior_calls=raw, callers=idx.funcs[start]["callers"], jumps=jumps,
                tables={hx(a):dict(entries=len(v),distinct=len(set(v)),targets=list(map(hx,v)))
                        for a,v in tables.items()})


def reason(f):
    if not f:
        return "removed"
    evidence = list(f["evidence"])
    if f.get("members"):
        evidence.extend(f["members"])
    evidence.append(f["end_evidence"])
    if f.get("range_conflicts"):
        evidence.append("Ghidra extends outside body")
    if not f["eligible"]:
        if f["kind"] == "asm-candidate":
            evidence.append("candidate only, check shared labels")
        elif f["end_evidence"].startswith("listing-end"):
            evidence.append("terminal unproved")
        elif not f.get("range_conflicts"):
            evidence.append("no independent entry corroboration")
    return ", ".join(evidence)


def review():
    INFRA = scratch()
    funcmap.PROPOSED = INFRA / funcmap.PROPOSED.name
    old, new = Index(), Index(True)
    block = dispatch(new)
    dump_json(INFRA/"dispatch.json",block)
    summary = {}
    for name,idx,path in [("installed",old,funcmap.SNAPSHOT),("proposed",new,funcmap.PROPOSED)]:
        summary[name] = dict(sha256=sha256_file(path), spans=funcmap.validate(idx.img,idx.data),
                             entries=Counter(f["kind"] for f in idx.funcs.values()),
                             holds=Counter(f["kind"] for f in idx.funcs.values() if not f["eligible"]))
    changes, holds = [], []
    for va in sorted(old.funcs.keys() | new.funcs.keys()):
        a, b = old.funcs.get(va), new.funcs.get(va)
        fields = [k for k in ("end","code_end","kind","eligible") if (a or {}).get(k)!=(b or {}).get(k)]
        row = dict(va=hx(va),old=a,new=b,changed=fields,evidence=reason(b))
        if fields:
            changes.append(row)
        if a and not a["eligible"]:
            holds.append(row)
    summary["runtime_code_delta"] = (summary["proposed"]["spans"]["runtime-library"]
                                     - summary["installed"]["spans"]["runtime-library"])
    summary["new_entries"] = len(new.funcs.keys()-old.funcs.keys())
    summary["removed_entries"] = len(old.funcs.keys()-new.funcs.keys())
    summary["end_changes"] = sum("end" in r["changed"] and bool(r["old"] and r["new"]) for r in changes)
    summary["old_hold_outcomes"] = Counter(
        f'{f["kind"]} / {f["eligible"]}' if f else "removed" for f in (r["new"] for r in holds))
    # Include every span boundary, even unowned gaps and internal data.
    def key(s):
        return s["va"],s["end"],s["kind"],s.get("owner","")
    previous, current = ({key(s):s for s in idx.data["spans"]} for idx in (old,new))
    delta = {label:[a[k] for k in sorted(a.keys()-b.keys())]
             for label,a,b in [("removed",previous,current),("added",current,previous)]}
    dump_json(INFRA/"inventory_changes.json",dict(summary=summary,changes=changes,holds=holds,spans=delta))
    dump_json(INFRA/"inventory_summary.json",summary)
    dump_json(INFRA/"review_proposed.json",[f for f in new.funcs.values() if not f["eligible"]])
    dump_json(INFRA/"unknown_proposed.json",[s for s in new.data["spans"] if s["kind"]=="unknown"])
    lines = ["# Proposed inventory review", "",
             "All VAs are hexadecimal, ends exclusive. No installed boundary was changed.",
             "Compare the canonical and proposed hashes in inventory_summary.json before review.",
             f"The proposal adds {summary['new_entries']} starts, removes {summary['removed_entries']} "
             f"and changes {summary['end_changes']} existing ends.",
             f"Runtime code rises from {summary['installed']['spans']['runtime-library']:,} to "
             f"{summary['proposed']['spans']['runtime-library']:,} bytes (+{summary['runtime_code_delta']:,}).",
             "Runtime members require matching masked CODE and HIGHLOW sites. Names may be aliases.",
             "See libraries.json for each matched archive and supplemental evidence.",
             "Assembly candidates are excluded from C. Internal labels may share one routine.",
             "", "## Dispatch at 00440bc8", "",
             f"Retain the extent through {block['end']}. There is one 55 89 E5 frame and a single "
             f"decoded return at {', '.join(block['returns'])}. "
             f"{len(block['callers'])} direct callers target the start. "
             f"Of {len(block['raw_interior_calls'])} raw interior E8 leads, "
             f"{sum(x['at_start'] for x in block['raw_interior_calls'])} start Ghidra instructions. "
             f"{len(block['external_pointers'])} external HIGHLOWs point inside.",
             f"Following fallthrough, direct branches and all relocated switch targets reaches "
             f"{block['reachable']} of {block['instructions']} decoded instructions. "
             "See dispatch.json for unvisited addresses. Neither case labels nor dead jumps establish new functions.",
             "", "| Dispatch | Table | Entries | Distinct targets |","|---|---|---:|---:|"]
    for site,tab in block["jumps"].items():
        t = block["tables"][tab]
        lines.append(f"| {site} | {tab} | {t['entries']} | {t['distinct']} |")
    lines += ["","## Specific corrections","",
              "The 0040fc50 and 00470cdc gaps start with new register saves after terminal instructions. "
              "Their loops reach a register restore and return. The 00485e40 gap has a complete I/O routine.",
              "The two copy tails at 0048d9d5 and 0048de28 have eight relocated interior destinations each, "
              "selected by ECX and reached via pushed return addresses. They share the preceding helper's stack.",
              "The thredwnt signature supplies its post-ExitThread pops and return. enterdb jumps over WVIDEO. "
              "The startup pointer and runtime banner are data. Extra library entries use OMF public offsets.",
              "Aligned frames without an independent caller, pointer or Ghidra entry remain held.",
              "The raster classification at 00401010 is tentative. Its 772 bytes agree across all three "
              "images after masking the two HIGHLOW operands. This alone cannot distinguish optimized C from assembly."]
    for title,rows in [("Function changes",changes),("Review of all original holds",holds)]:
        lines += ["","## "+title,"","| Start | Old end / kind | Proposed end / kind | Eligible | Evidence |",
                  "|---|---|---|---|---|"]
        for r in rows:
            def cell(f):
                return f'{f["end"]} / {f["kind"]}' if f else "absent"
            lines.append(f'| {r["va"]} | {cell(r["old"])} | {cell(r["new"])} | '
                         f'{(r["new"] or {}).get("eligible", "-")} | {r["evidence"]} |')
    lines += ["","## Span changes including gaps and tables","",
              "| Change | Start | End | Kind | Owner | Evidence |","|---|---|---|---|---|---|"]
    for label,rows in delta.items():
        for s in rows:
            why = s["evidence"]
            if isinstance(why,list):
                why = ", ".join(why)
            lines.append(f'| {label} | {s["va"]} | {s["end"]} | {s["kind"]} | {s.get("owner","")} | {why} |')
    (INFRA/"inventory_changes.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    review()
