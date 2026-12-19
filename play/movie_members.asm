; Play-only library requests. No code, data or PUBLICs.
; Request the provisional globals and retain the complete movie API in
; archive order, including VGA and context which have no game caller.
; The player itself pulls the decoder.
.386
.model flat
extrn _movie_video_flags:dword
extrn _movie_memory:near
extrn mve_vga_:near
extrn _movie_set_graphics_mode:near
extrn _movie_open_context:near
end
