# r9mix | structural second pass

All 12 targets remain UNRESOLVED. Six independent full TUs are in `ready/`. No hit or STRICT claim. The two winvideo files share one macro definition. Keep only one definition when integrating.

## Measurements

Lower scores are better. Initial means the lowest applicable search state rescored with the current target-aware scorer, or src when no search state existed. The suffix identifies the initial search directory. After is the ready file's score, or the unchanged initial score when no structural gain warranted a new seed. Lengths are scorer bytes after / oracle. Search is a snapshot, separate from the valid C. A dash means no new r9mix result observed.

| VA | Function | src | Initial | After | Bytes | Ready | New search |
|---|---|---:|---:|---:|---:|---|---|
| 0043731c | STREAM_DrawClippedTri_ | 64775* | 28698 a437ea | 49787 | 5856/5972 | yes | 29938 4bced1, invalid |
| 0046fae0 | expand_video_pixels_ | 1271 | 1271 src | 1173 | 148/128 | yes | 768 258c33, invalid |
| 0046fa3c | showBitmap_ | 1176 | 1176 src | 944 | 176/164 | yes | 707 fd1080, invalid |
| 0046f6b8 | present_indexed_frame_ | 1208 | 966 2f72fd | 966 | 508/488 | no | - |
| 0043a58c | profile_display_ | 4361 | 935 db6adc | 4410 | 584/585 | yes | 09cd41 started |
| 00433b50 | STREAM_init_ | 752 | 675 s1 | 376 | 3176/3168 | yes | 352 d973eb |
| 00401cb8 | event_loop_ | 776 | 449 b621e8 | 449 | 1548/1548 | no | - |
| 004352ac | STREAM_action_ | 4015 | 438 456323 | 1416 | 1656/1664 | yes | a0fe31 started |
| 0046f460 | move_video_view_ | 1143 | 333 09ab6b | 333 | 464/468 | no | - |
| 00438bfc | STREAM_DrawBG_ | 2441 | 243 8f9acf | 243 | 852/852 | no | - |
| 0043c258 | tpath_alien_ | 13063 | 150 fdef86 | 150 | 1340/1340 | no | - |
| 0043d224 | destroy_alien0_ | 2177 | 138 0c0b4a | 138 | 1100/1100 | no | - |

* The triangle src score reflects a 476-byte appended test body after the clipping macros were undefined. It cannot measure the real src function. The candidate keeps those macros in scope for the scorer. Older stored scores include 703 for init, 441 for event and 414 for action. Action 1242fd rescored at 482 and tpath e674ea at 544.

[regions.tsv](regions.tsv) lists all 719 nonaligned regions from bsearch_try for the starting files and the six new files. Each row gives the start VA, instruction counts, register/slot or branch-only differences where recognizable, otherwise the area discussed below, and both instruction streams (40 instructions per side at most). Addresses in those listings can be relocation placeholders. Paired reference checks in `build/r9mix/*.refs` compare absolute operands, sizes and direct calls after applying known bindings. Unbound references remain unproven. The raw starts, listings, alternatives, diffs and dry reports are under `build/r9mix/` with indices 0 through 11 in assignment order.

## Findings by function

### 0043731c STREAM_DrawClippedTri_

The initial short flags discard high bits. 004373b0-bc ORs three dwords at +14h and branches on zero. 004389f6 tests all of EBX. Plane selection tests low bits, but this does not justify a narrow accumulator. Kept int count too (dword compares against three at 00437e5d, 00438287, 00438647, 004389e8). Retained the separate output side, three near edges, two edges per remaining plane including the closing edge, explicit polygon path at 00438a3c and triangle paths at 004374fe and 00438a61.

00438733-3f and 004388c3-cf subtract Y before Z then add for mask 2. Corrected both through CLIP_EDGE. Multiplying t by the delta in that order restores the shared x87 expression around 00437b6e, 00437d44, 00437f9b and 00438167. All 44 channel conversions call 004797c0 and all 11 projection sites remain. No inline conversion through 004d3a38 here. Submitters at 00471c20 and 004721b0 lack bindings.

