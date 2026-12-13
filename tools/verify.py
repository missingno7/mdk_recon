"""Rebuild accepted units and replay D32, D34, D37 and D39."""
import argparse
import os
import shutil
import sys
from contextlib import redirect_stdout

import idata
import objcert
import pe
import promote
import runtime
from common import default_oracle, dump_json, load_json, scratch


def section_certificate():
    """Replay D34 from source. Only consult the reviewed order after linking."""
    objcert.require(default_oracle() == "mdkd3d", "D34 requires the MDKD3D primary")
    previous = os.environ.get("MDK_SCRATCH")
    try:
        # idata announces its work directory. Keep status.py stdout valid JSON.
        with redirect_stdout(sys.stderr):
            work, candidate, order = idata.derive()
    finally:
        if previous is None:
            os.environ.pop("MDK_SCRATCH", None)
        else:
            os.environ["MDK_SCRATCH"] = previous

    proof = idata.verify(candidate, order)
    if not idata.reviewed_order(work):
        proof["errors"].append("derivation differs from frozen order")
        proof["match"] = False
    evidence = work / "results.json"
    dump_json(evidence, proof)
    objcert.require(proof["match"], f"D34 .idata verification failed, see {evidence}")
    primary = pe.load("mdkd3d")
    objcert.require(primary.sections[1].name == candidate.sections[1].name == ".idata"
                    and proof["idata_equal"] == proof["total"] == 3584
                    and proof["thunks_equal"] == proof["thunks_total"] == proof["targets_verified"] == 109
                    and proof["auto_equal"] == proof["auto_total"] == 654,
                    f"changed D34 scope, see {evidence}")
    shutil.rmtree(work, ignore_errors=True)  # keep the work directory only when verification fails
    return dict(certificates=dict(SECTION_STRICT=1, SECTION_STRICT_file_bytes=proof["idata_equal"]),
                file_backed_sections=sum(s.filesize > 0 for s in primary.sections),
                import_thunks=dict(count=proof["thunks_equal"], auto_bytes=proof["auto_equal"]))


def replay(*, publish=False):
    """Shared fresh verification for the CLI, status JSON and README."""
    before = promote.baseline()
    coverage = section_certificate()
    objcert.require(before == promote.baseline(), "stale inputs during D34 replay")
    state, catalog, funcs, strict, normalized = objcert.replay(publish=publish)
    objcert.require(before == promote.baseline(), "stale inputs across D34, D37 and D39 replay")
    coverage["runtime-library"] = runtime.subtotal(strict.runtime)
    coverage["D39"] = dict(placements=strict.d39["passed"],discharged=strict.d39["discharged"],
                           closed=len(strict.d39["newly_closed"]),
                           pending=strict.d39["discharged"]-len(strict.d39["newly_closed"]))
    # Keep D34 outside the D32 ledger, audit and function progress metrics.
    coverage["certificates"] = {**strict.certificates, **coverage["certificates"]}
    return state, catalog, funcs, strict, normalized, coverage


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--objcert", action="store_true", help="also save fresh certificate evidence in scratch")
    parser.add_argument("--publish-objcert", action="store_true", help="publish the reviewed D32 scopes")
    args = parser.parse_args()
    state, _, funcs, strict, normalized, coverage = replay(publish=args.publish_objcert)
    print(f"Verified {len(state['tus'])} TUs, {len(strict)} STRICT functions, "
          f"{sum(funcs[v]['size'] for v in strict)} bytes, {len(normalized)} RELOC_NORMALIZED")
    assembly = {v for v in strict if funcs[v]["kind"] == "asm"}
    rt = coverage["runtime-library"]
    print("Runtime library (separate)",rt["members"],"members",rt["STRICT"]["entries"],
          "STRICT entries",rt["STRICT"]["bytes"],"bytes,",rt["RELOC_NORMALIZED"]["entries"],
          "RELOC_NORMALIZED",rt["RELOC_NORMALIZED"]["bytes"],"bytes")
    if assembly:
        print("of which assembly", len(assembly), "functions", sum(funcs[v]["size"] for v in assembly), "bytes")
    coff = {v for v,(tu,_) in strict.rows.items() if state["tus"][tu]["profile"] == "msvc42"}
    if coff:
        print("of which MSVC 4.2 COFF", len(coff), "functions", sum(funcs[v]["size"] for v in coff), "bytes")
    for label,values in (("closed",strict-strict.pending),("pending-binding",strict.pending),
                         ("STRICT_RESTORED (separate)",strict.restored-strict),
                         ("held-boundary",strict.held)):
        print(label,len(values),"functions",sum(funcs[v]["size"] for v in values),"bytes")
    bss = coverage["D39"]
    print(f"D39 discharged {bss['discharged']} object BSS bindings across {bss['placements']} placements, "
          f"{bss['closed']} closed, {bss['pending']} still pending")
    if not state["tus"]:
        print("Empty ledger, no accepted source to rebuild.")
    for label,count in strict.certificates.items():
        print(label,count)
    certs = coverage["certificates"]
    thunks = coverage["import_thunks"]
    print(f"SECTION_STRICT {certs['SECTION_STRICT']}/{coverage['file_backed_sections']} "
          f"file-backed sections (.idata), {certs['SECTION_STRICT_file_bytes']} file bytes")
    print(f"Import thunks (separate) {thunks['count']}, {thunks['auto_bytes']} AUTO bytes")
    if args.objcert or args.publish_objcert:
        path = scratch()/"certificates.json"
        dump_json(path,strict.audit)
        print("Evidence",path)
