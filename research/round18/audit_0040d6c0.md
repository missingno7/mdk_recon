# 0040d6c0 draw_effect_ — RIGHT PROGRAM

The packet body agrees with build/best and the body in src. No incorrect or uninitialized read, missing side effect, spurious copy or incorrect conversion found. See derivation.md for the access trace and plain.txt for the independent first body.

- 0040d6d2–d726 reject intersecting masks, combine flags, initialize both weights and copy only flagged endpoints. The draft computes the union before the weights. My first body reversed these independent statements. The draft's source order fits the machine code. The grouped points match draw_line_3d and the two 24-byte areas at EBP-60 and EBP-48 hex.
- 0040d739/d7ca/d85a/d8e2/d960 swap points, colors and weights as a unit. The draft's macro is a natural way to keep the five copies identical. I expanded them for search and folded them back into a macro for delivery.
- 0040d758–d7ae and d9e0–da32 support the double near constant, updated weight, ordered x/y clip tests and projection only in the inside case. The one negative depth is compiler reuse across both tests.
- 0040d7e9/d879 reuse the x difference in interpolation. The order of the multiplication on those two planes also occurs in the accepted sibling. The y < -z test at da37/da63 compiles like the reversed comparison in my initial body.
- 0040d901/d97f give equal or opposite y and z. My chained stores and the draft's separate assignments give the same instructions. Both planes clear flags, project and reload only a's flags. No stale union.
- 0040da8f–dad8 support two signed differences, truncation at daad/dac9 before negation and the original order of the four arguments. The casts clarify the conversions.

## Measurements
bsearch_try scored src and best 7 (3 unequal bytes). Negative depth at 0040d796/d79b/da10 used EBP-1c instead of EBP-10 hex. The independent initial.c scored 2315.
The first 1,800 forms trials reached 6. Only the second result at 0040dace/dad1 used EBP-1c instead of EBP-14. The trace showed an unused fraction home at EBP-14. The stack model tried 9,869 orders and none fixed it.
The second run found a zero in 1,080 trials. Keep fraction first at function scope, saved_weight inside the clip block, result_b at function scope and result_a local to the final draw block. Putting both results at function scope scored 20 or 26 and both at block scope 1848 or 1854. Another 57,165 modeled orders with both at function scope left two homes displaced.
Cleaned up the swaps, y/z assignments and conversions. Both plain.c and exact.c score 0 (0 differing bytes, 1060/1060) in bsearch_try. No remaining difference or apparent C limitation. No publication or STRICT gate run.
