"""Check all locks and rebuild every accepted C and assembly unit from source."""
import argparse

import objcert
from common import dump_json, scratch

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--objcert", action="store_true", help="also save fresh certificate evidence in scratch")
    parser.add_argument("--publish-objcert", action="store_true", help="publish the reviewed D32 scopes")
    args = parser.parse_args()
    state, _, funcs, strict, normalized = objcert.replay(publish=args.publish_objcert)
    print(f"Verified {len(state['tus'])} TUs, {len(strict)} STRICT functions, "
          f"{sum(funcs[v]['size'] for v in strict)} bytes, {len(normalized)} RELOC_NORMALIZED")
    assembly = {v for v in strict if funcs[v]["kind"] == "asm"}
    if assembly:
        print("of which assembly", len(assembly), "functions", sum(funcs[v]["size"] for v in assembly), "bytes")
    coff = {v for v,(tu,_) in strict.rows.items() if state["tus"][tu]["profile"] == "msvc42"}
    if coff:
        print("of which MSVC 4.2 COFF", len(coff), "functions", sum(funcs[v]["size"] for v in coff), "bytes")
    for label,values in (("closed",strict-strict.pending),("pending-binding",strict.pending),
                         ("STRICT_RESTORED (separate)",strict.restored-strict),
                         ("held-boundary",strict.held)):
        print(label,len(values),"functions",sum(funcs[v]["size"] for v in values),"bytes")
    if not state["tus"]:
        print("Empty ledger, no accepted source to rebuild.")
    for label,count in strict.certificates.items():
        print(label,count)
    if args.objcert or args.publish_objcert:
        path = scratch()/"certificates.json"
        dump_json(path,strict.audit)
        print("Evidence",path)