Remaining x87 difference after ignoring locations is a memory FADD for Y in place of FLD and FADDP at 00437fb2-b7. Integer differences are widespread in edge copying, flag tests, counter updates and spills (frame 2e8h vs 2d0h). Separate dx/dy locals lost subtractions and scored 58123. Moving flag/count updates and making flags unsigned did not solve this. Search tried short count, then short flags and testing flags before initialization. Rejected these. The larger score is the cost of retaining the tested widths and arithmetic.

### 0046fa3c showBitmap_ and 0046fae0 expand_video_pixels_

0046fa84 and 0046fafd start the same four-pixel operation. Read two bytes, fetch two palette words, read the next two bytes, store the first pair, then fetch and store the second pair. EXPAND_FOUR preserves that source and palette access order. Fetching all four words before any store would change behavior if palette and output overlap. Both routines push EBP a second time and use it for the 00581c28 palette. Their counters live on ESP. This looks like a shared inline assembly block. Ordinary C still has frame spills and four or five absolute word accesses instead of one palette address. No assembly supplied.

For showBitmap, 0046fa61-67 doubles the halved pitch and subtracts 1200 bytes. The two DEC/JNE loops at 0046fab8 and 0046fac1 run 150 groups by 360 rows. Kept separate counters and byte skip. Byte index locals scored 957. Search 707 uses dest before assigning frame and merges both counters with skip.

For expand, 0046faf7 SUB/JB and 0046fb31 SUB/JAE handle unsigned groups. ADD 4/JE and DEC/JNE handle zero to three remaining bytes. The C uses a guarded group loop and guarded tail. Watcom still compares instead of branching on borrow and restoring the count. Explicit wrapping scored 1786. Byte indices scored 1100 but added masks and grew to 152 bytes. Search 768 reads uninitialized locals, truncates count and preincrements the tail pointers.

### 0046f6b8 present_indexed_frame_

Both surfaces already have the descending two-pixel REMAP_ROW and the lock failure exits. 0046f759 and 0046f82a load the palette base once each. 0046f769-8b and 0046f83a-5c use a single index, two byte reads, two word lookups and two word stores with SUB 2/JAE. C strength-reduces the loop to pointer updates and uses four absolute palette references. Signed countdown (1678), unsigned bounded (1137), and subtract-before-bound (1255) retained extra updates or comparisons. No better structure.

### 0043a58c profile_display_

The low score relies on an uninitialized index, conflating the color and counter, integer division after premature truncation and a missing palette reload. Restored int pitch for lockFrame, separate total, color and index, and a pointer to 16-byte names. 0043a601 initializes 0057f8b0, 0043a62a indexes 0057fab0, 0043a68a zero-extends the word at 00581c2a plus offset, and 0043a714-39 advances 4/2/16 plus a separate index to 32. Two unsigned-value qword FILDs at 0043a63a/64e precede FDIVP and the 004797c0 conversion. 0043a749 reloads color zero for the unused width.

The new file preserves those strides, conversions and bound targets. It still carries an absolute palette pointer plus two, folds the mask load into TEST and the cycles load into ADD, and spills differently. Explicit cycle/color pointers scored 4108/4088, short color 4282 lost zero extension, a running mask 1996 lost SHL by CL. read_cycles_ twice and draw_small_ remain unbound. The isolated test includes three bytes of alignment beyond the actual 581-byte gate extent.

### 00433b50 STREAM_init_

Kept a single Gunter pointer after the transform as at 00434574. Removed the artificial double for rand() & 63 and the shared integer -1. 004344ab-be stores word -1, float -1 and word -1. 004345bd-d3 reads the flags byte, sets bit 8 and stores animation +114h and flags +148h. LUT byte products and shifts at 0043420f-1d and 0043431b onward have the required operands. Opcode counts agree.

Remaining problem is reuse of 3f800000h from 00434406/444c at scale stores 00434499, 00434579 and 00434750. The last two use immediate stores in C. The 00520874 animation load at 0043457c comes late. Explicit animation and flags temporaries scored 984 and 1031. Shared search reached 352 by placing the animation assignment before velocity initialization. The extent is still 3176. This is a statement-order lead only. Some LUT, stereo and detail references remain unbound.

### 004352ac STREAM_action_

