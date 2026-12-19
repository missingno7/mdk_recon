# MemError_ 00424540, D51 and message storage

The [full prototype](replay.json) gains one closed STRICT function, 16 bytes.
The only relocation is the call field at 00424546 to debug_error_ at 0040a2d0.
D51 supplies identity and extent. There is no claim of reachability.
No canonical inputs or accepted state changed in this lane.

## What the proof needs

The [control](control.json) applies the new proof to msg alone. The following four
consumers reopen because each menu object has a single PUBLIC and no D39 clear.
The complete prototype also uses the two neighboring scalar placements checked at
the outgoing boundary of the extended message.c certificate. It changes how these
four dependencies close. The approval names message.c. Before integration the owner
must cover the D32 discharge of these four readers in two other units as well.
Without that extension the ordinary D39 witness test still refuses both scalars.
Removing the menu definitions leaves 32 bytes to options, so D32 lacks an adjacent
successor and the options D39 records would be at risk again.

| Consumer | Confirmed name | Independent field in the other reader |
|---|---|---|
| 00425940 optdispl_init_ | display_row | 00425b1e |
| 00425b08 optdispl_action_ | display_row | 00425964 |
| 00425e70 opthelp_init_ | previous_mode | 00425eb0 |
| 00425eac opthelp_finit_ | previous_mode | 00425e9c |

## Storage evidence

* [Original scans](evidence.json) and [data4](../data4/REPORT.md) put seven counters and
  the 40-byte Packet root at 0057ec48..0057ec8c. MemAlloc_ adds 40 at 00424b9b.
  MDK95's end 0054b7a0 is already 16-aligned, yet msg starts at 0054b7a4.
  MDK3DFX moves the allocator to 00539830. The GIF accumulator follows at 00539878,
  again +72. DOS CDZone has the same step to palette data. Thus the four-byte step
  travels with the allocator across different successors. The only displacement in
  the word is the next buffer minus one. The inferred static unknown_after_heap at
  +68 has no claimed original name, type or purpose. Packet is unchanged.
* PS1 MESSAGE unit 30 has msg at 800d6d80..800d6e10, bounded by streamers and stats.
  The two 36-byte lines, six words and four 12-byte MQs fill 144 bytes.
  Both Mac builds use +93e8..+9478. The PC confirms offsets 0,36,72,76,80,84,88,92,96.
  Eleven ordinary +0 HIGHLOWs, including 00425829, establish 0057ec90.
* [Partial WLINK diagnostics](links.json) agree at 481/481 primary and 171/171 MDK3DFX
  relative fields including 58/58 message and 16/16 menu fields in each. Unrelated
  externals remain unresolved. No link output enters the proof. In 3DFX eight fields
  address mto_size at 00543994 immediately before msg. Four-aligned message.c gives
  msg 00543998 and the next 16-aligned row at +152. A 16-aligned msg would miss all
  58 by eight. MDKD3D has the row at +144, then help at +160 and options at +176.
  Both 12-byte gaps are incoming 16-byte alignment. The closed walk has zero excess.

## Changes and controls

* [object_data.py](tools/object_data.py) admits only MDKD3D 00425806 in message.c
  HandleMessages_. Check the fresh local definition, FLAT LOC9 EXTDEFs, unique
  HIGHLOWs and all eleven zero addends before testing -1. IMUL at 004257fb forms
  36*nlines, INC EAX at 00425802 precedes the BL store. The displacement cancels
  the increment. No row bound is assumed. The signed field can only veto.
* [objcert.py](tools/objcert.py) keeps the original pending check, relocation,
  placement, fill and byte checks. [Certificate](message_certificate.json) retains
  the 1,184-byte _TEXT and 24-byte CONST records verbatim, three functions and
  94 fixups. It adds 144 unbacked zero bytes, the eleven anchors and seven peer fields.
* The pre-D39 binding check requires the complete mem..options neighborhood, exact
  SEGDEFs, unique confirmed symbols, zero fill, relocation-free storage and agreement
  of all 58+14+2 code operands with the original census. Each consumer needs other
  STRICT readers after excluding its own fields. For HandleMessages_ the peer at
  00425410 has offset +92. Both menu widths have dword stores. Every other dependency
  survives. No new D39 credit, general single-PUBLIC rule or menu object certificate.
* [test_gate.py](tools/test_gate.py) rejects wrong site, -2, wrong PUBLIC, absent INC,
  missing +0 evidence, negative-only inference, foreign readers, changed sizes,
  missing peers and hypotheses. An unrelated hypothesis remains pending.

## Replay and handoff

| Ledger 5d250a5e | STRICT / bytes | Closed | Pending | D39 | D32 objects / segments | Runtime STRICT |
|---|---|---:|---:|---:|---|---:|
| Current | 1265 / 523363 | 1191 | 74 | 278 | 21 / 3 | 307 |
| msg only | 1266 / 523379 | 1188 | 78 | 278 | 21 / 3 | 307 |
| With both boundary cells | 1266 / 523379 | 1192 | 74 | 278 | 21 / 3 | 307 |

Run `python -B research/memerr2/lane.py baseline`, then `lane.py stable`, `tests.py`,
`evidence.py`, `links.py`, `replay.py --message-only` and `replay.py` from the same
directory prefix at repo root. Scratch stays in build/memerr2 with 42-byte compiler
paths. All four units produced one variant each in 40 builds. The complete comparison
uses baseline.compare, asserts identical D39 and D37 records and replays D34 on the
copies. One .idata section of 3584 bytes survives. Zero game RELOC_NORMALIZED.
80 gate tests passed. Two skips cover optional scratch inventory and the forbidden
publication subprocess. MinGW rejected the unused word with warnings as errors.
Guarding it out of MDK_NATIVE fixed that. Two in-flight D34 checks correctly refused
the changing mem.c. Both final replays use the same hashes as [changes.json](changes.json).
`native.py` compiled and partially linked the changed MinGW units and storage.c.
`play.py` linked after correcting two unrelated stale Timing members in a scratch
views.c (ticks, dt_ticks). 34 unrelated linker warnings remain. No image was run.

For integration review [sources.patch](sources.patch), [tools.patch](tools.patch) and
[hashes](changes.json). Full C copies are under candidates/memerr2, including removal
of duplicate definitions from play/st4.c and port/game/storage.c. Use the config copy
with the one D51 addition. Under the supervisor's writer lock stage [tus.json](tus.json)
with a fresh pubmk base and implication off. In memory append only the last contribution
of message_certificate.json to the unchanged message.c certificate before
promote.verify_proposal, as in [replay.py](replay.py). Require unchanged prior scopes
and zero losses before publishing the pair together. The normal batch alone still
expects the two-contribution certificate.
