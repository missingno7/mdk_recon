# r10mix structural pass

All 13 functions are UNRESOLVED. Three full TUs are in ready/. None passed STRICT.
Scores below compare the supplied best, current src and the indicated diagnostic run of bsearch_try. Lower is better.
Old leads can rescore differently. A trial or earlier lead in the last column is evidence only. Only ready rows are new submissions.

| VA | Function | Supplied | src | Diagnostic result |
|---|---|---:|---:|---|
| 0040e770 | draw_tri | 252 | 252 | 252 retained |
| 0042aa30 | optperf_draw (performance_grid) | — | 2217 | 1060 r8mis → 1053 grid7 |
| 00478be8 | muse_draw_arena | 387 | 904 | 751 ready |
| 00420830 | draw_hud | 291 | 1847 | 432 ready |
| 00475b4c | sky_draw | 208 | 262 | 262 retained |
| 0040e018 | DRAW_objects_nosort | 296 | 512 | 512 obj0 |
| 0043a58c | profile_display | 683 | 4369 | 2588 bars0 |
| 0046f6b8 | present_indexed_frame | 966 | 1296 | 1034 earlier row macro |
| 0043daf4 | trun_pickup | 265 | 387 | 325 earlier S1 |
| 0046f460 | move_video_view | 353 | 1183 | 1118 r8mis → 1047 ready |
| 0043eb48 | Alien2AlienBBoxHit | 183 | 410 | 410 earlier S1 |
| 0042e654 | read_config | 155 | 187 | 187 retained |
| 004709d8 | set_palette_range | 206 | 697 | 374 r8nea3 → 358 packed3 |

## Instruction evidence and open differences

### 0040e770 draw_tri
The three Point3D2D and three TexUV pointers in the matrix fit the repeated clipping passes.
Only 36 bytes differ in 3880, all at +9ff through +a23. After TEST BL,1 at 40f160 the top pass
forms the point and UV bank offsets with strides 240 and 80 via shift, subtraction and LEA.
Both strides and the other clip passes are present. Only address formation differs.

### 0042aa30 optperf_draw
The Mac name and current TU agree. The angle offsets 120 and 240 use doubles. The alternating sine and cosine
products use single constants. The r8mis object matches all 24 bytes at 4953fc (80, 50, 48.333332, 18.25, 34.166668, 219.125).
42ab74 keeps the X product live across vertices. X stores at 42ab8f before the Y multiply at 42ab98.
42ac77–42aca4 passes three 24-byte vertices and UVs at frame offsets -b8, -c0 and -b0 in argument order.
The first U and third V are 254. The remaining four values are 1. The Z stores share a value.
Separate vertices and grouped UVs gave 827/824 bytes. The reuse of 1 in MOVs feeding XOR at 42ab4c–64 still differs.
Sine/cosine arrays scored at least 1208. Repeating the Y expression scored 2137. No structural gain over r8mis.

### 00478be8 muse_draw_arena
The ready TU tests the assignment to arena->tfvertbase directly, restoring the allocation guard and loop entry
at 478bff–478c2f. The saved lead rescored 407 but projects an uninitialized position and narrows the count.
478d1c loads depth from 5739e0 via FLD/FSTP. Three MOVSDs copy the position before raising Z and projecting at 478d3e.
The new TU preserves this dependency and the signed dword count at 479024. Watcom still copies early and uses MOV for depth.
479015–17 masks then compares memory directly. A cached operand remains. A double cast scored 791 and a parts local 801.
Dry run measured 1398/1396 bytes and flagged an independent data-site peer difference. The diagnostic measured 1400/1396.

### 00420830 draw_hud
The ready TU uses the stereo globals at 574314 and 490018 for the 4208bb and 420aea tests and damp_snipergo
at 573a64 for 420957. It uses the PS1 range and r2 locals for the bullet loop. Double 1.0 minus zoom gives
FLD [57391c], FLD1, FSUBRP at 420971 with the qword multiplier and low clamp intact. The saved lead subtracts from memory.
Timer height and Y accesses still move around 420911–23. Splitting the computation scored 430 but added a store.
Dry run found a byte difference at +6e, HIGHLOW differences at 42090f, 420912, 420939 and 420941,
and an independent data-site peer difference. Diagnostic size was 928/928.

