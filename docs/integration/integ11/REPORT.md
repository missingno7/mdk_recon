# MASM 6.00B integration | 2026-12-13

## Verified results

Promotion raised STRICT coverage from 1,065 functions (364,445 bytes) to
1,073 (373,769 bytes) across 112 TUs. The entire increase of 9,324 bytes
comes from cases 7 through A in both decoder tables. The decoder went from
77 (16,542 bytes) to 85 (25,866 bytes). All existing function records survived.
Comparing the saved ledger with recovery.json after excluding the decoder
gave exact equality, including the inventory hash and certificate records.
The decoder source hash, data records, peers and data map stayed unchanged.
The gate upgraded eight symbols from confirmed to matched, retaining the
previous evidence. See before.json, delta.json and promotion.json.

## Reproduction and negative controls

Run from the root with MDK_SCRATCH set to build/p4.

- `python -B tools/build_masm600b.py` verified the archive, 7-Zip, disk 057,
  compressed pair, DECOMP, DOSBox-X and expanded pair. Repeating the build
  independently verified the installed pair (install.log).
- `python -B build/integ11/check.py` rebuilt both profiles and checked the
  primary using the public extents (results.json). DOSBox-X ran ML with
  `/c /Cp`. All 396 code fixups and 48 data fixups resolved. The 25,872-byte
  code span includes two matching three-byte gaps excluded from credit.
  Data at 0049a100 matched all 6,464 bytes. The 6.11d control differed at
  16 comparisons (38 E0 versus 3A C4), 32 bytes total. Both matched all 84
  fills. There was no masking. This check covers contributions and function
  extents and grants no additional object certificate.
- `python -B tools/promote.py src/asm/mve_decode.asm --tu src/asm/mve_decode.asm --scratch build/p4 --publish --json`
  replayed all claims and published the new profile and 85 entries.
- `python -B tools/test_gate.py` passed 65 tests, including wrong ML, ERR
  and runner hash rejection, invalid flags, restricted source and the 6.11d
  control. `python -B tools/test_idata.py` passed seven tests (gate.log and idata.log).
- `python -B tools/symbols.py check` passed with 2,339 symbols, 1,073 matched.
  `python -B tools/funcmap.py --check` reproduced the 1,877-entry inventory.

## Interpretation and next steps

The combined encoding and alignment evidence supports 6.00B as a reproducing
configuration. Attribution to the historical build remains speculative.
Seek original build logs or assembler metadata for attribution. Of the 85
decoder entries, 83 are closed. The same two pending bindings remain.
Review the display mode and display buffer used by `_movie_present_mapped`
and the pixel translation table used by `mve_48d3bd_` independently.
D38.md and Q12.md are drafts for the documentation owner.

## Final replay

`python -B tools/verify.py --objcert` verified 112 TUs and 1,073 STRICT
entries, including 97/97 reviewed assembly entries (29,229/29,229 bytes).
Seven RELOC_NORMALIZED entries remain excluded. D32 replay confirmed 22
OBJECT_STRICT and one SEGMENT_STRICT. D34 confirmed one SECTION_STRICT
(.idata, 3,584 bytes) and separately 109 import thunks (654 bytes).
See verify.log and certificates.json.

`python -B tools/status.py` completed (status.json). Its game-only STRICT
subtotal remains 976 functions and 344,540 bytes. `python -B tools/readme.py`
regenerated overall coverage at 71.3% from 69.5%. The README also lists
the archive and both local install commands. The default whitespace check
flagged CRLF in CRLF files. The check with core.whitespace=cr-at-eol passed.
