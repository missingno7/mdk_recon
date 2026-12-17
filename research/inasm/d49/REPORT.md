# D49 proposal: six more original inline assembly routines in four functions (2026-12-17)

**Applied 2026-12-17 after the user approved D49. The routines are in `src/include/inasm_pc.h`, see docs/decisions.md. The text below is the proposal.**

Four functions that no C version ever came near (best 26% to 74% equal instructions for three of them, after 10 rounds) contain inline assembly in the original.

| Function | Bytes | Best C version (score) | With the routine (score, differing bytes) |
|---|---:|---:|---:|
| expand_video_pixels_ 0046fae0 | 128 | 847 | 0, 0 |
| showBitmap_ 0046fa3c | 164 | 705 (a wrong program), valid 986 | 0, 0 |
| present_indexed_frame_ 0046f6b8 | 488 | 1051 | 0, 0 |
| event_loop_ 00401cb8 | 1,548 | 378 | 0, 0 |

Scores are from tools/bsearch_try.py: every byte equal with relocation fields masked. Relocation targets and peers have not been proven by the gate, because the gate rightly refuses the files.

## Evidence that these places were assembly
1. **Instructions the compiler never produces.** `asmscan.py` compares every instruction shape of the 21 open functions with all accepted C functions except those of D45. In the three pixel functions, EBP is saved inside the body and used
   as a data pointer (`mov cx,[ebp+eax*2]`), and loop counters live at [esp] (`sub dword ptr [esp],4`, `dec dword ptr [esp]`): among the accepted functions only two of the third-party movie library (00487390, 00487970, another compiler) have anything like it. The compiler keeps EBP as frame pointer and addresses locals through it.
   No accepted function contains FNSTCW or FLDCW. WCC386 emits neither from C; it calls `_control87`.
2. **Fixed blocks with fixed registers.** The pixel code is the same in both loops of present_indexed_frame_ (0046f76a, 0046f83b), and the group of 14 instructions for four pixels is the same at 0046fa84 and 0046fafd. Arguments arrive in one order everywhere
   (EDI, ESI, then EAX/EBX/ECX), and only that order gives the original loads: dest before palette before the rest in two of the functions (12 of 24 permutations), dest, src, count, palette in the third (1 of 24).
3. **Same in the other builds.** MDK3DFX has the four pixel groups and both rows with the same registers. MDK95 and MDK3DFX have the same control word code (0040104a, 00401c7a).
4. **The surrounding C becomes exact at once**, which is what happened with D45. expand_video_pixels_ and showBitmap_ were exact on the first try with the right argument order, present_indexed_frame_ after 204 versions (declaration order only),
   event_loop_ when the FLDCW routine is declared to change EDX.
5. The PS1 symbols contain `required_FPU_round_and_precision`, a global short: the original name of the word that event_loop_ sets to 0F00h (`fp_mode` in our source, 004d1b54).

## Limits
- The original text is lost. Names, comments and the split into routines are ours: no Mac or PS1 symbol names these six. For the control word, three routines (store; load; store + OR 0C00h + load) are the simplest split that gives the code. The middle OR
  works on memory, where the compiler uses a register in every version tried, so it belongs to the assembly.
- `modify [edx]` on the load routine is a deduction: without it the constant 1 gets EDX instead of ECX. It may stand for an argument that the original passed.
- No other open function shows such instructions. This proposal is complete for the 17 others: their rare instructions are ordinary (a 16-bit structure copy, XOR of two floats as integers, pushes of new strings).

## What would change if approved
`src/include/inasm.h` gets the text of [inasm_additions.h.txt](inasm_additions.h.txt) and a new hash in `config/inline_routines.json`, which lists the six names and the four functions. AGENTS.md names twelve routines instead of six.
Every check of the gate stays. Sources: [winvideo.c.txt](winvideo.c.txt), [main.c.txt](main.c.txt).
