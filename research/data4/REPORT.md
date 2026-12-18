# data4 | Traversal bindings and the word before msg

Scratch results on ledgers 6604bfd0 and ff436e72. Both functions compile STRICT. The memory layout remains **UNRESOLVED**.
No publication, accepted-state change, verifier change or new indexed exception. All addresses below are hex. Sizes and field offsets are decimal unless prefixed with 0x. Mac code and data addresses are section relative.

| Primary | bsearch_try score | Bytes | Full TU under candidates/data4 | Limit |
|---|---:|---:|---|---|
| traversal_load_ 0041b0c0 | 55 to 0 | 2,472 | ready/0041b0c0.c | STRICT with eight pending data identities |
| MemError_ 00424540 | 0 | 16 | ready/00424540.c | Existing data2 function with scratch D51 review and external msg. No solution to the data veto |

## Four bytes at 0057ec8c

[Memory scan](memory.json) and [sites](memory.csv) cover the heap, next word, following base and message record in five PE and two LE images.
The PE scan uses every HIGHLOW. LE scans use code fixups in the demo address spaces. Shared ranges appear once. See [retail instructions](pc.csv).
* MDKD3D has 62 references to seven counters and the root at 0057ec48+28. The highest direct word starts at +40. The packet ends at +68.
  MemAlloc_ adds 40 at 00424b9b, passes 20 for the file at +16, stores line at +36 and returns from +40 at 00424bf0. Both retail siblings agree.
  The root has the same next, prev and magic offsets as allocated nodes. Extending Packet contradicts these reads. memblock uses state at 00501474.
* The only operand in [0057ec8c,0057ec90) is 00425806. Its displacement is 0057ec8f. There is no independent read, write or pointer to the word.
  004257d5 zeroes EAX, 004257fb forms 36*nlines, 00425802 increments EAX and 00425803 stores BL at msg-1+36*nlines+EAX.
  The effective index is the old zero-based column. 00425834 resets it. Terminator fields 00425829, 00425842 and 0042585a use msg+0.
* MDK95 has heap 0054b75c and msg 0054b7a4. 0041ced7 increments EDX before the store with field 0041cedd, combining (8+1)*4 times the line.
  DEM3D 0041bc4a, DEM95 004285fa and DOS PCW95 000395ea also encode their own msg-1. Several bases rule out a common 16-byte rule.
* In 3DFX the same field at 0041d086 is 00543997. Eight fields in four loadmto functions use 00543994 for mto_size, including the read destination and largest-size comparison.
  That build puts GIF accum at 00539878, 72 bytes after heap 00539830. Its field 0041852e likewise encodes accum-1 with INC before the store.
  The CDZone LE heap at 0009a2a4 precedes palette data at 0009a2ec by 72. At 0001b84e the first range has 16 colours, then 80 and 160.
  The 72-byte spacing follows the allocator in seven builds even when the next user changes. These distances alone cannot distinguish unused storage in mem.c from alignment fill in D3D.
* [PS1 and Mac](ports.json) and [PPC instructions](mac.csv) favor one 144-byte MESSAGES. PS1 unit 30 has msg at 800d6d80, ending at unit 31 stats, 800d6e10.
  Tint is an independent int at 800b8f90. PS1 unit 38 uses different BlockHeader heaps. Mac MemAlloc calls its allocator directly and tracks totals.
  Both Mac builds use data+93e8 and have the next target at +9478. +93e4 belongs to keyboard_init and keyboard_read. Update +122a4..b4 stores at 36*line+r6 and then increments r6.
  The CD store is at +122ac. These builds give no support to a one-based buffer or a portable leading field.

### Natural source tests and failing controls

