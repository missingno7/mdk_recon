# alloc1 | Watcom allocation

| Function | Search score | Differing bytes | Full TU check | Candidate under candidates/alloc1/ |
|---|---:|---:|---|---|
| 0047070c write_palette_ | 12 to 0 | 0 / 420 | STRICT, 6 resolved, 14 peers kept | ready/0047070c.c |
| 00433b50 STREAM_init_ | 22 | 6 / 3168 | UNRESOLVED (DIFF), 29 peers kept | near/00433b50.c |
| 004174d0 calc_camera_ | 39 | 23 / 2584 | UNRESOLVED (DIFF), 56 peers kept | near/004174d0.c |

[results.json](results.json) gives hashes, gate issues, controls, missing.py and round.py counts. Scores are diagnostic.
B.confirm ran gate.rebuild on fresh full TU copies with the ledger peers protected. No claims were published.
stable.py gave one object variant each, 120 runs for palette and 12 each for the two diagnostic copies.
All scratch is under build/alloc1. The lane launcher redirected round.py state and compiler scratch here.
The pool adapter ran reorder serially and missing with up to three subprocesses. No more than four compiles ran together.

## Natural C and evidence

### write_palette_

- The original reserves 0x41c. The old 12 already had this size. Its bright bound at 4707d5/470875 and reloaded blue at 470854/470859 exchanged EBP-20 and EBP-10. Shorter bodies kept blue in a register.
- like.py at 470854 found palette_444, palette_555 and palette_565 among nine hits. Their channel additions and word conversions motivated separate channel and signed sum locals. Separate counters did not help.
- The TU changed during this lane. The original search context declared pack_color returning unsigned. The current accepted set_palette_range uses an unsigned short return and word channel copies. I kept those current declarations and that peer untouched.
- The ready body reads three unsigned short RGB locals after the unadjusted call. In the bright loop it writes the raw byte, forms and clamps the signed sum, then converts it back through a word channel before storing each palette byte. Packing reads the finished entries. Grouping and local names are inferred, as in set_palette_range.
- Controls on the final TU gave 27 with byte RGB locals, 50 with one raw word, and 15 with an int bright channel. Using a byte bright channel or storing the sum directly gave 647 and 412 bytes. The word copies recover the spill and both homes.
- members.py on the earlier plain TU gave 1181 to 1035, on current plain 1129 to 946. Neither the old best nor the final body improved. missing.py found 90 objects with the right bound and 11 with the right blue spill, disjoint in the older context.
- bsearch_min.py on fin/hit.c against now0.c confirmed STRICT. I rewrote the result with one counter, grouped declarations, and identical processing for all channels. round.py with this body in current src returned STRICT with no losses. Passing a whole TU starting with a comment to round.py initially confused its body parser. fin/check.json records the independent check of the actual ready file.

### STREAM_init_

- At 43431b the 80 percent LUT needs ECX for the scaled index and EAX for light_luts. These are reversed at +7cb, +7d3, +7d6 and +7db. The HIGHLOW field moves from 434327 to 434328. No accepted three-instruction match at 43431b.
- PS1 lut[9] and templut[1024] plus STORE_STREAM_CHANNEL gave 22 on current source. The diagnostic copy includes the best TU's named declarations for the actual targets. members.py retained 22 and changed plain 752 to 264.
- Of 707 objects, 51 recovered call three. A scoped step count and a separate blue weight with inline power150 depth fixed three but lost five and six (44). The blend split in shape10.c ties 22 with only call six wrong. Other forms recovered the LUTs but lost red multiply scheduling.
- Tested uniform weighted sums, byte and word inputs, bounded 16-bit products, output pointers and offsets, ramp copies, actor depth locals and layer counters. No improvement. reorder found no stack-only version among 524 stored. The short search stayed at 22.
- The gate resolves 295 references and leaves seven _colour_ramp fields unbound. The 00491ccc entry in config/symbols.json has label status. A correct instruction layout alone would still need binding evidence.

### calc_camera_

- First difference at 417622. Compiled versus required EBP offsets are upper -40/-30, negative pivot zero -30/-40, sinta -5c/-1c and zang -1c/-18 (hex). All 211 references resolve. The gate also reports an independent DIFF in a data-site peer. Kept the 119-newline body for later __LINE__ calls.
- like.py at 417622 gave four generic floating-point sequences including tfire_score. No shared camera helper emerged. members.py retained 39 and changed plain 11508 to 11086.
- Of 2423 objects, 45 recovered upper, 60 recovered the first sinta address and only two recovered zang. The upper-correct versions missed both angle homes.
- Tested PS1 zdiff, tmp and d2 splits, shared pitch and pivot storage, separate sine/cosine scopes, fall-angle and clamp expressions, magnitude scopes and nx/ny/nz dot products. Recomputing the lower bound tied 39, upper gave 45. A scoped startpos gave 1102.
- The full reorder scan spent its time allowance compiling 5946 versions and edits. Targeted runs solved nine and twelve structures, minimum four wrong homes. The two round starts stayed at 39 and 45.

## Mechanical diagnostics

- Broad generated orders, asymmetric product splits, synthetic member views and stack-model insertions/deletions are probes. The latter did not reduce camera below four. The early palette reorder runs left at least two wrong homes. Search logs are in state/, ro/, target/, again/ and missing/.
- The old floating/short palette seed and an unsigned-return hit with a redundant output word were discarded. A replay of the old context lost the newly accepted set_palette_range. Only the current word-return version was staged.
- The near copies are diagnostic starting points. Camera retains the inherited declaration order. The alternative sixth-call miss uses uneven product splits and was left in scratch.

## Semantic exclusions

- No altered resource names, pointer narrowing, changed LUT levels or extra reads in place of required source reloads were accepted. Narrowing a weighted product to a byte would truncate it. Only inputs, weights and already divided results fit a byte.
- Pitch splits that introduce extra floating-point rounding points and generated edits with unverified meaning were excluded from the result. No behavioral equivalence is claimed for either near miss.
