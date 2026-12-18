# Lane dead | MDKD3D.EXE | exclusive ends, hexadecimal addresses

All nine game routines already had C bodies in this checkout. The seven patches annotate the existing entry in place and include its tested body as context.
The two graphics files are complete replacement scratch units. The tenth file models a library member. Full test copies are in build/dead.
Nine game extents (1,211 bytes, 37 resolved fields) agree with the primary image. Each has only the gate diagnostic "boundary needs review".
All nine remain UNRESOLVED for acceptance. No inventory, status, binding or source changes proposed here have been applied.

## Boundary evidence

The first nine have 16-byte aligned 55 89 E5 frames, no range conflict, zero primary calls and zero entry pointers in config/functions.json.
Zeros in the table are unowned bytes BEFORE the start. The next column gives the final instruction and any owned fill before the exclusive end.
Peer counts are accepted functions compared in each chosen unit. Fixups count resolved fields in the target. Sizes and counts are decimal.

| VA | Prior terminal | Zeros | Last instruction and fill | End | Bytes | Fixups | Peers |
|---|---|---:|---|---|---:|---:|---:|
|004082f0|4082e1 ret|14|408309 ret + 8bc0|40830c|28|3|6|
|00415540|415535 ret|10|415613 ret|415614|212|1|0|
|00416d00|416cf3 jmp 416ce2|11|416f75 jmp 416ef7|416f77|631|7|0|
|00420040|42002f ret 12|14|420063 ret|420064|36|2|11|
|004217a0|421797 ret|8|421803 ret|421804|100|8|2|
|004232b0|4232a2 ret|13|4232bb ret|4232bc|12|1|7|
|00424540|42453b ret|4|42454d ret + 8bc0|424550|16|1|17|
|0046ec70|46ec64 ret|11|46ec95 ret + 8bc0|46ec98|40|2|22|
|00479160|479157 jmp 478e56|4|4791e4 ret + 8d4000|4791e8|136|12|2|
|0048420e|48420c ret|1|48420e jmp 402ab8|484213|5|1|0|

D7 fixes the inventory. tools/status.py selects ineligible functions for held, including some accepted exceptions.
For these nine, tools/funcmap.py inventory supplies no held_evidence. No HIGHLOW points at a start, and the previous extent stops before the gap.
The adjacent-terminal rule requires the previous extent to reach the start with at most three bytes of owned fill (empty, 90, 8bc0 or 8d4000).
tools/compare.py reports the hold through gate.py even on full byte equality. D18 covers one shared return. D46 covers reviewed MVE counterparts only.
Admission needs supervisor review and a documented decision for each fixed VA and end using the evidence below, or new independent entry evidence.
A narrow game-specific review could preserve all extents and leave zero gaps uncredited. Rebuild and recheck all peers and data obligations before acceptance.
Sibling corroboration uses research/tumap/functions.csv positions and fresh reads of MDK95 and MDK3DFX. For eight unique pairs all ordinary bytes agree
after skipping HIGHLOW words and call displacements. The ambiguous getter is identified separately below. Sibling agreement alone gives no credit.

## Attribution and prototypes

Names marked R are reconstructed. Directory and file names are project labels except where an embedded path is cited.
Mac offsets refer to research/mac/functions.csv and tracebacks.csv, PS1 to MAIN.SYM in research/ps1/functions.json, globals.json and units.json.
DOS sites refer to research/demo/MDKDEMO.asm.txt. PC paths and strings can be checked in research/demo/MDKD3D.xref.csv.

### 004082f0 | main/control.c first | medium
R void parse_ctl_init(char *text). Pushes 490570, "%lu" at 493428 and text for sscanf. This is the only relocated code use of 490570.
PS1 CONTROL.CPP unit 6 has static int ctl_init and begins with do_ctl_init (50), control_any (84), control_traversal (100), then the mode handlers.
Mac control_spacetec and control_any precede traversal. The parser is absent on both. DOS goes from the col_lut tree return at 15684 to debug at 15690.
The PC unsigned long choice follows the format. Review the parser with the following control group and both sibling starts 406ed0 and 408250.

### 00415540 | share/float_raster_wrap.c alone | strong separation, uncertain historical filename
R void raster_triangle_clipped(int colour, const Point3D2D *a, const Point3D2D *b, const Point3D2D *c).
Tests sx/sy against 600 by 360, sorts by sy and calls raster_float_ at 40f9c0, which expands AL. Replacing the old raster_triangle_sorted alias resolves 41560a.
DOS 1e4b0 has the same offsets, bounds and sorting, ends at 1e5d8 and is called at 44c76 and 44cea with colours 11 and 13.
PS1 DUMMY.CPP 218 has a plausible gf_reflect(int offset, p1, p2, p3) but both argument orders are empty stubs (also 379). Identity is uncertain.
Mac FLIC_FLICopy_SB goes straight to gf_text_find. PC has 12 zeros after the wrapper. Appending it grows flic_copy_ from 90 to 92.
Prepending it places gf_text_find_ at +212 instead of +224. Review the isolated unit against the DOS calls and siblings 4147b0 and 414ae0.

