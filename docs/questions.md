# Open questions and blockers

| # | Question | Status | Notes |
|---|---|---|---|
| Q1 | Are the GOG executables unmodified original retail files (v1.1 patch level?) | open | Need original CD/patch hashes or evidence from external repos |
| Q2 | Exact Watcom release and flags | largely answered (D4) | per-TU flag variants still open |
| Q3 | Which portions are hand-written assembly | in progress | |
| Q4 | Does MAIN.SYM (PS1) describe the shipped PS1 executable; overlap with PC source | in progress (research/ps1) | |
| Q5 | What is on the magazine discs; is a 1996 build unoptimized | in progress (research/demo) | |
| Q6 | Struct packing: PC `anon_PLAYER` has an unaligned float at +199 (research/crosswalk) — -zp1 globally or per struct `#pragma pack`? Toolchain lane: WCC386 11.0 NT default packs to 8 | open | test with a matched function touching such fields |
| Q7 | Symbol DB key convention (C name vs Watcom external `name_`/`_name`) and merge of labels + PS1 originals | open → infra-3 | |
