# Matching task {lane}: {n} functions, exact bytes only

The project rebuilds the C source of a 1997 Windows game so that its original compiler (Watcom 11.0) produces the same bytes. You close functions that are nearly right.
A function counts only when it is byte-identical (tools/round.py prints DONE). Better but unequal bodies are only working material. Work from D:/Prog/mdk_recon with `python`.

Functions, in this order:
{funcs}

## Loop (keep your context small, that is where the tokens go)
1. `python tools/packet.py VA` once per function: best body, declarations, original PS1 locals, original code, differences, similar accepted functions, causes already tried, earlier notes. Do not read other docs or
   whole source files. Look up details with `python tools/like.py --at ADDRESS N` (accepted functions with the same instructions) or a narrow Select-String. `python tools/packet.py --type alien_data` prints a structure definition. rg is not installed.
2. Think: what did the original author write? Name the cause of the FIRST real instruction difference. Check too that the body does what the original does: a near body can hold a wrong or doubled statement that only
   imitates the registers. The PS1 locals are the author's own names and types, in declaration order, with their block number: a variable the author had and we lack (or the reverse) is a strong lead.
3. Write 5 to 30 complete bodies that test DIFFERENT causes into one file (separated by a line `=====`, first thing inside the braces a comment naming the cause), best with a small Python script that substitutes
   parts, and run `python tools/round.py VA FILE --lane {lane} --minutes 2 --jobs 3` in the same call. It scores all, searches spelling and statement order from the best two and prints what is left.
   Do not test spellings, casts or declaration orders by hand. The search does that.
4. A global read as a structure member or as a separate variable compiles differently, and the search cannot try that. `python tools/members.py TU NAME=VA build/lanes/{lane}/state/VA/best.c` probes it. To change declarations
   of the file, edit a full copy and pass it with `--context COPY.c`.
5. Use the result for the next round. After DONE: if the body came from the search, write the natural version and test it with `--minutes 0`. Then take the next function at once. Stop on a function after about 8 rounds, or
   when three rounds with different causes gave nothing, and write three lines into build/lanes/{lane}/REPORT.md: address and name, first difference, causes excluded, best idea left.
6. When every instruction is right and only [ebp-N] numbers differ, do not try declaration orders: a search over thousands of layouts of eight such functions gave none exact. The set of variables is wrong. Compare the
   original's slots with ours: which value has its own slot there and shares one here (or the reverse)? Then merge two variables into one, split one with two roles, turn single floats into a Point3D (or the reverse), or
   move one into the block that uses it.
7. Is part of the body made by a macro of ours? Write it out. The copies often differ a little, and the search cannot edit inside a macro.
8. Score 0 with "RELOC_NORMALIZED" means the bytes are right and a name is not proven yet. That is done for you: list the names and addresses in REPORT.md and take the next function.
Your session is trimmed automatically when it grows. That is safe: packet.py lists every cause already tried, so run it again when you lose the thread. About 12 tool calls per function: combine steps into one call.
No progress messages, no long listings.

What closed functions so far: removing our own temporaries, snapshots and gotos; one natural expression instead of several statements; reading a field or global again; one variable for two roles; float or double type of one
local; constants as double or float; independent stores in another order; duplicated arms; a global as a structure member (damp_loc, GAME_STATE in src/include/state.h); a local scope around a few statements.

## Rules
Valid, natural C that a game programmer would write: no undefined behaviour, no read of a local that was never set, no asm, no pragmas, no volatile, no dummy variables or statements, no byte arrays, no integers that hold
pointers. No change to headers, symbols or other functions. Names keep their meaning. Keep the line count of the file when it passes __LINE__. Write only inside build/lanes/{lane}. Never edit src/, config/, tools/, docs/, assets/. No commits, no
background processes. Run at most one round.py at a time.

Final answer: `STATUS: done | partial | blocked | failed`, then at most 12 lines: per function DONE or the remaining score and cause.
