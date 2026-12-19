"""Publish MemError_ with message.c's storage (owner approval 2026-12-19, D62). Supervisor only.

  python -B research/memerr2/publish.py           dry run
  python -B research/memerr2/publish.py --write   publish

Stages mem.c (with the D51 claim for MemError_), message.c, optdispl.c and opthelp.c through promote.prepare, appends the
reviewed _BSS contribution (msg, 144 bytes at 0057ec90, anchored only by its eleven +0 references) and the seven
binding peers to message.c's existing OBJECT_STRICT certificate, replays the whole ledger with promote.verify_proposal
and publishes ledger and catalog together under the writer lock. The two prior contributions must stay identical and no
D39 record may change.
"""
import sys
sys.path.insert(0, "tools")
import gate, object_data, promote, symbols
from common import sha256_bytes

write = "--write" in sys.argv
with promote.writer():
    frozen = promote.baseline()
    state, cat = symbols.ledger(), symbols.load()
    before = symbols.ledger()
    ctx = gate.context(state, cat)
    old_d39 = state["D39"]
    for tu in ("src/main/mem.c", "src/main/message.c", "src/main/optdispl.c", "src/main/opthelp.c", "src/main/tr_pick.c"):
        entry = state["tus"][tu]
        build = gate.compile_checked(gate.tu_path(tu), tu, entry["profile"])
        at = {n: int(r["va"], 16) for n, r in entry["functions"].items()}
        if tu.endswith("mem.c"):
            at["MemError_"] = 0x424540
        state, rows, cat = promote.prepare(state, tu, build, at, ctx, cat)
        ctx = (*ctx[:2], symbols.bindings(*ctx[:2], state, catalog=cat))
        print("prepared", tu, len(at), flush=True)
    img = ctx[0]
    sites = sorted(p for p in img.reloc_sites() if img.u32_va(p) == 0x57ec90)
    assert set(sites) == object_data.MSG_STARTS and img.read_va(0x57ec90, 144) == bytes(144)
    new = dict(segment="_BSS", va=0x57ec90, size=144, alignment=4, fill_before=0, highlow=[],
               sha256=sha256_bytes(bytes(144)), data_anchors=[f"{v:08x}" for v in sites], binding_peers={})
    for reader, name, site, offset in (
            (0x425400, "_msg", 0x4254dd, 0), (0x425474, "_msg", 0x425410, 92),
            (0x42587c, "_msg", 0x4254dd, 0), (0x425940, "_display_row", 0x425b1e, 0),
            (0x425b08, "_display_row", 0x425964, 0), (0x425e70, "_previous_mode", 0x425eb0, 0),
            (0x425eac, "_previous_mode", 0x425e9c, 0)):
        assert site in img.reloc_sites() and img.u32_va(site) == ctx[2][name] + offset
        assert not reader <= site < reader + ctx[1][reader]["size"]
        new["binding_peers"][f"{reader:08x}"] = dict(symbol=name, site=f"{site:08x}", offset=offset)
    cert = state["certificates"]["OBJECT_STRICT"][object_data.MESSAGE]
    assert [p["segment"] for p in cert["contributions"]] == ["_TEXT", "CONST"]
    prior = before["certificates"]["OBJECT_STRICT"][object_data.MESSAGE]["contributions"]
    cert["contributions"].append(new)
    assert cert["contributions"][:2] == prior
    funcs, strict, _ = promote.verify_proposal(state, None, cat)
    assert old_d39 == strict.d39["records"], "D39 records changed"
    assert promote.baseline() == frozen, "inputs changed during the replay"
    print("STRICT", len(strict), "pending", len(strict.pending), "D39", len(strict.d39["records"]),
          "certificates", strict.certificates, "MemError_", 0x424540 in strict and 0x424540 not in strict.pending)
    if write:
        symbols.publish_pair(state, cat)
        print("published")
