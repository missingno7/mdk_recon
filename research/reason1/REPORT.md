# 004709d8 set_palette_range_ (176 bytes)

## Original blocks (hex offsets and stack displacements)

- +00..10 Save EBP, ECX, ESI, EDI and reserve 0xc. Save EAX start at [EBP-14] and EDX count at [-10]. Move EBX source to ECX.
- +11..32 ESI = 4*start, EDX = 2*start, EDI = 0. Load EAX = palette_remap (581c28), add palette_rgb (581828) to ESI and EDX to EAX. Reload count into EDX and save the 16-bit table cursor at [-18]. Signed count <= 0 skips the loop only.
- +34..47 Clear EBX, EDX, EAX. Load BL, AL, DL from source offsets 2, 0, 1. Call [581e28] with zero-extended R, G, B in EAX, EDX, EBX.
- +48..67 Recover the remap cursor into EDX. Store AX there. Three ECX increments pair with three *new* byte loads at ECX-1, after the call and word store. Store red at ESI+2, advance ESI by four, then green at ESI-3 and blue at ESI-4. Reserved is untouched.
- +60..72 Increment EDI once. EBX = EDX+2. Reload count into EAX and save EBX at [-18]. Signed EDI < count repeats at +34.
- +74..97 If dirty_count is nonzero, set count = 256 and start = 0 in that order. Restore registers and return.
- +98..af Otherwise write original count and start in that order. Separate restore and return.

## Comparison

- like.py --at 004709d8 10 and --at 004709f0 4 gave no accepted sequence. The eight-instruction prefix has four generic peers.
- --at 00470a0c 6 found only store_palette_ (4702d0). Its loop at +30..6f agrees except for the stack locations. Its entry saves only count. The shorter EDX=base, EAX+=EAX setup also occurs in the open write_palette_ (47070c), which loads B,G,R and writes PALETTEENTRY as well as RGBQUAD.
- flush_palette_ (4708b0) reads dirty start and count separately, scaling the start by four. Both PC callers (419582/419dc0) pass 64, the arena color count and the arena palette.
- Mac update +35d4 and +4064 copy 3*count to +0xc0 in a full palette, then call MacSetLUT(0,256,base) followed by MacGetLUT. At +63ea0 MacSetLUT takes short,short,char*, indexes by 3*i and stores expanded channels into an eight-byte entry. Different storage and indexing from PC.
- PS1 PAL.CPP symbols in research/ps1/functions.json give Pal_Set(int,short*) and Pal_Alias(int,unsigned short*), with i, rgb and unsigned short Palette[256]. No corresponding three-argument function or PC cursor locals.

## Natural source alternatives (N)

- The packet's current build/best body scored 312. The counted loop agreed after alignment. At 4709f0 Watcom put the remap base in EDX and doubled EAX destructively, shortening setup by one byte and leaving a NOP before the dirty test.
- Separate bases, advancing two cursors, forming the two addresses in reverse order, a shared index and a guarded loop failed to fix that setup. The accepted store_palette loop alone in the current canonical source gives 697 here. Calling store_palette emits a call and a 68-byte function.
- The callback type matters. The word store after the call suggested checking the return width. stream_render.h already returns unsigned short for pack_color. The only two targets assigned by ddraw.c pack three byte channels into 565 or 555, with maxima 0xffff and 0x7fff. The arguments of both accepted packers are bytes. Making those arguments int loses both packers.
- With a 16-bit return and one byte reload variable, the score is 21. Every instruction matches except nine displacements cycling the three stack homes. reorder.solve confirmed three misplaced homes after reordering. A filtered spelling walk of 72,737 variants gave just one layout of the right instructions.
- Final reconstruction uses the two table cursors and increments as in store_palette. It stages the swapped outer components (red and blue) through one unsigned short and the middle component through another. As in palette_444 the intermediate colors are words. The copy preserves all eight bits, without applying the packer's masks. Each assignment reads the source once and supplies the next RGBQUAD store.
- This grouping is an inference. The PC stores establish the BGR positions and the two packers share the same five-bit outer channels. The exact local grouping and original source types cannot be read from the port symbols. Controls with one word, byte or int reloads, or any of the three stores direct instead, all miss. With the old callback declaration the final body returns to 312.
- wcctrace on the exact file reproduced 23/23 allocation decisions. In the 312 trace the channel and result have used full EAX before the scaled index is assigned. In the exact trace the channel and result use AX. For the index at IR 100..110 the reuse mask changes from 3f0003ff to 3e0003ff. EDX has already been used at full width and wins the tie. The later cursor calculation now gets EAX. This accounts for both LEAs and the MOV/ADD pair.
- The changed type affects the still-open write_palette_ (47070c). Its src score changes from 1181 to 1129, the mechanical 12 to 33 and struct1's natural 15 to 217. Giving its adjusted local word width or writing directly scores 605. No changes to that body.

