# d17a | Worktree prototype against 1480ab0

## Proposed decisions for supervisor review

1. Extend D17 and D39 for MDKD3D HIGHLOW 00425806 only, in src/main/message.c HandleMessages_ (00425474).
   Require a local use of the unit's own global PUBDEF _msg at +0 of an exact 144-byte _BSS, LOC9 FLAT EXTDEF,
   signed addend -1 and image word 0057ec8f. Require ordinary +0 at 00425829 to witness 0057ec90 independently.
   Use the negative field only as a constraint. It may never establish a base, second PUBLIC or full-span proof.
   The original two D17 sites retain their checks. Comparison.resolve already consumes the audited signed offset.
2. Separately withdraw only message.c from objcert.REVIEWED and certificates.OBJECT_STRICT for this proposal.
   The first attempt to publish local msg stopped at D32 "pending binding". The old scope covers _TEXT 1184 and
   CONST 24 but omits the newly owned _BSS. D32 runs before D39 and its local relocation check separately rejects -1.
   This follows the mechanism of D48. D48 approved input.c alone. Adoption here requires a separate decision.
   No change to D32 proof rules, other certificates, inventory or function boundaries.

## Evidence and limits

- PS1 unit 30 and both Mac builds support one 144-byte MESSAGES. Two 36-byte lines precede state and four MQs.
  With data5's inferred unused allocator word, mem ends at 0057ec90. The 4-aligned msg ends at optdispl 0057ed20.
- EAX clears at 004257d5 and 00425834. IMUL at 004257fb forms 36*nlines from msg+76. INC EAX at 00425802
  precedes MOV [ECX+EAX+msg-1],BL at 00425803. The displacement cancels the increment. Other +0 sites include
  00425842 and 0042585a. No 36-column bound is claimed. The data2 default text scan cannot prove one.
- MDK95 0041ced7 (field 0041cedd), 3DFX 0041d086, DEM3D 0041bc4a, DEM95 004285fa and DOS PCW95 000395ea
  encode their own msg-1. 3DFX also has accum-1 at 0041852e and a live mto_size before msg. See data4/REPORT.md.
- Rebuilt both forms. Same 1184 raw code bytes and 94 fixups. All 58 _msg HIGHLOWs agree, one negative.
  The original gate gave three RELOC_NORMALIZED with local msg. No signed offset outside the three named sites qualifies.

## Worktree replays

| Stage | STRICT | Bytes | Closed | Pending-binding | D39 | OBJECT_STRICT |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| HEAD | 1257 | 508977 | 1163 | 94 | 199 | 21 |
| data5, external msg | 1259 | 509413 | 1158 | 101 | 236 | 21 |
| Local msg with proposed withdrawal | 1259 | 509413 | 1155 | 104 | 236 | 20 |

- MemError_ 00424540 (D51, 16 bytes) and write_palette_ 0047070c (420) are closed. No lost D39 records.
  31 menu and six palette discharges added. Two window records refreshed. Seven menu readers became pending
  (optdispl 2, opthelp 2, optmenu 3). Each unit offers only one PUBLIC start.
- Local msg eliminates +144 in the closed order walk. The seven remain pending. GenerateMessage_, HandleMessages_ and
  FlushMessageQueue_ also become pending, since msg offers only +0. No extra D39 credit or change to a data5 discharge.
  Of the 236 consumers across 37 placements, 235 close. All three replays had zero game RELOC_NORMALIZED.
- The three confirmed data names use the D33 spelling procedure (docs/integration/names1.md). symbols.amend
  rejects direct active renames. Joined amended labels at fixed VA and kind after checking fresh PUBDEFs.
  joy_button -> joy_column, mouse_column -> mouse_col and frame_total -> total_frames retain status, aliases and
  complete previous rows. Preserved earlier function provenance.

## Controls and deliverables

- Refused another _msg site, -2, a different symbol at +0 and absent INC. D39 also rejects foreign and wrong-reader fields.
- 120 stable.py builds per changed C file gave one variant each. A long header root changed tr_alcmd despite a 42-byte cwd.
  Used worktree scratch with 42-byte compiler cwd and the byte-identical read-only 29-byte include root, checked before and after.
  Both batches used pubmk and promote --publish with implication off. Ledger hashes start 59aa9d21, 8d58195b, 7f260f8a.
- Passed tools/verify.py --objcert (120 TUs, 20 objects, 3 segments, .idata 3584 bytes), tools/test_gate.py (82/82),
  tools/symbols.py check (2470), tools/funcmap.py --check (1379 Ghidra, 1878 inventory). D34c reported existing
  mve_player.h drift against idata1. The frozen order and import proof still passed.
- apply.patch is the complete conditional prototype. data5.patch is an alternative against the same HEAD retaining
  the old certificate and external msg. Both replayed byte-for-byte against HEAD files. new_files.txt is empty.
