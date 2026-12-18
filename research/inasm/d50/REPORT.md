# D50 investigation, PC timer and processor detection

**Verdict** All three look like Watcom C calling inline register helpers. Six proposed helpers cover 17 expansions.
The evidence favors `#pragma aux` over statement `_asm` or standalone assembler. Names, types, source boundaries and lists are deductions.
[Header](inasm_cpu.h) and scratch units [timer.c](timer.c), [processor.c](processor.c) are proposals only.

## Scratch proof against MDKD3D

| Public | VA | Bytes | tools/compare.py result |
|---|---|---:|---|
| timer_now_ | 0043a4bc | 40 | STRICT, including three bytes of owned alignment |
| processor_type_ | 0042db70 | 288 | STRICT, both cyrix_type_ references depend on its placement |
| cyrix_type_ | 0042dc90 | 457 | STRICT, no fixups |

- Three fresh builds per unit, identical CODE each time. All ten timer functions (1717 bytes) and both processor functions (745 bytes) compare STRICT.
  The original timer draft gave 36 bytes for timer_now_. Each of the other nine had the same VA, extent, resolved sites and STRICT result before and after.
  No other processor peer exists. This is a scratch comparison, with no change to the inline policy or acceptance state.
- 0043a4c1 resolves to confirmed cpu_type 005742f0 (startup stores processor_type's result at 004027d1).
  With RDTSC in place, the old processor_flags name left this RELOC_NORMALIZED. The processor unit resolves the three vendor strings at 00495934/44/54
  via object data and three confirmed _stricmp calls to 004793e0. The comparator labels cyrix_type_ provisional.
  Independent original calls at 0042dbca and 0042dc11 both target 0042dc90. The two publics are 288 bytes apart in the object,
  and --find gives just one hit apiece at the supplied VAs. The final comparison resolves every field after the masked search.
- From the root, `python -B build/inasm50/verify.py` runs the baseline, rebuilds and checks both files, writing receipts in that lane.
  It directs cc.py's temporary directories into the lane at the required 42-character length. Only scratch allocation is redirected.
  WCC386 11.0, project default `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`, presented as main/timer.c and main/processor.c.
  The equivalent wrapper arguments for each NAME (timer or processor) are
  `--as main/NAME.c research/inasm/d50/NAME.c -fo=build/inasm50/NAME.obj`.
  To check the objects again use `python -B tools/compare.py build/inasm50/timer.obj --tu src/main/timer.c`
  and `python -B tools/compare.py build/inasm50/processor.obj --tu src/main/processor.c --find`.

## Where C stops

Below, "no C" means no ordinary WC11 operation or known supplied intrinsic under this profile. A finite census cannot rule out every compiler trick.
The flag operations are significant for their operands and context. CLI, IN, OUT and SAHF alone would be poor evidence.

- **timer_now_** Only 0043a4d9 RDTSC requires assembly. C emits the EBP frame, EDX save, load, clearing AH for the mask,
  unsigned 5..15 checks, zero fallback, both epilogues and alignment. No calls. The upper vendor bits survive the mask.
- **processor_type_** No C mechanism found for reading and restoring EFLAGS.ID (PUSHFD 0042db7b and 0042db86, POPFD 0042db85 and 0042db89),
  observing status after integer division (SAHF 0042dba3 from cleared AX, DIV BL 0042dbac, LAHF 0042dbae),
  or CPUID 0042dbe2 and 0042dc23. SAHF also occurs in compiled floating comparisons after FNSTSW AX, e.g. 00403451.
  A division in C does not expose its flags. The register moves, masks, comparisons and SETNE CL 0042db99 / SETE CL 0042dbb4
  are attributed to the probes by the paired patterns and controls below, without claiming that every opcode is impossible in C.
  Helper spans, end exclusive, are 0042db7b..0042db9c, 0042dba0..0042dbb7, 0042dbe0..0042dbef and 0042dc21..0042dc30.
  C emits the EBP frame, five saves, 24-byte allocation, both TEST ECX branches, default 4, two local calls and returns,
  CPUID argument setup, vendor termination, three string comparisons, family extraction, feature flags and all result handling.
- **cyrix_type_** No C equivalent found for the 16-bit PUSHF/POPF transactions with immediate ports. Every address below has prefix 0042.
  Each row lists one expansion, with the instruction at each column. Writes also move BL to AL between the two OUTs.

| Access | PUSHF | CLI | OUT 22h | IN or OUT 23h | POPF |
|---|---|---|---|---|---|
| read CCR2 | dc9c | dc9e | dc9f | dca1 | dca3 |
| write CCR2 | dcb1 | dcb3 | dcb4 | dcb8 | dcba |
| read CCR0 | dcc0 | dcc2 | dcc3 | dcc5 | dcc7 |
| read CCR2 | dccd | dccf | dcd0 | dcd2 | dcd4 |
| restore CCR2 | dce4 | dce6 | dce7 | dceb | dced |
| read CCR3 | dcf1 | dcf3 | dcf4 | dcf6 | dcf8 |
| write CCR3 | dd06 | dd08 | dd09 | dd0d | dd0f |
| read CCR0 | dd13 | dd15 | dd16 | dd18 | dd1a |
| read CCR3 | dd1e | dd20 | dd21 | dd23 | dd25 |
| restore CCR3 | dd35 | dd37 | dd38 | dd3c | dd3e |
| read DIR0 | dd4a | dd4c | dd4d | dd4f | dd51 |
| read DIR1 | dd57 | dd59 | dd5a | dd5c | dd5e |

C emits the EBP frame, four saves, eight local bytes, every index load, XOR, saved register value, comparison and branch,
including the repeated tests at 0042dd8e and the complete switch tree with four exits. The draft dropped the CCR2 comparison.
The four cases share the two DIR reads when CCR3 is writable. Otherwise the inferred FE/FD assignments fold to the same 10004h return.
Their precise source values cannot be recovered. Separate saved bytes in declaration order ccr3, ccr2 fix four reversed stack displacements.

## Interfaces and controls

- `inasm_timestamp` has no input. RDTSC returns EDX:EAX, so value EAX and modify EDX for the low 32 bits.
  A 64-bit return with both halves also matches. Omitting EDX gives 32 bytes. An _asm block storing a C local gives 64 with extra saves.
- `inasm_has_cpuid` and `inasm_cyrix_div_flags` have no arguments. Both clear ECX, set CL and immediately feed TEST ECX.
  EAX/EBX hold new/saved flags or AX/BX dividend and divisor, so both are declared changed (whole registers conservatively for AX/BX).
  The assembly includes the two Boolean results. Returning AH and testing it in C gives a direct JE and 284 bytes.
  Returning the flag pair in EBX:EAX and comparing masked halves in C gives 300. An _asm ID probe storing a local gives 296.
- `inasm_cpu_id` takes leaf EAX and buffer EBX. Both sites copy EBX to EDI before CPUID destroys the input registers.
  The identical stores capture all four outputs before C resumes. EDI, ECX and EDX are additional clobbers, with no scalar return.
  Taking the pointer directly in EDI gives 284 bytes. Statement assembly loading EDI and the leaf gives 300.
  A C dword shift for family gave 292. Reading signature byte 1 as unsigned before masking produces the original zero extension.
- `inasm_cyrix_read` takes index AL and returns AL. `inasm_cyrix_write` takes index AL and data BL, consumes AL, preserves BL and returns void.
  No additional register changes. As in D49, argument registers are expendable by default. Every flags push balances its pop.
  The compiler schedules zeroing ECX and ESI between index loads and two reads. A first read via _asm and a C local gives 546 bytes.
- WC11 I86.H and CONIO.H provide _disable, inp and outp. A compiled probe gives CLI but DX ports and no flags save.
  Even with pragma intrinsic, __rdtsc and __cpuid probes give calls. Simple C equality probes branch, and byte division promotes to IDIV ECX.
  A D49-style Capstone scan of 1118 accepted C extents excluding registered inline users found no RDTSC, CPUID, PUSHF(D), POPF(D),
  LAHF, DIV by an 8-bit register, CLI, IN, OUT, SETE or SETNE. SAHF occurs frequently.

## Independent evidence

- research/tumap/{tus,boundaries,functions}.csv puts timer_now eighth in a ten-function object starting 0043a120.
  Twelve zero bytes after picture_frame precede 0042db70, no gap separates the probes, seven zeros precede ray_test at 0042de60.
  Only processor_type calls cyrix_type. Both preserve their spacing in MDK95 (00425310/00425430) and MDK3DFX (00424f80/004250a0).
  Across those builds the entire Cyrix body agrees. Only string and comparison call fields change in processor_type,
  and only the global address in timer_now (0042fecc/0043162c). Grouping supports a C object but cannot establish a filename.
- research/demo/MDKDEMO.asm.txt shows RDTSC feeding EAX locals at 000311ee, 000312f6 and 000314fa.
  The frameless 0003f800 probe shares the first 12 instructions through both masks (MOV EBX,EAX has a different encoding),
  branches directly on CMP and uses CPUID at 0003f823. No matching Cyrix path there. The DOS probe could be separate assembler.
- Mac 1.0.1 TIMER_GetTime at +130f8 calls +7ffb0 (TOC 8000h minus 7f44h, import BCh TickCount) and doubles the result.
  Both processor functions are unmapped in research/mac. PS1 functions.json has two TIMER_ frame functions in DUMMY.CPP, no matching probes.
- [Collins, 1996](https://www.rcollins.org/ddj/Sep96/Sep96.html) discusses the flags technique.
  [Balsa, November 1997](https://lkml.iu.edu/9711.1/0284.html) uses the 5/2 flags test. A [1997 Linux patch](https://lkml.iu.edu/9711.0/0173.html)
  protects indexed port pairs and tests CCR3 with a dummy bus read. These illustrate period idioms only. No source ancestry is inferred.
