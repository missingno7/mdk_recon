# D34 proposal for review only | SECTION_STRICT

## Scope

Introduce SECTION_STRICT as a separate image proof for one complete, file-backed PE section in a named locked oracle. Keep STRICT, RELOC_NORMALIZED, EQUIVALENT and UNRESOLVED unchanged for functions. A section proposal has no effect on the ledger until reviewed and accepted. This proposal assigns no credit by itself.

## Acceptance rules

1. Identify the primary by digest. Record section name and index, base, RVA, raw offset, raw size, virtual size, characteristics, alignments, neighbouring boundaries, directory entries and any associated file ranges. Verify placement from independent anchors and the actual candidate link. Explicitly classify file-backed fill and mapped-only slack.
2. Pin inputs and tools, supply a reproducible build and account for every contribution. Derive order, lengths, alignments and bindings from sources, object records, library selection and documented or experimentally verified linker behaviour. Keep oracle bytes and oracle-derived symbol sequences out of generation. Preserve unsuccessful controls and state any hypothesis used to select the build model.
3. A scoped link may reserve unscored external space with independently supported sizes. Identify all support objects and show they supply no scored bytes or guessed targets. No unresolved references in the scored link. An incomplete extraction trace must be disclosed, have all relevant references positively resolved, and be checked against the clean link. Recheck the proof if missing inputs or new bindings affect the section.
4. Require exact equality from the first to last raw byte, including alignment, terminators and padding. No normalization, masking, RVA subtraction, patching or extrapolation from screenshots, zeros or hashes alone. Record hashes, counts and byte offsets for any differences. Reject missing bytes, overlapping contributions or unexplained fill.
5. Check every incoming or outgoing binding in scope and all overlapping relocation sites, including multiplicity, type, encoded value and independent target identity. For imports, verify descriptor order, ILT, IAT, names, hints, terminators, one-to-one thunk destinations and HIGHLOW operands. Verify external ranges separately. A relocation-site check earns no bytes in the relocation directory.
6. Require fresh replay, positive control and destructive tests on candidate copies for order, contents, placement or missing fill and relevant bindings. Any failed condition leaves the section UNRESOLVED. Partial counts are diagnostic only. Require independent review before integration.

## Accounting

Count a reviewed whole section once in its own section numerator and denominator. For image byte coverage take the union of verified file intervals, subtracting any existing coverage. Keep virtual-only space separate. Do not increment function or object totals, infer a complete image, or award bytes in other sections automatically.

The proposed first case is MDKD3D section index 1 (zero based), .idata, 3,584 raw bytes at file [0x8d800,0x8e600). The 512-byte mapped tail receives no credit. Separately record 109 generated transfer stubs, 654 AUTO bytes at VA [0x48e13c,0x48e3ca), subject to their own review. This leaves AUTO as a whole open. No .reloc, header, support object or game function credit. See research/idata1/REPORT.md and tools/idata.py.

