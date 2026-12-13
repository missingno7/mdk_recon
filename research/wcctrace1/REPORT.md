# Watcom 11.0 compiler traces and operand review

## Results

The debugger reproduced all measured allocation, scratch and scheduling choices for two controls. The MDK control is the existing 696-byte STRICT `find_jump_set_` at 00460a6c. Three probable source bugs survived manual review and separate full-TU probes. There are **zero new STRICT functions**. The first four variants per allocation case scored 0/3 against regmatch1's 7/38. A fifth edit scored one instruction on `CHUNK_DrawBlit_`, with the rest of the function still DIFF.

All commands below run from the repository root with Win64 Python. The tools default to short private directories under `build/wt1`. No source, inventory, accepted record, original binary, compiler installation or reference checkout was changed. Only compiler copies were debugged. No MDK code was executed.

## A. Operand review

```powershell
python -B tools/semdiff.py -o research/wcctrace1/semdiff.csv
python -B research/wcctrace1/check.py
python -B research/wcctrace1/probes.py
```

Verified against the working tree at scan time. The scan rebuilt 110 C files across profiles. Of 1,116 eligible inventory entries of kind function, 953 compared STRICT and 163 remain in the CSV. There are 149 DIFF, 13 RELOC_NORMALIZED and one UNRESOLVED. The last is the five-byte map-only `matherr_bridge` at 0048420e in `research/image1/tus.csv`. No C public was available to compare there. Status is diagnostic and only STRICT counts. Unplaced extra object publics are reported on stderr. The unit of coverage is the inventory VA.

The tool uses the checked build and GateComparison used by try.py, then the instruction-byte SequenceMatcher alignment from compare.display's show.diff. It pairs equal runs and corresponding positions in replace runs. It compares same-mnemonic, same-position typed immediate or memory operands. Register spelling drops out of these values. The last two columns preserve the actual text for review. Jump destinations are omitted. An unresolved candidate fixup cannot create a hit. For unequal extents a separate evaluate call resolves candidate fields at their own offsets without changing the raw gate result. Historical TU/name placements from `research/evidence1/matrix.csv` fill otherwise unplaced addresses for diagnosis only. These placements and partial disassemblies cannot prove matches.

The CSV has 74 field displacement, 65 immediate, 125 global and 6 direct call differences across 70 functions, plus 2,148 EBP/ESP-relative operands. Another 66 compared functions had no reported differences. Stack arithmetic such as sub esp stays in immediates. A field can also be an array, pointer update or LEA. An absolute relocation can represent a switch or constant. Alignment can pair different operations. The tool does not detect every semantic difference, changed mnemonic, reordered operands, scale or access width.

`check.py` kept 51 rows across 23 functions in `leads.json` where a mnemonic/type/value count fell on one side and rose for the replacement, excluding ESP instructions. This is a review queue. Only the camera call passed that filter among the six apparent call changes. Swapped load/add operands in STREAM_action and advancing pointers in the palette loops illustrate why a count difference alone is weak. In draw_damp_ at +ffc the apparent −4 versus +4 field discrepancy is compensated by adding 4 versus 2 to the index before multiplying by four. Both address the same element. Pass public names to check.py to print linear disassemblies for context.

### Three probable source bugs

Each change below reproduced the oracle operand at the corresponding operation in scratch. See `probes.json` for hashes, sizes and disassemblies. The underlying mismatches are verified. The source repairs are supported hypotheses. All three probes remain DIFF.

* `event_loop_` in main.c tests and clears level_over at 00573b60. The oracle uses endlev.finished at 00490638 in both places (0040211d and 00402181). The existing STRICT ENDLEV_HandleDamp_ writes 1 there at 0040b7da. The probe reused endlev.c's packed declaration.
* `FALL3D_RenderAliens_` in fall_3d.c passes standface (+2b0) to DRAW_objects. Using objhideflags produces the oracle's +2c8 ECX load at the corresponding call (oracle 00411db6).
* `do_bullet_camera_` in tr_bull.c calls set_stereo_eye at 00433b28. The oracle's shared call at 00461ce4 targets set_eye at 004339a0. In state_scale.c only the latter also adjusts the camera and projection. Both branches reach that call.

## B. Construct shapes

```powershell
python -B tools/asmshapes.py research/wcctrace1/palette.json | Set-Content -Encoding ascii research/wcctrace1/shapes.json
```

