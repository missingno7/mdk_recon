Natural score 0 for 0041357c FALL3D_RenderLandscape_. Full TU result RELOC_NORMALIZED, pending draw_fall_landscape_.

# r11nat

Five current TU copies in ready/. Each was rescored with bsearch_try using the canonical TU path.
Independent full-TU rebuilds via the confirm helper preserved all accepted peers. No publication.
Scores below are batch scores. Only the landscape target has equal bytes after masking.

| VA | src | Earlier lead rescored | ready | Full TU |
|---|---:|---|---:|---|
| 0041357c | 468 | sup 11, search 0 | 0 | RELOC_NORMALIZED |
| 00461bcc | 200 | tbh 0, without state conversion 136 | 184 | UNRESOLVED |
| 00463174 | 122 | hit1 0, prior natural 22 reported | 21 | UNRESOLVED |
| 00429100 | 1280 | r8nea2 278, search 110 (formerly 58) | 110 | UNRESOLVED |
| 00467a70 | 3362 | r9dmp 336, search 59 | 336 | UNRESOLVED |

## 0041357c FALL3D_RenderLandscape_

The supervisor copy exchanges two float homes at 004135e9 and 004135f5 (-3c and -2c).
The search hit converts the first pod pixel to float. At 004136bb and 004136c2 both loads
are bytes followed by byte stores. There is no floating-point work in the pair.
Prediction confirmed by the body probe. Naming one byte and reusing it for the two copies
keeps the intermediate the compiler needs. There is no duplicate scale setup or pixel cast.
In the hit context direct copies scored 148 (1168 B), int pixel 2216, two live bytes 1918.
Indexing, reversing the scale chain and regrouping declarations also failed.
Kept the hit's declaration order, single sy = sx assignment and local cloud colour.
like.py at 004136bb for three instructions finds scale_indexed, with a byte destination
advanced after each store. flic_copy and convert_palette_rgb32 also advance byte pointers.
For the earlier float stores, damp_sprite_draw_d3d has paired dimensions and the same TU's
FALL3D_DrawIntroGlobe chains width and height. Neither implies duplicate scale assignments.
All 1166 bytes agree after masking. The only missing binding is the operand at 00413926.
The original CALL at 00413925 goes to 00470b40. Supervisor review needed for that binding.

## 00461bcc do_bullet_camera_

The load at 00461be9 supplies EDX for TEST and both comparisons at 00461d0c and 00461d1b.
With a proper char pointer for the animation base, the artificial hit still scores 0.
Removing only the double conversion gives 136 and an extra MOV EAX,EDX before the comparison.
Removing only the dead count read gives 320. Removing only the clamp flag gives 765.
These edits perturb allocation without explaining a numeric conversion in the original.
The animation pointer is reloaded at 00461c90 after draw_anim and the stereo test.
The frames load at 00461c9b and doubled count support the Animation header in tr_damp.h.
anim_step_dir and damp_run_anim_frame use a byte base plus a relative offset.
like.py at 00461c6e finds DAMP_ControlAlertDroid and DAMP_StandardControls using direct > 2 tests.
A cached state, explosion predicate, animation pointer across the call, count taken before
the eye test and shared frame index failed to recover the hit naturally. The 136 ablation
retains a dead assignment. Submitted the local ticks and frame limit with a typed header.
The clamp now agrees. Sky argument homes differ at 00461bd6 and frame indexing and count
allocation diverge from 00461c83. _bullet_camera_anim remains unbound (original 00574adc).

## 00463174 BulletTurn_

0046320c duplicates delta on the x87 stack for FABS, saving the magnitude at -18.
004632d1 rounds horizontal distance into the old dx home before the pitch call.
0046332d adds the saved magnitude. The result spans the call while the yaw angle is dead.
PS1 newvpn, difvpn and totdif and tr_alops.c thome_turn2 support separate roles.
like.py finds FLD ST(0) then FABS in CompDeriv. The store and
two pushes at 004632d1 also occur in calc_bullet_camera and the alien visibility tests.
Deleting the hit's unused double and overwritten product preserved 0. Dropping its named
fabs result alone gave 20. Splitting yaw from error alone gave 74. Reusing delta for yaw
gave 271. A double pitch rate changed the multiplier width. Symmetric WRAP_DIFF forms
gave 118 and deferring the sum of two magnitudes gave 247.
A scoped yaw, named yaw magnitude, double sqrt result, float pitch and float dt give 21.
Only dx and the pitch step exchange -24 and -10, starting at 00463182 and 0046333f.
All 13 differing bytes are displacements. The exact hit's variable sharing remains unexplained.

## 00429100 load_menu_

The original updates and stores the 32-bit page index before CMP at 004291da.
Naming the clamped last index gives the search score without converting an integer to double.
004295fc loads save_top once for both row tests. After the selection branches 0042961e
reloads it before save_names. A loop-local top for the tests restores that reload order.
Caching the summed row for the call scored 1018. A separate count for page down gave 318.
like.py at 0042950c finds backdrop_setup's descriptor indexing. At 0042961e sky_setup
and mto_load_arena_chunk load base and offset separately. open_load and optsave agree on
nine-byte names. A typed entry pointer, char pointer or explicit stride left 110 unchanged.
A preview row local scored 262. Grouping adjacent globals as a list struct scored 3563 or worse.
The click path at 00429388 and preview path use opposite destinations for the stride sum.
Only the preview still differs. 00429511 wants ADD EDX,EAX and a five-byte accumulator
load from 0049135c. Compiled ADD EAX,EDX leaves a six-byte load into EDX. That accounts
for the standalone 1578 vs 1577 and the branch displacement. Batch adds two padding bytes.

## 00467a70 damp_debug_keys_

The search lead gets the control flow by changing both zoom operands. 00467c3e multiplies
by qword 0049784c (1.05) and 00467e54 by qword 00497844 (0.95238095238095233).
The lead emits a dword multiply and dword divide. The original shares the store at 00467c44.
like.py at 00467c38 finds FALL3D_CreateCamera's float field times a double constant.
options_get_zoom also uses double arithmetic. The toggle pattern at 00467da7 occurs in
optperf_action and check_passwords with ordinary logical negation.
Kept r9dmp's StateStruct view from drawscreen and explicit double products in the current TU.
The packed view from quit_game scored 1000. A named float width or positive clamp flag
also gave 1000. A double product local stayed at 336. Explicit division scored 384,
compound forms 879 or worse and a shared local zoom factor 1408 or worse.
All 1292 bytes are present. Toggle result registers differ at 00467b92, 00467d6e and
00467dae, shifting branches and false paths near 00467f40. _debug_display is unbound.

## Reusable findings

- A cast can force a temporary far from the apparent mismatch. Check operand widths at
  the expression itself and test a named intermediate of the actual width.
- Compare repeated accesses on separate paths. The two save-name expressions compile
  differently in the original despite identical stride and base.
- Distinguish batch padding from full-TU extent and verify constant values independently
  of the masked distance. Preserved total lines and __LINE__ positions in both affected TUs.