* [OMF addends](addends.csv), [preparation and conditional walks](addend_tests.json), [peer results](controls.json). Scratch message.c defines MESSAGES msg in its PS1 unit.
  All 1,184 raw code bytes and all 94 fixup descriptions agree with the accepted external form. All 58 HIGHLOW words agree with the confirmed catalog base, including one signed -1.
  The original separate store and increment, explicit [++i - 1] and increment followed by [i - 1] give that same object code. The exact C expression is not identifiable.
  D17 admits only 0042013e and 00431dbb. Local definition leaves all three readers RELOC_NORMALIZED. D39 bss_agreement independently rejects 00425806.
  The PC loop lacks a 36-column test. [data2 text bounds](../data2/text_bounds.json) cover only the default resource under stated assumptions.
* A postfix subscript or flat postfix cursor grows HandleMessages_ from 1,032 to 1,036 bytes. Ordinary alignment leaves +4 before msg.
  The win_types.h control aligns to 16, removes the order excess conditionally and still fails D17. A separate Tint lands after msg at +144 and overshoots the next aligned base by 16.
* **Rejected structural control.** msgprefix.c places Tint before msg inside one record solely to test the proposed layout. Field 00425806 becomes +3.
  All 58 targets and the conditional order agree. HandleMessages_ differs at +0x29 and promote.prepare refuses it. No reader supports the prefix.
  None of these conditional calculations enters gate.verify. A lone msg PUBLIC also lacks two independent starts for D39 consumer discharge.
* [Passing external replay](extern.json) uses the scratch D51 entry from build/p4/d51/mem_entry.json and the ten pinned files of [data2 mem.patch](../data2/mem.patch).
  All 17 prior mem and 66 menu functions survive. D39 retains 199 records identically and reaches 230. mem to optdispl still fails the closed order test by +144.
  The D51 routine itself has one call field and no heap reference. A passing gate with external msg does not grant the missing placement.

## traversal_load_ at 0041b0c0

[13 sites](sites.csv) match the current rows of struct1/unbound.csv. Each includes declaration, size, owner confidence and three independently checked PE HIGHLOW words.
[All direct users and tables](readers.json) include sites outside traversal. Names below use PC catalog spellings or descriptive labels unless PS1 provides a spelling.
* 0041b204 is int command_size, 00574af0, probably traverse.c. readbin.c:509 writes the first CMI word through int *outSize. SAVE stores and checks that value at 0042f362 and 0042fb6d.
  world.h models it as arena_list.fileVersion at +16. D3D arena_list is 00574ae0, MDK95 0054c670 and 3DFX 00544f00. The size word is +12 in 3DFX.
  PS1 unit 3 has separate arena_list and command_table pointers. Mac uses data+9040 for the fifth argument and both SAVE operations at +59d0, +77178 and +77afc. The table pointer uses data+9044.
  No original PC identifier is proven. Replacing the two SAVE uses directly loses SAVE_ReadTravData_ at +0x268. Leave that peer intact.
* Four top and five bottom references are int secondary_top and secondary_bottom at 005991f4 and 00599204. Fresh gfxtback.c PUBDEFs are +20 and +36 from 005991e0.
  LevelStart top2 and bottom2 are read at +44 and +48. Signed top > 0 selects the shifted sky. Both colours expand by shifts 8 and 16.
  MDK95 tests 0054ec98, adds the texture offset and reads both colours at 0047a8e5 and 0047a8ed. Mac +5b88 and +5b94 write +4 in two colour pairs. No PS1 named counterpart.
* 0041b84a passes char *thudnames[21] at 00490f00 to HUD_ReadBitmaps. PS1 HUD unit 27 has thudnames and shudnames 84 bytes apart at 800adb08 and 800adb5c.
  Mac uses +6114 for traversal and +6168 for stream and fall. Both tables, including all nulls, match in all three PC builds. hud_bitmap_names is the second.
  Optional candidates/data4/hud.c defines both. [HUD proof](hud.json) expands _DATA from 00490fa8/104 to 00490f00/272, with bulllines and bulldots at +168 and +216. All seven peers pass.
