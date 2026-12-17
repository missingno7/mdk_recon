# 0042fb18 SAVE_ReadTravData_ - WRONG PROGRAM as stored

The packet Best and build/best match. One wrong external target in Best.
The src body is the right program. See derive.md for accesses and plain.txt
for the independent first body. Addresses are hexadecimal.

- 0042fb26-fbcd MORE, PLAY, initialization, version check and fields agree
  except 0042fbc1 writes 00490de0 (eventState). Best writes zm_eventState.v,
  a one-member probe from tools/members.py with no project binding. Even a
  correct instruction shape cannot justify that external. Restored eventState.
  Both time destinations really do read more.duration, skipping more.last_time_left.
- 0042fbce-fc40 DAMP and CAME agree. At 0043016a the missing percent in
  "found d", extra argument and continuation after show_error are original.
  sizeof(Camera) vs sizeof(camera) and assigning 1 vs 1.0f agree.
- 0042fc52-fe65 first arena pass and copies agree. The cached arena and
  recomputed allocation arguments distinguish two real accesses. Best was
  right about caching nverts and ntris. My first loop bounds reloaded them
  after calls. The original loads each once at 0042fd7f and 0042fde4.
  A single count suffices. Stepping via the restored links gives the same
  next nodes as the draft's saved pointers after ALIE and FAND copies.
- 0042fe6b-00430003 three BULL reads, ID and offset conversions, song
  clears, 16 palette entries and floor repairs agree.
- 00430004-008a second arena pass agrees. Used separate k and fan cursor.
  0043008c-010d three bullets agree. state and active alias offset zero.
  The draft's indexed loop gives the end-pointer test at 0043010b. My
  explicit pointer loop gave different code. 0043010f-0169 reload agrees.
  No further discrepancies or tricks found.

bsearch_try Best 120 (24 differing bytes), src 680 (244), first body 2884
(784), plain.c and exact.c 0 (0), size 1704/1704, same 100%.
F1 tried 192 variants. One count, separate fixup variables, restored-link
steps and indexed bullets reached 70. First difference 0042fffd, ESI/EDI.
F2 found five zeros in 60. Moving k initialization out of the loop was
unnecessary. Four loop forms tied within each declaration order (0, 70,
70, 25). F3 found seven zeros in 60. Used grouped declarations and normal
for loops. Restored the TU line count and rescored both final copies.
No remaining difference or apparent C limitation. Search result only.
The supervisor still needs the strict relocation and publication gate.

