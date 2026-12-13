STATUS: done

# Selective label alignment in WCC386 11.0

## Result for the integrator

**Use the four C changes in [action.diff](action.diff) on build 99, retaining CRLF.** In the consecutive action checks before case 49, expand only the outer `TEST_STATE` call. Keep the existing comparisons, calls, state macros and breaks. The case numbers are 46, 197, 221 and 229. **Case 46 tests 43**, as before. For example, the first check becomes

```c
        case 46: GET_STATE()
            sub_45dbac(alien);
            if (alien->action == 43) SET_STATE()
            else ELSE_STATE()
            break;
```

This spells out the existing conditional from the macro at line 283 and drops its redundant enclosing compound statement. The two arms are braced macros. The four checks contain no declarations in that outer scope. No edit to 49, 74, the jump table or the compiler options is needed. The review diff is LF text. `python -B research/align/isolate.py prepare` writes the exact CRLF candidate to `build/align/wide_explicit.c`, plus an independent LF control to `build/align/reallf.c`. The vm02 lane is unchanged.

**A second sufficient change is to save untouched build 99 with uniform LF.** This produces identical _TEXT to the four-check version. It even has the same preprocessed SHA-256 as build 99. Source bytes as consumed by WCC matter. I recommend the explicit checks because they preserve the lane's line endings and make the choice visible in a review. Recheck after further source edits or newline conversion. There is no evidence about the historical source's line endings.

## Verified against the primary oracle

Both alternatives were built directly, traced in GDB and rebuilt through `tools/loop.py` with the vm02 placements. The raw _TEXT is identical across those builds, 120055 bytes, SHA-256 `aa6534c94d71f69d1269358f353822e826ff8211a4943e748d71fd7b240039bd`. Build 99 has 120051 bytes. See [validation.json](validation.json) for source and preprocessor hashes, per-view summaries and table counts.

| Test | Build 99 | Four checks or uniform LF |
|---|---:|---:|
| tcmd_alien_ extent in bytes | 103864 | 103868 |
| Placed blockdiff | 3303 | 3304 |
| CLI blockdiff | 3012 | 3013 |
| Same shape | 3466 | 3467 |
| Placed instruction differences | 1 | 0 |
| Placed blocks with unknown references | 163 | 163 |
| Peer verdicts | 10 STRICT, 16 RELOC_NORMALIZED | same 26 by name |

Both views gained only VA `004507eb` and lost zero. All 3467 paired blocks agree in offset and size. All 279 slots across six independently recovered tables agree in function-relative target, including six at +0x12d14. The validation also checks each peer's comparison hash, extent, VA, verdict and unknowns against the archived receipt. Later peers move by four bytes within the object. See [explicit.peers.csv](explicit.peers.csv) and [lf.peers.csv](lf.peers.csv).

**The interpreter is RELOC_NORMALIZED.** The 270 unresolved fields across those 163 blocks still prevent STRICT. Blockdiff counts are diagnostic, and placements remain provisional. No new bindings, verifier changes, inventory changes or acceptance claims.

At _TEXT 0x104e9 the sequence changes from `74 0c 8b 85 58` to the oracle's `74 0d 90 8b 85`. The one-byte fill starts at 0x104eb, function +0xfc23, VA 004507eb. The earlier jump grows in displacement only. At the later embedded table the mask stays 3 in both builds. Its pre-fill PC changes from 0x135d8 (already aligned) to 0x135d9, function +0x12d11, VA 004538d9. Consequently the compiler emits `8d 40 00` and starts the table at 0x135dc. This accounts for both shifts. The old first shifted reachable blocks at 004507f8 and 004538f4 return to their oracle offsets.

## Predictive rule and its limits

