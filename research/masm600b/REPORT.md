# Q12 | DOS MASM 6.00B on mve_decode

## Verified result

The listing header reads "Microsoft (R) Macro Assembler Version 6.00B".
ML.EXE is 250,074 bytes, SHA-256 048648e507679ff490bf5c7b699407ac22ef0c9b5657eed9fea7c9f8e8327a75.
ML.ERR is 8,849 bytes, SHA-256 911328396f01249a05851fc7e298d4cc7b40ee3a6576251e287cae65edef1263.
The DOS pair came from disk 057. The OS/2 pair on 058 was expanded only.

On unchanged src/asm/mve_decode.asm, /c /Cp gives 85/85 STRICT under the
project's GateComparison against MDKD3D. The 77 existing matches survive and
the eight newly matching A/B handlers add 9,324 bytes. Total credited extent
size is 25,866 bytes. Two three-byte gaps at 0048a02d and 0048b19d also agree
within the 25,872-byte span. They have unplaced sentinel publics and no credit.
The data at 0049a100 matches all 6,464 bytes. All 396 code and 48 data fixups
resolve with HIGHLOW checks. No masking was used.

Function status and binding closure are separate. Of 85 STRICT rows, 83 are
closed. The same two rows as in the control remain pending-binding.
_movie_present_mapped depends on _movie_display_mode and _movie_display_59a8c0.
mve_48d3bd_ depends on _movie_pixel_translation. These addresses are still
marked hypothesis. This is a TU experiment without promotion or a full ledger replay.

The fresh masm611d control reproduced exactly the ledger's 77 STRICT entries
(16,542 bytes). Its eight DIFF entries account for 32 differing bytes at 16
CMP AL,AH instructions, all 38 E0. DOS 6.00B emits 3A C4 at all 16. Both
produce 28 single-byte 90, 23 two-byte 8B C0 and 33 three-byte 2E 8B C0 fills.
No source adaptations or flag variants were needed.

## Reproduction from repository root

All script paths below are under build/m60b. The short reproduction uses only
the original archive, the project and pinned local tools.

    python -I -B build/m60b/build_masm600b.py
    python -I -B build/m60b/check.py

The first command streams named members through 7-Zip, expands only the DOS
pair with the pinned 6.11 DECOMP via tools/build_masm611d.py, verifies hashes,
and runs DOSBox-X with a fresh scratch copy. A separate /Fl probe captures
banner.txt because redirected ML stdout only said "Assembling: unit.asm".
The unchanged TU run produced unit.obj SHA-256
f8f64bef5100d8a024fd6d583e14edff2c0e51a706cb4d747923473a5b5a4d4a
on both the full-media and independent short paths.

The second command uses the installed Capstone package via an explicit site
directory because isolated Python omitted it. It checks ML source restrictions,
loads the OMF, and uses the same inventory, placements, data map and gate as
the fresh 6.11d build. results.json records both runs, source hash, individual
rows, closure, changed addresses and instruction sites from the primary decode.
An initial whole-code evaluate call lost the public origin for interior
references and resolved only 344 fields in the control. Discarded that
diagnostic. The final cross-check evaluates each public extent with its own
origin, checks placements and concatenates all extents including gaps. Function
counts come directly from gate reports. No verifier files changed.

## Media provenance

WinWorld Microsoft Macro Assembler 6.0b (3.5-1.44m), 4,037,827 bytes, SHA-256
6bc0b896578903cca5d3257632309ca2e704f4b180c1b3ea79f6e426227f43c9.
The seven FAT images each contain 737,280 bytes despite the archive label.
inventory.json records all seven image names and hashes, 129 files and 117
KWAJ expansions under extracted/masm600b/expanded with .bin appended.
The unrelated archive text was skipped. No downloaded setup or decompressor ran.

Full inventory commands for fresh directories in PowerShell follow.

    $z='C:/Program Files/7-Zip/7z.exe'
    $p='extracted/masm600b'
    Get-FileHash "$p/dl/masm600b.7z"
    & $z e "$p/dl/masm600b.7z" "-o$p/media" '*.img' -r
    Get-ChildItem "$p/media" | ForEach-Object {
        $id=[regex]::Match($_.Name,'045-(\d+)').Groups[1].Value
        & $z x $_.FullName "-o$p/files/$id" -tFAT
    }
    python -I -B build/m60b/expand.py
    python -I -B build/m60b/run.py
    python -I -B build/m60b/check.py

## Interpretation and next step

The observed combination of CMP and fill encodings supports the intermediate
release hypothesis. Which assembler the original developers used remains open.
Review build/m60b/D38.md and profile.json for a TU-only switch. The current
asm.checked explicitly accepts only masm611d for ML. Supervisor integration
and a full gate replay are still required.
