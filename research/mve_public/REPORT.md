# Public sources of the MVE movie library (2026-12-15)

Question (from the owner): which third-party code in MDK already has public source, so we need not reconstruct it?

| Component | Functions | State | Public source |
|---|---:|---|---|
| Watcom C runtime | 309 entries | 306 STRICT from the original library files (D37) | not needed |
| DirectX | import thunks only | done | SDK headers |
| Interplay MVE player (C part) | 64 | 51 STRICT, 13 held on boundary evidence | see below |
| Interplay MVE decoder (assembly) | `src/asm/mve_decode.asm`, `mve_vga.asm` | STRICT | see below |
| GIF writer | `src/share/gifwrite.c` | done except one held inline helper | names look derived from the public `compress`/GIF encoder code |
| Everything else | | Shiny's own code | none found |

Read through the GitHub API on 2026-12-15. Nothing was built or run, and no code was copied into `src/`.

- **NBlood/Redneck-Rampage-RE, `mve/`**: a byte-matching reconstruction of the DOS version of the same library, built
  there with Watcom 9.5a and MASM 6.1a. It also holds a file named `MVELIB32.LIB` (74,240 bytes), which was not
  downloaded. The repository declares no licence, so it is evidence only.
- **klei1984/max, `src/mvelib32.c`** (MIT): a port of the library used by M.A.X. The same names.
- DescentNetwork/libmve-lgpl2.1 and the d2x/Descent 3 `libmve` are independent decoders, not this library.

MDK links a Windows build of the library (MSVC 4.2 shape, DirectDraw output), so the DOS files cannot replace ours.
They supply names and independent function boundaries.

## The 13 held entries

All 13 lack callers in MDK, so our binary alone does not prove that they are separate functions. The public
reconstruction has a separate function with the same parameters and effects at the same position in the file order:

| VA | Bytes | Ours | Public name | Agreement |
|---|---:|---|---|---|
| 00485ba0 | 25 | not written into a TU | none found | no public counterpart identified |
| 00485be0 | 24 | not written into a TU | MVE_memIO | hands (pointer, size) to MemInit for the input buffer |
| 00485d40 | 37 | not written into a TU | ForceVres350 | passes 167, 420, 350, 370, 0, 0, 0, 0, the same eight constants |
| 00485e80 | 21 | movie_use_default_mode | MVE_gfxReset | sets sf_auto = 1 and sf_auto_mode = 0 |
| 00485eb0 | 10 | movie_set_control | MVE_rmCallbacks | stores the control callback |
| 00485ec0 | 10 | movie_set_video_flags | MVE_rmFastMode | stores the option |
| 00485ed0 | 29 | movie_set_horizontal_divisor | MVE_rmHScale | 3 or else 4 |
| 00485ef0 | 25 | movie_frame_counts | MVE_rmFrameCounts | two counters through pointers |
| 00487520 | 97 | movie_play | MVE_RunMovie | prepare, step, control, hold loops, then end |
| 00487590 | 84 | movie_play_without_cleanup | MVE_RunMovieContinue | the same without the final end call |
| 00487670 | 167 | movie_error_string | MVE_strerror | table of messages, clamped at 2 |
| 00487720 | 207 | movie_open_context | MVE_frOpen | allocate, clear, save/load, first record |
| 00487970 | 610 | movie_step_context | MVE_frGet | opcode switch 0, 1, 5, 7, 15, 17 |

The last ten are written. In a trial publish on 2026-12-15 seven reported "boundary needs review" as the only
problem. `_movie_set_control`, `_movie_play` and `_movie_play_without_cleanup` also need the identity of
`movie_control` @0059a584. The trial changed no accepted state. Decision D46 in docs/decisions.md proposes the
boundary rule.
