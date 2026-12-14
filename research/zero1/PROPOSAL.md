# Review requests only, no credit applied

## D9 and D29, optd3d leading aggregate

**Proposed decision.** Preserve all function extents and leave [00475fc1,00475fd0) as padding. Review [00475fd0,00475fe8) as a single data-in-code object prefix requiring separate proof by the first public, `open_d3d_`. The current inventory splits this interval between padding through 00475fda and unknown bytes. No change was made here.

Verified by `python -B research/zero1/evidence.py` in [prefixes.json](prefixes.json). The first 24 bytes of fresh optd3d `_TEXT` equal the complete primary interval, with only one CODE occurrence. They encode two float triples (0, 0, 80) and (160, 160, 210). HIGHLOWs 00476b0e and 00476b19 load the two addresses into ESI. Three dword copies at 00476b12–14 and three at 00476b23–25 cover the interval exactly. The object fixes the same reader to `_TEXT` +0 and +12. `render_d3d_test_` differs elsewhere and gains no credit. The 32-byte first public agrees in isolation.

Counterexamples to using a filler scan or relaxed comparison include losing the initial zeros of the first float triple, swallowing 15 bytes of preceding padding, or proving only the second triple and ignoring corruption of the first. Two fields from the same reader show exact coverage here. They are not independent matched functions. Require supervisor evidence review under D9, a written decision, inventory regeneration and full replay, including negative tests changing either triple or shifting the start. Do not waive prefix comparison.

## fall_3d, possible radar face initializer

**Supported hypothesis only.** The primary range [0040fec0,0040ff78) has one CODE occurrence. Its first zero byte is classified as padding through 0040fec1. The remainder is unknown. A single HIGHLOW at 00412fb3 supplies ESI. A count of 0x2e dwords and `rep movsd` at 00412fbe copy exactly 184 bytes to stack storage. Decoding 46 four-byte faces produces 25 distinct vertex indices and band counts 6, 12, 12, 12 and 4.

This is strong evidence for the range and its use. The current external `_radarLUT` does not prove which object emitted it. A shared table owned by another TU could have the same single reader. Starting at the first nonzero byte would misalign every face. A CODE data-symbol exception or masking the address would also let an unrelated table through.

Recover a genuine typed C aggregate and local CODE fixup, establish the emitting TU and first public, reproduce all 184 bytes, and then request the same independent inventory review. Retain the prior four padding bytes if those checks confirm the proposed boundary. No raw-byte substitute or broad symbol exception is proposed.

## D15, repeated initialized buffers

No blanket relaxation is recommended. The three wininput hits, 7,332 drawbsp hits and 5,965 DirectDraw hits are direct counterexamples to treating byte equality as position. An offset-zero alias plus its own corroborating uses could all derive from the same wrong placement. Repeated reads of one field in optload also fail to establish two offsets. For DirectDraw the existing all-site path already supplies a solution.

If a future decision studies a separate proof for repeated contents after exclusions, require two independently established external primary identities at different PUBLIC offsets, with fresh STRICT foreign readers and documented provenance independent of this candidate. Require unique agreement of all such roots, complete field reconciliation, no overlap, full content and a veto on any conflicting supported site. Withhold each asserted consumer in a control and reject shifted aliases, duplicate roots, interiors and derived names. This is a research suggestion only. No such extension or projected credit was used here.
