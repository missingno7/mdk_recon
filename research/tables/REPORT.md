# Initialized tables and movie storage

[Whole-ledger dry run](replay.json) on dac84a09 with **zero losses** under `baseline.compare()`.
All 1,266 game and assembly STRICT extents (523,379 bytes) remain. Game RELOC_NORMALIZED stays zero.
Closed 1,194 → 1,197, pending 72 → 69. The gains cover 1,928 already STRICT bytes.
D32 retains 21 objects and 3 segments. D34 retains 3,584 bytes and 109 imports.
D37 is identical (307 STRICT, 3 RELOC_NORMALIZED). All 278 D39 discharges retain their witnesses.
Only source hashes change in ten D39 rows. No publication or edits to accepted state.

## Verifier proposal

[tools.patch](tools.patch) contains the copied gate changes, new data_tables.py, test_gate.py and
three guarded catalog changes from [proposal.json](proposal.json). No inventory or extent changes.
The exception is specific to the three reviewed owner, name, type, count, VA and reader tuples.
New tables need independent review. This preserves the ban on arbitrary blobs and code substitutes.
The raw and preprocessed checks require the same file-scope definitions, explicit decimal elements
and the exact values read independently from the locked primary. Only those definitions are removed
from the ordinary array scans. Other syntax bans and the pinned inline headers remain in force.
Each must emit one nonlocal PUBLIC in a USE32, public-combine _DATA in DGROUP with complete
coverage, exact literal bytes, no overlapping fixups, relocations or PUBLICs, and no executable storage.
Text and compilation alone are provisional. After protection of all accepted rows, the gate requires
the complete D15 record at the implied base, including exact size and digest. A designated STRICT
reader must resolve the named HIGHLOW at the recorded site. Local uses must be in D15, and the
foreign level_order witness must have confirmed identity. Every named object fixup must correspond
to a STRICT load or comparison. Capstone verifies the memory access, width, target and index scale
where present. Address-taking, transfers and extra unclaimed references fail.

## Independent bounds

[Image scans](evidence.json) and [resolved sites](replay.json) extend bind1 and bind2.
Addresses are hexadecimal, ends exclusive. Each complete PC run occurs once in each locked DGROUP.

| Definition | MDKD3D range | MDK95 / 3DFX start | Mac CD and update data offset |
|---|---|---|---|
| main.c level_order int[8] | 490030..490050 | 4999e8 / 4909c8 | 3298 |
| fall_3d.c haze_blend byte[24] | 490d1c..490d34 | 49a6dc / 49168c | 6a02 |
| tr_alien.c mortar_frames int[15] | 491e4c..491e88 | 49b884 / 4927d4 | 572c |

* Six dword fields include the stride-four load at 424244 and start_level's eight-slot scan at
  42657e/426595. The table ends at game_paused. Removed the stale six-entry comment in options.c.
* The 24 haze levels follow oba_names. FALL3D_GenerateLUTs reads bytes at 410990 and 4109fd (+20).
  Identical 48-byte table and vector runs end at radar_ring in all three images. FALL3D_Intro_
  passes the zero Point3D at 490d34 to FALL3D_CreateCamera (4110e0). los2mat_ substitutes the
  (0,0,1) Point3D at 490d40 on null input (4123f8). Both bindings close.
* trun_thumper_ compares the frame to a stage-indexed dword at 43e6d0. Fifteen thresholds fit
  between alternate_target's end and strikeCylinder. Both Mac runs end immediately before DUMMY.
  This closes the binding. The name is provisional and no stage bound is inferred.
* The four extended _DATA records grow by 148 bytes total, including the two floats below.

## Conversion biases at 4900f0..4900f8

The same 144-byte tripnts and two floats precede the next referenced cell in all three PC images.
Only MDK95 reads the pair. All 21 uses of 499aac add 103079215104 (1.5 × 2^36) to a float, store
a double at 4a1e30 and reload its low dword. The double spacing there is 2^-16, consistent with
16.16 conversion. The qword overlaps the control workspace. No reader of 12582912 (1.5 × 2^23)
was found. Both Mac builds contain tripnts followed by cpnt and neither bias.
The candidate places these ordinary scalar definitions after tripnts in share/allocenm.c.
Its entire 152-byte contribution verifies from three original tripnts operands. The precise historical
owner is **unresolved**. In the [control](ownership.json), prepending them in chunks.c disturbed
BSS order, but moving processing_chunk below the BSS declarations let the pair verify there too.
Only the allocenm grouping is staged. No original TU, BSS or reader credit follows for the floats.

## COFF decision

[MSVC 4.2 probes](movie.json) show tentative external definitions emit COMMON (external class 2,
section 0, values 4, 4 and 768). Extern-only gives zero values. Both forms have identical unrelocated
text. Explicit zero grows setup .data from 60 to 68 and moves player .data#19 to #20.
File-static definitions emit real .bss. Setup then has width at height+4. The player palette aligns
to eight and shifts string COMDAT indices. Neither model proves historical COMMON allocation.
Two diagnostic WLINK orders with 71 unresolved names each place width at height−4 in c_common.
The primary requires height+0x424, with the palette at height+8. Both siblings reproduce all 61
target offsets and the counts per target (492 fields). Each disputed object has one site per image.
485c85/485c8f mirror dimensions, 487374 passes the palette to a callback. The builder writes a
different array. Withholding the sole consumer leaves no independent witness. Keep all three pending.
D39 covers OMF _BSS only. A COFF extension would need the full set of common requests, independent
resolution of competing definitions, WLINK allocation order and alignment, disjoint unbacked spans
and evidence outside each consumer. No COFF or D39 relaxation is proposed.

## Handoff

Full C copies are in `candidates/tables/`. [sources.patch](sources.patch) and tools.patch reproduced
the tested files byte for byte in private copies. Integrate both together with a fresh batch base
and [tus.json](tus.json), implication off. Coordinate removal of any duplicate storage providers
with the layout lane. Play and native builds were outside this lane.
Run `python -B research/tables/lane.py baseline` at repo root before staging. Under that same prefix
run `lane.py stable`, `tests.py`, `evidence.py`, `ownership.py`, `movie.py`, `replay.py`, then `package.py`.
[Checks](checks.json) show one variant per TU in 40 builds each and 85 tests passed. Two skips cover
optional scratch inventory and the forbidden publication subprocess. D34 reported the existing
movie header drift under D34c on both runs. No original or linked executable was run.
