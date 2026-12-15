# Q11 / Watcom 11.0 compiler paths

Round 6, r6q11, HEAD `61c20a5`, Windows NT host, checkout `D:\Prog\mdk_recon`. All sizes and path lengths below are bytes. The paths tested here are ASCII. No changes to the accepted tree.

**Decision for review.** Keep the existing default 42-byte private compiler directory. Separate it from the caller's output scratch. [cc.diff](cc.diff) is a proposal only. The unmodified gate at the default length replayed all 115 TUs and all **1,133 STRICT functions / 399,267 bytes**. The proposed wrapper with nested output scratch preserved exactly that set. The natural Point3D candidate is **UNRESOLVED** there. It also loses a required peer. No publication.

Two effects share a cause. WCC386 keeps absolute filenames in its own heap before optimization. A different length can move subsequent allocations. The setupob multiply optimizer then reads a byte of a pointer as a constant type. In tr_alcmd an uninitialized block field can instead inherit a previous block's alignment sentinel. There is also variation at a *fixed* absolute path for tr_alcmd. A single modulus on cwd length cannot predict both TUs.

## 1. Evidence and controls

Starting points were Q11 in `docs/questions.md`, `docs/integration/infra7.md`, `research/align/REPORT.md`, `research/wcctrace1/REPORT.md`, the r5c controls and nested failure, r5d path sweep and r5bind cursor and workdir receipts. These describe earlier builds. The results here use the current ledger and fresh compiles. [gate_paths.json](gate_paths.json) records full gate comparisons including data checks. The SHA-256 of preprocessed source stayed identical across the path changes within each TU.

| Input | Profile | Preprocessed SHA-256 | Observed compiler cwd lengths in gate comparison |
|---|---|---|---|
| `candidates/r6q11/setupob.c` presented as `share\setupob.c` | base | `05e246145782fde92f81ad88e7620248c766462cc13585e3d4bcc98c2abd6139` | 40, 41, 42, 44 |
| `src/main/tr_alcmd.c` presented as `main\tr_alcmd.c` | base-d2 | `3f50438b57a4b3ee9ae9f8f3315c1fada7030977eb84698a43893213144c3f9e` | 42, 47, 54, 77, 80 |

`gate_paths.py` controls the private TemporaryDirectory for 40 and 41 only. For 42 and up it uses the real cc wrapper with `MDK_SCRATCH`. Each compile gets the ledger placements and data map. `protect` and `check_records` are separate checks. In the 40-byte diagnostic, protecting the old claims succeeded and both functions compared STRICT. This is path evidence only.

[probe.py](probe.py) calls `tools/wcctrace.py` for the register and scheduling traces. [observe.py](observe.py) uses the same debugger and hash-checked EXE/DLL with new hardware breakpoint sets. These extra runs keep the driver at a fixed path on disk, `-fo=unit.obj`, flags, input argument, header search, environment and TMP/TEMP fixed while changing only cwd. Each has a fresh plain compile in the same directory. Separate modes may have different OMF metadata. Use the per-pair controls, public extents and code hashes. All selected setupob, heap and four full block traces agreed with their plain OMF controls. The statistical runs explicitly retain disagreements. Only the gate can certify STRICT.

[controls.csv](controls.csv), [cursor.csv](cursor.csv) and [alcmd.csv](alcmd.csv) isolate axes. The setupob checks include both sides of the discontinuity at 40 and 42.

