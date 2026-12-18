# check_connect_ at 0041c550, 3444 bytes | UNRESOLVED

The closest diagnostic scores 208 and is unsuitable for adoption. The supported source in
`candidates/reason3/0041c550.c` scores 862 with the correct 0xa4 frame. No exact hit or ready file.
[stack.csv](stack.csv) lists every local access by VA for the oracle and three compiled bodies.
[comparison.json](comparison.json) records the source hashes, frame sizes, return registers and scores.

## Frame from original instructions

- 0041c550 saves EBP then ECX, ESI and EDI at -04, -08 and -0c. 0041c556 subtracts 0xa4 from ESP.
  The bottom is EBP-0xb0. ESI holds signed nhot, EDX hot, ECX start and EBX end.
  EDI carries type 6 into the param comparison at +612. EAX holds param until the selected arm.
- Each of 18 spans has two XORs. Each XOR stores one endpoint predicate as a dword on both paths
  and reads it back against the other predicate in EDI or EAX. All 36 addresses from -10 through
  -9c are distinct. No two boundaries or arms share one. Some upper XORs have duplicated read sites.
  On three upper false paths (+119, +19a, +299), EDI already holds zero from the failed lower XOR.
- Each entry below gives lower then upper bound. S denotes start spilled and E denotes end spilled.
  Numbers are hex distances below EBP. The order follows the short-circuit evaluation.

| param | first span | second span | third span | id multiply |
|---|---|---|---|---|
| 0 | Z S28 E88 | Y S24 E60 | | EAX |
| 1 | Z S4c E2c | Y S40 S34 | | EAX |
| 2 | Z S20 S3c | X S38 S44 | | EDX |
| 3 | Z E48 E50 | X E80 S18 | | EAX |
| 6 | X S5c S6c | Y E64 E54 | | EAX |
| 7 | X E14 S30 | Y E98 E90 | | EDX |
| 5 | Z E1c S10 | X S70 S68 | Y S78 S74 | EDX |
| else | Z S9c S94 | X S8c S84 | Y E58 S7c | EDX |

- Param 6 stores min.z minus 0.5 once as a double at -b0 (+655) and reuses it at +65e and +670.
  Param 7 has its own double at -a8 (+7ce, +7d7 and +7e9). All 18 additions of -5 are single precision.
  That accounts for 144 + 16 bytes. No instruction addresses the remaining dword at -a0.
- Both diagonals keep the arithmetic on x87. The complete result is X*H - Y*W for X,Y relative to
  the minimum and W,H the box extents. They form Y*W first and reject nonpositive for 5 and
  nonnegative for the fallback on ordered inputs. No separate end-Y difference is stored.

## Natural source and platform evidence

- PS1 functions.json gives hot, nhot and a four-byte flixed nz at outer scope. Resident SYM address
  80019454 falls in the preceding function. SCPS_100.52 at 800194b0 fits the 216-byte frame,
  the 4800-byte extent through the return delay slot, hotlist/count offsets, type and branch sequence.
  Under this local correspondence, the two stores at 8001a3e4 and 8001a728 to 0(SP) are both
  complete determinants. This is the location predicted for nz by the SYM offset of -216.
- Mac update +7090 loads the same fields. +7958/+795c and +7b08/+7b0c form Y*W then X*H - Y*W
  with fmuls/fmsubs. Both Mac and PC have zero calls. These support the same formula in both arms.
- The candidate uses the span macros, one shared float nz, the PS1 names and two full expressions.
  Watcom 11 base tracing of this expanded formula assigns float t7 to -a0 even though the final code
  never touches it. This supports a compiler reservation for nz, with no added storage in source.
  The first changed jump is at 0041c588. At 0041c68f and 0041c834, the compiler spills end Y
  instead of start Y. The four displaced flags are 0 Y low, 1 Y high, 2 Z high and 2 X low.
  At 0041cef8 it scales the id into EAX instead of EDX. The candidate is 3451 bytes.
- Nested spans, the PS1 declaration order and while with a shared advance all tied 862.
  The positive type guard gave 2216. Explicit Y flag assignments gave at best 2760 before search.
  Named double thresholds gave at best 3488. Local XY vectors or a pair of products enlarged the frame.
  Static helpers left calls. Explicit inline span and crossing helpers eliminated calls but changed the blocks.
  The best inline diagonal helper tested scored 2928. Neither members.py probe offered a global regrouping.

## Mechanical diagnostics

- Replaying the 342 draft gives 3455 bytes with 0xa8 reserved. The earlier a7/s0 trace assigns the
  fallback float t167 to -58 and t7 to -a4. Neither is accessed. Eighteen flags and both doubles
  shift by four bytes. Moving -80 to -84 widens the encoding. This asymmetry lacks platform support.
- Reusing arena only on the param 7 success scored 336 with 33 wrong flag offsets. Discarded.
- In build/reason3/diag208.c a single fallback low Z comparison assigns end.z to nz before testing it.
  This isolates a register allocation effect. tools/wcctrace.py shows 147 first-pass conflicts in
  base.we versus 148 in diag208.we. The latter adds t7 at zero-based index 54 with savings 1501.
  All flag addresses, endpoints, threshold slots and eight index registers then agree. The first
  jump displacement differs at 0041d0af. Instead of the direct compare at 0041d12c, the compiler
  loads end.z at 0041d126, stores it to -a0 at 0041d12f and compares that slot at 0041d135.
  This costs 12 bytes. The extra assignment has no source evidence and is excluded from the candidate.
- Assigning the computed low boundary there instead removes that store but scores 5568. The 148
  weights have the same counts, yet the order of the tied predicates changes. The remaining problem
  is reproducing both the temporary order and the spill choices without a third use of nz.

## Semantic changes rejected

- The 312 lead shortens param for the 7 test. The 320 search result narrows param to unsigned char
  for 5, accepting 261. The 1512 search result overwrites the live loop count with a Y predicate.
  None can be used. No new semantic change is proposed.

## Checks

Four round.py runs searched 8370 variants. missing.py covered all 1136 sites across 1118 objects.
reorder.py found zero structures with only home differences among 577 stored versions. The lane
launcher redirected scratch and round state, using serial maps for missing and reorder.
Full TU replay of the natural candidate gave DIFF with all 56 accepted peers retained. The 28
references agree in order by named target or literal value. All __LINE__ locations are preserved.
stable.py produced one segment-data hash (e49a9a6520a0) in 120 runs with four jobs.