**Source rule for this exact TU and profile.** Keeping the rest of build 99 fixed, use all four explicit action checks above to get the case 74 flag. Keeping the original four macro calls on CRLF gives zero. Expanding just the first two gives zero there and adds an unwanted LEA in case 200. Splitting all four case labels onto their own lines also adds four lines, yet produces a NOP in 71 and leaves 74 wrong. The kind and position of the earlier statements matter. For a second positive control, keep all the macros and use immediate LF throughout. A space before every LF restores the baseline code. Mixed line endings below are diagnostic experiments only.

**Compiler rule for other variants.** Predict from where the compiler puts each block and what previously occupied that storage. The alignment input for an ordinary emitted block is the signed word at +0xb8. That word was already present when the block was allocated. A common direct hit occurs when an earlier block's final address is exactly four bytes above the new block's original address. The earlier block wrote -1 at +0xb4, and the same four bytes survive as the new +0xb8. Also follow copies when a block grows. A stale -1 can travel through an unrelated offset in a copied block. A test of only the final addresses misses those paths.

This predicts a flag during compilation from allocation history. It does not analytically predict heap addresses from arbitrary C text. No loop, branch kind, count of cases or local spelling in 74 alone explains the results. The source recipes are demonstrated sufficient for this checkpoint. The examples below delimit their portability.

### Direct evidence from the compiler

[compiler.json](compiler.json) gives hashes, flags and disassembly ranges. RVAs below are hex relative to WCCD386.DLL base 69400000. Names A, R, W, E and P are trace events in [experiment.py](experiment.py).

- At 46cb0 the constructor requests 0xec + 0x14 times the number of edges beyond one. A at 46cce observes the returned storage before constructor stores. The constructor writes many fields and skips +0xb8. Every observed initial request had one edge. The allocation path at 45ae7 and 5f0fd adds 7, rounds down to a multiple of four, enforces minimum 16 and returns storage past a four-byte header. An 0xec request normally uses 0xf0. A split takes the high part of a free region at 5f05f.
- For more than one edge, R at 46ee0 observes a new allocation and the old pointer. At 46eee the compiler copies 0xec bytes with the routine at 500e0, repairs links and releases the old block at 46f63. This transports the uninitialized word too.
- W at 73491 stores -1 at +0xb4. Other passes can change that word. At 764d1 a special path supplies -2 if bit 0x10 at +0xcc is set and the signed field at +0xd0 is at least 10. Otherwise 764ee loads +0xb8. E at 764f4 records the input. All 25680 E values in these runs equaled the corresponding original A value.
- With these -5r options the CPU path at 65f17..65f27 selects 4 for -1 and 1 otherwise. 678fb subtracts one to form the mask. P at 63489 sees the actual PC and final mask. 6348f..63493 computes `(-PC) & mask`. For lengths 0, 1, 2, 3 the observed fills are empty, `90`, `8b c0`, `8d 40 00`. Public and embedded table records follow separate paths.

[events.csv](events.csv) identifies the donor and recipient by object PC and allocation ordinal. These are sample process addresses. The relationship within each run is what matters.

| Run | Case 49 final block at _TEXT f0a9 | Case 74 original block at _TEXT 104eb | Initial +b8 | Mask | Fill |
|---|---|---|---:|---:|---|
| 99 | 028eef2c | 028ef040 | 0 | 0 | empty |
| explicit | 028eee5c | 028eee58 | -1 | 3 | 90 |
| LF | 028eee78 | 028eee74 | -1 | 3 | 90 |

The donor is W number 2559 and the recipient is A number 2751 in both successes. In the explicit run the donor grew from 028eef60 to 028eee5c. Its +0xb4 and the recipient's +0xb8 both point to 028eef10. The argument for the LF run is stronger still. A hardware access watch on 028eef2c saw the store complete at 6947349b, then the read complete at 694764f4 with EAX ffffffff, then a later zeroing write. There was no intervening access. See [access.csv](access.csv) and `build/align/watchlf.log`. Case ownership was checked with the placed graph.

### Replay across twelve traces

