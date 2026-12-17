## Round 2
UNRESOLVED. bsearch_try improved from 120 to 55, 11 differing bytes.
ld21 did not benefit from changing colour or loop counter scopes alone.
ld22 used k for the fourth colour word (alpha) then for both enemy searches.
That puts the enemy index in EBX and keeps the original B,A,G,R stores and
their addends. Blue in k, as in the draft, scored worse in the new template.
First difference 0041b717 is LEA ECX instead of ESI for the hotspot name.
ECX and ESI exchange name and enemy base in both searches up to 0041ba29.
ld23-26 tested indexed and running pointers, cursor reuse, search exits,
name and message scopes, switch, multiple shared colour and index locals.
A shared name before the tests beat per-arm names. A saved type, switch,
and reversing the HotGen failure test all lost. No further improvement.
Used eleven database names and adjusted three extern lines in this copy.
182 addresses and 30 constants agree at the original offsets, including
bullet_camera_anim (hypothesis). Thirteen references to six globals have
no standalone database entry. bindings.md gives their original placements.
Frame 4f0 is full (12 dwords, 32+80+80+256+768 bytes), no holes.
Next try reusing the debris lookup's enemy cursor inside each type arm
with a fresh assignment to enemies at each search.

# Round 1, 0041b0c0 traversal_load_
RIGHT WITH TRICKS for build/best and the identical packet body.
Addresses omit 0041 below. derive.md and original.txt give the detailed walk.

* b0ce-b2b3 same skill dispatch, level, format strings, callbacks, sizes and
  progress calls. Best sets active before text. Watcom schedules text first
  (b10a then b125). My first version and src set current and total at entry.
  Best correctly initializes them after setPalette (b15a-b164). Use the same
  Allocate callback casts as the other readers for the signed size prototype.
* b2be-b3ea count, three palette clears and pointer agree. Best's workptr
  handles three sections. Its record and my dtiptr both walk the arena records.
  The src LevelStart and ArenaRecord struct accesses hide the cursor advances
  and whole position copy misses the four float transfers at b353-b37d.
  damp_vpn/lastloc/arena name the same fields as the damp_loc members.
* b386-b447 best expands one colour at a time as in src, which works despite
  the interleaved instructions. I used unsigned shifts for both pairs since
  EXTEND_COLOUR can shift a signed value into the sign bit. The secondary test
  is signed >0, with second_sky cleared on the cold path (b9a4).
* b449-b48a best reuses k for blue then enemy index and i for colour then
  debris. Its alpha-first stores differ in order only. Checked OMF addends at
  b462/b46b/b477/b483 of -1,-4,-3,-2 after i advances by 4, vs -4,-1,-3,-2
  originally. Masked disassembly alone misleadingly suggests swapped channels.
  src reads the channels directly from a struct. I kept PS1's r,g,b,t.
* b48c-b5ae lastloc, allocation, zeroing, chunk links, name, flags and records
  agree. Best uses an for aid then iteration, plus a separate arenaIndex.
* b5af-b6d6 same zero fills, free lists of 399 and 31 links, setup and 80x80
  debris lookup. Best reuses j for both free lists and the inner lookup.
* b6d8-b799 both searches use name at +18. src passes Point3D * to sprintf
  for %s. Best and mine use char *. The id/info union at +4 gets OR for
  type 2 (b9de) and assignment for 4 (ba08,ba21). Both failure paths agree.
* b79f-b964 control links, fix_connect, all art reads, steps 9-13, detail
  branch and cleanup agree. Best adds an unnecessary sky pointer at b7f7.
  No missing calls, wrong bounds or uninitialized reads found in best.

UNRESOLVED. bsearch_try scores 97 for best (13 bytes differ), 8840 for src,
5286 for my initial plain.txt in base.c and 120 for round1.c (24 bytes differ).
Both best and round1.c are 2472 bytes. Best first differs at 0041b454.
Full first-round notes remain in round1.md.
