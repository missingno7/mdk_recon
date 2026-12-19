# MemError_ 00424540 | Publication blocked by message storage

The [D51 copy](../../candidates/memerr/mem.c) changes only the comment. The existing body is STRICT and closed
in scratch, 16 bytes with one call field at 00424546 to debug_error_ (0040a2d0). D51 establishes the boundary only.
No evidence-backed proposal both closes the storage interval and preserves the checks. No publication or rule edit.

## Whole-ledger dry runs

Ledger 0b0d1a85, Watcom 11.0. The passing proposals retain all 21 OBJECT_STRICT, 3 SEGMENT_STRICT and all 277
saved D39 records identically. Both have zero game RELOC_NORMALIZED. Neither supplies a clean placement of msg.

| Replay | STRICT | Pending | D39 | Outcome |
|---|---:|---:|---:|---|
| [Baseline](baseline.json) | 1,263 | 75 | 277 | Open mem to options, +176 after alignment |
| [D51 alone](only.json) | 1,264 before refusal | — | 268 | Closed +176, nine lost options consumers starting at 0042618c |
| [D51 and two menu scalars](menu.json) | 1,264 | 79 | 277 | Pass, closed +144 veto on mem and optdispl, msg external |
| [Also msg in optdispl](display.json) | 1,264 | 79 | 277 | Pass, D39 rejects foreign offset at 00425806 and marks the interval open |

The last row has zero excess only because bss_order consumes an unplaced 148-byte contribution. It supplies no D39
placement proof. Both passing trials reopen optdispl_init_, optdispl_action_, opthelp_init_ and opthelp_finit_
(00425940, 00425b08, 00425e70, 00425eac). The individual keep checks flag their new object-bss dependencies.
Each menu scalar alone has one PUBLIC. The joint display trial fails field agreement before witness counting.

## Where the storage can fit

[Frozen order and original readings](evidence.json) agree with the D32 partition. D34's first mem entry is 00424550.
Adding 00424540 leaves the order mem, memblock, message, optdispl, opthelp, options. The live ledger already
accounts for 1,392 of the original 1,572 bytes from options at 0057ed40 through the start of optsave at 0057f2b0.
The 180 bytes before options decompose as four uncertain bytes after heap, msg at 0057ec90 (144), display_row
at 0057ed20 (4), previous_mode at 0057ed30 (4), and two 12-byte gaps explained by incoming 16-byte alignments.
message_time, message_zoom and message_queue are interior labels at +80, +84 and +96. Separate storage would overlap.

* [mem](heap.json) emits msg at +0 and heap at +144. Watcom sorts 144 ahead of 68 by size rank regardless
  of name order. Eight heap readers become RELOC_NORMALIZED. MDK3DFX moves the allocator away from msg.
* [memblock](block.json) passes keep but fails D32 with an extra contribution. Its own MEMBLOCK is at 00501474.
  Both memblock and message are certified for exactly _TEXT and CONST. Even an in-range addend cannot expand that
  scope under objcert.reviewed. D32 also checks pending bindings before D39.
* [message](local.json) and the [D47 video header control](video.json) both lose all three readers at prepare.
  004257fb forms 36 times nlines. INC EAX at 00425802 precedes the store through 0057ec8f. The effective column
  is the old index. Eleven +0 HIGHLOWs, including 00425829, identify 0057ec90. The -1 is outside D17.
* Any ordinary in-range placement for that word must start at or below 0057ec8f. After the protected heap ends
  at 0057ec8c, the first possible 16-aligned start for optdispl, opthelp or options is already 0057ec90.
  Even a four-aligned successor would need a real prefix at 0057ec8c. There is no independent reader for it.

## Independent ownership test

PS1 streamers (unit 29) ends exactly at 800d6d80. Unit 30 MESSAGE.CPP's external msg ends exactly at unit 31
stats at 800d6e10. No recovered PS1 record contains MESSAGES. Both [Mac builds](../data4/ports.json) use +93e4
for keyboard state and +93e8 for msg. Eight MDK3DFX fields use msg-4 for loadmto's mto_size. All three retail
PEs give the same distribution of 58 message fields including one -1. The PS1 lines start at offset zero.

[Partial WLINK tests](links.json) compare original HIGHLOW targets relative to loadmats, with no placement
directives. Unrelated externals remain unresolved. These are layout diagnostics only. MDK3DFX moves mem earlier,
leaving loadmats and loadmto (28 bytes each) immediately before the message storage. The MDKD3D and MDK3DFX
message code agrees over 1,184 bytes after masking HIGHLOWs and direct call displacements for this comparison.

* Putting msg in optdispl fits 481/481 primary fields but places all 58 message fields eight bytes too high in
  MDK3DFX. The other 113 agree. The D47 message control gives exactly the same two outcomes.
* A separate four-aligned msg in message fits 171/171 sibling fields, including all 58 message and 16 menu fields.
  The sibling display row is at msg+152, exactly the next 16-byte boundary after msg. MDKD3D and MDK95 use +144.
  In the primary link the same four-aligned definition is four bytes early at all 58 fields. The [allocator-side
  spacing](../data4/REPORT.md) supports a missing word or alignment, with no identified type. No filler was added.

## Decision and replay

Keep MemError_ held. D51 needs no further decision. Absent new ownership evidence, the owner would need to authorize
proof work covering the signed field under D17/D39 and an expanded D32 message certificate with independent pre-D39
BSS proof. The first four bytes still need evidence. The two menu definitions also require resolving four reopened
bindings if preserving closure. The existing play and port storage definitions would need reconciliation on integration.

[Checks](checks.json) record keep.py gate and stable.py --runs 40 for all eight copies, one variant each.
Run `python -B research/memerr/replay.py baseline only menu display block local video heap`, then evidence.py
and links.py in the same directory from repo root. [lane.py](lane.py) redirects scratch with the Q11 cwd length
and supplies build/p4/d51/mem_entry.json in memory. All catalog and ledger staging stays in memory.