* 0041b896 and 0041b8a5 bind H150_I and H150_R to healthIdle and healthRun, existing catalog hypotheses at 00574b14 and 00574b20.
  Each is a four-byte AlienAnim pointer, likely traverse.c. PS1 unit 3 names h150idle_anim (800bc9ec) and h150run_anim (800bc9dc). Mac loads +9154 and +9150 and calls FixAlienAnim.
  PC trun_pickup_ uses the idle and running records in separate SW_H150 branches at 0043dd5a/0043ddc8 and 0043dc83/0043de3c. The catalog TU is the witnessing reader.
* Four additional fans sites require the existing label as a hypothesis for strict comparison. PS1 GAMEVARS unit 2 gives 32 entries. PC clears 2,304 bytes with stride 72.
  The PC owner of fans is unproved. [Scoring hypotheses](bindings.json) are separate from the [inferred gate delta](solo_traverse-final.json). bullet_camera_anim is also pending.
  The final [225 fields](fields.csv) check every original absolute or relative operand, including HIGHLOW membership. No sibling address supplies a primary target.

### Natural alternatives, mechanical search and semantic controls

* Transplanted the struct1 score-55 body into the ledger TU, retaining line 2600. After binding, only eleven ordinary bytes differed, all in the two hotspot name lookups.
  [Search](search.json) records bsearch_try, 126 hand variants and round.py searches of 1,194 and 1,793 variants. Both stalled at 55. missing.py found all 643 instructions across variants.
  members.py gave no supported improvement. like.py found no accepted analogue at 0041b717. Mac +6010 and +60b4 independently take the name at hotspot +24. PS1 has char *namptr.
* **Mechanical search only.** A branch-local alias reached 15. The first stack reorder predicted zero and scored 43. One of 61 trace orders hit zero after line restoration.
  That reduced form grew draw_sniper_bullets_ by 12 bytes and was rejected. Removing the unused tr_level.h restored the peer. Four of 300 grouped declaration orders were exact.
* **Natural source.** Keep Point3D *payload for hot->max. Give its char view a name in HotGen and cast at use in HotPick. The shared char pointer control scores 85 on the final layout.
  bsearch_min.py retained only this change against that control, cost 32, no peers lost. Its output SHA-256 equals the ready source. The historical scopes remain inferred.
* **Semantic changes rejected.** Swapping idle/run or top/bottom adds 2 or 18 byte differences in [binding controls](traversal.json). The stream HUD list omits traversal names.
  An extra queue slot changes the message extent and contradicts the four-entry mask. No invented prefix, padding, swapped tables, queue resizing or mechanical hit is proposed.

## Replay

[Stability](stable.json) ran tools/stable.py 120 times per listed source with two jobs. Each produced one variant. Probe stability alone does not establish a match.
Traversal [alone](solo_traverse-final.json) and [with HUD](gate_traverse-final.json) reached 1,256 STRICT with 199 D39 discharges. All 56 previous traverse functions survived.
[Combined](combined.json) reached 1,257 STRICT and 230 D39 with external msg. All 149 prior functions in the 12 proposed units and unchanged message.c survived.
No discharges were lost. Three HUD hashes and four gfxtback witness pairs refreshed. The latter use traversal's already confirmed width and height references at 0041b319/325.
Replays used gate.compile_checked, promote.prepare in memory and gate.verify with refresh_d39. Concurrent stream header changes interrupted a live replay.
build/data4/combined.py uses ledger-matching 0d97297 copies of stream and its header, palette, ddraw, the D34 input and corresponding unmodified object_data.py.
Moving the entire include tree first disturbed chunks.c. Only changed inputs were isolated for the successful run. No assets were executed and no publication was attempted.

A [second combined replay](live.json) on the updated live ledger ff436e72 used the current gate and no substitute peer sources. It reached 1,258 STRICT and 230 D39.
Both extents, touched peers, seven refreshed records and the +144 veto were identical. The scratch D51 review and external msg were still required for this replay.