### 00475b4c sky_draw
475cfa masks the bottom color and doubles its index for a word at 581c28. The top reads 5991f0 at 475e7f,
masks to 255 and loads a word with scale 2 at 475e97. Both fills are present. The top scale is a separate operation.
38 bytes differ with diagnostic size 1143/1141. No missing branch or palette access found.

### 0040e018 DRAW_objects_nosort
Three IMULs by 0x18 at 40e102, 40e10b and 40e11f index projected vertices. The release at 40e210–16
uses count [obj+c] and base [obj+1c]. The 288 rerun loses a stride through an integer cast and passes the count twice.
A shared typed base tied src at 556/556 bytes. The correct argument pair and all strides are already present in src.

### 0043a58c profile_display
TIMER_Draw has three int parameters. 43a5c7 uses an unsigned start-cycle test. Both unsigned cycle values
reach FILD via qwords for the scale by 512 and division. The pitch halves with SAR.
43a714–39 advances cycles by 4, color by 2, name by 16 and index by 1. 43a68a indexes 581c2a.
43a749 reloads remap[0] for the remainder. The saved lead loses that reload and narrows the dword width.
A name cursor alone did little. Separate widths and an 8-row advance gave 600/585 bytes and still used
a walking palette pointer. Left the existing two column loops and cycle reader alone.

### 0046f6b8 present_indexed_frame
46f759 and 46f82a start paired conversions with an immediate palette base and count 640. Each uses two byte
loads, two word lookups and two word stores with SUB 2 and JAE at 46f78b and 46f85c.
The earlier REMAP_ROW compiles to walking pointers, 508/488 bytes. Possible original inline assembly remains
unconfirmed and outside D45. No replacement attempted.

### 0043daf4 trun_pickup
The PS1 xdiff and ydiff calculations at 43dc97–43dd43 differ in storage. Byte operations OR 2 at 43dd2c,
AND f7 at 43dddb and OR 8 at 43de32 are present, as are the dword animation, word frame resets at
43ddd2 and 43de4d and sound call at 43de56. S1 introduces a float temporary for a double product,
risking early rounding. No missing state transition found.

### 0046f460 move_video_view
46f4ff reads the previous top then current top. The second arm at 46f5e1 saves the previous value,
reloads video_top and uses signed JGE. The ready TU uses a full-width previous local there.
The 353 lead narrows bottom and introduces a double. Precomputing the right edge scored 2369.
The original jumps from 46f618 to the shared Blt setup at 46f546. The new TU still duplicates the call.
Dry run and diagnostic both measured 472/468 bytes.

### 0043eb48 Alien2AlienBBoxHit
43ede4 onward sets the return flag, ORs status with 16 at 43edff, optionally writes the hit at 43ee12
and tests contact 2 at 43ee14. These agree with src and the PS1 ret and hital roles.
The appended diagnostic shares an epilogue with 43d7b5 instead of emitting the tail at 43ee8d.
An in-place dry run of src reports its first byte difference at +29d. No missing exit established.

### 0042e654 read_config
Only 11 bytes differ. The scanner compares bytes at 42e760 and 42e768. The '-' test at 42e775
follows a scan to '=' in the original too. Keep this behavior. The saved short cast makes a word comparison.
Explicit signed and unsigned byte delimiters scored 209. Remaining differences are byte register choices.

### 004709d8 set_palette_range
4709f0 doubles the starting index with LEA. 470a0c–17 reads RGB bytes at +2, +0 and +1 for pack_color
and the source advances by three. Earlier mechanical leads use an uninitialized cursor or add a source read.
A separate cursor gave 176/176 bytes with the same mapping as r8nea3. ADD versus LEA, byte load order
and padding remain. No structural gain over the earlier ready TU.

## Cross-checks

Capsules, original listings o0–o12, diagnostics, trial TUs and attempts.jsonl are in build/r10mix/.
Unique 12-byte windows sampled every five bytes support common code in MDK95 and MDK3DFX.
The strongest aligned groups had 146 windows each for the bbox test, 100/101 for object drawing and 90/88 for pickup.
Triangle clipping had 495 in 3DFX and split offsets in MDK95. The grid and timer had 64 and 56 in 3DFX only.
Sky and move had no such anchors. Frame and palette had at most two per image. These counts establish no boundaries.
No D45 sequence was identified. Check width, initialization and argument identity before reusing a lower score.
The last search report check showed only the previous 387, 291 and 353 states for the three queued VAs.
