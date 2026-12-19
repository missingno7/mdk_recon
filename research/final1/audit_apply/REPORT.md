# Source-quality audit

| Area | Applied | Needed by compiler | Skipped high | Rejected or excluded |
| --- | ---: | ---: | ---: | ---: |
| Aliens | 52 | 0 | 12 | 5 |
| Files | 361 | 0 | 90 | 40 |
| Gameplay | 69 | 0 | 6 | 2 |
| Rendering | 137 | 0 | 29 | 22 |
| World | 56 | 0 | 7 | 1 |
| **Total** | **675** | **0** | **144** | **70** |

[log.csv](log.csv) accounts for all 889 input rows in audit order. [open.csv](open.csv)
lists every high-risk proposal and every rejected or excluded row with the original finding,
proposal, evidence and disposition.

The staging tree is ../../../build/a. It contains edited C units, the complete include
overlay and the native callers of renamed shared members. The original source and port
trees were left untouched. The protected snowboard function is byte-for-byte unchanged
as source. The two excluded units are absent from staging. The diagnostic line numbers
and original LF or CRLF conventions were verified.

The 70 rejections comprise 45 findings outside the requested kinds, 13 protected
file-scope renames, nine protected-code findings and three assembly comments outside
the C staging scope. Where a proposal combined an allowed edit with a protected rename
or declaration change, the log identifies the portion used. For example, the texture
palette entry keeps its linkage name and uses entry_size as its parameter.

## Layout pass

Grouped constants after the includes in ordinary units. For the units listed in
`build/codex/line_files.txt`, moved new constants to existing included headers and
kept the diagnostic sites on their original lines. The GIF constants use the memory
header because the port supplies its own file header.

Restored section breaks and wrapped the edited comments. The revised notes retain
provenance and matching evidence, including D51 for `parse_ctl_init`, `verify_cd`
and `dsb_volume`, and the AUTO relocation classification for the DirectInput descriptors.
The row counts are unchanged. The log still uses the original audit coordinates.

## Watcom

The untouched staging tree and the layout revision both reported **105 of 107 units kept**
against the saved object snapshot. The pre-existing differences were in event_loop_
in main.c and airstrike_anim_ in strikean.c. Fresh builds of both final staged units
matched their current-source object signatures, and both units passed the STRICT gate.
See [object comparison](check.log) and [STRICT gate](gate.log).

No proposal had to be dropped for a Watcom byte change. Early builds caught missing
shared-field references after renames. The staged callers were updated, and the timing
member used by the excluded message.c retained its original name.

## Native port

The MinGW SDL3 overlay in ../../../build/af built with MDK_WERROR=ON.
CTest passed all four tests: game_native, core, settings and platform. [Build and test log](port.log).