[predict.py](predict.py) tracks potential -1 donors from W addresses, invalidates fields initialized by constructors and propagates the tracked addresses through R copies. It predicts at A **before** consulting observed +0xb8. It compares with A, E, P and actual emitted bytes from independent ordinary builds. The model omits other arbitrary writes, so a hit requires survival of the stale word. The count from [traces.csv](traces.csv) is 25774 allocations, 9929 grows, 28 predicted -1, 28 observed, zero misses or false positives. A search for prior W at original pointer +4 alone identifies only eight. Across 23826 paired label records there are 25 nonempty fills and zero fill-length errors. 121 separate records were excluded from the basic-block predictor.

One final mask differs. In the 81-pair probe the label at 1068 has input 0 and was queued with mask 0 at 67952, then emitted with mask 3 immediately after two bytes of fill at 1066. It is already aligned, so its fill remains zero. Sharing an address with the preceding aligned label is a possible explanation. The downstream transformation was not traced. This is the only observed exception to predicting the final mask directly from E.

For tiny80, all five -1 inputs started at the same allocation address, two later grew. One was already aligned. The other four fills total six bytes. In the recorded trace the donor at ec2198 wrote ec224c, a subsequent block starting ec21b8 carried that value at +0x94, and its copy to ec266c placed it at ec2700, exactly ec2648 + 0xb8. Two hardware-watch runs independently followed the source and destination, with different heap bases. The source was briefly -2 and restored to -1 before the copy. This explains why the previous simple plus-four search could miss tiny80.

## One-axis probes and negative results

**Source location effects.** [markers.csv](markers.csv) uses the six-line `READ(value)` probe in [small.py](small.py). With CRLF after the invocation, line 5 starts at 0x2f. With immediate LF it starts at 0x23, inside the macro's conditional. Space-LF and tab-LF restore 0x2f. Code is identical in this tiny example. In the real TU line 1656 moves from 0xe557 to 0xe4d7 and line 1658 from 0xe786 to 0xe56f with LF. The explicit form introduces separate else line records at 0xe6d3, 0xe9a3, 0xec8f and 0xef7a. See [lines.csv](lines.csv). The debug results support a change in source-location handling and allocation history. The exact internal temporary allocations linking each line record to the changed heap layout remain unproven.

**Size and localization.** Appending an 8192-space comment leaves CRLF code unchanged. LF with trailing spaces at EOF to restore exactly the original file length still succeeds. LF only on the macro-call lines selected by `macro()` succeeds. LF only in the definition prefix, only after line 1768, or only from 1673 through 1767 fails. Lines 1633..1672 suffice, though the two halves tested separately fail. Restricting LF to 1655, 1657, 1659 and 1661 also suffices. Omitting either the first or the last of those four still works. Omitting 1657 fails, omitting 1659 also adds a fill in 200. No singleton or tested pair worked. Two cross-pairs were not tried. These tests are nonmonotone, so no minimality claim follows.

**Statement and declaration controls.** In the 1560-byte tiny80 TU, swapping two prototypes or the order of `state_cmd, tag` preserved the four fill sites. Moving a small function from after `parse` to before it removed them. More decisively, compiling `bump` then `nonzero` before `parse` produced four fills. Reversing those functions produced none, with both files 1628 bytes and `parse_` at 0x2dc in both. Adding one, two, three or four increments before the switch gave 0, 0, 7 and 0 fill bytes respectively. Changing 80 pairs to 79 or 81 moved the fills. [small.csv](small.csv) lists candidate fill instructions decoded within `parse_` up to its last return. The dispatch table and inter-function alignment are excluded. [traces.csv](traces.csv) gives direct GDB checks for selected controls.

**Environment and path.** On this Windows NT installation both CRLF and LF real TUs reproduced their own _TEXT with an identical repeat, a working-directory change from `build/align/t` to `build/align/elsewhere`, and an extra 8192-character environment value (269 to 8476 characters including separators). Changing the relative argument from `main\tr_alcmd.c` to `x.c` or `main\other\interpreter_long.c` preserved the whole interpreter in each variant. The embedded source name in CONST changed. The only other _TEXT changes were seven later CONST fixup addends, each shifting by -12 or +12. See [paths.csv](paths.csv). The tiny probe has no such CONST string but the long argument changed six fill bytes to nine, reproducibly. Moving that long-name probe to the other directory removed all fills. Path effects can depend on both names. No DOS compiler, other compiler version, or other host was tested.