### 00416d00 | main/gfx_span.c alone | strong separation and name, inferred filename
void gfx_line_fade(int shade1, int shade2, int x1, int y1, int x2, int y2). Mac .gfx_line_fade__Fiiiiii at 65e5c follows gfx_flickerflash.
PPC saves r3/r4 as shades, compares both coordinate deltas and divides their shade difference by inclusive length (65ef0 through 65f3c).
Mac order supports the fade family. PC has nine zeros after the back edge, with the shared ret 8 at 416de9. Three calls reach screen_plot_ at 4162c0.
DOS 1e5e0 is a five-argument flat line with both axis loops and plotter 201a0. It is an algorithm control only.
MDK95 and 3DFX insert another 416-byte routine after RLE, before the corresponding line at 416190 and 416580. Review with the Mac body and loop exits.
Appending grows the last RLE extent 425 to 428. Prepending to gfx_fade produces 632 bytes and places gfx_setfade_ at +632 instead of +640.
The old 625-byte body first differs at 416d0a. Symmetric plot-before-loop forms, shared error variables, separate ends and searched declaration order give 631.
The caller passes int colour. A byte prototype produced 654. The current gfx_rle definition takes byte. A scratch int definition kept all seven accepted
RLE bodies STRICT, including the BL store. Reconcile this cross-unit type before integration.

### 00420040 | share/gifwrite.c first | high
R void gif_write_bytes(int count, void *data), inline with an out-of-line copy. Passes data, 1, count and static file at 574c30 to fwrite.
The next word and byte helpers read it at 420079 and 4200a0. GIF87a is at 494788. The earlier reader cites share/gifread.c at 494768.
Review with DOS 27c70 following ret 12 and zero fill, called by 27d68, 27de8, 27e50 and GIF87a writer 28354.

### 004217a0 | main/intro.c first | direct
R void intro_init(void). MemAllocMsg gets 216000, "wibble", ..\mdksrc\main\intro.c at 4948c4 and line 246.
The final row is seeded with 600 random values. Frame code uses static fire at 57ebdc. The next function at 421804 frees it with the same path and line 261.
Review on that path and lifetime. DOS 297b0 says "Intro Not Implemented" and supplies no matching implementation.

### 004232b0 | main/loadmto.c first | high
R FILE *mto_file(void). The load at 4232b4 reads 57ec38, written at 4232cf by load_overlay_init and read for seek, read and close.
Mac load_omats ends the material group, and load_overlay_init starts the overlay group without this getter. PC loadmats.c path is at 494954.
Review by adjacency and storage. MDK95 41a840 and 3DFX 41b6a0 read 54b74c and 543988, respectively, written by each next initializer.

### 00424540 | main/mem.c first | high for unit, inferred unused parameter
R void MemError(int code, char *msg). Moves EDX into EAX for debug_error at 40a2d0. The first parameter is unused and its type is uncertain.
Review against DOS 2b320 passing its second argument to 15690, then 2b344 and 2b364 corresponding to MemBreak and MemCheckBounds.
PC packet corruption diagnostics start at 494ba0. PS1 MEM.CPP has a different heap and the Mac allocator group starts with MemAlloc.

### 0046ec70 | share/winsound.c first | high
R int dsb_volume(int volume). Signed x87 conversion, scale 2500.0 / 32767.0, truncate and subtract 2500.
Review against identical double values at 497e54, 497ee4 and 497eec and matching arithmetic inside SndVolume and SndPlay at 46efe3 and 46f201.
Mac SndSetVolume at 5a4e8 identifies the operation only. The next PC diagnostic at 497e5c prints DirectSound buffer state.

### 00479160 | main/cdcheck.c first | high
int verify_cd(void), Mac .verify_cd__Fv at 78ab8 followed by cd_dialog. PC spelling check_cd retained for linkage.
CD_NONE and MDK, globals 599950 and 599970, calls to find_cd_drive at 4791e8 and cd_dialog at 47928c identify the unit.
Review the latent call under Q1/D14. At 402945 the B8 operand as rel32 reaches 479160. MDK95 401cf1 and 3DFX 4028bd similarly reach 47cf40 and 474500.
All three continue with 85c00f85. No live call is claimed. This does not require restoring WinMain.

### 0048420e | MATH387R.LIB member __mtherr | definitive
PUBLIC __matherr, inferred int (struct _exception *), C model named matherr_bridge. Already eligible by Ghidra and relocated pointer, outside held.
runtime.extract and Layout.check verify member offset 11632, 154 bytes, sole five-byte CODE public, rel32 at 48420f to matched matherr_ at 402ab8.
The _matherr member supplies HIGHLOW 492e00. D37 places and checks this dependency but credits only reviewed runtime-library intervals.
Review the game-function classification and D37 scope together, preserving the interval and preventing double counting. Prefer the actual archive member.

## Checks
Watcom 11.0 base, MDK_SCRATCH and private compiler directories confined to build/dead with 42-character working paths.
bsearch_try.py scratch name_=VA scratch --diff 20 and full gate.rebuild comparisons used unchanged checks. All 67 accepted peers kept bytes and targets.
stable.py ran 16 builds per unit, at most three workers. For units absent from recovery.json the same compile_checked and stable.whole calls ran directly.
One variant each. The runtime C model starts with push ebp under base (12 bytes). Removing only -of+ produced the exact five-byte jump in 16 builds.
