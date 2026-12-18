# st4 | small BSS pools and movie storage

HEAD 85972d2. WLINK 11.0 without UNDEFSOK went from **479 to 383** unresolved.
The link resolved all 96 assigned names and added none. The seven intervals contain 970 HIGHLOW
references. The clean checkout differs from the 478-name image3 trial by `_set_file_pointer_thunk`
(00486104 points to 0048e13c). This is a decoder boundary outside the assigned storage.
The remaining `_movie_buffer` at 4911b0 belongs to the options pool. Full lists in the st4 worktree
are `build/before.txt` and `build/play/unresolved.txt`. WLINK still exits 1. No game executable ran.

## Definitions in source (10)

- main.c emits save_preview, diagnostic_buffer and gameInitialized at +0, +3648 and +3904.
  Main lies between sprite_draw and 3d_sound in D34 order. Its 16-aligned start is 4d0c10.
  The independent save, diagnostic and font readers agree with those offsets. 3DFX and 95 repeat
  both strides from 4c2060 and 49f010 (research/data1/census.csv). WinMain loads the font and
  PS1 MAIN has font_table. The main assignment is inferred, with no D39 credit from draft WinMain.
  The 256-byte diagnostic span reaches that pointer in all three images. sprintf supplies
  no exact array bound, so an unused suffix cannot be excluded. No extra alignment bytes claimed.
- tr_damp.c emits next_damp_animpri, roll_set and next_damp_anim at 57ff70 +0/+4/+8.
  Only draw_damp uses muzzle_x, muzzle_y, player_sprite and muzzle_sprite, now static locals
  at +12/+16/+20/+24. Their values must persist between stereo passes. PS1 did_camera_roll
  is static. The 28-byte contribution has 148 direct witnesses and six excluded draft snowboard sites.
  No block access supports combining these scalars into a struct.
- The save/load and traversal paths now share Thumbnail (palette at +0, 45 x 64 picture at +768).
  Corrected traversal's save prototypes and address arguments. The PS1-compatible MESSAGES record is shared
  through message.h. Queue indices +88/+92 and four 12-byte entries from +96 end at +144.

## Experimental play/st4.c (86)

- Local fp_mode at +3908 would remove its required hypothesis witness. inasm_fistp_temp and fp_control use distinct dwords
  at 4d3a38/3c outside their readers' contributions. MDK95 also uses the pair as qword scratch
  (research/round7/r7align). No such access in MDKD3D. Pinned headers unchanged.
- msg in message.c failed local proof at 425806 (indexed msg-1, research/data2). Local display_row,
  previous_mode and stream_light would reopen 2, 2 and 3 functions respectively under D39.
  stream_light uses the 56-byte matdef with bitmap +36 and texture +52. slide_slope_x,
  slide_slope_y and slide_heading still depend on the lone DAMP_HandleSliding reader. A trial definition
  placed Y before X at +8 and displaced next_damp_anim to +20.
- Movie names below omit `movie_`. The 18 initialized definitions reproduce 499cc8..499f0c in order.
  video_flags, display_mode, dpcm_delta, direct_draw, timer_started, drop_frame, previous_frame_dropped,
  direct_sound, sound_buffer, surface, previous_surface, show_callback, mode_initialized, current_mode,
  palette_callback, held, prepared, decoder_unprotected. All 580 bytes including explicit zeros agree
  with pe.load() after resolving 499ef0 to movie_setup_noop (485d20) and 499efc to movie_write_palette
  (48de71). The no-op cast relies on the target cdecl ABI. After calls at 4872e7 and 487311
  the caller drops 36 bytes. The default handler is a plain RET. Giving it nine parameters disturbed
  movie_program_vga at +13, so its accepted definition is unchanged. Byte indexes select signed
  16-bit deltas. A scratch player .data fits, but library boundaries remain unproved and the
  source gate rejects the numeric table. MSVC emits unsupported COMMONs for tentative definitions.
- Movie BSS (58) uses the existing C types and assembly widths, including three byte-sized dimensions.
  audio_read_index, audio_caps, screen_width, bank_switch, frames_dropped, audio_compressed, input_buffer,
  chunk, audio_16bit, audio_write_pos, frames_shown, screen_height, display_height, gradient_palette,
  alloc, control, dst_x, dst_y, audio_packet_bytes, stream, chunk_offset, free, audio_stereo, chunk_data,
  audio_positions, clock_period, display_width, track_mask, clock_deadline, read, audio_write_index,
  decoder_buffer, pixel_translation, block_skip_bytes, bank_aperture, bank_window, display_59a8c0,
  width_bytes, block_rows_bytes, display_pitch, bank_callback, palette_data, blocks_high, blocks_wide,
  bank_overlap, banks_per_window, field_count, change_width_bytes, change_x_bytes, change_y, change_rows,
  high_color, last_block_offset, height, pixels, previous_pixels, bank_size, screen_segment.
  MovieContext copies independent globals. MovieBuffer, MovieChunkHeader and MovieSoundCaps stay intact.
  The ring of 60 DWORDs, two RGB palettes and 256-word pixel lookup are separate. Last dword ends 59ac14.

## Checks

| Gate | HEAD | st4 |
|---|---:|---:|
| STRICT | 1,258 / 509,397 B | 1,258 / 509,397 B |
| Closed / pending | 1,164 / 94 | 1,164 / 94 |
| D39 discharges / placements | 239 / 38 | 250 / 39 |
| OBJECT_STRICT | 21 | 21 |

- Ran stable.py with 120 runs per affected unit and three jobs. main, tr_damp and message had one variant.
  tr_alcmd returned 1 (91 whole hashes, no function variation). A separate 120-build comparison found
  only .debug_info and .debug_line differed. All loadable bytes, PUBLICs and fixups were stable.
- Git Bash failed CreateFileMapping. Used relpub.py's same four claims with pubmk.py and promote.py
  --publish directly in this worktree. verify.replay passed on 120 units. The pending set is identical.
  All 11 new D39 records belong to tr_damp. D34 reproduced all 3,584 .idata bytes.
- Used temporary input junctions and PYTHONPATH pointing at build/ for sitecustomize.py, the 42-byte
  cwd and 29-byte include alias at build/st4/h. Longer includes lost tr_alcmd and setupob on HEAD.
  D34 header and inputs hashes refreshed. No gate rule, pinned helper, inventory or asset changed.
- Shared Git metadata is read-only. Used a private index and object directory under build/ for add -N
  and diff. Applying the patch to an independent HEAD index reproduced all ten files byte for byte.