- Changing TMP and TEMP together (31 to 97 sampled), adding an environment value of 1 through 8192 bytes sampled, output name lengths 5 through 33, and 1 through 20 additional redundant `-zq` arguments preserved each baseline body. These controls reject total argv length, total environment size and the output path as sufficient explanations here. tr_alcmd at 42 also retained its text on those axes.
- Increasing the relative directory spelling by 1 through 20 bytes at cwd 40 lost the 728-byte shape. Trading cwd bytes for relative bytes one-for-one kept the resolved filename at 56 and the shape at 728 for all ten pairs. Repeated `.\` prefixes also kept the shape. These variations can change `__FILE__`, CONST offsets and fixup addends. They do **not** establish byte equality or constitute candidate placements.
- Changing an unused INCLUDE entry preserved the shape. Moving six byte-identical, actually opened project headers from their 29-byte include root to roots of 31 through 43 bytes lost it. Resolved header paths belong to the compile environment too. A copied tree is a weak control.
- The hashes named `body` and `text` are for OMF code before resolving fixups. With the actual spelling held fixed, the setupob body prefixes are `17b3688cc` (728) and `560eddd98` (712). A matching size alone does not establish a match.

## 2. First divergence for setup_one_ob_

RVA values in this section refer to the locked `wccd386.dll` (`81460d4c6b5eaf87540eb29225d113dc360977f580b4b3991fb8e1bed441b275`). Reconstructed labels follow the later Open Watcom `bld/cg/c/multiply.c` (`MulToShiftAdd`, lines 232 onward in the sibling reference). The later source has the same fall-through. The proof here comes from the Watcom 11 DLL and runtime values. Allocation indices start at zero.

1. [heap.json](heap.json) records a common prefix of 76 calls at `45aec` by caller, size and returned address relative to allocation zero. Across 40, 41 and 42 there were 785 allocations before the first multiply test. **Only request 76 changed size**. At `3abad` the request is length plus 8. The return is `3abb5`, the length plus terminator is stored at `3abb8` and the resolved path starts at offset 6. The actual path was read back. With n cwd bytes and 15 argument bytes, request = n + 24. `5f0fd` uses max(16, 4 * floor((request + 7)/4)), including a four-byte header. The allocator searches fitting free spans and splits from the high end (`5f005`, `5f05f`). Requests 64, 65 and 66 use 68, 72 and 72 bytes. The first changed relative address occurs right there. This identifies the first divergence in the measured allocation sequence. Earlier compiler instructions were outside that trace.
2. [join.json](join.json) follows one process per length through allocation, temp initialization, optimizer test and call. Allocation 507 (48 bytes, return `607e9`) supplied the name used in the third multiply. `47ff7` initializes `[eax+1c] = eax`. At n=40 this name and its alias were both `00db3400`. At n=41 and 42 both were `00db33fc`. Address high bits vary between runs.
3. At `7dad7` the backend selects a multiply. `7daf5` saves operand 1 in EBX. For class 2 (TEMP) and the flag bit at +2b, `7db09` loads its symbol from +14 and `7db0c` rewrites the instruction operand at +4c to that constant. **EBX still holds the temp**. For integer types 4/5, `7db1c` compares byte `[ebx+1c]` against zero. On a real constant this is the constant kind. On the temp it is the low byte of the alias pointer. Nonzero skips `7db24`. This rules in a stale operand pointer, without needing a pointer hash or a sort tie.
4. [mul40.json](mul40.json) and [mul42.json](mul42.json) show the same factor sequence 92, 12, 12, 36. The first two operands are direct constants. Third is a constant temp pointing to the **same 12** as the second, with actual constant kind zero in both builds. At 40 the alias low byte is zero. `CheckMul` runs, cost 11 exceeds 6 at `7d94c`, and the IR changes. At 42 the low byte is fc, the cost test is skipped and the machine multiply remains. The fourth multiply by 36 skips both times.
5. [compare.json](compare.json) shows the downstream instructions. After the store to `obj->verts`, at 00430e3e the 40 case loads nverts then uses LEA times four, SUB and SHL by two. The 42 case emits `imul eax,[edx+0xc],0xc`. Branch displacements can differ earlier in the final bytes. The first register sort already has 55 vs 53 inputs. The 40 case introduces t118 and t119 at IR 1370..1400 and 1380..1420 with savings 181 and 281, colored EDX and EAX. [reg40.json](reg40.json) and [reg42.json](reg42.json) validate all 98 vs 96 color decisions and 234 vs 230 scheduler choices. There is no deciding register conflict to tune. The IR has already changed.

### Measured rule

For this exact cursor and fixed header paths, let u = 4 * ceil(n / 4). [scale.csv](scale.csv) tests every integer n from 31 through 100. In that interval the low byte is `(K - u) mod 256`. The third multiply takes the call exactly when that byte equals zero. **Only 37 through 40** gave 728 bytes. All 66 other lengths gave 712.

| n | K | Early buffer requests returning at 4bca1 | Index of temp in joined samples |
|---|---|---|---|
| 31..77 | 40 | 100 | 507 |
| 78..83 | 140 | 100 then 150 | 508 |
| 84..100 | 244 | 150 | 507 |

The buffer growth loop at `4bc78` accounts for the jumps in the joined samples. The extra 150-byte request consumes 156 bytes, hence -156 = +100 modulo 256. Replacing the 100-byte request by 150 costs 52 extra, hence 40 - 52 = 244 modulo 256. This is a bounded empirical formula. The exact branch rule uses the operand kind, flags and pointer byte. It does not imply a globally repeating 256-byte path rule.


## 3. tr_alcmd on the current accepted source

**First divergence.** [alheap.json](alheap.json) stops before the first block at `46cce`. All four samples have 2,315 calls with an identical relative prefix through index 136. With `-d2`, there are two path records. The first is a debug record at index 137 (`5bc73`, n + 25 bytes). The second is at 2261 (`3abb5`, n + 24). For 42 vs 47 these are the only differing caller/size pairs. The first request changes from 67 to 72, the second from 66 to 71. Each consumes four extra bytes. The two path addresses move by -4 and -8 respectively. [debug.csv](debug.csv) also records the paths directly at both returns.

Rounding those two requests alone is insufficient. Debug output buffers are interleaved with allocations. At 52 the second 8192-byte buffer returned at `43a57` is allocation 1575. At 53 it is 1641, as at 42. The first debug request at 52 and 53 uses the same rounded space. This gives another observed discontinuity. A complete prediction from the path alone would require modeling debug stream contents, allocator history and region order.

**Alignment.** [blocks.py](blocks.py) follows `research/align`. A observes a new block at `46cce` before stores. Its +b8 field survives initialization. W at `73491` writes -1 at +b4 and R at `46ee0` copies a growing block. A donor starting four bytes above the recipient can thus leave -1 at the recipient's +b8. This input reaches the ordinary label alignment decision (`764ee` in the earlier work). P at `63489` gives the mask and current PC. Fill length is `(-pc) & mask`. The block numbers below start at one, and hex PCs are offsets within TU _TEXT before padding.

| n | Changed fills and donor evidence | tcmd_alien_ extent | STRICT rows in gate |
|---|---|---:|---:|
| [42](blocks42.json) | W2559 at `028cee5c` to A2751 at `028cee58`. Mask 3 gives 90 at 104eb and 3 bytes at table 135d9 | 103868 | 27 |
| [47](blocks47.json) | W596 to A598, 2 bytes at 369a and 2 at table 8a0e. Later 104ef and 135dd retain 1+3. A4340 already aligned | 103872 | 24 |
| [77](blocks77.json) | No -1, no 104eb fill. Table 135d8 needs zero | 103864 | 26 |
| [80](blocks80.json) | W494 to A501, 503, 504, 505. Three bytes each at 2cd9 and 2cf9, 2 at table 8a12. Loses later 1+3 | 103872 | 24 |

Each full trace had 4,736 A, 1,863 R, 4,736 W and 4,364 P. The donor model predicted every initial -1 with zero misses and zero false positives. At 80 five allocations had -1, four paired with emitted labels. The test only attributes the changing pads. There are also 27 paired mask differences per run if using -1 as the sole mask predictor across the whole TU, plus six separate records. The aggregate observed pad sizes 49, 53, 45, 53 account for the extent changes.

The failing gate at 54 had the same text as 47. At 47, 54 and 80 it also lost `get_var_ptr_` and `get_flag_ptr_` to RELOC_NORMALIZED via ambiguous _DATA, including 00440a0a. In all four failing gates the extent failure of `tcmd_alien_` invalidated data sites. CONST examples start at 00440d1d and _BSS at 00440bda. The gate is correctly rejecting changed code and lost evidence. Assigning new data identities or relaxing the checks would hide the cause.

### Fixed-path variability

[repeat.csv](repeat.csv) includes ordinary compiles without a debugger. Five of seven identical invocations in the same 54-byte directory gave 103872, two gave 103868. At 61 even a fixed extent sometimes had different text. These are counterexamples to a deterministic length-only rule.

[order.csv](order.csv) contains 231 debugger runs, each paired with a separate plain process. Watch the first two region returns at `5f309`. For the 221 with region two **below** region one, this is the complete mapping of the measured lengths. Hashes are prefixes of SHA-256 of the entire OMF _TEXT.

| n | Text | Shape |
|---|---|---|
| 31..46, 53, 61..76, 84..87 | `851bcd1` | like 42 |
| 47..52, 54..60 | `bfa7f80` | like 47 |
| 77 | `38b3413` | like 77 |
| 78..83, 88..100 | `9c8c84a` | like 80 |

With region two **above** region one (10 observations), 54, 55, 81 and 99 gave `851bcd1`, 84 gave `38b3413` twice, and 61 gave `f4bf0bc`. The other three (76, 42, 42) gave `851bcd1`. In all, 14 of 231 paired plain controls disagreed. All 48 observations at 42 agreed with their controls and produced `851bcd1`, including the two higher cases. Treat this as sample evidence, without assuming stability under every placement or across OS versions.

[arena54.csv](arena54.csv) isolates a single directory in 60 further runs. Region two was lower 53 times. Region three then arrived after block 137 for request 8196. W596 at `027afc44` and A598 at `027afc40` overlap at W+b4 = A+b8. All 53 inherited -1 and gave `bfa7f80`. In the other seven, region three came after block 142 for request 40. W596 and A598 both began at `027aff3c`, +b8 read zero, and all seven gave `851bcd1`. Twelve pairs differed from their plain control, including all seven higher placements. These are correlations inside the debugger process. The independent ordinary repeats establish the actual variability. The allocator walks addresses in unsigned order (`5f1ee..5f1f4`) and chooses a fitting span (`5f005`), supporting the region order explanation. The reason Windows chose those addresses was not isolated.

## 4. Gate and proposed decision

- `common.scratch` resolves an explicit argument, then `MDK_SCRATCH`, then `build/infra`. `promote.py --scratch` sets the environment variable. `gate.compile_checked` creates an outer directory for artifacts. For preprocessing and compilation separately, `cc.compile_one` makes another private directory directly under `scratch()/cc` with a c prefix and eight random characters. The compiler runs there with TMP and TEMP there, a relative TU name without `src/` and `-fo=unit.obj`. The outer random directory does not nest into the compiler cwd. Here n = length(resolved scratch) + 13. Both `build/infra` and `build/r6q11` resolve to 29 bytes. A nested `build/r6q11/nest` would give n=47.
- The single-TU proposal checks the candidate and, if it survives staging, replays the ledger using `gate.verify`. `verify.replay` separately calls D34 `idata.derive` with its own `build/idata1` (normally n=43), restores the previous environment and then calls `objcert.replay` for the accepted functions. The default accepted-function paths agree. Overriding scratch can invalidate this agreement.
- [canonical.json](canonical.json) is the original `objcert.replay` from the real root using the equal-length lane, including all VA, TU and size rows. It records 1,133 STRICT, 399,267 bytes, one RELOC_NORMALIZED, 22 OBJECT_STRICT and three SEGMENT_STRICT. No writes in the real infra or idata1 directories. [pinned.json](pinned.json) is a full `verify.replay` with the proposed cc change and nested output scratch. [pin.py](pin.py) copies tools only, redirects its root to the real checkout, and redirects the private infra and D34 output directories to the lane. The real compiler and inputs are unchanged. The replay compares all strict rows and also passes one SECTION_STRICT for 3,584 .idata bytes. D34 reported the existing local `src/movie/mve_player.h` difference from its historical pin.
- **Proposal for integrator review.** Keep output scratch free to vary. Pin only WC110 WCC386 private work to `INFRA/cc/cXXXXXXXX` and fail on an unexpected length or non-ASCII path. Keep the existing TU names, driver, flags, output basename, fixed include order and canonical header roots. The latter matter even for identical header bytes. Avoid alternate source trees in claim verification. Preserve isolated random directories of fixed width. Do not retry until a favorable object appears. Keep full peer and data replay mandatory and compare fresh independent compiles on sensitive TUs. If unequal, report both code hashes and reject. The supplied diff only implements the private directory rule. It assumes the existing checkout and tool roots, does not virtualize headers and cannot force heap region order. Record the path contract and review the verifier change before integration.
- The evidence for 42 is compatibility with the entire accepted set and the current default. `src/include/mdk.h` constructs SOURCE from `"..\\mdksrc\\"` and `__FILE__`. The embedded relative TU spelling constrains that argument. It cannot identify an absolute drive, checkout root, compiler cwd or header search length. The diagnostic success at 37..40 is insufficient to infer any original absolute path.

## 5. Reproduction

Use the checkout root, Python 3 and the locked local tools. Run `python -B research/q11/check.py` against the saved lane *before* regenerating results. It checks the historical sample counts, data tables, proposal receipts and replay hashes.

Keep the ignored `candidates/r6q11/` with the research when reviewing this lane. The test input `candidates/r6q11/setupob.c` is the LF source produced by applying its sibling `setupob.diff` to a private copy of `61c20a5:src/share/setupob.c`. Its source SHA-256 is `4b005da4c479fe051a285c27f6041e4236ac0e050107ac547c5cb4e2a3b95a86`. It can also be taken unchanged from `candidates/r5bind/diagnostics/setupob.path-sensitive.c`. Run sequentially. The drivers regenerate only lane files. Statistical traces can differ on later runs. [inspect_dll.py](inspect_dll.py) accepts hexadecimal RVA ranges such as `7dad7-7db48`. For the candidate CLI commands and source tests see `candidates/r6q11/REPORT.md`.

```powershell
python -B research/q11/replay.py
python -B research/q11/pin.py --verify
python -B research/q11/gate_paths.py
python -B research/q11/probe.py
python -B research/q11/scale.py
python -B research/q11/join.py
python -B research/q11/sweep.py cursor
python -B research/q11/controls.py
python -B research/q11/sweep.py alcmd
python -B research/q11/repeat.py
python -B research/q11/blocks.py 42 47 77 80
python -B research/q11/order.py
python -B research/q11/arenas.py 54 60
python -B research/q11/debugpaths.py debug.csv (1..20 | ForEach-Object { 54 })
python -B research/q11/variants.py
```

`blocks.py` requires identical plain controls and stops on disagreement. The fixed sweeps record both outcomes. The JSON files preserve the actual historical runs even where an address would change on a later invocation. No generated game code was run.

