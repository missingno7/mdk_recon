"""Display a canonical extent or a diagnostic aligned instruction diff."""
import argparse
import difflib

import capstone
import funcmap
import pe


def instructions(data, base):
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.skipdata = True
    return [(bytes(x.bytes), f"{x.address:08x} {x.bytes.hex():20s} {x.mnemonic} {x.op_str}")
            for x in md.disasm(data, base)]


def diff(want, got, base, label="resolved fields"):
    left, right = instructions(want, base), instructions(got, base)
    sm = difflib.SequenceMatcher(None, [x[0] for x in left], [x[0] for x in right], autojunk=False)
    for group in sm.get_grouped_opcodes(3):
        print(f"{'oracle':60} | candidate ({label})")
        for tag, a, b, c, d in group:
            for i in range(max(b-a,d-c)):
                l = left[a+i][1] if a+i < b else ""
                r = right[c+i][1] if c+i < d else ""
                print(f"{l:60} {' ' if tag=='equal' else '|'} {r}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("va", type=lambda s:int(s,16))
    start = parser.parse_args().va
    image = pe.load()
    entry = funcmap.inventory(image)[start]
    print(entry)
    sites = image.reloc_sites()
    for chunk, text in instructions(image.read_va(start, entry["size"]), start):
        print(text, " ".join(f"HIGHLOW@{p:08x}" for p in range(start,start+len(chunk)) if p in sites))
        start += len(chunk)