## Mechanical steering (M), diagnostic only

- The compiler trace of a rejected old result revealed the difference between having used AX and having used EAX. missing.py found the two required LEAs and the base load among stored objects, but the base load was absent from every correct-sized frame in that survey.
- members.py on the src body moved 697 to 312 using grouped dirty fields. On the plain 312 and word 21 it gained nothing. No new data layout or storage was introduced.
- By varying the widths and scopes of the post-call reads, six of 744 spellings were exact. The first had an inner a for red, an outer b for green and blue. bsearch_min.py confirmed it, but this split is arbitrary. That body stays in build/reason1. Reloads through a common RGB struct, three independent word locals and snapshots for the call did not solve it.
- Rewrote the result with both word temporaries at function scope, paired outer channels and both pointer increments at the end. bsearch_min.py against the canonical body under the corrected declarations returned the rewritten body unchanged. round.py --minutes 0 confirmed it separately.

## Semantic changes (S), rejected

- The historical 206 reads unset values and alters source. A spelling search from 312 reached 293 by writing through *++remap, skipping the first slot. A diagnostic 329 with the desired address sequence reads a self-initialized float and writes red in the next entry instead of blue. None is a valid starting body.
- Do not install a narrow callback declaration alone against the old unsigned definitions. The three candidate files make the function types consistent across the known users.

## Lane verification and integration

- 004709d8 is STRICT in the scratch gate, 176/176 bytes with all eight references verified. No publication or ledger change. checks.json records fresh gate rows and the compared addresses.
- candidates/reason1/ready/004709d8.c is the full palette.c. Pair it with candidates/reason1/companion/ddraw.c and candidates/reason1/companion/stream_render.h for src/main/ddraw.c and src/include/stream_render.h. Only the matching prototypes change in those two files.
- stable.py produced a single object in 120 runs each. Palette 396ce1afa58b, ddraw bdf146b46c2a, stream be852cbd819f. The stream check used an identical copy of src/main/stream.c beside the proposed header. Gate retained 13, 7 and 29 accepted peers respectively.
- experiments.csv records the round labels and controls. Blank score means rejected. causes, s2 and s3 use the original callback. s4, s5 and final use the word result. Counts per exploratory round were 22, 16, 18, 25 and 23. The 13,856-variant spelling run produced the rejected 293.
- Recheck from the repository root with PYTHONDONTWRITEBYTECODE=1 and PYTHONPATH set to the absolute build/reason1 and tools directories, separated by the Windows path separator. build/reason1/sitecustomize.py redirects compiler scratch, retaining the pinned 42-character path. lane.py redirects round.py state to build/reason1. checks.py replays all three full-file gate checks.
- One early reginv.py invocation launched wcctrace.py with its default temporary output directory under build/wt1. That temporary directory was automatically removed. Compiler work directories were under build/reason1/cc. Later direct trace runs specified --scratch build/reason1.
