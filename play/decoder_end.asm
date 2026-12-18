; Experimental overlay for tools/playbuild.py only, never part of the accepted ledger.
; movie_make_decoder_writable (src/movie/mve_player.c) unprotects the decoder from its first routine up to this
; label. In the original the decoder module was the last code, so its end coincided with the first import thunk
; (catalog name set_file_pointer_thunk, 0048e13c). Linked after src/asm/mve_decode.asm, this label lies at or
; after the end of the decoder, which is all the reader needs. The ledger cannot hold it in mve_decode.asm,
; because the comparator accepts no public at the end of a segment.
.386
.model flat
.code
public _set_file_pointer_thunk
_set_file_pointer_thunk:
end
