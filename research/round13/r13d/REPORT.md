00417ee8 camera_check_walls_ - 7. First mismatch 00418221 stores d*0.5*ny at -5c instead of -4c, reused at 00418227 and 004182b6.
Expanded MOVE_CAMERA, varied saved tangent and endpoint lifetimes, scoped second-probe products, pointer reuse and member access. No improvement.
Try a grouped plane normal and tangent scope across probes. Inversion allows another eight-byte temporary at place 60.

0043b65c setup_alien_draw_ - 0 RELOC_NORMALIZED, no lost neighbours. 0043b7a4 object counter and 0043ba91 planar distance swapped.
Direct matrix and focus expressions, separate rn loop index and pitch-block run, rise and newvpnz removed the swap. Inlining the distance failed.
Unproven fields 0043b960 _sniper_depth -> 00573a64 and 0043b972 _sniper_lock_disabled -> 00573b08. Natural TU in state/0043b65c/best.c.

0047070c write_palette_ - 12 in inherited body. 004707d5 bright-loop limit at -10 instead of -20 swaps with packed blue.
Tried isolated blue, byte inputs, separate channel sums, packed result, branch order and scoped level. Best clean sample 14 in 0047070c.win3.
Try common byte intermediates for both loops with a shared output cursor. Inversion of the mechanical seed suggests 7-8 more byte or short names.

0040d6c0 draw_effect_ - 7. Negative depth at 0040d796 uses -1c instead of -10, reused at 0040d79b and 0040da10.
Expanded swaps, tested draw_line_3d interpolation and chains per plane, depth and weight reuse, comparison direction and nested scopes. No gain.
Try sharing projected point storage with a copied endpoint in a block. Inversion had no single name change for this layout.

00462708 tmove_bullet_ - 6. The triangle output at 0046284e and 00462868 uses -48 instead of -40.
Separated plane and wall distance lifetimes, scoped collision and bounce variables, expanded BULLET_HIT and tested direct validity, position and magnitude forms.
Try a shared planar speed calculation with the direction test. The unused home belongs to a float temporary near the velocity computations.

0043c258 tpath_alien_ - 18. At 0043c42c cosine and the path bearing exchange -24 and -28. At 0043c511 view sine gets -50 instead of -54.
Tried shared speed and angle variables, PS1 bearing and offset scope, direct differences, step and push, member access and targeted slot permutations.
Try splitting the new heading from the lateral bearing while reusing the reciprocal's home for view sine. Inversion shows no single change.

0045f588 hit_vec_bbox_2_noz_ - DONE STRICT, no lost neighbours. The inter argument at 0045f593 and second x fraction at 0045f7ee exchanged -10 and -18.
Direct centers, a common midpoint scope, slide copies and separate fractions failed. Expanded four faces and gave the two double midpoint calculations distinct scopes.
Cleaned up the comparisons and midpoint expressions. Verified exact/0045f588.c with round.py --minutes 0 in the real TU.
