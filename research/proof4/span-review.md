# Separate review request for one exact full-span operation

D39 as published recognizes SOUND_Init_ at 00402b40 only. No new rule or witness is used in the replay. The following candidate keeps all the other checks intact. No general pattern matcher is proposed.

## SoundInit_ in src/share/winsound.c

The STRICT reader starts at 0046eeb0. The proposed exception is the following **interior** sequence, with the same argument convention and D37 member as the accepted example. These are locked primary bytes.

| VA | Bytes | Effect |
|---|---|---|
| 0046ef2b | bb00180000 | EBX = 0x1800, the entire fresh SEGDEF size |
| 0046ef30 | b800005800 | EAX = 00580000, HIGHLOW 0046ef31 for _sound_buffers at zero |
| 0046ef35 | 31d2 | EDX = 0 |
| 0046ef37 | e884a40000 | rel32 field 0046ef38, next 0046ef3c + a484 = 004793c0 |

Require these bytes, this specific consumer, the protected direct offset-zero field, exact base, size and the resolved call to D37 STRICT clib3r/memset. The count, destination and fill survive intact to the call. The covered interval is [00580000,00581800). Inspect the internal basic block and reject incoming control transfers that skip argument loads. This is a coverage observation on the path executing the call. Initialization need not run on every error or early return path.

After excluding each consumer, retain the above operation and an independent field from a third function. For alloc_sound_buffer_ 0046ec98 use dump_sound_buffers_ at field 0046ed63. For dump_sound_buffers_ 0046ed58, collect_sound_duplicates_ 0046edb8 and collect_finished_sounds_ 0046ee28 use alloc_sound_buffer_ at field 0046ecc4. All four have the BSS obligation alone (408 bytes total). **Do not discharge SoundInit_** using its own instruction sequence. See fields.csv, withheld.csv and placements.py. A separate supervisor review, decision and fresh protected replay would be needed. No byte, segment or object credit.

## Counterexamples and other observations

* STREAMER_InitStreamers_ 00439000 has bb008d0100 b874155000 31d2 e8a9030400 at 00439006. This is a matching 0x18d00-byte clear from 00501574 through 0051a274 exclusive. The order veto and single reader independently prevent credit.
* save_stereo_camera_ 00433940 and restore_stereo_camera_ 00433970 have reciprocal sequences at +6. The first is b9d4000000 beec385700 bf9cf75700 57 89c8 c1e902 f2a5 8ac8 80e103 f2a4. The second exchanges the immediate ESI and EDI addresses. ECX starts at 212, matching SEGDEF size, ESI and EDI refer to camera 005738ec and storage 0057f79c. The intended quotient is 53 dwords with no remaining bytes. The unusual F2 prefixes merit independent review before making a copy-semantics claim. Even a verified operation leaves no separate third reader.
* keys 00421b0f sets EDI to the base but computes split lengths by subtraction at 00421b29 and 00421b4c. No constant 33-byte transfer or independent reader. d3d_device 00472cea..00472cfb clears 80 of 84 bytes and also fails order.
* gfx_rle 0041630a and 00416323 clear portions of an allocation reached through the slot. Neither covers the four-byte pointer. col_lut 00408179 similarly clears a 40-byte node via ECX. A single ordinary pointer store cannot establish both endpoints under D39. mem has 62 qualifying sites yet all starts are zero. Do not equate array interiors with another PUBLIC.
* The screening window in span-scan.csv covers 12 instructions before through 17 after a decoded zero-target relocation and includes calls to the known memset and memcpy plus string copies and stores. Duplicates retain separate window origins. This is a bounded lead search. Indirect addressing, distant register flows and custom loops could escape it. No such inference is used to discharge a dependency.
