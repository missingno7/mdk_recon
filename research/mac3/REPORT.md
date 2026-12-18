# Mac CD evidence for MDKD3D

**No new game build or signatures.** Both forks of MacMDK match the Toast 1.0.1 OEM application.
The CD confirms the existing evidence and supplies a different copy of the Concept Movie.
The PC comparisons below can help isolate data revisions. All those Mac game files already exist on Toast.

## Reproduce from the repository root

- `python -I -B research/mac3/hfs.py` writes [volume.csv](volume.csv) for all 123 files. Empty forks use SHA-256 of zero bytes.
- `python -I -B research/mac3/compare.py` repeats the inventory, tests the reader and rebuilds the comparison tables.
  It uses research/mac, the extracted Toast image and CD forks, and assets/gog. The Toast partition listing goes to build/mac3.
- Owner ISO CD-MCR-062-AP-E, 252,291,072 bytes, SHA-256 `92b5bfa0a0963ac1cdd28e7f48318a62aa1143a29327b840447d25607b27c67c`.
  The ISO and GOG hashes agree with config/asset_hashes.json. No programs from the media were run.

## Reader and controls

APM entry 2 starts at sector 37 and spans 491,517 sectors of 512 bytes. The classic BD master directory block
at partition +1024 agrees with the alternate through byte 161. Allocation starts at relative sector 19 with 12,288-byte blocks.
The catalog has 165 leaf records comprising 123 files, 21 directories including root and 21 directory threads.
The reader checks leaf links, bounds, counts, parent chains and fork lengths. It requires a single unwrapped classic HFS
partition, 512-byte nodes and an overflow tree reachable from the MDB extents. It rejects unconsumed overflow records.
The actual overflow tree is empty. A synthetic leaf extended a three-extent resource fork and correctly rejected the wrong fork key.
Both DrawSprocketLib forks passed byte comparisons with extracted/mac/cd/22_DrawSprocketLib and its .rsrc sidecar.

## File comparison with Toast

[toast.csv](toast.csv) joins exact paths to research/mac/volume.csv. Of 120 common files, 117 match in Finder type,
creator, both lengths and hashes. No Toast file is missing. CNIDs are identifiers within each volume.
- Concept Movie has the same resource fork and QuickTime moov atom. Of 43,668,608 data bytes, 441,306 differ in
  mdat across 111 aligned 4 KiB blocks between offsets 18,333,696 and 19,009,536 exclusive. Which copy is intact is unverified.
- Desktop DB and Desktop DF differ in type, creator and both forks.
- Only DesktopPrinters DB, `Icon\r` and `OpenFolderListDF\r` are new. All have empty data forks. The last two
  names end in literal carriage returns inside quoted CSV fields. Read CSV with `newline=''`.

## Programs and debug evidence

[vers.csv](vers.csv) records all version resources. MacMDK ID 1 says 1.0.1 OEM, ID 2 carries the copyright.
InstallMDK has no vers. These are the only APPL files. Both match Toast in full, as does DrawSprocketLib 1.1.3.
[pef.csv](pef.csv) accounts for all five Joy!peff hits on the ISO. Four are PEF v1 containers, one PowerPC per
application and m68k plus PowerPC in the library. DesktopPrinters DB has a hit at resource fork +26 in reserved
header space with 26,990 claimed sections in 286 bytes and an empty resource map. It cannot contain that PEF.

MacMDK has 889 named PowerPC bodies. Re-decoding with research/mac/pef.py reproduces every cd_functions.csv offset
and size, plus both builds' full ordered manglings, 881 parameter lists and 41 named types. All 804 pc_names.csv
signatures agree. No added PC names, types, parameters or proof of PC ABI or bytes.
InstallMDK has 1,237 named traceback bodies including four plain console helpers. Neither application exports symbols.
[macsbug.csv](macsbug.csv) lists 43 length-prefixed names after 68K RTS or JMP (A0), all inside DrawSprocketLib
CDEF 0, including DrawRadioTitle. These UI names and installer tables are separate from the game.
Catalog names, Finder types, fork signatures, source directives and resource maps yielded no standalone xSYM/SYM,
source, build project or additional debug application. No deleted-file recovery or arbitrary nested archive unpacking.

## PC data

[pc.csv](pc.csv) compares 92 data forks under FALL3D, MISC, STREAM and TRAVERSE with pinned GOG files by
case-insensitive relative path. Of 70 shared paths, 59 match and 11 differ. The differences are MISC/MDKS_001.GIF,
MISC/OPTIONS.BNI, LEVEL3/6/7/8 CMI, LEVEL3O.MTO and LEVEL5O through LEVEL8O SNI.
LEVEL7.CMI differs at only three decimal offsets. PC to Mac hex changes are 38911 0C→FC, 72273 10→D0 and 72274 1F→22.
Of 22 additional Mac paths, six D3D readmes match readme.d3d and FONTE.FTI matches MISC/mdkfont.fti.
The other 15 lack identical GOG files. Three PC paths lack same-path CD files (mdkfont.fti, UINSTALL.FTI and MDKBZK.MVE).
