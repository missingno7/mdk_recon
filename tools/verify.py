"""Check all locks and rebuild every accepted C and assembly unit from source."""
import gate
import symbols

if __name__ == "__main__":
    state = symbols.ledger()
    funcs, strict, normalized = gate.verify(state)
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
