# Log for ai_decomp

Findings after `ai_decomp_2026-12-16.md`, newest last. One entry each: what, evidence, where, how far it carries.

## 2026-12-16
- **Throw the old draft away before slot work.** Old drafts carry invented variables from earlier searches. Two projects saw the same on one function each: tpath_alien_ here (18 to 12, not exact) and setBossReachingSpeeds in
  rayman_recon (exact after 2,909 versions of a plain template with about 18 named alternatives, after 272 traced forms of the old draft had failed) [R]. Two cases, so a lead and not a rule.
- **Trap in counting wrong homes** [R]: an edit that merges two variables can lower the count although the original has two homes. rayman_recon adds a penalty when one home of ours stands for two. Not used here yet.
- **Always compile what a model predicts** and print both numbers. See the bug note in the main file, section 5.