**Additional failed forms.** Combining the handler with the read, joining the break, or extracting another macro in the first two checks retained the baseline. Splitting those two labels or expanding only those two checks inserted an extra LEA at 00459675 in case 200. Splitting all four labels gives the right function size and table fill but inserts the NOP at 0045028f in 71. [groups.csv](groups.csv) covers all 75 ordinary full-TU probes grouped by raw _TEXT, with placed block differences and shifts. The per-batch CSVs record options, source hashes and byte windows. The first tiny debugger launch failed with E1139 from argument handling. Setting the arguments explicitly in GDB fixed it. Only successful traces were used.

## Reproduction from the repository root

The compiler command, run in the short scratch directory, was `C:\tools\watcom-11.0\binnt\wcc386.exe -zq -bt=nt -mf -5r -s -oaxt -of+ -fpi -d2 main\tr_alcmd.c -fo=unit.obj`. The harness uses the pinned `wc110` install via `cc`, an explicit environment for ordinary invocations and the same flags for GDB. GDB inherits additional host variables. The ordinary controls establish the environment comparison. Inputs include the existing build/vm02 archives, the candidate and placements. The input source SHA-256 is `1687f48314dd93a0793b837c26f418552084aa5b3e3a51dec1880726425cd394`. The run used 75 ordinary real compilations, four real debugger runs and two loop rebuilds, 81 total plus small probes and preprocessing. Nothing generated was executed.

To reproduce only the two successful candidates and verification, run the following in PowerShell. The CLI outputs are unplaced. The final script supplies the existing provisional placements for the second view and checks the loop receipts.

```powershell
$env:MDK_SCRATCH = 'build/align'
python -B research/align/isolate.py prepare solutions
foreach ($item in @('wide_explicit','reallf')) {
    $receipt = if ($item -eq 'wide_explicit') { 'explicit' } else { 'lf' }
    python -B tools/loop.py "build/align/$item.c" --tu src/main/tr_alcmd.c --placements candidates/vm02/tr_alcmd.placements.json --first 1
    Copy-Item -LiteralPath build/align/try.json -Destination "build/align/$receipt.json"
    python -B tools/blockdiff.py 440bc8 "build/align/$item.obj" --tu src/main/tr_alcmd.c --public tcmd_alien_ --first 1 --json "build/align/$item.cli.json" --previous build/vm02/99.obj
}
python -B research/align/validate.py
```

The following commands reproduce the research batches. Existing scratch logs allow running only the analysis commands `predict.py`, `audit.py` and `validate.py` without any compiles. The watch scripts use event ordinals and offsets for these pinned inputs. The raw GDB files, objects, source copies, logs and full block JSON are in `build/align/`.

```powershell
python -B research/align/inspect_cc.py > build/align/disassembly.txt
python -B research/align/experiment.py controls
python -B research/align/small.py
python -B research/align/isolate.py cases locality prefix narrow singles styles quartet wider
python -B research/align/experiment.py 99 lf explicit tiny80 sm_ab sm_ba sm_stmt1 tinylong sm_pairs79 sm_pairs81 sm_stmt3 sm_subdir
python -B research/align/watch.py lf tiny origin
python -B research/align/predict.py
python -B research/align/audit.py
```

## Remaining work

Review the four-check change against the lane's preferred C style, then preserve its exact source bytes for the next binding pass. The outstanding proof work is relocation-target evidence. If a later edit moves the pad again, compare the W-to-A overlap and R copies before changing case 74. A general source-only predictor would need to model the compiler's other allocations and the downstream handling of coincident labels. The historical 213/214 interaction is compatible with this mechanism, but its original allocation chain was not retraced.