The initial seed copies vpn before the clone. Retail copies matrix, position at 00435368-6a, vpn +4ch, vpnz +13ch, then tilt +54h using FLD/FSTP at 0043538c/96. Local Kurt during the copy, a byte palette intensity after int conversion, and the explicit target.x sum preserve those and the dword float pairs for frameno +dch and framespd +e0h at 004353fa and 00435430-3d. The alternate 1242fd used a qword frame store. Moving Kurt's lifetime past memcpy lost both float pairs. Simpler variants lost one.

Remaining differences include the timing of pointer reloads, palette temporaries and the fade subtraction. 004354ae-b4 loads 00520860 then subtracts 00491e24. C reverses the load and uses FSUBR for the same value. An explicit subtraction and a fade temporary did not correct it. Frame counter, camera and stereo helpers still need bindings.

### 00401cb8 event_loop_

All five alignment regions are in 00401cc6-00401d1d. Retail uses two FNSTCW/FLDCW pairs through 004d3a3c with masks 0f00h and 0c00h and a word store to 004d1b54. The C uses _control87 calls. Left this inline x87 decision untouched. The search also moves a setter past state initialization. Later dispatch aligns with relocation fields masked. Several menu, pause, saved-frame and mode references remain unbound. The call at 0040204e goes to 0046f6b8. Reconcile copy_saved_frame_ with present_indexed_frame_ before binding.

### 0046f460 move_video_view_

The best file narrows bottom and inserts MOVSX. 0046f4ff-510 compares previous top at 004922a8 with current top at 004922a0 as signed dwords. 0046f5e1-eb retains previous top and reloads current top for JGE. The candidate instead reloads previous top. 0046f5f1-618 stores min_left, right, bottom and previous top minus one, sharing the Blt tail at 0046f546. Local old/new top (1297/1229) and assignment to rect.top (776, correct extent) merged the compare or duplicated the indirect call. No valid replacement restored both reload and shared tail.

### 00438bfc STREAM_DrawBG_

Only 00438f08-40 differs. The final rectangle, 360 constant, 01000000h flag, surface and indirect Blt are present with different store/push order. The best's double bottom temporary and subtraction of known-zero scroll X are unnecessary. Natural common right-edge arithmetic scored 645 and introduced a difference near 00438e55. Using dest.top or scroll X as the zero source left did not help. No missing wrap branch or copy found. Many scroll globals remain unbound.

### 0043c258 tpath_alien_

All 28 resolved references agree in order and all 28 regions concern frame offsets. The sign-specific pause and wrap logic near 0043c2ef and 0043c34b and 0043c672 onward, sine/cosine offsets near 0043c42c-45a, movement threshold at 0043c476-499 and repeated speed adjustment after 0043c50d are already represented. No structural edit or slot tuning.

### 0043d224 destroy_alien0_

At 0043d360-6b the original stores the link at +84h, global 00573c6c and byte ffh at +9. The best emits byte, global, link. Other regions only swap local offsets 38h/40h. The existing seed correctly omits src's else-zero for vpnz. 0043d665 branches to 0043d452 or jumps past the store to 0043d466. The hidden-object test is already inside the matching-name branch. The debris head and commander delay still need bindings. No new structural change.

## Verification and handoff

For each ready file I generated the pubmk manifest and passed its placement, reviewed placement and imply settings to the single-file promote dry run with the actual candidate and original TU name. I did not run --batch. It selects gate.tu_path(tu) under src and has no candidate path option. All six dry runs were sequential. No publication or changes to accepted state.

| Candidate | Gate extent / oracle | Existing STRICT peers retained |
|---|---:|---:|
| 0043a58c | 581/585 | 8/8 |
| 0046fa3c | 176/164 | 6/6 |
| 0046fae0 | 148/128 | 6/6 |
| 00433b50 | 3176/3168 | 22/22 |
| 004352ac | 1656/1664 | 22/22 |
| 0043731c | 5856/5972 | 22/22 |

Only the requested target in each placement set returned DIFF. Timer and stream also report "independent DIFF in data-site peer". See the individual `build/r9mix/<va>.dry.json` reports. The peer totals repeat across candidates from the same TU. No target is claimed as STRICT, RELOC_NORMALIZED or EQUIVALENT.
