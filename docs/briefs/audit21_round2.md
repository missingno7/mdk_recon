Round 2 for lane {lane}. Same rules, same directory. Open here: {funcs}

Five functions of round 1 became exact (draw_diagnostic_lines_, SAVE_ReadTravData_, draw_effect_, STREAM_DrawClippedTri_, DAMP_HandleSliding_), three of them with one wrong stack home or fewer before. What closed them:
1. **One variable with two roles.** DAMP_HandleSliding_: the turn of this frame (`angle = rot * SECONDS`) and the blended heading much later are ONE function-level float. As two variables no order of 600,000 versions was exact; as one it took 15 seconds.
   The PS1 list of locals shows which names the author declared at function level (block @0) and which in inner blocks. PC code may reuse one of them where you have two.
2. **Every local has its own scope.** draw_effect_: `result_b` at function level and `result_a`, its twin, in the last block. Never sample the scope of a pair together.
3. **Read the holes in the original's frame.** Homes that the original never touches belong to variables that live in registers or on the x87 stack. List the holes with their sizes (4 or 8 bytes), compare with ours
   (`python build/w12/homes.py TRACE.json FRAMESIZE` prints every name with its home from the trace.json that order.py writes): a hole of 8 where we have two means one `double` temporary less, and so on. That tells the number and the type of the variables you cannot see.
4. A draft can name a wrong global: masked addresses hide that. Compare the store order and the target of every global with original.txt.

**Searches: use the search server, not your own pool.** Your sandbox may not create process pools, so forms.py ran serially for you and tried 50 times fewer versions than it should. Write a job file
`build/lanes/{lane}/queue/NAME.job` (create the directory):
  {"kind": "forms", "tu": "src/main/x.c", "target": "name_=VA", "file": "build/lanes/{lane}/.../copy.c", "template": "build/lanes/{lane}/.../t.txt", "minutes": 4, "seed": 1}
and wait until NAME.done exists (a loop of `Start-Sleep 5`). NAME.log is the output (best score per choice: read it, an alternative that is never near the best is excluded), NAME/best1.c or NAME/exact1.c the versions. About 100,000 versions in 3 minutes.
`"kind": "order"` (no template) computes the declaration order of one version with the right instructions and writes NAME_ordered.c. At most two jobs waiting at a time.
So make WIDE templates now: the scope of every local (function, block), every pair of variables that could be one, float/double, temporaries present or written inline, all orders of independent statements, if/else and loop forms. 8 to 20 choices per template are fine.
Read the result, remove what is excluded, add what is missing, repeat. Stop when four wide templates in a row with new causes give nothing.

{hint}

Deliver as before (exact.c, or plain.c when it improved, and a new section at the top of AUDIT.md of at most 25 lines: what was tried, what is excluded, first remaining difference). Clean indentation in exact.c. Names that the gate accepts: use the names of
config/symbols.json for globals and functions.
Final answer: `STATUS: ...`, at most 12 lines.