The example is `convert_palette_rgb32_` at 00470348 in strict5/small_targets.txt. The small1 CSV was initially absent. The subsequent completed 40-row file lists this case as exhausted. No active small1 target was used. The application cases below are outside that list.

Each slot marks a unique literal span with `match` and supplies a label-to-replacement `choices` dictionary. Slots cannot overlap. The optional pair `markers` contains unique full-match regular expressions for decoded instructions, both excluded. Without markers the entire function is used. Each Cartesian combination gets a full checked TU compile. The key includes encodings and operand text at the same VA. Unknown bytes display as ?? and cannot equal known oracle bytes. The last group is always the original for a successful scan, including any reaching variants. Window equality is diagnostic. The separate function status still controls.

Verified result for indexed versus post-increment RGB input crossed with ascending versus countdown brightness loops was four successful builds, four shapes, zero reaching the original. The baseline was 160 bytes versus 164. The test adds a duplicate alternative to check that six variants coalesce. No reachability claim extends beyond the specified choices.

## C. Compiler map and observation

### Evidence and reproduction

I used the [Open Watcom 1.x regalloc.c](https://raw.githubusercontent.com/open-watcom/owp4v1copy/master/bld/cg/c/regalloc.c) ordering and helper names as a source map, with the local sibling's `build/ref/ow/bld/cg/c/{regalloc,conflict,regsave,inssched}.c` as secondary evidence. These are related versions. The following internal names are inferred. Addresses are measured RVAs in WCCD386.DLL, the compiler backend loaded by WCC386.EXE. The two SHA-256 pins are in every trace's meta object. Ghidra used preferred image base 69400000.

```powershell
New-Item -ItemType Directory -Force build/wt1
Copy-Item C:/tools/watcom-11.0/binnt/WCC386.EXE,C:/tools/watcom-11.0/binnt/WCCD386.DLL -Destination build/wt1
python -B research/wcctrace1/map_rvas.py
# In a disposable PowerShell session with JDK 25
$env:JAVA_TOOL_OPTIONS="-Duser.home=$pwd\build\wt1 -Djava.io.tmpdir=$pwd\build\wt1"
$env:APPDATA=$env:LOCALAPPDATA=$env:USERPROFILE=$env:TEMP=$env:TMP="$pwd\build\wt1"
$env:JAVA_HOME="C:\Program Files\Eclipse Adoptium\jdk-25.0.4.101-hotspot"
& C:/tools/ghidra_12.1_PUBLIC/support/analyzeHeadless.bat "$pwd\build\wt1" wc -import "$pwd\build\wt1\WCCD386.DLL" -scriptPath "$pwd\research\wcctrace1" -postScript WccMap.java -deleteProject *> build/wt1/gh.log
```

See `ghidra.txt` for the containing functions and calls and `rvas.json` for the Capstone cross-check. The initial headless attempt needed writable user and temporary paths. Auto-analysis missed the indirect scheduling callback. The static chain below and the live ready lists resolve that gap.

* GiveBestReg at 70868 is recursive, called from 70ba0. It calls scoring at 70320, TooGreedy at 7076c and WorthProlog at 5276c. At 70915 EDI points at the conflict and EBX at the ordered zero-terminated register masks. Observe the greed result at 7095a, scoring at 70973 in the sort pass, and EBX at 70a42 for the selected mask, including zero for no allocation.
* The 88-byte conflict view has next at +0, name +8, block +12, constant link +16, savings +20, busy mask +32, first and last instruction pointers +56/+60, local live bits +64, global bits +68 through +80 and flags +84. Instruction opcode is at +36, destination +52, number +56, operands from +72. Name class 2 carries a temporary number at +36, byte offset +16, size +8 and a possible front-end handle at +20. Pointer IDs can be reused. Pair each with the event index and never equate pointers between processes.
* Savings accumulation starts at 68994 with contributions at 68ec5, constant and bonus handling at 52808/5288b and sort at 70d60, bracketed by 70d6e/70d73. regalloc1 computes depth-weighted net savings and ranks each round. The given mask is at DLL+9ec2c. A tie favors a register already used, then list order, subject to interference, greed and save costs.
* Scratch selection starts at 7df6c. The caller at 7e076 supplies the IR request. At 7dfd0 EDX gives the list, [ESI] its current pointer and EBX the exclusion mask. Selection advances one entry before testing, wraps at zero and stores the winner. The trace records start, ordered choices, exclusion, observed winner at 7e07b and inferred next index. Replay checks measured starts independently.
* Schedule at 7f8e4 is called at 55629. It loads callback 7f894 at 7f914 before calling 5f510. The callback calls ScheduleIns at 7f8c3, targeting 7f5b8. Ready candidate and chosen node probes are 7f66d and 7f710.
* SymGet at 18580 and SymAccess at 183e8 led to the current-function, precompiled and resident symbol paths. The regular segment table is at 9a110 with eight-byte entries, 400 handles per segment, 25 records of 40 bytes per 1 KiB page. The first pointer gives the identifier. The tool reads resident records only and accepts plausible ASCII identifiers. Compiler-generated temporaries often have no source symbol. Names are evidence for the supplied reconstruction only.

### Running and validating

```powershell
python -B tools/wcctrace.py research/wcctrace1/tiny.c tiny_ --full --out research/wcctrace1/tiny.json
python -B tools/wcctrace.py src/main/tr_alops.c find_jump_set_ --full --out research/wcctrace1/jump.json
python -B tools/wcctrace.py src/main/tr_bull.c do_bullet_camera_ --out research/wcctrace1/camera.json
python -B tools/wcctrace.py src/main/chunks.c CHUNK_DrawBlit_ --out research/wcctrace1/draw.json
python -B tools/wcctrace.py src/main/tr_alien.c trun_ws_nuke_ --out research/wcctrace1/nuke.json
python -B tools/test_wcctrace.py
```

Use the decorated OMF public. Supply `--tu src/main/file.c` for an external variant. Only the base WCC386 profile is supported. A standalone control has no oracle. The tool imports the read-only regalloc1 model and extends its observer and the stackslots ctypes debugger. Popen creates the child with DEBUG_ONLY_THIS_PROCESS. Four hardware breakpoints per pass avoid patching any code. The run hook copies the EXE and DLL into the private compiler directory and verifies hashes. The debug loop terminates its child on failure. The temporary observer substitution assumes one tracing session per Python process.

Each pass requires identical complete OMF bytes from a same-path untraced control. Cross-pass temporary paths can change OMF metadata. Across passes the tool checks source hash, public order, equal pass count and disassembly, then selects by public ordinal. An early attempt to stack observer subclasses across runs was discarded. Each pass now starts from the original debugger class. The validation depends on the public order corresponding to backend passes. Source names, call operands and function-level comparisons provide independent checks on the examples.

The replay removes measured winner, given registers and busy result from the colour inputs. It reconstructs interference, previous winners and scratch cursors, retaining traced IR, reservations, greed and cost inputs. Full mode also replays priorities, order and ready lists. A test corrupting one stored colour leaves the prediction unchanged and drops agreement to 74/75. This validates a conditional model. It does not derive IR from C.

| Control | Colours | Interference | Scratch and cursor | Savings | Sort rounds | Scheduler |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tiny_ | 6/6 | 6/6 | 0 requests | 6/6 | 1/1 | 9/9 |
| find_jump_set_ | 75/75 | 75/75 | 18/18 each | 107/107 | 3/3 | 213/213 |

The tiny control yielded left, right and sum. Twelve decisions on find_jump_set_ have names. `jump_receipt.json` is a separate gate rebuild with no extra placements, closed STRICT, identical hashes and all 35 prior records preserved. The unit suite passed eight tests including the injected field, pure register swap, markers, grouped full-TU compilation, live debug control, tie attribution and independent replay.

`model.trace_first` supplies the first aligned register or home difference. The tool adds decision numbers, conflict IDs, source names and why each possible register owner lost the requested alternative. Scratch indices are separate. This anchor can skip earlier structural differences. Unknown equal-size relocations are masked by trace_first for diagnosis alone. The oracle has no conflict trace. A unique inverse mapping from an emitted register to a source variable is generally impossible, particularly after scheduling and copy propagation.

## Application evidence

```powershell
python -B research/wcctrace1/ties.py
python -B research/wcctrace1/apps.py
python -B research/wcctrace1/apps.py --extra
git apply --check research/wcctrace1/CHUNK_DrawBlit.DIFF.diff
```

The three baseline JSON files retain complete trace inputs. `ties.json` changes one mask at a time in the model with the remaining IR fixed. `trials.json` holds the first 12 builds and `extra.json` the subsequent ten, including unified diffs, source hashes and gate receipts. The first variant of each case, the fourth draw variant and the successful follow-up were retraced. Run the baseline captures first if a TU hash changes. Full-TU source and ledger edits by another lane during the experiment affected create_bullet_. I refreshed the camera baseline, variants, operand probes and scan. The result of that other work is excluded from yield.

A scored flip follows regmatch1's criterion. The baseline and oracle have the same extent and the anchor at the same offset. The variant must keep that extent and all previously STRICT records and match the entire oracle instruction at that offset with no unknown bytes there. Raw object previews at different sizes are unscored and may show zero addresses. Prior matching bytes are tracked separately. All 22 builds preserved the previous STRICT records, with 21 camera, 24 draw and 37 nuke peers in the refreshed run.

### do_bullet_camera_ at 00461bcc

Verified first register difference at +a2, load from 00491e18 into EDI instead of EDX. Decision 7, t19 ticks, IR 1040–1160, savings 4, has four zero-affinity options EDX, ECX, EBX and EDI. Decision 4, t18 colour, already used EDI. Only EDI among the eligible set was given. If EDX were given too, list order would choose EDX. The suggested edit was to declare ticks in the stereo block to let another saving-4 range go first.

The predicted colour was achieved in camera1. It is now t45 at decision 12 and EDX was used for x1 at decision 7. The anticipated t60 now got ECX. The function shrank from 436 to 432 bytes and diverged earlier. Neither reversing declarations nor rewriting the clamp nor moving the declaration to the other block boundaries gave a scored flip. The set_eye bug is independent and was left in place during this test.

### CHUNK_DrawBlit_ at 00407048

Verified first register difference at +5c, width from [ecx+90] in EBX versus EAX. The trace points to scratch request 0 at IR 221, starting at index 0 with exclusion 4cfffcf0. It skips EDX and ECX and takes EBX. Underlying decision 44 t28 takes EAX in a saving-2 tie before decision 45 t10 w, IR 230–260, also saving 2. EAX is now busy for w, so it gets EDX and t27 follows its affinity for EDX. In the fixed model making EAX free gives w that register. Matching EBX alone also yields several unrelated temporaries. The scratch attribution is supported by IR proximity, operands and the variant response.

I predicted commuting width and scale could fold the scale operand and avoid the EBX load. draw1 got EDX. Commuting both or only height also failed. Materializing width first in draw4 raised w to savings 4, decision 24, and got EAX before t28 but shortened 844 bytes to 840. The next prediction combined that split with commuting height alone to restore the missing instruction length. drawX1 reached the requested EAX instruction at +5c, with no unknown bytes and size 844. Its first byte mismatch is already at +41. Its next aligned register difference is at candidate +125 versus oracle +127. The patch passes git apply --check and is a research DIFF only.

### trun_ws_nuke_ at 0043efcc

Verified first register difference at +1f, damp_arena from 00573a0c in ECX versus EAX. Decision 4 t6 arena, IR 370–880, savings 11261, ties EAX and ECX at affinity 8. Decision 0 t5 other already used ECX and EAX has not been used. With EAX given as well the model selects EAX. I tried separate arena definitions, initializing the first path before overriding for the second, to change reuse or remove the tie. nuke1 did change the priorities. At decision 7 the new arena range saved 581 and favored ECX outright. The 448-byte extent survived but ECX stayed. Alternate guards, loading list heads in the branches, initialization and separating loop setup did not give a flip.

### Interpretation and next steps

The comparison within four tries is **0/3 (0%)** versus **7/38 (18.4%)** in regmatch1, including its **3/24** register-only subset. The additional experiments raise the observed count to **1/3 (33.3%)** with a larger budget. That is a retrospective result over three selected cases, insufficient to claim an improvement. No variant reached STRICT. Further screening traces `run.json`, `save.json` and `target.json` were excluded before edits. In RunStreamer the me conflict already has ESI while an incoming EAX copy remains available. ReadTravData has multiple overlapping loop candidates. The airstrike target was already STRICT.

The most useful next work is to check the three operand fixes with their owning lanes and trace the late, scheduled load/store operands for CHUNK_DrawBlit. An instruction-number mapping through lowering and scheduling could distinguish scratch from colour more reliably. It remains open whether another source arrangement can keep the earlier prefix and still make the +5c load match.
