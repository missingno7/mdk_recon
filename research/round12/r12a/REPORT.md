00462708 tmove_bullet_ (score 6)
First difference at 0046284e. The triangle output uses [ebp-48h] instead of [ebp-40h], also at 00462868.
Tested pass and hit lifetimes, local wall and bounce state, direct validation and position reads. Next try separating the lifetime of the plane output from the wall distance.
0041b0c0 traversal_load_ (score 97)
First difference at 0041b454. Blue and alpha loads change places, then the hotspot name and enemy counter swap registers.
Tested color records, component store order, shared setup indices, progress snapshots, private hotspot scopes and structure members. Next try sharing the enemy index with the debris lookup in a separate color block.
0042fb18 SAVE_ReadTravData_ (score 120)
First difference at 0042fd7f. The saved alien count and the arena offset trade EDX and ECX. Later the fan pointer trades registers with the arena offset.
Tested separate counts, earlier counter reads, local fixup pointers, new arena indices and link snapshots. Next try a separate index shared just by the two allocation loops and palette clearing.
00468db8 DAMP_HandleSliding_ (score 97)
First difference at 00468dc0 reserves 0x64 vs expected 0x5c. Animation constants use different registers from 00468f3d and blended speed lands at -58 vs -18.
Tested push and tilt scopes, speed and turn reuse, snapshots, animation choices and global members. Next try sharing the normalization and rotation intermediates across the two calculations.
004185f0 draw_arena_ (score 67)
First difference at 00418627, nverts reload uses ECX instead of EDX. Also bullet arena test, platform split and line endpoint slots.
Tested projection and line iterators, platform mask and object reuse, player, hotspot, model and bullet scopes. Fixed FAN_Show to run only under option_a. Next try a shared vertex projection helper expanded at both line sites.
00429100 load_menu_ (score 72)
First difference at 00429388. EAX and EDX trade places in save_names indexing for the click and again at 00429511 for the preview. Earlier branch displacements follow the first change in instruction length.
Tested filename pointers, page and scroll state, preview buffers and palette lifetimes. Search score 58 did not reproduce on recompilation. Next try separating the key scan and click selection into independent blocks with a shared row index.
