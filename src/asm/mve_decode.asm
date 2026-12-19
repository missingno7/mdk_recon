; MVE decoder and video helpers. All names are reconstructed.
; PUBLIC marks inventory boundaries (including internal paths) and two gap sentinels.
; Q12 uses ML 6.11d as a reproducing profile only. Historical assembler unknown.
; Cases 7 through A in both 8-bit tables remain DIFF. ML emits 38 E0 for
; CMP AL,AH at 16 sites where the image has 3A C4.
.386
.model flat
extrn _movie_display_mode:byte
extrn _movie_dpcm_delta:byte
extrn _movie_pixel_translation:byte
extrn _movie_block_skip_bytes:byte
extrn _movie_bank_aperture:byte
extrn _movie_bank_window:byte
extrn _movie_display_59a8c0:byte
extrn _movie_width_bytes:byte
extrn _movie_block_rows_bytes:byte
extrn _movie_display_pitch:byte
extrn _movie_bank_callback:byte
extrn _movie_palette_data:byte
extrn _movie_bank_overlap:byte
extrn _movie_banks_per_window:byte
extrn _movie_field_count:byte
extrn _movie_change_width_bytes:byte
extrn _movie_change_x_bytes:byte
extrn _movie_change_y:byte
extrn _movie_change_rows:byte
extrn _movie_high_color:byte
extrn _movie_last_block_offset:byte
extrn _movie_pixels:byte
extrn _movie_previous_pixels:byte
extrn _movie_bank_size:byte
extrn _movie_screen_segment:byte
.code

public _movie_decode_dpcm_mono
_movie_decode_dpcm_mono:
    push    ebp
    mov     ebp, esp
    push    esi
    push    edi
    push    ebx
    mov     eax, dword ptr [ebp + 014h]
    mov     ecx, dword ptr [ebp + 010h]
    jecxz   loc_487c58
    mov     esi, dword ptr [ebp + 0ch]
    mov     edi, dword ptr [ebp + 8]
    xor     ebx, ebx
loc_487c42:
    mov     bl, byte ptr [esi]
    add     esi, 1
    add     ax, word ptr FLAT:[ebx*2 + _movie_dpcm_delta]
    mov     word ptr [edi], ax
    add     edi, 2
    dec     ecx
    jne     loc_487c42
loc_487c58:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public _movie_decode_dpcm_stereo
_movie_decode_dpcm_stereo:
    push    ebp
    mov     ebp, esp
    push    esi
    push    edi
    push    ebx
    movzx   eax, word ptr [ebp + 014h]
    movzx   edx, word ptr [ebp + 016h]
    mov     ecx, dword ptr [ebp + 010h]
    jecxz   loc_487ca1
    mov     esi, dword ptr [ebp + 0ch]
    mov     edi, dword ptr [ebp + 8]
    xor     ebx, ebx
loc_487c78:
    mov     bl, byte ptr [esi]
    add     esi, 1
    add     ax, word ptr FLAT:[ebx*2 + _movie_dpcm_delta]
    mov     word ptr [edi], ax
    add     edi, 2
    mov     bl, byte ptr [esi]
    add     esi, 1
    add     dx, word ptr FLAT:[ebx*2 + _movie_dpcm_delta]
    mov     word ptr [edi], dx
    add     edi, 2
    dec     ecx
    jne     loc_487c78
loc_487ca1:
    shl     edx, 010h
    or      eax, edx
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

; Compute the destination and row increments for the changed rectangle.
public mve_487cab_
mve_487cab_:
    push    ebp
    mov     ebp, esp
    add     esp, -010h
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr FLAT:[_movie_previous_pixels]
    sub     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 0ch], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr [ebp + 0ch]
    shl     eax, 4
    mov     dword ptr FLAT:[_movie_change_x_bytes], eax
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 4
    mov     dword ptr FLAT:[_movie_change_width_bytes], eax
    mov     eax, dword ptr [ebp + 010h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_y], eax
    mov     eax, dword ptr [ebp + 018h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_rows], eax
    mov     eax, dword ptr FLAT:[_movie_block_rows_bytes]
    sub     eax, dword ptr FLAT:[_movie_change_width_bytes]
    mov     dword ptr [ebp - 8], eax
    mov     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 4], eax
    cmp     dword ptr [ebp + 0ch], 0
    jne     loc_487d22
    cmp     dword ptr [ebp + 010h], 0
    je      loc_487d36
loc_487d22:
    mov     eax, dword ptr FLAT:[_movie_change_y]
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     eax, dword ptr FLAT:[_movie_change_x_bytes]
    add     dword ptr [ebp - 4], eax
loc_487d36:
    mov     eax, dword ptr [ebp + 014h]
    mul     dword ptr [ebp + 018h]
    mul     ebx
    shl     eax, 1
    mov     dword ptr [ebp - 010h], eax
    mov     edi, dword ptr [ebp - 4]
    mov     edx, dword ptr FLAT:[_movie_last_block_offset]
    mov     ebx, dword ptr [ebp + 8]
    mov     esi, ebx
    add     esi, dword ptr [ebp - 010h]
    mov     cl, byte ptr FLAT:[_movie_field_count]
loc_487d5a:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 018h]
loc_487d5f:
    mov     cl, byte ptr [ebp + 014h]
loc_487d62:
    cmp     word ptr [ebx], 0
    je      loc_487d87
    add     edi, 010h
loc_487d6b:
    add     ebx, 2
    dec     cl
    jne     loc_487d62
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_487d5f
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_487d5a
    jmp     loc_487dbd
loc_487d87:
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    jmp     loc_487d6b
loc_487dbd:
    sub     ebx, dword ptr [ebp - 010h]
    mov     edi, dword ptr [ebp - 4]
    mov     cl, byte ptr FLAT:[_movie_field_count]
    xor     esi, esi
loc_487dcb:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 018h]
loc_487dd0:
    mov     cl, byte ptr [ebp + 014h]
loc_487dd3:
    or      si, word ptr [ebx]
    jg      loc_487dfe
    jl      loc_487dfc
    add     edi, 010h
loc_487ddd:
    add     ebx, 2
    dec     cl
    jne     loc_487dd3
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_487dd0
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_487dcb
    jmp     loc_487ecb
loc_487dfc:
    jmp     short loc_487e7b
loc_487dfe:
    lea     esi, [edi + esi*2 - 08000h]
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    xor     esi, esi
    jmp     loc_487ddd
loc_487e4b:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 018h]
loc_487e50:
    mov     cl, byte ptr [ebp + 014h]
loc_487e53:
    or      si, word ptr [ebx]
    jl      loc_487e7b
    jg      loc_487e79
    add     edi, 010h
loc_487e5d:
    add     ebx, 2
    dec     cl
    jne     loc_487e53
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_487e50
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_487e4b
    jmp     loc_487ecb
loc_487e79:
    jmp     loc_487dfe
loc_487e7b:
    lea     esi, [edi + esi*2 - 018000h]
    add     esi, dword ptr [ebp - 0ch]
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    xor     esi, esi
    jmp     loc_487e5d
loc_487ecb:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public mve_487ed0_
mve_487ed0_:
    push    ebp
    mov     ebp, esp
    add     esp, -010h
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr FLAT:[_movie_previous_pixels]
    sub     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 0ch], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 4
    mov     dword ptr FLAT:[_movie_change_x_bytes], eax
    mov     eax, dword ptr [ebp + 01ch]
    shl     eax, 4
    mov     dword ptr FLAT:[_movie_change_width_bytes], eax
    mov     eax, dword ptr [ebp + 018h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_y], eax
    mov     eax, dword ptr [ebp + 020h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_rows], eax
    mov     eax, dword ptr FLAT:[_movie_block_rows_bytes]
    sub     eax, dword ptr FLAT:[_movie_change_width_bytes]
    mov     dword ptr [ebp - 8], eax
    mov     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 4], eax
    cmp     dword ptr [ebp + 014h], 0
    jne     loc_487f47
    cmp     dword ptr [ebp + 018h], 0
    je      loc_487f5b
loc_487f47:
    mov     eax, dword ptr FLAT:[_movie_change_y]
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     eax, dword ptr FLAT:[_movie_change_x_bytes]
    add     dword ptr [ebp - 4], eax
loc_487f5b:
    mov     edi, dword ptr [ebp - 4]
    mov     edx, dword ptr FLAT:[_movie_last_block_offset]
    mov     esi, dword ptr [ebp + 010h]
    mov     ebx, dword ptr [ebp + 0ch]
    mov     eax, dword ptr [ebp + 8]
    mov     dword ptr [ebp - 010h], eax
    mov     eax, 0
    mov     cl, byte ptr FLAT:[_movie_field_count]
loc_487f7b:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 020h]
loc_487f80:
    mov     cl, byte ptr [ebp + 01ch]
loc_487f83:
    add     ax, ax
    ja      loc_487f93
    je      loc_487faf
    cmp     word ptr [ebx], 0
    je      loc_487fbb
    add     ebx, 2
loc_487f93:
    add     edi, 010h
loc_487f96:
    dec     cl
    jne     loc_487f83
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_487f80
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_487f7b
    jmp     loc_487ff4
loc_487faf:
    mov     eax, dword ptr [ebp - 010h]
    add     dword ptr [ebp - 010h], 2
    mov     ax, word ptr [eax]
    jmp     loc_487f83
loc_487fbb:
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    add     ebx, 2
    jmp     loc_487f96
loc_487ff4:
    mov     edi, dword ptr [ebp - 4]
    mov     ebx, dword ptr [ebp + 0ch]
    mov     eax, dword ptr [ebp + 8]
    mov     dword ptr [ebp - 010h], eax
    mov     eax, 0
    mov     cl, byte ptr FLAT:[_movie_field_count]
    xor     esi, esi
loc_48800d:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 020h]
loc_488012:
    mov     cl, byte ptr [ebp + 01ch]
loc_488015:
    add     ax, ax
    ja      loc_488026
    je      loc_488045
    or      si, word ptr [ebx]
    jg      loc_488056
    jl      loc_488051
    add     ebx, 2
loc_488026:
    add     edi, 010h
loc_488029:
    dec     cl
    jne     loc_488015
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_488012
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_48800d
    jmp     loc_48813f
loc_488045:
    mov     eax, dword ptr [ebp - 010h]
    add     dword ptr [ebp - 010h], 2
    mov     ax, word ptr [eax]
    jmp     loc_488015
loc_488051:
    jmp     loc_4880ec
loc_488056:
    lea     esi, [edi + esi*2 - 08000h]
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    xor     esi, esi
    add     ebx, 2
    jmp     loc_488029
loc_4880a6:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 020h]
loc_4880ab:
    mov     cl, byte ptr [ebp + 01ch]
loc_4880ae:
    add     ax, ax
    ja      loc_4880bf
    je      loc_4880db
    or      si, word ptr [ebx]
    jl      loc_4880ec
    jg      loc_4880e7
    add     ebx, 2
loc_4880bf:
    add     edi, 010h
loc_4880c2:
    dec     cl
    jne     loc_4880ae
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_4880ab
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_4880a6
    jmp     loc_48813f
loc_4880db:
    mov     eax, dword ptr [ebp - 010h]
    add     dword ptr [ebp - 010h], 2
    mov     ax, word ptr [eax]
    jmp     loc_4880ae
loc_4880e7:
    jmp     loc_488056
loc_4880ec:
    lea     esi, [edi + esi*2 - 018000h]
    add     esi, dword ptr [ebp - 0ch]
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    add     ebx, 2
    xor     esi, esi
    jmp     loc_4880c2
loc_48813f:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public _movie_decode_unmapped
_movie_decode_unmapped:
    push    ebp
    mov     ebp, esp
    add     esp, -010h
    push    esi
    push    edi
    push    ebx
    cmp     dword ptr FLAT:[_movie_high_color], 0
    je      loc_488172
    push    dword ptr [ebp + 018h]
    push    dword ptr [ebp + 014h]
    push    dword ptr [ebp + 010h]
    push    dword ptr [ebp + 0ch]
    push    dword ptr [ebp + 8]
    call    mve_487cab_
    add     esp, 014h
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret
loc_488172:
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr FLAT:[_movie_previous_pixels]
    sub     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 0ch], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr [ebp + 0ch]
    shl     eax, 3
    mov     dword ptr FLAT:[_movie_change_x_bytes], eax
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 3
    mov     dword ptr FLAT:[_movie_change_width_bytes], eax
    mov     eax, dword ptr [ebp + 010h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_y], eax
    mov     eax, dword ptr [ebp + 018h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_rows], eax
    mov     eax, dword ptr FLAT:[_movie_block_rows_bytes]
    sub     eax, dword ptr FLAT:[_movie_change_width_bytes]
    mov     dword ptr [ebp - 8], eax
    mov     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 4], eax
    cmp     dword ptr [ebp + 0ch], 0
    jne     loc_4881e0
    cmp     dword ptr [ebp + 010h], 0
    je      loc_4881f4
loc_4881e0:
    mov     eax, dword ptr FLAT:[_movie_change_y]
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     eax, dword ptr FLAT:[_movie_change_x_bytes]
    add     dword ptr [ebp - 4], eax
loc_4881f4:
    mov     eax, dword ptr [ebp + 014h]
    mul     dword ptr [ebp + 018h]
    mul     ebx
    shl     eax, 1
    mov     dword ptr [ebp - 010h], eax
    mov     edi, dword ptr [ebp - 4]
    mov     edx, dword ptr FLAT:[_movie_last_block_offset]
    mov     ebx, dword ptr [ebp + 8]
    mov     esi, ebx
    add     esi, dword ptr [ebp - 010h]
    mov     cl, byte ptr FLAT:[_movie_field_count]
loc_488218:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 018h]
loc_48821d:
    mov     cl, byte ptr [ebp + 014h]
loc_488220:
    cmp     word ptr [ebx], 0
    je      loc_488245
    add     edi, 8
loc_488229:
    add     ebx, 2
    dec     cl
    jne     loc_488220
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_48821d
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_488218
    jmp     loc_48826b
loc_488245:
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    jmp     loc_488229
loc_48826b:
    sub     ebx, dword ptr [ebp - 010h]
    mov     edi, dword ptr [ebp - 4]
    mov     cl, byte ptr FLAT:[_movie_field_count]
    xor     esi, esi
loc_488279:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 018h]
loc_48827e:
    mov     cl, byte ptr [ebp + 014h]
loc_488281:
    or      si, word ptr [ebx]
    jg      loc_4882ac
    jl      loc_4882aa
    add     edi, 8
loc_48828b:
    add     ebx, 2
    dec     cl
    jne     loc_488281
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_48827e
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_488279
    jmp     loc_488359
loc_4882aa:
    jmp     loc_488319
loc_4882ac:
    lea     esi, [esi + edi - 04000h]
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    xor     esi, esi
    jmp     loc_48828b
loc_4882e9:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 018h]
loc_4882ee:
    mov     cl, byte ptr [ebp + 014h]
loc_4882f1:
    or      si, word ptr [ebx]
    jl      loc_488319
    jg      loc_488317
    add     edi, 8
loc_4882fb:
    add     ebx, 2
    dec     cl
    jne     loc_4882f1
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_4882ee
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_4882e9
    jmp     loc_488359
loc_488317:
    jmp     loc_4882ac
loc_488319:
    lea     esi, [esi + edi - 0c000h]
    add     esi, dword ptr [ebp - 0ch]
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    xor     esi, esi
    jmp     loc_4882fb
loc_488359:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public _movie_decode_with_skip_map
_movie_decode_with_skip_map:
    push    ebp
    mov     ebp, esp
    add     esp, -010h
    push    esi
    push    edi
    push    ebx
    cmp     dword ptr FLAT:[_movie_high_color], 0
    je      loc_488392
    push    dword ptr [ebp + 020h]
    push    dword ptr [ebp + 01ch]
    push    dword ptr [ebp + 018h]
    push    dword ptr [ebp + 014h]
    push    dword ptr [ebp + 010h]
    push    dword ptr [ebp + 0ch]
    push    dword ptr [ebp + 8]
    call    mve_487ed0_
    add     esp, 01ch
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret
loc_488392:
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr FLAT:[_movie_previous_pixels]
    sub     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 0ch], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 3
    mov     dword ptr FLAT:[_movie_change_x_bytes], eax
    mov     eax, dword ptr [ebp + 01ch]
    shl     eax, 3
    mov     dword ptr FLAT:[_movie_change_width_bytes], eax
    mov     eax, dword ptr [ebp + 018h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_y], eax
    mov     eax, dword ptr [ebp + 020h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_rows], eax
    mov     eax, dword ptr FLAT:[_movie_block_rows_bytes]
    sub     eax, dword ptr FLAT:[_movie_change_width_bytes]
    mov     dword ptr [ebp - 8], eax
    mov     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 4], eax
    cmp     dword ptr [ebp + 014h], 0
    jne     loc_488400
    cmp     dword ptr [ebp + 018h], 0
    je      loc_488414
loc_488400:
    mov     eax, dword ptr FLAT:[_movie_change_y]
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     eax, dword ptr FLAT:[_movie_change_x_bytes]
    add     dword ptr [ebp - 4], eax
loc_488414:
    mov     edi, dword ptr [ebp - 4]
    mov     edx, dword ptr FLAT:[_movie_last_block_offset]
    mov     esi, dword ptr [ebp + 010h]
    mov     ebx, dword ptr [ebp + 0ch]
    mov     eax, dword ptr [ebp + 8]
    mov     dword ptr [ebp - 010h], eax
    mov     eax, 0
    mov     cl, byte ptr FLAT:[_movie_field_count]
loc_488434:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 020h]
loc_488439:
    mov     cl, byte ptr [ebp + 01ch]
loc_48843c:
    add     ax, ax
    ja      loc_48844c
    je      loc_488468
    cmp     word ptr [ebx], 0
    je      loc_488474
    add     ebx, 2
loc_48844c:
    add     edi, 8
loc_48844f:
    dec     cl
    jne     loc_48843c
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_488439
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_488434
    jmp     loc_48849d
loc_488468:
    mov     eax, dword ptr [ebp - 010h]
    add     dword ptr [ebp - 010h], 2
    mov     ax, word ptr [eax]
    jmp     loc_48843c
loc_488474:
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    add     edi, edx
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    add     ebx, 2
    jmp     loc_48844f
loc_48849d:
    mov     edi, dword ptr [ebp - 4]
    mov     ebx, dword ptr [ebp + 0ch]
    mov     eax, dword ptr [ebp + 8]
    mov     dword ptr [ebp - 010h], eax
    mov     eax, 0
    mov     cl, byte ptr FLAT:[_movie_field_count]
    xor     esi, esi
loc_4884b6:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 020h]
loc_4884bb:
    mov     cl, byte ptr [ebp + 01ch]
loc_4884be:
    add     ax, ax
    ja      loc_4884cf
    je      loc_4884ee
    or      si, word ptr [ebx]
    jg      loc_4884ff
    jl      loc_4884fa
    add     ebx, 2
loc_4884cf:
    add     edi, 8
loc_4884d2:
    dec     cl
    jne     loc_4884be
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_4884bb
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_4884b6
    jmp     loc_4885c8
loc_4884ee:
    mov     eax, dword ptr [ebp - 010h]
    add     dword ptr [ebp - 010h], 2
    mov     ax, word ptr [eax]
    jmp     loc_4884be
loc_4884fa:
    jmp     loc_488585
loc_4884ff:
    lea     esi, [esi + edi - 04000h]
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    xor     esi, esi
    add     ebx, 2
    jmp     loc_4884d2
loc_48853f:
    push    ecx
    push    edi
    mov     ch, byte ptr [ebp + 020h]
loc_488544:
    mov     cl, byte ptr [ebp + 01ch]
loc_488547:
    add     ax, ax
    ja      loc_488558
    je      loc_488574
    or      si, word ptr [ebx]
    jl      loc_488585
    jg      loc_488580
    add     ebx, 2
loc_488558:
    add     edi, 8
loc_48855b:
    dec     cl
    jne     loc_488547
    add     edi, dword ptr [ebp - 8]
    dec     ch
    jne     loc_488544
    pop     edi
    pop     ecx
    add     edi, dword ptr FLAT:[_movie_width_bytes]
    dec     cl
    jne     loc_48853f
    jmp     loc_4885c8
loc_488574:
    mov     eax, dword ptr [ebp - 010h]
    add     dword ptr [ebp - 010h], 2
    mov     ax, word ptr [eax]
    jmp     loc_488547
loc_488580:
    jmp     loc_4884ff
loc_488585:
    lea     esi, [esi + edi - 0c000h]
    add     esi, dword ptr [ebp - 0ch]
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    add     esi, edx
    add     edi, edx
    movsd
    movsd
    sub     edi, dword ptr FLAT:[_movie_block_skip_bytes]
    add     ebx, 2
    xor     esi, esi
    jmp     loc_48855b
loc_4885c8:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

.data
; Signed vertical byte to row displacement, initialized by _movie_decode_tables.
row_offsets dd 256 dup (0)
.code

; Build signed row displacements for motion vectors.
public _movie_decode_tables
_movie_decode_tables:
    push    esi
    push    edi
    push    ebx
    mov     edi, offset FLAT:row_offsets
    mov     ebx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, 0
    mov     ecx, 080h
loc_4885e5:
    mov     dword ptr [edi], eax
    add     edi, 4
    add     eax, ebx
    dec     ecx
    jne     loc_4885e5
    mov     eax, ebx
    shl     eax, 7
    neg     eax
    mov     ecx, 080h
loc_4885fb:
    mov     dword ptr [edi], eax
    add     edi, 4
    add     eax, ebx
    dec     ecx
    jne     loc_4885fb
    pop     ebx
    pop     edi
    pop     esi
    ret

.data
; Signed x in the low byte, signed y in the high byte.
near_vectors dw 0f8f8h, 0f8f9h, 0f8fah, 0f8fbh, 0f8fch, 0f8fdh
    dw 0f8feh, 0f8ffh, 0f800h, 0f801h, 0f802h, 0f803h
    dw 0f804h, 0f805h, 0f806h, 0f807h, 0f9f8h, 0f9f9h
    dw 0f9fah, 0f9fbh, 0f9fch, 0f9fdh, 0f9feh, 0f9ffh
    dw 0f900h, 0f901h, 0f902h, 0f903h, 0f904h, 0f905h
    dw 0f906h, 0f907h, 0faf8h, 0faf9h, 0fafah, 0fafbh
    dw 0fafch, 0fafdh, 0fafeh, 0faffh, 0fa00h, 0fa01h
    dw 0fa02h, 0fa03h, 0fa04h, 0fa05h, 0fa06h, 0fa07h
    dw 0fbf8h, 0fbf9h, 0fbfah, 0fbfbh, 0fbfch, 0fbfdh
    dw 0fbfeh, 0fbffh, 0fb00h, 0fb01h, 0fb02h, 0fb03h
    dw 0fb04h, 0fb05h, 0fb06h, 0fb07h, 0fcf8h, 0fcf9h
    dw 0fcfah, 0fcfbh, 0fcfch, 0fcfdh, 0fcfeh, 0fcffh
    dw 0fc00h, 0fc01h, 0fc02h, 0fc03h, 0fc04h, 0fc05h
    dw 0fc06h, 0fc07h, 0fdf8h, 0fdf9h, 0fdfah, 0fdfbh
    dw 0fdfch, 0fdfdh, 0fdfeh, 0fdffh, 0fd00h, 0fd01h
    dw 0fd02h, 0fd03h, 0fd04h, 0fd05h, 0fd06h, 0fd07h
    dw 0fef8h, 0fef9h, 0fefah, 0fefbh, 0fefch, 0fefdh
    dw 0fefeh, 0feffh, 0fe00h, 0fe01h, 0fe02h, 0fe03h
    dw 0fe04h, 0fe05h, 0fe06h, 0fe07h, 0fff8h, 0fff9h
    dw 0fffah, 0fffbh, 0fffch, 0fffdh, 0fffeh, 0ffffh
    dw 0ff00h, 0ff01h, 0ff02h, 0ff03h, 0ff04h, 0ff05h
    dw 0ff06h, 0ff07h, 000f8h, 000f9h, 000fah, 000fbh
    dw 000fch, 000fdh, 000feh, 000ffh, 00000h, 00001h
    dw 00002h, 00003h, 00004h, 00005h, 00006h, 00007h
    dw 001f8h, 001f9h, 001fah, 001fbh, 001fch, 001fdh
    dw 001feh, 001ffh, 00100h, 00101h, 00102h, 00103h
    dw 00104h, 00105h, 00106h, 00107h, 002f8h, 002f9h
    dw 002fah, 002fbh, 002fch, 002fdh, 002feh, 002ffh
    dw 00200h, 00201h, 00202h, 00203h, 00204h, 00205h
    dw 00206h, 00207h, 003f8h, 003f9h, 003fah, 003fbh
    dw 003fch, 003fdh, 003feh, 003ffh, 00300h, 00301h
    dw 00302h, 00303h, 00304h, 00305h, 00306h, 00307h
    dw 004f8h, 004f9h, 004fah, 004fbh, 004fch, 004fdh
    dw 004feh, 004ffh, 00400h, 00401h, 00402h, 00403h
    dw 00404h, 00405h, 00406h, 00407h, 005f8h, 005f9h
    dw 005fah, 005fbh, 005fch, 005fdh, 005feh, 005ffh
    dw 00500h, 00501h, 00502h, 00503h, 00504h, 00505h
    dw 00506h, 00507h, 006f8h, 006f9h, 006fah, 006fbh
    dw 006fch, 006fdh, 006feh, 006ffh, 00600h, 00601h
    dw 00602h, 00603h, 00604h, 00605h, 00606h, 00607h
    dw 007f8h, 007f9h, 007fah, 007fbh, 007fch, 007fdh
    dw 007feh, 007ffh, 00700h, 00701h, 00702h, 00703h
    dw 00704h, 00705h, 00706h, 00707h
; Signed x in the low byte, signed y in the high byte.
motion_pairs dw 00008h, 00009h, 0000ah, 0000bh, 0000ch, 0000dh
    dw 0000eh, 00108h, 00109h, 0010ah, 0010bh, 0010ch
    dw 0010dh, 0010eh, 00208h, 00209h, 0020ah, 0020bh
    dw 0020ch, 0020dh, 0020eh, 00308h, 00309h, 0030ah
    dw 0030bh, 0030ch, 0030dh, 0030eh, 00408h, 00409h
    dw 0040ah, 0040bh, 0040ch, 0040dh, 0040eh, 00508h
    dw 00509h, 0050ah, 0050bh, 0050ch, 0050dh, 0050eh
    dw 00608h, 00609h, 0060ah, 0060bh, 0060ch, 0060dh
    dw 0060eh, 00708h, 00709h, 0070ah, 0070bh, 0070ch
    dw 0070dh, 0070eh, 008f2h, 008f3h, 008f4h, 008f5h
    dw 008f6h, 008f7h, 008f8h, 008f9h, 008fah, 008fbh
    dw 008fch, 008fdh, 008feh, 008ffh, 00800h, 00801h
    dw 00802h, 00803h, 00804h, 00805h, 00806h, 00807h
    dw 00808h, 00809h, 0080ah, 0080bh, 0080ch, 0080dh
    dw 0080eh, 009f2h, 009f3h, 009f4h, 009f5h, 009f6h
    dw 009f7h, 009f8h, 009f9h, 009fah, 009fbh, 009fch
    dw 009fdh, 009feh, 009ffh, 00900h, 00901h, 00902h
    dw 00903h, 00904h, 00905h, 00906h, 00907h, 00908h
    dw 00909h, 0090ah, 0090bh, 0090ch, 0090dh, 0090eh
    dw 00af2h, 00af3h, 00af4h, 00af5h, 00af6h, 00af7h
    dw 00af8h, 00af9h, 00afah, 00afbh, 00afch, 00afdh
    dw 00afeh, 00affh, 00a00h, 00a01h, 00a02h, 00a03h
    dw 00a04h, 00a05h, 00a06h, 00a07h, 00a08h, 00a09h
    dw 00a0ah, 00a0bh, 00a0ch, 00a0dh, 00a0eh, 00bf2h
    dw 00bf3h, 00bf4h, 00bf5h, 00bf6h, 00bf7h, 00bf8h
    dw 00bf9h, 00bfah, 00bfbh, 00bfch, 00bfdh, 00bfeh
    dw 00bffh, 00b00h, 00b01h, 00b02h, 00b03h, 00b04h
    dw 00b05h, 00b06h, 00b07h, 00b08h, 00b09h, 00b0ah
    dw 00b0bh, 00b0ch, 00b0dh, 00b0eh, 00cf2h, 00cf3h
    dw 00cf4h, 00cf5h, 00cf6h, 00cf7h, 00cf8h, 00cf9h
    dw 00cfah, 00cfbh, 00cfch, 00cfdh, 00cfeh, 00cffh
    dw 00c00h, 00c01h, 00c02h, 00c03h, 00c04h, 00c05h
    dw 00c06h, 00c07h, 00c08h, 00c09h, 00c0ah, 00c0bh
    dw 00c0ch, 00c0dh, 00c0eh, 00df2h, 00df3h, 00df4h
    dw 00df5h, 00df6h, 00df7h, 00df8h, 00df9h, 00dfah
    dw 00dfbh, 00dfch, 00dfdh, 00dfeh, 00dffh, 00d00h
    dw 00d01h, 00d02h, 00d03h, 00d04h, 00d05h, 00d06h
    dw 00d07h, 00d08h, 00d09h, 00d0ah, 00d0bh, 00d0ch
    dw 00d0dh, 00d0eh, 00ef2h, 00ef3h, 00ef4h, 00ef5h
    dw 00ef6h, 00ef7h, 00ef8h, 00ef9h, 00efah, 00efbh
    dw 00efch, 00efdh, 00efeh, 00effh, 00e00h, 00e01h
    dw 00e02h, 00e03h, 00e04h, 00e05h, 00e06h, 00e07h
    dw 00e08h, 00e09h, 00e0ah, 00e0bh
; Four ModR/M selectors per packed index. Register order [3, 1], index order [1, 0, 3, 2]
binary_swapped dd 0c3c3c3c3h, 0c3c3c1c3h, 0c3c3c3c1h, 0c3c3c1c1h, 0c1c3c3c3h, 0c1c3c1c3h
    dd 0c1c3c3c1h, 0c1c3c1c1h, 0c3c1c3c3h, 0c3c1c1c3h, 0c3c1c3c1h, 0c3c1c1c1h
    dd 0c1c1c3c3h, 0c1c1c1c3h, 0c1c1c3c1h, 0c1c1c1c1h
; Four ModR/M selectors per packed index. Register order [3, 2, 1, 5], index order [1, 0, 3, 2]
selector_pairs dd 0c3c3c3c3h, 0c3c3c2c3h, 0c3c3c1c3h, 0c3c3c5c3h, 0c3c3c3c2h, 0c3c3c2c2h
    dd 0c3c3c1c2h, 0c3c3c5c2h, 0c3c3c3c1h, 0c3c3c2c1h, 0c3c3c1c1h, 0c3c3c5c1h
    dd 0c3c3c3c5h, 0c3c3c2c5h, 0c3c3c1c5h, 0c3c3c5c5h, 0c2c3c3c3h, 0c2c3c2c3h
    dd 0c2c3c1c3h, 0c2c3c5c3h, 0c2c3c3c2h, 0c2c3c2c2h, 0c2c3c1c2h, 0c2c3c5c2h
    dd 0c2c3c3c1h, 0c2c3c2c1h, 0c2c3c1c1h, 0c2c3c5c1h, 0c2c3c3c5h, 0c2c3c2c5h
    dd 0c2c3c1c5h, 0c2c3c5c5h, 0c1c3c3c3h, 0c1c3c2c3h, 0c1c3c1c3h, 0c1c3c5c3h
    dd 0c1c3c3c2h, 0c1c3c2c2h, 0c1c3c1c2h, 0c1c3c5c2h, 0c1c3c3c1h, 0c1c3c2c1h
    dd 0c1c3c1c1h, 0c1c3c5c1h, 0c1c3c3c5h, 0c1c3c2c5h, 0c1c3c1c5h, 0c1c3c5c5h
    dd 0c5c3c3c3h, 0c5c3c2c3h, 0c5c3c1c3h, 0c5c3c5c3h, 0c5c3c3c2h, 0c5c3c2c2h
    dd 0c5c3c1c2h, 0c5c3c5c2h, 0c5c3c3c1h, 0c5c3c2c1h, 0c5c3c1c1h, 0c5c3c5c1h
    dd 0c5c3c3c5h, 0c5c3c2c5h, 0c5c3c1c5h, 0c5c3c5c5h, 0c3c2c3c3h, 0c3c2c2c3h
    dd 0c3c2c1c3h, 0c3c2c5c3h, 0c3c2c3c2h, 0c3c2c2c2h, 0c3c2c1c2h, 0c3c2c5c2h
    dd 0c3c2c3c1h, 0c3c2c2c1h, 0c3c2c1c1h, 0c3c2c5c1h, 0c3c2c3c5h, 0c3c2c2c5h
    dd 0c3c2c1c5h, 0c3c2c5c5h, 0c2c2c3c3h, 0c2c2c2c3h, 0c2c2c1c3h, 0c2c2c5c3h
    dd 0c2c2c3c2h, 0c2c2c2c2h, 0c2c2c1c2h, 0c2c2c5c2h, 0c2c2c3c1h, 0c2c2c2c1h
    dd 0c2c2c1c1h, 0c2c2c5c1h, 0c2c2c3c5h, 0c2c2c2c5h, 0c2c2c1c5h, 0c2c2c5c5h
    dd 0c1c2c3c3h, 0c1c2c2c3h, 0c1c2c1c3h, 0c1c2c5c3h, 0c1c2c3c2h, 0c1c2c2c2h
    dd 0c1c2c1c2h, 0c1c2c5c2h, 0c1c2c3c1h, 0c1c2c2c1h, 0c1c2c1c1h, 0c1c2c5c1h
    dd 0c1c2c3c5h, 0c1c2c2c5h, 0c1c2c1c5h, 0c1c2c5c5h, 0c5c2c3c3h, 0c5c2c2c3h
    dd 0c5c2c1c3h, 0c5c2c5c3h, 0c5c2c3c2h, 0c5c2c2c2h, 0c5c2c1c2h, 0c5c2c5c2h
    dd 0c5c2c3c1h, 0c5c2c2c1h, 0c5c2c1c1h, 0c5c2c5c1h, 0c5c2c3c5h, 0c5c2c2c5h
    dd 0c5c2c1c5h, 0c5c2c5c5h, 0c3c1c3c3h, 0c3c1c2c3h, 0c3c1c1c3h, 0c3c1c5c3h
    dd 0c3c1c3c2h, 0c3c1c2c2h, 0c3c1c1c2h, 0c3c1c5c2h, 0c3c1c3c1h, 0c3c1c2c1h
    dd 0c3c1c1c1h, 0c3c1c5c1h, 0c3c1c3c5h, 0c3c1c2c5h, 0c3c1c1c5h, 0c3c1c5c5h
    dd 0c2c1c3c3h, 0c2c1c2c3h, 0c2c1c1c3h, 0c2c1c5c3h, 0c2c1c3c2h, 0c2c1c2c2h
    dd 0c2c1c1c2h, 0c2c1c5c2h, 0c2c1c3c1h, 0c2c1c2c1h, 0c2c1c1c1h, 0c2c1c5c1h
    dd 0c2c1c3c5h, 0c2c1c2c5h, 0c2c1c1c5h, 0c2c1c5c5h, 0c1c1c3c3h, 0c1c1c2c3h
    dd 0c1c1c1c3h, 0c1c1c5c3h, 0c1c1c3c2h, 0c1c1c2c2h, 0c1c1c1c2h, 0c1c1c5c2h
    dd 0c1c1c3c1h, 0c1c1c2c1h, 0c1c1c1c1h, 0c1c1c5c1h, 0c1c1c3c5h, 0c1c1c2c5h
    dd 0c1c1c1c5h, 0c1c1c5c5h, 0c5c1c3c3h, 0c5c1c2c3h, 0c5c1c1c3h, 0c5c1c5c3h
    dd 0c5c1c3c2h, 0c5c1c2c2h, 0c5c1c1c2h, 0c5c1c5c2h, 0c5c1c3c1h, 0c5c1c2c1h
    dd 0c5c1c1c1h, 0c5c1c5c1h, 0c5c1c3c5h, 0c5c1c2c5h, 0c5c1c1c5h, 0c5c1c5c5h
    dd 0c3c5c3c3h, 0c3c5c2c3h, 0c3c5c1c3h, 0c3c5c5c3h, 0c3c5c3c2h, 0c3c5c2c2h
    dd 0c3c5c1c2h, 0c3c5c5c2h, 0c3c5c3c1h, 0c3c5c2c1h, 0c3c5c1c1h, 0c3c5c5c1h
    dd 0c3c5c3c5h, 0c3c5c2c5h, 0c3c5c1c5h, 0c3c5c5c5h, 0c2c5c3c3h, 0c2c5c2c3h
    dd 0c2c5c1c3h, 0c2c5c5c3h, 0c2c5c3c2h, 0c2c5c2c2h, 0c2c5c1c2h, 0c2c5c5c2h
    dd 0c2c5c3c1h, 0c2c5c2c1h, 0c2c5c1c1h, 0c2c5c5c1h, 0c2c5c3c5h, 0c2c5c2c5h
    dd 0c2c5c1c5h, 0c2c5c5c5h, 0c1c5c3c3h, 0c1c5c2c3h, 0c1c5c1c3h, 0c1c5c5c3h
    dd 0c1c5c3c2h, 0c1c5c2c2h, 0c1c5c1c2h, 0c1c5c5c2h, 0c1c5c3c1h, 0c1c5c2c1h
    dd 0c1c5c1c1h, 0c1c5c5c1h, 0c1c5c3c5h, 0c1c5c2c5h, 0c1c5c1c5h, 0c1c5c5c5h
    dd 0c5c5c3c3h, 0c5c5c2c3h, 0c5c5c1c3h, 0c5c5c5c3h, 0c5c5c3c2h, 0c5c5c2c2h
    dd 0c5c5c1c2h, 0c5c5c5c2h, 0c5c5c3c1h, 0c5c5c2c1h, 0c5c5c1c1h, 0c5c5c5c1h
    dd 0c5c5c3c5h, 0c5c5c2c5h, 0c5c5c1c5h, 0c5c5c5c5h
; Four ModR/M selectors per packed index. Register order [3, 7, 1, 5], index order [2, 3, 0, 1]
byte_selectors dd 0e3c3e3c3h, 0e3c7e3c3h, 0e3c1e3c3h, 0e3c5e3c3h, 0e7c3e3c3h, 0e7c7e3c3h
    dd 0e7c1e3c3h, 0e7c5e3c3h, 0e1c3e3c3h, 0e1c7e3c3h, 0e1c1e3c3h, 0e1c5e3c3h
    dd 0e5c3e3c3h, 0e5c7e3c3h, 0e5c1e3c3h, 0e5c5e3c3h, 0e3c3e3c7h, 0e3c7e3c7h
    dd 0e3c1e3c7h, 0e3c5e3c7h, 0e7c3e3c7h, 0e7c7e3c7h, 0e7c1e3c7h, 0e7c5e3c7h
    dd 0e1c3e3c7h, 0e1c7e3c7h, 0e1c1e3c7h, 0e1c5e3c7h, 0e5c3e3c7h, 0e5c7e3c7h
    dd 0e5c1e3c7h, 0e5c5e3c7h, 0e3c3e3c1h, 0e3c7e3c1h, 0e3c1e3c1h, 0e3c5e3c1h
    dd 0e7c3e3c1h, 0e7c7e3c1h, 0e7c1e3c1h, 0e7c5e3c1h, 0e1c3e3c1h, 0e1c7e3c1h
    dd 0e1c1e3c1h, 0e1c5e3c1h, 0e5c3e3c1h, 0e5c7e3c1h, 0e5c1e3c1h, 0e5c5e3c1h
    dd 0e3c3e3c5h, 0e3c7e3c5h, 0e3c1e3c5h, 0e3c5e3c5h, 0e7c3e3c5h, 0e7c7e3c5h
    dd 0e7c1e3c5h, 0e7c5e3c5h, 0e1c3e3c5h, 0e1c7e3c5h, 0e1c1e3c5h, 0e1c5e3c5h
    dd 0e5c3e3c5h, 0e5c7e3c5h, 0e5c1e3c5h, 0e5c5e3c5h, 0e3c3e7c3h, 0e3c7e7c3h
    dd 0e3c1e7c3h, 0e3c5e7c3h, 0e7c3e7c3h, 0e7c7e7c3h, 0e7c1e7c3h, 0e7c5e7c3h
    dd 0e1c3e7c3h, 0e1c7e7c3h, 0e1c1e7c3h, 0e1c5e7c3h, 0e5c3e7c3h, 0e5c7e7c3h
    dd 0e5c1e7c3h, 0e5c5e7c3h, 0e3c3e7c7h, 0e3c7e7c7h, 0e3c1e7c7h, 0e3c5e7c7h
    dd 0e7c3e7c7h, 0e7c7e7c7h, 0e7c1e7c7h, 0e7c5e7c7h, 0e1c3e7c7h, 0e1c7e7c7h
    dd 0e1c1e7c7h, 0e1c5e7c7h, 0e5c3e7c7h, 0e5c7e7c7h, 0e5c1e7c7h, 0e5c5e7c7h
    dd 0e3c3e7c1h, 0e3c7e7c1h, 0e3c1e7c1h, 0e3c5e7c1h, 0e7c3e7c1h, 0e7c7e7c1h
    dd 0e7c1e7c1h, 0e7c5e7c1h, 0e1c3e7c1h, 0e1c7e7c1h, 0e1c1e7c1h, 0e1c5e7c1h
    dd 0e5c3e7c1h, 0e5c7e7c1h, 0e5c1e7c1h, 0e5c5e7c1h, 0e3c3e7c5h, 0e3c7e7c5h
    dd 0e3c1e7c5h, 0e3c5e7c5h, 0e7c3e7c5h, 0e7c7e7c5h, 0e7c1e7c5h, 0e7c5e7c5h
    dd 0e1c3e7c5h, 0e1c7e7c5h, 0e1c1e7c5h, 0e1c5e7c5h, 0e5c3e7c5h, 0e5c7e7c5h
    dd 0e5c1e7c5h, 0e5c5e7c5h, 0e3c3e1c3h, 0e3c7e1c3h, 0e3c1e1c3h, 0e3c5e1c3h
    dd 0e7c3e1c3h, 0e7c7e1c3h, 0e7c1e1c3h, 0e7c5e1c3h, 0e1c3e1c3h, 0e1c7e1c3h
    dd 0e1c1e1c3h, 0e1c5e1c3h, 0e5c3e1c3h, 0e5c7e1c3h, 0e5c1e1c3h, 0e5c5e1c3h
    dd 0e3c3e1c7h, 0e3c7e1c7h, 0e3c1e1c7h, 0e3c5e1c7h, 0e7c3e1c7h, 0e7c7e1c7h
    dd 0e7c1e1c7h, 0e7c5e1c7h, 0e1c3e1c7h, 0e1c7e1c7h, 0e1c1e1c7h, 0e1c5e1c7h
    dd 0e5c3e1c7h, 0e5c7e1c7h, 0e5c1e1c7h, 0e5c5e1c7h, 0e3c3e1c1h, 0e3c7e1c1h
    dd 0e3c1e1c1h, 0e3c5e1c1h, 0e7c3e1c1h, 0e7c7e1c1h, 0e7c1e1c1h, 0e7c5e1c1h
    dd 0e1c3e1c1h, 0e1c7e1c1h, 0e1c1e1c1h, 0e1c5e1c1h, 0e5c3e1c1h, 0e5c7e1c1h
    dd 0e5c1e1c1h, 0e5c5e1c1h, 0e3c3e1c5h, 0e3c7e1c5h, 0e3c1e1c5h, 0e3c5e1c5h
    dd 0e7c3e1c5h, 0e7c7e1c5h, 0e7c1e1c5h, 0e7c5e1c5h, 0e1c3e1c5h, 0e1c7e1c5h
    dd 0e1c1e1c5h, 0e1c5e1c5h, 0e5c3e1c5h, 0e5c7e1c5h, 0e5c1e1c5h, 0e5c5e1c5h
    dd 0e3c3e5c3h, 0e3c7e5c3h, 0e3c1e5c3h, 0e3c5e5c3h, 0e7c3e5c3h, 0e7c7e5c3h
    dd 0e7c1e5c3h, 0e7c5e5c3h, 0e1c3e5c3h, 0e1c7e5c3h, 0e1c1e5c3h, 0e1c5e5c3h
    dd 0e5c3e5c3h, 0e5c7e5c3h, 0e5c1e5c3h, 0e5c5e5c3h, 0e3c3e5c7h, 0e3c7e5c7h
    dd 0e3c1e5c7h, 0e3c5e5c7h, 0e7c3e5c7h, 0e7c7e5c7h, 0e7c1e5c7h, 0e7c5e5c7h
    dd 0e1c3e5c7h, 0e1c7e5c7h, 0e1c1e5c7h, 0e1c5e5c7h, 0e5c3e5c7h, 0e5c7e5c7h
    dd 0e5c1e5c7h, 0e5c5e5c7h, 0e3c3e5c1h, 0e3c7e5c1h, 0e3c1e5c1h, 0e3c5e5c1h
    dd 0e7c3e5c1h, 0e7c7e5c1h, 0e7c1e5c1h, 0e7c5e5c1h, 0e1c3e5c1h, 0e1c7e5c1h
    dd 0e1c1e5c1h, 0e1c5e5c1h, 0e5c3e5c1h, 0e5c7e5c1h, 0e5c1e5c1h, 0e5c5e5c1h
    dd 0e3c3e5c5h, 0e3c7e5c5h, 0e3c1e5c5h, 0e3c5e5c5h, 0e7c3e5c5h, 0e7c7e5c5h
    dd 0e7c1e5c5h, 0e7c5e5c5h, 0e1c3e5c5h, 0e1c7e5c5h, 0e1c1e5c5h, 0e1c5e5c5h
    dd 0e5c3e5c5h, 0e5c7e5c5h, 0e5c1e5c5h, 0e5c5e5c5h
dispatch_a dd offset FLAT:mve_block_a_0_, offset FLAT:mve_block_a_1_, offset FLAT:mve_block_a_2_, offset FLAT:mve_block_a_3_, offset FLAT:mve_block_a_4_, offset FLAT:mve_block_a_5_
    dd offset FLAT:mve_block_a_6_, offset FLAT:mve_block_a_7_, offset FLAT:mve_block_a_8_, offset FLAT:mve_block_a_9_, offset FLAT:mve_block_a_a_, offset FLAT:mve_block_a_b_
    dd offset FLAT:mve_block_a_c_, offset FLAT:mve_block_a_d_, offset FLAT:mve_block_a_e_, offset FLAT:mve_block_a_f_
.code

; Packed 8-bit blocks. Each pair uses two return addresses and a table jump.
public _movie_decode_packed
; ESI reads the block stream. EDI addresses the destination.
_movie_decode_packed:
    push    ebp
    mov     ebp, esp
    add     esp, -014h
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr FLAT:[_movie_previous_pixels]
    sub     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 0ch], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr [ebp + 010h]
    shl     eax, 3
    mov     dword ptr FLAT:[_movie_change_x_bytes], eax
    mov     eax, dword ptr [ebp + 018h]
    shl     eax, 3
    mov     dword ptr FLAT:[_movie_change_width_bytes], eax
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_y], eax
    mov     eax, dword ptr [ebp + 01ch]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_rows], eax
    mov     eax, dword ptr FLAT:[_movie_block_rows_bytes]
    sub     eax, dword ptr FLAT:[_movie_change_width_bytes]
    mov     dword ptr [ebp - 8], eax
    mov     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 4], eax
    cmp     dword ptr [ebp + 010h], 0
    jne     loc_488680
    cmp     dword ptr [ebp + 014h], 0
    je      loc_488694
loc_488680:
    mov     eax, dword ptr FLAT:[_movie_change_y]
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     eax, dword ptr FLAT:[_movie_change_x_bytes]
    add     dword ptr [ebp - 4], eax
loc_488694:
    mov     eax, dword ptr FLAT:[_movie_block_skip_bytes]
    sub     eax, 8
    mov     dword ptr [ebp - 010h], eax
    mov     esi, dword ptr [ebp + 0ch]
    mov     edi, dword ptr [ebp - 4]
loc_4886a5:
    mov     eax, dword ptr [ebp + 018h]
    shr     eax, 1
    mov     dword ptr [ebp - 014h], eax
    align 4

public mve_next_pair_a_
mve_next_pair_a_:
    dec     dword ptr [ebp - 014h]
    js      loc_4886db
    mov     ebx, dword ptr [ebp + 8]
    mov     al, byte ptr [ebx]
    inc     ebx
    mov     dword ptr [ebp + 8], ebx
    xor     ebx, ebx
    mov     bl, al
    shr     bl, 4
    and     eax, 0fh
    ; RET chain runs low nibble, high nibble, then next pair.
    push    offset FLAT:mve_next_pair_a_
    push    dword ptr FLAT:[ebx*4 + dispatch_a]
    jmp     dword ptr FLAT:[eax*4 + dispatch_a]
loc_4886db:
    add     edi, dword ptr [ebp - 8]
    dec     dword ptr [ebp + 01ch]
    jne     loc_4886a5
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public mve_block_a_0_
mve_block_a_0_:
    mov     eax, dword ptr [ebp - 0ch]
    jmp     loc_48877c

public mve_block_a_1_
mve_block_a_1_:
    add     edi, 8
    ret

public mve_block_a_2_
mve_block_a_2_:
    xor     eax, eax
    mov     al, byte ptr [esi]
    inc     esi
    mov     ax, word ptr FLAT:[eax*2 + motion_pairs]
loc_488701:
    xor     ebx, ebx
    mov     bl, ah
    shl     eax, 018h
    sar     eax, 018h
    add     eax, dword ptr FLAT:[ebx*4 + row_offsets]
    jmp     loc_48877c

public mve_block_a_3_
mve_block_a_3_:
    xor     eax, eax
    mov     al, byte ptr [esi]
    inc     esi
    mov     ax, word ptr FLAT:[eax*2 + motion_pairs]
    neg     al
    neg     ah
    jmp     loc_488701
    align 4

public mve_block_a_4_
mve_block_a_4_:
    xor     eax, eax
    mov     al, byte ptr [esi]
    inc     esi
    mov     ax, word ptr FLAT:[eax*2 + near_vectors]
    jmp     loc_48873e
    align 4

public mve_block_a_5_
mve_block_a_5_:
    mov     ax, word ptr [esi]
    add     esi, 2
loc_48873e:
    xor     ebx, ebx
    mov     bl, ah
    shl     eax, 018h
    sar     eax, 018h
    add     eax, dword ptr FLAT:[ebx*4 + row_offsets]
    add     eax, dword ptr [ebp - 0ch]
    jmp     loc_48877c

public mve_block_a_6_
mve_block_a_6_:
    add     esp, 4
    add     ebx, 2
    align 4
loc_48875c:
    add     edi, 010h
    dec     ebx
    je      loc_488778
    dec     dword ptr [ebp - 014h]
    jns     loc_48875c
    add     edi, dword ptr [ebp - 8]
    dec     dword ptr [ebp + 01ch]
    mov     eax, dword ptr [ebp + 018h]
    shr     eax, 1
    dec     eax
    mov     dword ptr [ebp - 014h], eax
    jmp     loc_48875c
loc_488778:
    ret
    align 4
loc_48877c:
    mov     ebx, esi
    lea     esi, [edi + eax]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    sub     edi, dword ptr [ebp - 010h]
    mov     esi, ebx
    ret
    align 4

public mve_block_a_7_
mve_block_a_7_:
    mov     ax, word ptr [esi]
    cmp     al, ah
    ja      loc_4889a8
    xor     eax, eax
    mov     ecx, offset FLAT:selector_pairs
    mov     edx, offset FLAT:patch_4888d8 + 2
    mov     al, byte ptr [esi + 2]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 3]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bl
    mov     byte ptr [edx + 038h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 051h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bl
    mov     byte ptr [edx + 05ch], bh
    lea     edx, [edx + 064h]
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bl
    mov     byte ptr [edx + 038h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 051h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bl
    mov     byte ptr [edx + 05ch], bh
    push    ebp
    push    esi
    mov     cx, word ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    jmp     patch_4888d8
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_4888d8:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    pop     esi
    pop     ebp
    add     esi, 0ah
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_4889a8:
    xor     eax, eax
    mov     ecx, offset FLAT:binary_swapped
    mov     edx, offset FLAT:patch_488a24 + 2
    mov     al, byte ptr [esi + 2]
    and     al, 0fh
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0eh], bl
    mov     byte ptr [edx + 014h], bh
    mov     al, byte ptr [esi + 2]
    shr     al, 4
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 021h], bl
    mov     byte ptr [edx + 027h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 02fh], bl
    mov     byte ptr [edx + 035h], bh
    mov     al, byte ptr [esi + 3]
    and     al, 0fh
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 042h], bl
    mov     byte ptr [edx + 048h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 050h], bl
    mov     byte ptr [edx + 056h], bh
    mov     al, byte ptr [esi + 3]
    shr     al, 4
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 063h], bl
    mov     byte ptr [edx + 069h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 071h], bl
    mov     byte ptr [edx + 077h], bh
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     bx, word ptr [esi]
    mov     cl, bh
    mov     bh, bl
    mov     ch, cl
    jmp     patch_488a24
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_488a24:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     dword ptr [edi + 4], eax
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 4
    ret
    align 4

public mve_block_a_8_
mve_block_a_8_:
    mov     ax, word ptr [esi]
    cmp     al, ah
    ja      loc_488cb4
    xor     eax, eax
    mov     ecx, offset FLAT:selector_pairs
    mov     edx, offset FLAT:patch_488b90 + 2
    mov     al, byte ptr [esi + 2]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 013h], bh
    mov     al, byte ptr [esi + 3]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ah], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 027h], bl
    mov     byte ptr [edx + 02dh], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 049h], bl
    mov     byte ptr [edx + 04fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bl
    mov     byte ptr [edx + 05ch], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 063h], bl
    mov     byte ptr [edx + 069h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 070h], bl
    mov     byte ptr [edx + 076h], bh
    add     edx, 09bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 013h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ah], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 027h], bl
    mov     byte ptr [edx + 02dh], bh
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 049h], bl
    mov     byte ptr [edx + 04fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bl
    mov     byte ptr [edx + 05ch], bh
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 063h], bl
    mov     byte ptr [edx + 069h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 070h], bl
    mov     byte ptr [edx + 076h], bh
    push    ebp
    push    esi
    mov     cx, word ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    jmp     patch_488b90
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_488b90:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 4]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    lea     eax, [esi*8 - 4]
    sub     edi, eax
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 8]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 0ch]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    pop     esi
    pop     ebp
    add     esi, 010h
    sub     edi, 4
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_488cb4:
    mov     ax, word ptr [esi + 6]
    cmp     al, ah
    ja      loc_488e8c
    xor     eax, eax
    mov     ecx, offset FLAT:selector_pairs
    mov     edx, offset FLAT:patch_488d94 + 2
    mov     al, byte ptr [esi + 2]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 013h], bh
    mov     al, byte ptr [esi + 3]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ah], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 027h], bl
    mov     byte ptr [edx + 02dh], bh
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 034h], bl
    mov     byte ptr [edx + 03ah], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 047h], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 054h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05bh], bl
    mov     byte ptr [edx + 061h], bh
    add     edx, 086h
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 013h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ah], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 027h], bl
    mov     byte ptr [edx + 02dh], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 034h], bl
    mov     byte ptr [edx + 03ah], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 047h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 054h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05bh], bl
    mov     byte ptr [edx + 061h], bh
    push    ebp
    push    esi
    mov     cx, word ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    jmp     patch_488d94
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_488d94:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    lea     eax, [esi*8 - 4]
    sub     edi, eax
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 6]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    pop     esi
    pop     ebp
    add     esi, 0ch
    sub     edi, 4
    sub     edi, dword ptr [ebp - 010h]
    ret
loc_488e8c:
    xor     eax, eax
    mov     ecx, offset FLAT:selector_pairs
    mov     edx, offset FLAT:patch_488f60 + 2
    mov     al, byte ptr [esi + 2]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 3]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bl
    mov     byte ptr [edx + 038h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 051h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bl
    mov     byte ptr [edx + 05ch], bh
    add     edx, patch_488f60_second - patch_488f60
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bl
    mov     byte ptr [edx + 038h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 051h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bl
    mov     byte ptr [edx + 05ch], bh
    push    ebp
    push    esi
    mov     cx, word ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    jmp     patch_488f60
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_488f60:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 6]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
; The preceding selector stores rewrite ModR/M fields here.
patch_488f60_second:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    pop     esi
    pop     ebp
    add     esi, 0ch
    sub     edi, dword ptr [ebp - 010h]
    ret

public mve_block_a_9_
mve_block_a_9_:
    mov     eax, dword ptr [esi]
    cmp     al, ah
    ja      loc_4893c8
    shr     eax, 010h
    cmp     al, ah
    ja      loc_4892b8
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_4891c8 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ah], bl
    mov     byte ptr [edx + 03ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 047h], bl
    mov     byte ptr [edx + 049h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 050h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 057h], bl
    mov     byte ptr [edx + 059h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05eh], bl
    mov     byte ptr [edx + 060h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 064h], bl
    mov     byte ptr [edx + 066h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 06bh], bl
    mov     byte ptr [edx + 06dh], bh
    lea     edx, [edx + 074h]
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    mov     al, byte ptr [esi + 010h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ah], bl
    mov     byte ptr [edx + 03ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 011h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 047h], bl
    mov     byte ptr [edx + 049h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 050h], bh
    mov     al, byte ptr [esi + 012h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 057h], bl
    mov     byte ptr [edx + 059h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05eh], bl
    mov     byte ptr [edx + 060h], bh
    mov     al, byte ptr [esi + 013h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 064h], bl
    mov     byte ptr [edx + 066h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 06bh], bl
    mov     byte ptr [edx + 06dh], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_4891c8
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_4891c8:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     esi, 014h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_4892b8:
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48932c + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 017h], bl
    mov     byte ptr [edx + 010h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ch], bl
    mov     byte ptr [edx + 035h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 02ch], bl
    mov     byte ptr [edx + 025h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 061h], bl
    mov     byte ptr [edx + 05ah], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 051h], bl
    mov     byte ptr [edx + 04ah], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 086h], bl
    mov     byte ptr [edx + 07fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 076h], bl
    mov     byte ptr [edx + 06fh], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48932c
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48932c:
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    add     edi, edx
    add     esi, 8
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_4893c8:
    shr     eax, 010h
    cmp     al, ah
    ja      loc_489588
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_489498 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 0dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 02ah], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 01dh], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 047h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 03ah], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 06bh], bl
    mov     byte ptr [edx + 064h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05eh], bl
    mov     byte ptr [edx + 057h], bh
    lea     edx, [edx + 074h]
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 0dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 02ah], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 01dh], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 047h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 03ah], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 06bh], bl
    mov     byte ptr [edx + 064h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05eh], bl
    mov     byte ptr [edx + 057h], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_489498
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_489498:
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     esi, 0ch
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_489588:
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_489654 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 010h], bl
    mov     byte ptr [edx + 012h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 017h], bl
    mov     byte ptr [edx + 019h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 027h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 02ch], bl
    mov     byte ptr [edx + 02eh], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 035h], bl
    mov     byte ptr [edx + 037h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03ch], bl
    mov     byte ptr [edx + 03eh], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04ah], bl
    mov     byte ptr [edx + 04ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 051h], bl
    mov     byte ptr [edx + 053h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 05ah], bl
    mov     byte ptr [edx + 05ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 061h], bl
    mov     byte ptr [edx + 063h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 06fh], bl
    mov     byte ptr [edx + 071h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 076h], bl
    mov     byte ptr [edx + 078h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 07fh], bl
    mov     byte ptr [edx + 081h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 086h], bl
    mov     byte ptr [edx + 088h], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_489654
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_489654:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    lea     edi, [edi + edx*2]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    add     edi, edx
    add     esi, 0ch
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_a_a_
mve_block_a_a_:
    mov     ax, word ptr [esi]
    cmp     al, ah
    ja      loc_489988
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48986c + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0fh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 016h], bl
    mov     byte ptr [edx + 018h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01eh], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 027h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02dh], bl
    mov     byte ptr [edx + 02fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 034h], bl
    mov     byte ptr [edx + 036h], bh
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 044h], bl
    mov     byte ptr [edx + 046h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 04dh], bh
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 053h], bl
    mov     byte ptr [edx + 055h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05ah], bl
    mov     byte ptr [edx + 05ch], bh
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 062h], bl
    mov     byte ptr [edx + 064h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 069h], bl
    mov     byte ptr [edx + 06bh], bh
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 071h], bl
    mov     byte ptr [edx + 073h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 078h], bl
    mov     byte ptr [edx + 07ah], bh
    lea     edx, [edx + 091h]
    mov     al, byte ptr [esi + 014h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 015h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0fh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 016h], bl
    mov     byte ptr [edx + 018h], bh
    mov     al, byte ptr [esi + 016h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01eh], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 027h], bh
    mov     al, byte ptr [esi + 017h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02dh], bl
    mov     byte ptr [edx + 02fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 034h], bl
    mov     byte ptr [edx + 036h], bh
    mov     al, byte ptr [esi + 01ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 044h], bl
    mov     byte ptr [edx + 046h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 04dh], bh
    mov     al, byte ptr [esi + 01dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 053h], bl
    mov     byte ptr [edx + 055h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05ah], bl
    mov     byte ptr [edx + 05ch], bh
    mov     al, byte ptr [esi + 01eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 062h], bl
    mov     byte ptr [edx + 064h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 069h], bl
    mov     byte ptr [edx + 06bh], bh
    mov     al, byte ptr [esi + 01fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 071h], bl
    mov     byte ptr [edx + 073h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 078h], bl
    mov     byte ptr [edx + 07ah], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48986c
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48986c:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     bx, word ptr [esi + 8]
    mov     cx, word ptr [esi + 0ah]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    lea     eax, [edx*8 - 4]
    sub     edi, eax
    mov     bx, word ptr [esi + 010h]
    mov     cx, word ptr [esi + 012h]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     bx, word ptr [esi + 018h]
    mov     cx, word ptr [esi + 01ah]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     esi, 020h
    sub     edi, 4
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_489988:
    mov     ax, word ptr [esi + 0ch]
    cmp     al, ah
    ja      loc_489c10
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_489b04 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0fh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 016h], bl
    mov     byte ptr [edx + 018h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01eh], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 027h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02dh], bl
    mov     byte ptr [edx + 02fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 034h], bl
    mov     byte ptr [edx + 036h], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ch], bl
    mov     byte ptr [edx + 03eh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 043h], bl
    mov     byte ptr [edx + 045h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 04dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 052h], bl
    mov     byte ptr [edx + 054h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 05ah], bl
    mov     byte ptr [edx + 05ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 061h], bl
    mov     byte ptr [edx + 063h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 069h], bl
    mov     byte ptr [edx + 06bh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 070h], bl
    mov     byte ptr [edx + 072h], bh
    lea     edx, [edx + 089h]
    mov     al, byte ptr [esi + 010h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 011h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0fh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 016h], bl
    mov     byte ptr [edx + 018h], bh
    mov     al, byte ptr [esi + 012h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01eh], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 027h], bh
    mov     al, byte ptr [esi + 013h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02dh], bl
    mov     byte ptr [edx + 02fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 034h], bl
    mov     byte ptr [edx + 036h], bh
    mov     al, byte ptr [esi + 014h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ch], bl
    mov     byte ptr [edx + 03eh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 043h], bl
    mov     byte ptr [edx + 045h], bh
    mov     al, byte ptr [esi + 015h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 04dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 052h], bl
    mov     byte ptr [edx + 054h], bh
    mov     al, byte ptr [esi + 016h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 05ah], bl
    mov     byte ptr [edx + 05ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 061h], bl
    mov     byte ptr [edx + 063h], bh
    mov     al, byte ptr [esi + 017h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 069h], bl
    mov     byte ptr [edx + 06bh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 070h], bl
    mov     byte ptr [edx + 072h], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_489b04
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_489b04:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    lea     eax, [edx*8 - 4]
    sub     edi, eax
    mov     bx, word ptr [esi + 0ch]
    mov     cx, word ptr [esi + 0eh]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     esi, 018h
    sub     edi, 4
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_489c10:
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_489d7c + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ah], bl
    mov     byte ptr [edx + 03ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 047h], bl
    mov     byte ptr [edx + 049h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 050h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 057h], bl
    mov     byte ptr [edx + 059h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05eh], bl
    mov     byte ptr [edx + 060h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 064h], bl
    mov     byte ptr [edx + 066h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 06bh], bl
    mov     byte ptr [edx + 06dh], bh
    lea     edx, [edx + 07ch]
    mov     al, byte ptr [esi + 010h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 011h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 012h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 013h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    mov     al, byte ptr [esi + 014h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ah], bl
    mov     byte ptr [edx + 03ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 015h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 047h], bl
    mov     byte ptr [edx + 049h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 050h], bh
    mov     al, byte ptr [esi + 016h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 057h], bl
    mov     byte ptr [edx + 059h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05eh], bl
    mov     byte ptr [edx + 060h], bh
    mov     al, byte ptr [esi + 017h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 064h], bl
    mov     byte ptr [edx + 066h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 06bh], bl
    mov     byte ptr [edx + 06dh], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_489d7c
; The preceding selector stores rewrite ModR/M fields here.
patch_489d7c:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     bx, word ptr [esi + 0ch]
    mov     cx, word ptr [esi + 0eh]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     esi, 018h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_a_b_
mve_block_a_b_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 010h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 014h]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 018h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 01ch]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 020h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 024h]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 028h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 02ch]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 030h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 034h]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 038h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 03ch]
    mov     dword ptr [edi + 4], eax
    add     esi, 040h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_a_c_
mve_block_a_c_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, dword ptr [esi]
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + edx], ebx
    shr     eax, 010h
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx + 4], ebx
    lea     edi, [edi + edx*2]
    mov     eax, dword ptr [esi + 4]
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + edx], ebx
    shr     eax, 010h
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx + 4], ebx
    lea     edi, [edi + edx*2]
    mov     eax, dword ptr [esi + 8]
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + edx], ebx
    shr     eax, 010h
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx + 4], ebx
    lea     edi, [edi + edx*2]
    mov     eax, dword ptr [esi + 0ch]
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + edx], ebx
    shr     eax, 010h
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx + 4], ebx
    add     edi, edx
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 010h
    ret
    align 4

public mve_block_a_d_
mve_block_a_d_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     cl, byte ptr [esi]
    mov     ch, cl
    mov     eax, ecx
    shl     eax, 010h
    mov     ax, cx
    mov     cl, byte ptr [esi + 1]
    mov     ch, cl
    mov     ebx, ecx
    shl     ebx, 010h
    mov     bx, cx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx], eax
    mov     dword ptr [edi + edx + 4], ebx
    lea     edi, [edi + edx*2]
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx], eax
    mov     dword ptr [edi + edx + 4], ebx
    lea     edi, [edi + edx*2]
    mov     cl, byte ptr [esi + 2]
    mov     ch, cl
    mov     eax, ecx
    shl     eax, 010h
    mov     ax, cx
    mov     cl, byte ptr [esi + 3]
    mov     ch, cl
    mov     ebx, ecx
    shl     ebx, 010h
    mov     bx, cx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx], eax
    mov     dword ptr [edi + edx + 4], ebx
    lea     edi, [edi + edx*2]
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], ebx
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 4
    ret
    align 4

public mve_block_a_e_
mve_block_a_e_:
    mov     bl, byte ptr [esi]
    inc     esi
    mov     bh, bl
    mov     eax, ebx
    shl     eax, 010h
    mov     ax, bx
    mov     ebx, eax
    jmp     loc_48a044

; Unowned RET and alignment. The preceding jump enters case F.
public mve_unused_ret_a_
mve_unused_ret_a_:
    ret
    align 4

public mve_block_a_f_
mve_block_a_f_:
    mov     bx, word ptr [esi]
    add     esi, 2
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     ebx, eax
    rol     ebx, 8
loc_48a044:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    sub     edi, dword ptr [ebp - 010h]
    ret

.data
dispatch_b dd offset FLAT:mve_block_b_0_, offset FLAT:mve_block_b_1_, offset FLAT:mve_block_b_2_, offset FLAT:mve_block_b_3_, offset FLAT:mve_block_b_4_, offset FLAT:mve_block_b_5_
    dd offset FLAT:mve_block_b_6_, offset FLAT:mve_block_b_7_, offset FLAT:mve_block_b_8_, offset FLAT:mve_block_b_9_, offset FLAT:mve_block_b_a_, offset FLAT:mve_block_b_b_
    dd offset FLAT:mve_block_b_c_, offset FLAT:mve_block_b_d_, offset FLAT:mve_block_b_e_, offset FLAT:mve_block_b_f_
.code

; Scaled 8-bit blocks. The two handlers share the driver frame.
public _movie_decode_packed_scaled
; ESI reads the block stream. EDI addresses the destination.
_movie_decode_packed_scaled:
    push    ebp
    mov     ebp, esp
    add     esp, -014h
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr FLAT:[_movie_previous_pixels]
    sub     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 0ch], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr [ebp + 010h]
    shl     eax, 3
    mov     dword ptr FLAT:[_movie_change_x_bytes], eax
    mov     eax, dword ptr [ebp + 018h]
    shl     eax, 3
    mov     dword ptr FLAT:[_movie_change_width_bytes], eax
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_y], eax
    mov     eax, dword ptr [ebp + 01ch]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_rows], eax
    mov     eax, dword ptr FLAT:[_movie_block_rows_bytes]
    sub     eax, dword ptr FLAT:[_movie_change_width_bytes]
    mov     dword ptr [ebp - 8], eax
    mov     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 4], eax
    cmp     dword ptr [ebp + 010h], 0
    jne     loc_48a0fb
    cmp     dword ptr [ebp + 014h], 0
    je      loc_48a10f
loc_48a0fb:
    mov     eax, dword ptr FLAT:[_movie_change_y]
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     eax, dword ptr FLAT:[_movie_change_x_bytes]
    add     dword ptr [ebp - 4], eax
loc_48a10f:
    mov     eax, dword ptr FLAT:[_movie_width_bytes]
    shl     eax, 2
    sub     eax, dword ptr FLAT:[_movie_change_width_bytes]
    mov     dword ptr [ebp - 8], eax
    shr     dword ptr FLAT:[_movie_change_rows], 1
    mov     eax, dword ptr FLAT:[_movie_width_bytes]
    lea     eax, [eax + eax*2 - 8]
    mov     dword ptr [ebp - 010h], eax
    mov     esi, dword ptr [ebp + 0ch]
    mov     edi, dword ptr [ebp - 4]
loc_48a138:
    mov     eax, dword ptr [ebp + 018h]
    shr     eax, 1
    mov     dword ptr [ebp - 014h], eax

public mve_next_pair_b_
mve_next_pair_b_:
    dec     dword ptr [ebp - 014h]
    js      loc_48a16b
    mov     ebx, dword ptr [ebp + 8]
    mov     al, byte ptr [ebx]
    inc     ebx
    mov     dword ptr [ebp + 8], ebx
    xor     ebx, ebx
    mov     bl, al
    shr     bl, 4
    and     eax, 0fh
    ; RET chain runs low nibble, high nibble, then next pair.
    push    offset FLAT:mve_next_pair_b_
    push    dword ptr FLAT:[ebx*4 + dispatch_b]
    jmp     dword ptr FLAT:[eax*4 + dispatch_b]
loc_48a16b:
    add     edi, dword ptr [ebp - 8]
    dec     dword ptr [ebp + 01ch]
    jne     loc_48a138
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public mve_block_b_0_
mve_block_b_0_:
    mov     eax, dword ptr [ebp - 0ch]
    jmp     loc_48a21c

public mve_block_b_1_
mve_block_b_1_:
    add     edi, 8
    ret

public mve_block_b_2_
mve_block_b_2_:
    xor     eax, eax
    mov     al, byte ptr [esi]
    inc     esi
    mov     ax, word ptr FLAT:[eax*2 + motion_pairs]
loc_48a191:
    xor     ebx, ebx
    mov     bl, ah
    shl     eax, 018h
    sar     eax, 018h
    add     bl, 080h
    adc     bl, 080h
    sar     bl, 1
    add     eax, dword ptr FLAT:[ebx*4 + row_offsets]
    jmp     loc_48a21c

public mve_block_b_3_
mve_block_b_3_:
    xor     eax, eax
    mov     al, byte ptr [esi]
    inc     esi
    mov     ax, word ptr FLAT:[eax*2 + motion_pairs]
    neg     al
    neg     ah
    jmp     loc_48a191
    align 4

public mve_block_b_4_
mve_block_b_4_:
    xor     eax, eax
    mov     al, byte ptr [esi]
    inc     esi
    mov     ax, word ptr FLAT:[eax*2 + near_vectors]
    jmp     loc_48a1d6
    align 4

public mve_block_b_5_
mve_block_b_5_:
    mov     ax, word ptr [esi]
    add     esi, 2
loc_48a1d6:
    xor     ebx, ebx
    mov     bl, ah
    shl     eax, 018h
    sar     eax, 018h
    add     bl, 080h
    adc     bl, 080h
    sar     bl, 1
    add     eax, dword ptr FLAT:[ebx*4 + row_offsets]
    add     eax, dword ptr [ebp - 0ch]
    jmp     loc_48a21c

public mve_block_b_6_
mve_block_b_6_:
    add     esp, 4
    add     ebx, 2
    align 4
loc_48a1fc:
    add     edi, 010h
    dec     ebx
    je      loc_48a218
    dec     dword ptr [ebp - 014h]
    jns     loc_48a1fc
    add     edi, dword ptr [ebp - 8]
    dec     dword ptr [ebp + 01ch]
    mov     eax, dword ptr [ebp + 018h]
    shr     eax, 1
    dec     eax
    mov     dword ptr [ebp - 014h], eax
    jmp     loc_48a1fc
loc_48a218:
    ret
    align 4
loc_48a21c:
    mov     ebx, esi
    lea     esi, [edi + eax]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    sub     edi, dword ptr [ebp - 010h]
    mov     esi, ebx
    ret
    align 4

public mve_block_b_7_
mve_block_b_7_:
    mov     ax, word ptr [esi]
    cmp     al, ah
    ja      loc_48a358
    xor     eax, eax
    mov     ecx, offset FLAT:selector_pairs
    mov     edx, offset FLAT:patch_48a2ec + 2
    mov     al, byte ptr [esi + 2]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    lea     edx, [edx + 032h]
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    push    ebp
    push    esi
    mov     cx, word ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    jmp     patch_48a2ec
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48a2ec:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    pop     esi
    pop     ebp
    add     esi, 0ah
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48a358:
    xor     eax, eax
    mov     ecx, offset FLAT:binary_swapped
    mov     edx, offset FLAT:patch_48a3d4 + 2
    mov     al, byte ptr [esi + 2]
    and     al, 0fh
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 2]
    shr     al, 4
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    mov     al, byte ptr [esi + 3]
    and     al, 0fh
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bl
    mov     byte ptr [edx + 038h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 3]
    shr     al, 4
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bl
    mov     byte ptr [edx + 051h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bl
    mov     byte ptr [edx + 05ch], bh
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     bx, word ptr [esi]
    mov     cl, bh
    mov     bh, bl
    mov     ch, cl
    jmp     patch_48a3d4
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48a3d4:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 4
    ret
    align 4

public mve_block_b_8_
mve_block_b_8_:
    mov     ax, word ptr [esi]
    cmp     al, ah
    ja      loc_48a594
    xor     eax, eax
    mov     ecx, offset FLAT:selector_pairs
    mov     edx, offset FLAT:patch_48a4d8 + 2
    mov     al, byte ptr [esi + 2]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    mov     al, byte ptr [esi + 3]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 013h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02fh], bl
    mov     byte ptr [edx + 035h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ch], bl
    mov     byte ptr [edx + 042h], bh
    add     edx, patch_48a4d8_second - patch_48a4d8
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 013h], bh
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02fh], bl
    mov     byte ptr [edx + 035h], bh
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ch], bl
    mov     byte ptr [edx + 042h], bh
    push    ebp
    push    esi
    mov     cx, word ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    jmp     patch_48a4d8
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48a4d8:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 4]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    lea     eax, [esi*4 - 4]
    sub     edi, eax
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 8]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
; The preceding selector stores rewrite ModR/M fields here.
patch_48a4d8_second:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 0ch]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    pop     esi
    pop     ebp
    add     esi, 010h
    sub     edi, 4
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48a594:
    mov     ax, word ptr [esi + 6]
    cmp     al, ah
    ja      loc_48a6bc
    xor     eax, eax
    mov     ecx, offset FLAT:selector_pairs
    mov     edx, offset FLAT:patch_48a62c + 2
    mov     al, byte ptr [esi + 2]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    mov     al, byte ptr [esi + 3]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 013h], bh
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ah], bl
    mov     byte ptr [edx + 020h], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 027h], bl
    mov     byte ptr [edx + 02dh], bh
    add     edx, patch_48a62c_second - patch_48a62c
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 013h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ah], bl
    mov     byte ptr [edx + 020h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 027h], bl
    mov     byte ptr [edx + 02dh], bh
    push    ebp
    push    esi
    mov     cx, word ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    jmp     patch_48a62c
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48a62c:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    lea     eax, [esi*4 - 4]
    sub     edi, eax
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 6]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
; The preceding selector stores rewrite ModR/M fields here.
patch_48a62c_second:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    pop     esi
    pop     ebp
    add     esi, 0ch
    sub     edi, 4
    sub     edi, dword ptr [ebp - 010h]
    ret
loc_48a6bc:
    xor     eax, eax
    mov     ecx, offset FLAT:selector_pairs
    mov     edx, offset FLAT:patch_48a73c + 2
    mov     al, byte ptr [esi + 2]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    add     edx, patch_48a73c_second - patch_48a73c
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 6], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bl
    mov     byte ptr [edx + 011h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 02ah], bh
    push    ebp
    push    esi
    mov     cx, word ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
    jmp     patch_48a73c
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48a73c:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     cx, word ptr [eax + 6]
    mov     bl, cl
    mov     bh, cl
    mov     dl, ch
    mov     dh, cl
    mov     al, ch
    mov     ah, ch
    mov     ebp, eax
; The preceding selector stores rewrite ModR/M fields here.
patch_48a73c_second:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    pop     esi
    pop     ebp
    add     esi, 0ch
    sub     edi, dword ptr [ebp - 010h]
    ret

public mve_block_b_9_
mve_block_b_9_:
    mov     eax, dword ptr [esi]
    cmp     al, ah
    ja      loc_48aa00
    shr     eax, 010h
    cmp     al, ah
    ja      loc_48a914
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48a898 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    lea     edx, [edx + 03ah]
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 010h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 011h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48a898
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48a898:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     esi, 014h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48a914:
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48a984 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 0dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 02ah], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 01dh], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 047h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 03ah], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 06bh], bl
    mov     byte ptr [edx + 064h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05eh], bl
    mov     byte ptr [edx + 057h], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48a984
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48a984:
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     esi, 8
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48aa00:
    shr     eax, 010h
    cmp     al, ah
    ja      loc_48aaf8
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48aa7c + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 0dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 02ah], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 01dh], bh
    lea     edx, [edx + 03ah]
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 0dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 02ah], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 01dh], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48aa7c
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48aa7c:
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi], eax
    mov     ah, bl
    mov     al, ah
    shl     eax, 010h
    mov     al, bl
    mov     ah, al
    mov     dword ptr [edi + 4], eax
    add     esi, 0ch
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48aaf8:
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48abbc + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 03ah], bl
    mov     byte ptr [edx + 03ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 041h], bl
    mov     byte ptr [edx + 043h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 047h], bl
    mov     byte ptr [edx + 049h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04eh], bl
    mov     byte ptr [edx + 050h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 057h], bl
    mov     byte ptr [edx + 059h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05eh], bl
    mov     byte ptr [edx + 060h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 064h], bl
    mov     byte ptr [edx + 066h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 06bh], bl
    mov     byte ptr [edx + 06dh], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48abbc
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48abbc:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     esi, 0ch
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_b_a_
mve_block_b_a_:
    mov     ax, word ptr [esi]
    cmp     al, ah
    ja      loc_48adac
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48ad08 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0fh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 016h], bl
    mov     byte ptr [edx + 018h], bh
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 026h], bl
    mov     byte ptr [edx + 028h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 02dh], bl
    mov     byte ptr [edx + 02fh], bh
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 035h], bl
    mov     byte ptr [edx + 037h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03ch], bl
    mov     byte ptr [edx + 03eh], bh
    lea     edx, [edx + 055h]
    mov     al, byte ptr [esi + 014h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 016h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0fh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 016h], bl
    mov     byte ptr [edx + 018h], bh
    mov     al, byte ptr [esi + 01ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 026h], bl
    mov     byte ptr [edx + 028h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 02dh], bl
    mov     byte ptr [edx + 02fh], bh
    mov     al, byte ptr [esi + 01eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 035h], bl
    mov     byte ptr [edx + 037h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03ch], bl
    mov     byte ptr [edx + 03eh], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48ad08
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48ad08:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     bx, word ptr [esi + 8]
    mov     cx, word ptr [esi + 0ah]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    lea     eax, [edx*4 - 4]
    sub     edi, eax
    mov     bx, word ptr [esi + 010h]
    mov     cx, word ptr [esi + 012h]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     bx, word ptr [esi + 018h]
    mov     cx, word ptr [esi + 01ah]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     esi, 020h
    sub     edi, 4
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48adac:
    mov     ax, word ptr [esi + 0ch]
    cmp     al, ah
    ja      loc_48af10
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48ae7c + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0fh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 016h], bl
    mov     byte ptr [edx + 018h], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01eh], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 027h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02dh], bl
    mov     byte ptr [edx + 02fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 034h], bl
    mov     byte ptr [edx + 036h], bh
    lea     edx, [edx + 04dh]
    mov     al, byte ptr [esi + 010h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 012h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0fh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 016h], bl
    mov     byte ptr [edx + 018h], bh
    mov     al, byte ptr [esi + 014h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01eh], bl
    mov     byte ptr [edx + 020h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 027h], bh
    mov     al, byte ptr [esi + 016h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02dh], bl
    mov     byte ptr [edx + 02fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 034h], bl
    mov     byte ptr [edx + 036h], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48ae7c
; The preceding selector stores rewrite ModR/M fields here.
patch_48ae7c:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    lea     eax, [edx*4 - 4]
    sub     edi, eax
    mov     bx, word ptr [esi + 0ch]
    mov     cx, word ptr [esi + 0eh]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    add     esi, 018h
    sub     edi, 4
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48af10:
    xor     eax, eax
    mov     ecx, offset FLAT:byte_selectors
    mov     edx, offset FLAT:patch_48afd4 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    lea     edx, [edx + 042h]
    mov     al, byte ptr [esi + 010h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 2], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 7], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 011h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0dh], bl
    mov     byte ptr [edx + 0fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 016h], bh
    mov     al, byte ptr [esi + 014h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01dh], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bl
    mov     byte ptr [edx + 026h], bh
    mov     al, byte ptr [esi + 015h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 031h], bl
    mov     byte ptr [edx + 033h], bh
    mov     bx, word ptr [esi]
    mov     cx, word ptr [esi + 2]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48afd4
; The preceding selector stores rewrite ModR/M fields here.
patch_48afd4:
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     bx, word ptr [esi + 0ch]
    mov     cx, word ptr [esi + 0eh]
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi], eax
    mov     al, bl
    mov     ah, bl
    shl     eax, 010h
    mov     al, bl
    mov     ah, bl
    mov     dword ptr [edi + 4], eax
    add     esi, 018h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_b_b_
mve_block_b_b_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 010h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 014h]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 020h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 024h]
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 030h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 034h]
    mov     dword ptr [edi + 4], eax
    add     esi, 040h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_b_c_
mve_block_b_c_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, dword ptr [esi]
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi], ebx
    shr     eax, 010h
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     eax, dword ptr [esi + 4]
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi], ebx
    shr     eax, 010h
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     eax, dword ptr [esi + 8]
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi], ebx
    shr     eax, 010h
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     eax, dword ptr [esi + 0ch]
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi], ebx
    shr     eax, 010h
    mov     bl, ah
    mov     bh, ah
    shl     ebx, 010h
    mov     bl, al
    mov     bh, al
    mov     dword ptr [edi + 4], ebx
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 010h
    ret
    align 4

public mve_block_b_d_
mve_block_b_d_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     cl, byte ptr [esi]
    mov     ch, cl
    mov     eax, ecx
    shl     eax, 010h
    mov     ax, cx
    mov     cl, byte ptr [esi + 1]
    mov     ch, cl
    mov     ebx, ecx
    shl     ebx, 010h
    mov     bx, cx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx], eax
    mov     dword ptr [edi + edx + 4], ebx
    lea     edi, [edi + edx*2]
    mov     cl, byte ptr [esi + 2]
    mov     ch, cl
    mov     eax, ecx
    shl     eax, 010h
    mov     ax, cx
    mov     cl, byte ptr [esi + 3]
    mov     ch, cl
    mov     ebx, ecx
    shl     ebx, 010h
    mov     bx, cx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], ebx
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 4
    ret
    align 4

public mve_block_b_e_
mve_block_b_e_:
    mov     bl, byte ptr [esi]
    inc     esi
    mov     bh, bl
    mov     eax, ebx
    shl     eax, 010h
    mov     ax, bx
    mov     ebx, eax
    jmp     loc_48b1b4

; Unowned RET and alignment. The preceding jump enters case F.
public mve_unused_ret_b_
mve_unused_ret_b_:
    ret
    align 4

public mve_block_b_f_
mve_block_b_f_:
    mov     bx, word ptr [esi]
    add     esi, 2
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     ebx, eax
    rol     ebx, 8
loc_48b1b4:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    add     edi, edx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + 4], eax
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    sub     edi, dword ptr [ebp - 010h]
    ret

.data
; Four ModR/M selectors per packed index. Register order [3, 1], index order [0, 1, 2, 3]
binary_linear dd 0c3c3c3c3h, 0c3c3c3c1h, 0c3c3c1c3h, 0c3c3c1c1h, 0c3c1c3c3h, 0c3c1c3c1h
    dd 0c3c1c1c3h, 0c3c1c1c1h, 0c1c3c3c3h, 0c1c3c3c1h, 0c1c3c1c3h, 0c1c3c1c1h
    dd 0c1c1c3c3h, 0c1c1c3c1h, 0c1c1c1c3h, 0c1c1c1c1h
; Four ModR/M selectors per packed index. Register order [3, 2, 1, 5], index order [0, 1, 2, 3]
store_selectors dd 05f5f5f5fh, 05f5f5f57h, 05f5f5f4fh, 05f5f5f6fh, 05f5f575fh, 05f5f5757h
    dd 05f5f574fh, 05f5f576fh, 05f5f4f5fh, 05f5f4f57h, 05f5f4f4fh, 05f5f4f6fh
    dd 05f5f6f5fh, 05f5f6f57h, 05f5f6f4fh, 05f5f6f6fh, 05f575f5fh, 05f575f57h
    dd 05f575f4fh, 05f575f6fh, 05f57575fh, 05f575757h, 05f57574fh, 05f57576fh
    dd 05f574f5fh, 05f574f57h, 05f574f4fh, 05f574f6fh, 05f576f5fh, 05f576f57h
    dd 05f576f4fh, 05f576f6fh, 05f4f5f5fh, 05f4f5f57h, 05f4f5f4fh, 05f4f5f6fh
    dd 05f4f575fh, 05f4f5757h, 05f4f574fh, 05f4f576fh, 05f4f4f5fh, 05f4f4f57h
    dd 05f4f4f4fh, 05f4f4f6fh, 05f4f6f5fh, 05f4f6f57h, 05f4f6f4fh, 05f4f6f6fh
    dd 05f6f5f5fh, 05f6f5f57h, 05f6f5f4fh, 05f6f5f6fh, 05f6f575fh, 05f6f5757h
    dd 05f6f574fh, 05f6f576fh, 05f6f4f5fh, 05f6f4f57h, 05f6f4f4fh, 05f6f4f6fh
    dd 05f6f6f5fh, 05f6f6f57h, 05f6f6f4fh, 05f6f6f6fh, 0575f5f5fh, 0575f5f57h
    dd 0575f5f4fh, 0575f5f6fh, 0575f575fh, 0575f5757h, 0575f574fh, 0575f576fh
    dd 0575f4f5fh, 0575f4f57h, 0575f4f4fh, 0575f4f6fh, 0575f6f5fh, 0575f6f57h
    dd 0575f6f4fh, 0575f6f6fh, 057575f5fh, 057575f57h, 057575f4fh, 057575f6fh
    dd 05757575fh, 057575757h, 05757574fh, 05757576fh, 057574f5fh, 057574f57h
    dd 057574f4fh, 057574f6fh, 057576f5fh, 057576f57h, 057576f4fh, 057576f6fh
    dd 0574f5f5fh, 0574f5f57h, 0574f5f4fh, 0574f5f6fh, 0574f575fh, 0574f5757h
    dd 0574f574fh, 0574f576fh, 0574f4f5fh, 0574f4f57h, 0574f4f4fh, 0574f4f6fh
    dd 0574f6f5fh, 0574f6f57h, 0574f6f4fh, 0574f6f6fh, 0576f5f5fh, 0576f5f57h
    dd 0576f5f4fh, 0576f5f6fh, 0576f575fh, 0576f5757h, 0576f574fh, 0576f576fh
    dd 0576f4f5fh, 0576f4f57h, 0576f4f4fh, 0576f4f6fh, 0576f6f5fh, 0576f6f57h
    dd 0576f6f4fh, 0576f6f6fh, 04f5f5f5fh, 04f5f5f57h, 04f5f5f4fh, 04f5f5f6fh
    dd 04f5f575fh, 04f5f5757h, 04f5f574fh, 04f5f576fh, 04f5f4f5fh, 04f5f4f57h
    dd 04f5f4f4fh, 04f5f4f6fh, 04f5f6f5fh, 04f5f6f57h, 04f5f6f4fh, 04f5f6f6fh
    dd 04f575f5fh, 04f575f57h, 04f575f4fh, 04f575f6fh, 04f57575fh, 04f575757h
    dd 04f57574fh, 04f57576fh, 04f574f5fh, 04f574f57h, 04f574f4fh, 04f574f6fh
    dd 04f576f5fh, 04f576f57h, 04f576f4fh, 04f576f6fh, 04f4f5f5fh, 04f4f5f57h
    dd 04f4f5f4fh, 04f4f5f6fh, 04f4f575fh, 04f4f5757h, 04f4f574fh, 04f4f576fh
    dd 04f4f4f5fh, 04f4f4f57h, 04f4f4f4fh, 04f4f4f6fh, 04f4f6f5fh, 04f4f6f57h
    dd 04f4f6f4fh, 04f4f6f6fh, 04f6f5f5fh, 04f6f5f57h, 04f6f5f4fh, 04f6f5f6fh
    dd 04f6f575fh, 04f6f5757h, 04f6f574fh, 04f6f576fh, 04f6f4f5fh, 04f6f4f57h
    dd 04f6f4f4fh, 04f6f4f6fh, 04f6f6f5fh, 04f6f6f57h, 04f6f6f4fh, 04f6f6f6fh
    dd 06f5f5f5fh, 06f5f5f57h, 06f5f5f4fh, 06f5f5f6fh, 06f5f575fh, 06f5f5757h
    dd 06f5f574fh, 06f5f576fh, 06f5f4f5fh, 06f5f4f57h, 06f5f4f4fh, 06f5f4f6fh
    dd 06f5f6f5fh, 06f5f6f57h, 06f5f6f4fh, 06f5f6f6fh, 06f575f5fh, 06f575f57h
    dd 06f575f4fh, 06f575f6fh, 06f57575fh, 06f575757h, 06f57574fh, 06f57576fh
    dd 06f574f5fh, 06f574f57h, 06f574f4fh, 06f574f6fh, 06f576f5fh, 06f576f57h
    dd 06f576f4fh, 06f576f6fh, 06f4f5f5fh, 06f4f5f57h, 06f4f5f4fh, 06f4f5f6fh
    dd 06f4f575fh, 06f4f5757h, 06f4f574fh, 06f4f576fh, 06f4f4f5fh, 06f4f4f57h
    dd 06f4f4f4fh, 06f4f4f6fh, 06f4f6f5fh, 06f4f6f57h, 06f4f6f4fh, 06f4f6f6fh
    dd 06f6f5f5fh, 06f6f5f57h, 06f6f5f4fh, 06f6f5f6fh, 06f6f575fh, 06f6f5757h
    dd 06f6f574fh, 06f6f576fh, 06f6f4f5fh, 06f6f4f57h, 06f6f4f4fh, 06f6f4f6fh
    dd 06f6f6f5fh, 06f6f6f57h, 06f6f6f4fh, 06f6f6f6fh
; Four ModR/M selectors per packed index. Register order [3, 2, 1, 5], index order [0, 1, 2, 3]
word_selectors dd 0c3c3c3c3h, 0c3c3c3c2h, 0c3c3c3c1h, 0c3c3c3c5h, 0c3c3c2c3h, 0c3c3c2c2h
    dd 0c3c3c2c1h, 0c3c3c2c5h, 0c3c3c1c3h, 0c3c3c1c2h, 0c3c3c1c1h, 0c3c3c1c5h
    dd 0c3c3c5c3h, 0c3c3c5c2h, 0c3c3c5c1h, 0c3c3c5c5h, 0c3c2c3c3h, 0c3c2c3c2h
    dd 0c3c2c3c1h, 0c3c2c3c5h, 0c3c2c2c3h, 0c3c2c2c2h, 0c3c2c2c1h, 0c3c2c2c5h
    dd 0c3c2c1c3h, 0c3c2c1c2h, 0c3c2c1c1h, 0c3c2c1c5h, 0c3c2c5c3h, 0c3c2c5c2h
    dd 0c3c2c5c1h, 0c3c2c5c5h, 0c3c1c3c3h, 0c3c1c3c2h, 0c3c1c3c1h, 0c3c1c3c5h
    dd 0c3c1c2c3h, 0c3c1c2c2h, 0c3c1c2c1h, 0c3c1c2c5h, 0c3c1c1c3h, 0c3c1c1c2h
    dd 0c3c1c1c1h, 0c3c1c1c5h, 0c3c1c5c3h, 0c3c1c5c2h, 0c3c1c5c1h, 0c3c1c5c5h
    dd 0c3c5c3c3h, 0c3c5c3c2h, 0c3c5c3c1h, 0c3c5c3c5h, 0c3c5c2c3h, 0c3c5c2c2h
    dd 0c3c5c2c1h, 0c3c5c2c5h, 0c3c5c1c3h, 0c3c5c1c2h, 0c3c5c1c1h, 0c3c5c1c5h
    dd 0c3c5c5c3h, 0c3c5c5c2h, 0c3c5c5c1h, 0c3c5c5c5h, 0c2c3c3c3h, 0c2c3c3c2h
    dd 0c2c3c3c1h, 0c2c3c3c5h, 0c2c3c2c3h, 0c2c3c2c2h, 0c2c3c2c1h, 0c2c3c2c5h
    dd 0c2c3c1c3h, 0c2c3c1c2h, 0c2c3c1c1h, 0c2c3c1c5h, 0c2c3c5c3h, 0c2c3c5c2h
    dd 0c2c3c5c1h, 0c2c3c5c5h, 0c2c2c3c3h, 0c2c2c3c2h, 0c2c2c3c1h, 0c2c2c3c5h
    dd 0c2c2c2c3h, 0c2c2c2c2h, 0c2c2c2c1h, 0c2c2c2c5h, 0c2c2c1c3h, 0c2c2c1c2h
    dd 0c2c2c1c1h, 0c2c2c1c5h, 0c2c2c5c3h, 0c2c2c5c2h, 0c2c2c5c1h, 0c2c2c5c5h
    dd 0c2c1c3c3h, 0c2c1c3c2h, 0c2c1c3c1h, 0c2c1c3c5h, 0c2c1c2c3h, 0c2c1c2c2h
    dd 0c2c1c2c1h, 0c2c1c2c5h, 0c2c1c1c3h, 0c2c1c1c2h, 0c2c1c1c1h, 0c2c1c1c5h
    dd 0c2c1c5c3h, 0c2c1c5c2h, 0c2c1c5c1h, 0c2c1c5c5h, 0c2c5c3c3h, 0c2c5c3c2h
    dd 0c2c5c3c1h, 0c2c5c3c5h, 0c2c5c2c3h, 0c2c5c2c2h, 0c2c5c2c1h, 0c2c5c2c5h
    dd 0c2c5c1c3h, 0c2c5c1c2h, 0c2c5c1c1h, 0c2c5c1c5h, 0c2c5c5c3h, 0c2c5c5c2h
    dd 0c2c5c5c1h, 0c2c5c5c5h, 0c1c3c3c3h, 0c1c3c3c2h, 0c1c3c3c1h, 0c1c3c3c5h
    dd 0c1c3c2c3h, 0c1c3c2c2h, 0c1c3c2c1h, 0c1c3c2c5h, 0c1c3c1c3h, 0c1c3c1c2h
    dd 0c1c3c1c1h, 0c1c3c1c5h, 0c1c3c5c3h, 0c1c3c5c2h, 0c1c3c5c1h, 0c1c3c5c5h
    dd 0c1c2c3c3h, 0c1c2c3c2h, 0c1c2c3c1h, 0c1c2c3c5h, 0c1c2c2c3h, 0c1c2c2c2h
    dd 0c1c2c2c1h, 0c1c2c2c5h, 0c1c2c1c3h, 0c1c2c1c2h, 0c1c2c1c1h, 0c1c2c1c5h
    dd 0c1c2c5c3h, 0c1c2c5c2h, 0c1c2c5c1h, 0c1c2c5c5h, 0c1c1c3c3h, 0c1c1c3c2h
    dd 0c1c1c3c1h, 0c1c1c3c5h, 0c1c1c2c3h, 0c1c1c2c2h, 0c1c1c2c1h, 0c1c1c2c5h
    dd 0c1c1c1c3h, 0c1c1c1c2h, 0c1c1c1c1h, 0c1c1c1c5h, 0c1c1c5c3h, 0c1c1c5c2h
    dd 0c1c1c5c1h, 0c1c1c5c5h, 0c1c5c3c3h, 0c1c5c3c2h, 0c1c5c3c1h, 0c1c5c3c5h
    dd 0c1c5c2c3h, 0c1c5c2c2h, 0c1c5c2c1h, 0c1c5c2c5h, 0c1c5c1c3h, 0c1c5c1c2h
    dd 0c1c5c1c1h, 0c1c5c1c5h, 0c1c5c5c3h, 0c1c5c5c2h, 0c1c5c5c1h, 0c1c5c5c5h
    dd 0c5c3c3c3h, 0c5c3c3c2h, 0c5c3c3c1h, 0c5c3c3c5h, 0c5c3c2c3h, 0c5c3c2c2h
    dd 0c5c3c2c1h, 0c5c3c2c5h, 0c5c3c1c3h, 0c5c3c1c2h, 0c5c3c1c1h, 0c5c3c1c5h
    dd 0c5c3c5c3h, 0c5c3c5c2h, 0c5c3c5c1h, 0c5c3c5c5h, 0c5c2c3c3h, 0c5c2c3c2h
    dd 0c5c2c3c1h, 0c5c2c3c5h, 0c5c2c2c3h, 0c5c2c2c2h, 0c5c2c2c1h, 0c5c2c2c5h
    dd 0c5c2c1c3h, 0c5c2c1c2h, 0c5c2c1c1h, 0c5c2c1c5h, 0c5c2c5c3h, 0c5c2c5c2h
    dd 0c5c2c5c1h, 0c5c2c5c5h, 0c5c1c3c3h, 0c5c1c3c2h, 0c5c1c3c1h, 0c5c1c3c5h
    dd 0c5c1c2c3h, 0c5c1c2c2h, 0c5c1c2c1h, 0c5c1c2c5h, 0c5c1c1c3h, 0c5c1c1c2h
    dd 0c5c1c1c1h, 0c5c1c1c5h, 0c5c1c5c3h, 0c5c1c5c2h, 0c5c1c5c1h, 0c5c1c5c5h
    dd 0c5c5c3c3h, 0c5c5c3c2h, 0c5c5c3c1h, 0c5c5c3c5h, 0c5c5c2c3h, 0c5c5c2c2h
    dd 0c5c5c2c1h, 0c5c5c2c5h, 0c5c5c1c3h, 0c5c5c1c2h, 0c5c5c1c1h, 0c5c5c1c5h
    dd 0c5c5c5c3h, 0c5c5c5c2h, 0c5c5c5c1h, 0c5c5c5c5h
dispatch_c dd offset FLAT:mve_block_c_0_, offset FLAT:mve_block_c_1_, offset FLAT:mve_block_c_2_, offset FLAT:mve_block_c_3_, offset FLAT:mve_block_c_4_, offset FLAT:mve_block_c_5_
    dd offset FLAT:mve_block_c_6_, offset FLAT:mve_block_c_7_, offset FLAT:mve_block_c_8_, offset FLAT:mve_block_c_9_, offset FLAT:mve_block_c_a_, offset FLAT:mve_block_c_b_
    dd offset FLAT:mve_block_c_c_, offset FLAT:mve_block_c_d_, offset FLAT:mve_block_c_e_, offset FLAT:mve_block_c_f_
.code

; High-color blocks. Dispatch is by low nibble, then high nibble.
public _movie_decode_packed_hicolor
; ESI reads the block stream. EDI addresses the destination.
_movie_decode_packed_hicolor:
    push    ebp
    mov     ebp, esp
    add     esp, -018h
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr FLAT:[_movie_previous_pixels]
    sub     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 0ch], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr [ebp + 010h]
    shl     eax, 4
    mov     dword ptr FLAT:[_movie_change_x_bytes], eax
    mov     eax, dword ptr [ebp + 018h]
    shl     eax, 4
    mov     dword ptr FLAT:[_movie_change_width_bytes], eax
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_y], eax
    mov     eax, dword ptr [ebp + 01ch]
    shl     eax, 3
    mul     ebx
    mov     dword ptr FLAT:[_movie_change_rows], eax
    mov     eax, dword ptr FLAT:[_movie_block_rows_bytes]
    sub     eax, dword ptr FLAT:[_movie_change_width_bytes]
    mov     dword ptr [ebp - 8], eax
    mov     eax, dword ptr FLAT:[_movie_pixels]
    mov     dword ptr [ebp - 4], eax
    cmp     dword ptr [ebp + 010h], 0
    jne     loc_48b24f
    cmp     dword ptr [ebp + 014h], 0
    je      loc_48b263
loc_48b24f:
    mov     eax, dword ptr FLAT:[_movie_change_y]
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     eax, dword ptr FLAT:[_movie_change_x_bytes]
    add     dword ptr [ebp - 4], eax
loc_48b263:
    mov     eax, dword ptr FLAT:[_movie_block_skip_bytes]
    sub     eax, 010h
    mov     dword ptr [ebp - 010h], eax
    mov     esi, dword ptr [ebp + 0ch]
    mov     edi, dword ptr [ebp - 4]
    xor     eax, eax
    mov     ax, word ptr [esi]
    add     eax, esi
    mov     dword ptr [ebp - 018h], eax
    add     esi, 2
loc_48b281:
    mov     eax, dword ptr [ebp + 018h]
    shr     eax, 1
    mov     dword ptr [ebp - 014h], eax
    align 4

public mve_next_pair_c_
mve_next_pair_c_:
    dec     dword ptr [ebp - 014h]
    js      loc_48b2b7
    mov     ebx, dword ptr [ebp + 8]
    mov     al, byte ptr [ebx]
    inc     ebx
    mov     dword ptr [ebp + 8], ebx
    xor     ebx, ebx
    mov     bl, al
    shr     bl, 4
    and     eax, 0fh
    ; RET chain runs low nibble, high nibble, then next pair.
    push    offset FLAT:mve_next_pair_c_
    push    dword ptr FLAT:[ebx*4 + dispatch_c]
    jmp     dword ptr FLAT:[eax*4 + dispatch_c]
loc_48b2b7:
    add     edi, dword ptr [ebp - 8]
    dec     dword ptr [ebp + 01ch]
    jne     loc_48b281
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public mve_block_c_0_
mve_block_c_0_:
    mov     eax, dword ptr [ebp - 0ch]
    jmp     near ptr loc_48b348

public mve_block_c_1_
mve_block_c_1_:
    add     edi, 010h
    ret

public mve_block_c_2_
mve_block_c_2_:
    xor     eax, eax
    mov     ebx, dword ptr [ebp - 018h]
    inc     dword ptr [ebp - 018h]
    mov     al, byte ptr [ebx]
    mov     ax, word ptr FLAT:[eax*2 + motion_pairs]
loc_48b2e2:
    xor     ebx, ebx
    mov     bl, ah
    shl     eax, 018h
    sar     eax, 017h
    add     eax, dword ptr FLAT:[ebx*4 + row_offsets]
    jmp     loc_48b348
    align 4

public mve_block_c_3_
mve_block_c_3_:
    xor     eax, eax
    mov     ebx, dword ptr [ebp - 018h]
    inc     dword ptr [ebp - 018h]
    mov     al, byte ptr [ebx]
    mov     ax, word ptr FLAT:[eax*2 + motion_pairs]
    neg     al
    neg     ah
    jmp     loc_48b2e2

public mve_block_c_4_
mve_block_c_4_:
    xor     eax, eax
    mov     ebx, dword ptr [ebp - 018h]
    inc     dword ptr [ebp - 018h]
    mov     al, byte ptr [ebx]
    mov     ax, word ptr FLAT:[eax*2 + near_vectors]
    jmp     loc_48b32a

public mve_block_c_5_
mve_block_c_5_:
    mov     ax, word ptr [esi]
    add     esi, 2
loc_48b32a:
    xor     ebx, ebx
    mov     bl, ah
    shl     eax, 018h
    sar     eax, 017h
    add     eax, dword ptr FLAT:[ebx*4 + row_offsets]
    add     eax, dword ptr [ebp - 0ch]
    jmp     loc_48b348

public mve_block_c_6_
mve_block_c_6_:
    mov     ax, word ptr [esi]
    add     esi, 2
    jmp     loc_48b2e2
loc_48b348:
    mov     ebx, esi
    lea     esi, [edi + eax]
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    add     esi, edx
    add     edi, edx
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    sub     edi, dword ptr [ebp - 010h]
    mov     esi, ebx
    ret
    align 4

public mve_block_c_7_
mve_block_c_7_:
    test    word ptr [esi], 08000h
    jne     loc_48b57c
    xor     eax, eax
    mov     ecx, offset FLAT:store_selectors
    mov     edx, offset FLAT:patch_48b504 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 6], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0eh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 017h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ch], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 022h], bl
    mov     byte ptr [edx + 025h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 030h], bl
    mov     byte ptr [edx + 033h], bh
    lea     edx, [edx + 038h]
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 6], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0eh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 017h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ch], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 022h], bl
    mov     byte ptr [edx + 025h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 030h], bl
    mov     byte ptr [edx + 033h], bh
    push    ebp
    push    esi
    mov     ecx, dword ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
    jmp     patch_48b504
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48b504:
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    pop     esi
    pop     ebp
    add     esi, 0ch
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48b57c:
    xor     eax, eax
    mov     ecx, offset FLAT:binary_linear
    mov     edx, offset FLAT:patch_48b600 + 1
    mov     al, byte ptr [esi + 4]
    and     al, 0fh
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 7], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 010h], bl
    mov     byte ptr [edx + 019h], bh
    mov     al, byte ptr [esi + 4]
    shr     al, 4
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 035h], bl
    mov     byte ptr [edx + 03eh], bh
    mov     al, byte ptr [esi + 5]
    and     al, 0fh
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04ah], bl
    mov     byte ptr [edx + 051h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05ah], bl
    mov     byte ptr [edx + 063h], bh
    mov     al, byte ptr [esi + 5]
    shr     al, 4
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 06fh], bl
    mov     byte ptr [edx + 076h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 07fh], bl
    mov     byte ptr [edx + 088h], bh
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     ebx, dword ptr [esi]
    and     ebx, 07fff7fffh
    mov     ecx, ebx
    ror     ebx, 010h
    xchg    bx, cx
    jmp     patch_48b600
; The preceding selector stores rewrite ModR/M fields here.
patch_48b600:
    mov     eax, ebx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     eax, ebx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    mov     eax, ebx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + edx + 8], eax
    mov     eax, ebx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + edx + 0ch], eax
    lea     edi, [edi + edx*2]
    mov     eax, ebx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     eax, ebx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    mov     eax, ebx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + edx + 8], eax
    mov     eax, ebx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + edx + 0ch], eax
    lea     edi, [edi + edx*2]
    mov     eax, ebx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     eax, ebx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    mov     eax, ebx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + edx + 8], eax
    mov     eax, ebx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + edx + 0ch], eax
    lea     edi, [edi + edx*2]
    mov     eax, ebx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + edx], eax
    mov     eax, ebx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + edx + 4], eax
    mov     eax, ebx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + edx + 8], eax
    mov     eax, ebx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + edx + 0ch], eax
    add     edi, edx
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 6
    ret
    align 4

public mve_block_c_8_
mve_block_c_8_:
    test    word ptr [esi], 08000h
    jne     loc_48b850
    xor     eax, eax
    mov     ecx, offset FLAT:store_selectors
    mov     edx, offset FLAT:patch_48b77c + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 8], bl
    mov     byte ptr [edx + 0bh], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 010h], bl
    mov     byte ptr [edx + 013h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 018h], bl
    mov     byte ptr [edx + 01bh], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 035h], bl
    mov     byte ptr [edx + 038h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bl
    mov     byte ptr [edx + 040h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 045h], bl
    mov     byte ptr [edx + 048h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04dh], bl
    mov     byte ptr [edx + 050h], bh
    add     edx, patch_48b77c_second - patch_48b77c
    mov     al, byte ptr [esi + 010h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 8], bl
    mov     byte ptr [edx + 0bh], bh
    mov     al, byte ptr [esi + 011h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 010h], bl
    mov     byte ptr [edx + 013h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 018h], bl
    mov     byte ptr [edx + 01bh], bh
    mov     al, byte ptr [esi + 016h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 035h], bl
    mov     byte ptr [edx + 038h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bl
    mov     byte ptr [edx + 040h], bh
    mov     al, byte ptr [esi + 017h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 045h], bl
    mov     byte ptr [edx + 048h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 04dh], bl
    mov     byte ptr [edx + 050h], bh
    push    ebp
    push    esi
    mov     ecx, dword ptr [esi]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
    jmp     patch_48b77c
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48b77c:
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     ecx, dword ptr [eax + 6]
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    lea     eax, [esi*8 - 8]
    sub     edi, eax
    mov     eax, dword ptr [esp]
    mov     ecx, dword ptr [eax + 0ch]
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
; The preceding selector stores rewrite ModR/M fields here.
patch_48b77c_second:
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     ecx, dword ptr [eax + 012h]
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    pop     esi
    pop     ebp
    add     esi, 018h
    sub     edi, 8
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48b850:
    test    word ptr [esi + 8], 08000h
    jne     loc_48b9e0
    xor     eax, eax
    mov     ecx, offset FLAT:store_selectors
    mov     edx, offset FLAT:patch_48b938 + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 8], bl
    mov     byte ptr [edx + 0bh], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 010h], bl
    mov     byte ptr [edx + 013h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 018h], bl
    mov     byte ptr [edx + 01bh], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 020h], bl
    mov     byte ptr [edx + 023h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 028h], bl
    mov     byte ptr [edx + 02bh], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 030h], bl
    mov     byte ptr [edx + 033h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 038h], bl
    mov     byte ptr [edx + 03bh], bh
    add     edx, patch_48b938_second - patch_48b938
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 8], bl
    mov     byte ptr [edx + 0bh], bh
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 010h], bl
    mov     byte ptr [edx + 013h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 018h], bl
    mov     byte ptr [edx + 01bh], bh
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 020h], bl
    mov     byte ptr [edx + 023h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 028h], bl
    mov     byte ptr [edx + 02bh], bh
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 030h], bl
    mov     byte ptr [edx + 033h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 038h], bl
    mov     byte ptr [edx + 03bh], bh
    push    ebp
    push    esi
    mov     ecx, dword ptr [esi]
    and     ecx, 07fff7fffh
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
    jmp     patch_48b938
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48b938:
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    lea     eax, [esi*8 - 8]
    sub     edi, eax
    mov     eax, dword ptr [esp]
    mov     ecx, dword ptr [eax + 8]
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
; The preceding selector stores rewrite ModR/M fields here.
patch_48b938_second:
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    pop     esi
    pop     ebp
    add     esi, 010h
    sub     edi, 8
    sub     edi, dword ptr [ebp - 010h]
    ret
loc_48b9e0:
    xor     eax, eax
    mov     ecx, offset FLAT:store_selectors
    mov     edx, offset FLAT:patch_48babc + 1
    mov     al, byte ptr [esi + 4]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 6], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 5]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0eh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 017h], bh
    mov     al, byte ptr [esi + 6]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ch], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 022h], bl
    mov     byte ptr [edx + 025h], bh
    mov     al, byte ptr [esi + 7]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 030h], bl
    mov     byte ptr [edx + 033h], bh
    add     edx, patch_48babc_second - patch_48babc
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 6], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0eh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 017h], bh
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ch], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 022h], bl
    mov     byte ptr [edx + 025h], bh
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 030h], bl
    mov     byte ptr [edx + 033h], bh
    push    ebp
    push    esi
    mov     ecx, dword ptr [esi]
    and     ecx, 07fff7fffh
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
    jmp     patch_48babc
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48babc:
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     ecx, dword ptr [eax + 8]
    and     ecx, 07fff7fffh
    mov     edx, ecx
    ror     edx, 010h
    mov     ebx, edx
    mov     bx, cx
    mov     ebp, ecx
    mov     bp, dx
; The preceding selector stores rewrite ModR/M fields here.
patch_48babc_second:
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    pop     esi
    pop     ebp
    add     esi, 010h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_c_9_
mve_block_c_9_:
    test    word ptr [esi], 08000h
    jne     loc_48bfe4
    test    word ptr [esi + 4], 08000h
    jne     loc_48beac
    xor     eax, eax
    mov     ecx, offset FLAT:word_selectors
    mov     edx, offset FLAT:patch_48bd1c + 2
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bh
    mov     byte ptr [edx + 011h], bl
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 017h], bh
    mov     byte ptr [edx + 01dh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 023h], bh
    mov     byte ptr [edx + 029h], bl
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bh
    mov     byte ptr [edx + 037h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 03ch], bh
    mov     byte ptr [edx + 042h], bl
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 048h], bh
    mov     byte ptr [edx + 04eh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 054h], bh
    mov     byte ptr [edx + 05ah], bl
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 062h], bh
    mov     byte ptr [edx + 068h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 06dh], bh
    mov     byte ptr [edx + 073h], bl
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 079h], bh
    mov     byte ptr [edx + 07fh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 085h], bh
    mov     byte ptr [edx + 08bh], bl
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 093h], bh
    mov     byte ptr [edx + 099h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 09eh], bh
    mov     byte ptr [edx + 0a4h], bl
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0aah], bh
    mov     byte ptr [edx + 0b0h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0b6h], bh
    mov     byte ptr [edx + 0bch], bl
    lea     edx, [edx + 0c4h]
    mov     al, byte ptr [esi + 010h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bh
    mov     byte ptr [edx + 011h], bl
    mov     al, byte ptr [esi + 011h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 017h], bh
    mov     byte ptr [edx + 01dh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 023h], bh
    mov     byte ptr [edx + 029h], bl
    mov     al, byte ptr [esi + 012h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bh
    mov     byte ptr [edx + 037h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 03ch], bh
    mov     byte ptr [edx + 042h], bl
    mov     al, byte ptr [esi + 013h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 048h], bh
    mov     byte ptr [edx + 04eh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 054h], bh
    mov     byte ptr [edx + 05ah], bl
    mov     al, byte ptr [esi + 014h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 062h], bh
    mov     byte ptr [edx + 068h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 06dh], bh
    mov     byte ptr [edx + 073h], bl
    mov     al, byte ptr [esi + 015h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 079h], bh
    mov     byte ptr [edx + 07fh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 085h], bh
    mov     byte ptr [edx + 08bh], bl
    mov     al, byte ptr [esi + 016h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 093h], bh
    mov     byte ptr [edx + 099h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 09eh], bh
    mov     byte ptr [edx + 0a4h], bl
    mov     al, byte ptr [esi + 017h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0aah], bh
    mov     byte ptr [edx + 0b0h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0b6h], bh
    mov     byte ptr [edx + 0bch], bl
    push    ebp
    push    esi
    mov     bx, word ptr [esi]
    mov     dx, word ptr [esi + 2]
    mov     cx, word ptr [esi + 4]
    mov     bp, word ptr [esi + 6]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48bd1c
; The preceding selector stores rewrite ModR/M fields here.
patch_48bd1c:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    pop     esi
    pop     ebp
    add     esi, 018h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48beac:
    xor     eax, eax
    mov     ecx, offset FLAT:word_selectors
    mov     edx, offset FLAT:patch_48bf48 + 1
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 7], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 010h], bl
    mov     byte ptr [edx + 019h], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 025h], bl
    mov     byte ptr [edx + 02ch], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 035h], bl
    mov     byte ptr [edx + 03eh], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04ah], bl
    mov     byte ptr [edx + 051h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 05ah], bl
    mov     byte ptr [edx + 063h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 06fh], bl
    mov     byte ptr [edx + 076h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 07fh], bl
    mov     byte ptr [edx + 088h], bh
    push    ebp
    push    esi
    mov     ax, word ptr [esi]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     ax, word ptr [esi + 2]
    shrd    edx, eax, 010h
    mov     dx, ax
    mov     ax, word ptr [esi + 4]
    and     eax, 07fffh
    shrd    ecx, eax, 010h
    mov     cx, ax
    mov     ax, word ptr [esi + 6]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    shrd    ebp, eax, 010h
    mov     bp, ax
    jmp     patch_48bf48
; The preceding selector stores rewrite ModR/M fields here.
patch_48bf48:
    mov     eax, ebx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + esi], eax
    mov     eax, ebx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + esi + 4], eax
    mov     eax, ebx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + esi + 8], eax
    mov     eax, ebx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + esi + 0ch], eax
    lea     edi, [edi + esi*2]
    mov     eax, ebx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + esi], eax
    mov     eax, ebx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + esi + 4], eax
    mov     eax, ebx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + esi + 8], eax
    mov     eax, ebx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + esi + 0ch], eax
    lea     edi, [edi + esi*2]
    mov     eax, ebx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + esi], eax
    mov     eax, ebx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + esi + 4], eax
    mov     eax, ebx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + esi + 8], eax
    mov     eax, ebx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + esi + 0ch], eax
    lea     edi, [edi + esi*2]
    mov     eax, ebx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + esi], eax
    mov     eax, ebx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + esi + 4], eax
    mov     eax, ebx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + esi + 8], eax
    mov     eax, ebx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + esi + 0ch], eax
    add     edi, esi
    pop     esi
    pop     ebp
    add     esi, 0ch
    sub     edi, dword ptr [ebp - 010h]
    ret
loc_48bfe4:
    test    word ptr [esi + 4], 08000h
    jne     loc_48c158
    xor     eax, eax
    mov     ecx, offset FLAT:store_selectors
    mov     edx, offset FLAT:patch_48c0e0 + 1
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 6], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0eh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 017h], bh
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ch], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 022h], bl
    mov     byte ptr [edx + 025h], bh
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 030h], bl
    mov     byte ptr [edx + 033h], bh
    lea     edx, [edx + 038h]
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bl
    mov     byte ptr [edx + 3], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 6], bl
    mov     byte ptr [edx + 9], bh
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0eh], bl
    mov     byte ptr [edx + 011h], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 014h], bl
    mov     byte ptr [edx + 017h], bh
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01ch], bl
    mov     byte ptr [edx + 01fh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 022h], bl
    mov     byte ptr [edx + 025h], bh
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 02ah], bl
    mov     byte ptr [edx + 02dh], bh
    shr     ebx, 010h
    mov     byte ptr [edx + 030h], bl
    mov     byte ptr [edx + 033h], bh
    push    ebp
    push    esi
    mov     ax, word ptr [esi]
    and     eax, 07fffh
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     ax, word ptr [esi + 2]
    shrd    edx, eax, 010h
    mov     dx, ax
    mov     ax, word ptr [esi + 4]
    shrd    ecx, eax, 010h
    mov     cx, ax
    mov     ax, word ptr [esi + 6]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    shrd    ebp, eax, 010h
    mov     bp, ax
    jmp     patch_48c0e0
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48c0e0:
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    add     edi, esi
    mov     dword ptr [ebp], ebx
    mov     dword ptr [ebp + 4], ebx
    mov     dword ptr [ebp + 8], ebx
    mov     dword ptr [ebp + 0ch], ebx
    pop     esi
    pop     ebp
    add     esi, 010h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48c158:
    xor     eax, eax
    mov     ecx, offset FLAT:word_selectors
    mov     edx, offset FLAT:patch_48c260 + 2
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0eh], bh
    mov     byte ptr [edx + 014h], bl
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 01eh], bh
    mov     byte ptr [edx + 024h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 02eh], bh
    mov     byte ptr [edx + 034h], bl
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 041h], bh
    mov     byte ptr [edx + 047h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 04fh], bh
    mov     byte ptr [edx + 055h], bl
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 05fh], bh
    mov     byte ptr [edx + 065h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 06fh], bh
    mov     byte ptr [edx + 075h], bl
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 082h], bh
    mov     byte ptr [edx + 088h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 090h], bh
    mov     byte ptr [edx + 096h], bl
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0a0h], bh
    mov     byte ptr [edx + 0a6h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0b0h], bh
    mov     byte ptr [edx + 0b6h], bl
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0c3h], bh
    mov     byte ptr [edx + 0c9h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0d1h], bh
    mov     byte ptr [edx + 0d7h], bl
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0e1h], bh
    mov     byte ptr [edx + 0e7h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0f1h], bh
    mov     byte ptr [edx + 0f7h], bl
    push    ebp
    push    esi
    mov     bx, word ptr [esi]
    and     ebx, 07fffh
    mov     dx, word ptr [esi + 2]
    mov     cx, word ptr [esi + 4]
    and     ecx, 07fffh
    mov     bp, word ptr [esi + 6]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48c260
; The preceding selector stores rewrite ModR/M fields here.
patch_48c260:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + esi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + esi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + esi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + esi + 0ch], eax
    lea     edi, [edi + esi*2]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + esi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + esi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + esi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + esi + 0ch], eax
    lea     edi, [edi + esi*2]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + esi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + esi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + esi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + esi + 0ch], eax
    lea     edi, [edi + esi*2]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     dword ptr [edi + esi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     dword ptr [edi + esi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     dword ptr [edi + esi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    mov     dword ptr [edi + esi + 0ch], eax
    add     edi, esi
    pop     esi
    pop     ebp
    add     esi, 010h
    sub     edi, dword ptr [ebp - 010h]
    ret

public mve_block_c_a_
mve_block_c_a_:
    test    word ptr [esi], 08000h
    jne     loc_48c720
    xor     eax, eax
    mov     ecx, offset FLAT:word_selectors
    mov     edx, offset FLAT:patch_48c544 + 2
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bh
    mov     byte ptr [edx + 011h], bl
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bh
    mov     byte ptr [edx + 01fh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bh
    mov     byte ptr [edx + 02ah], bl
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bh
    mov     byte ptr [edx + 038h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bh
    mov     byte ptr [edx + 043h], bl
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bh
    mov     byte ptr [edx + 051h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bh
    mov     byte ptr [edx + 05ch], bl
    mov     al, byte ptr [esi + 014h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 077h], bh
    mov     byte ptr [edx + 07dh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 082h], bh
    mov     byte ptr [edx + 088h], bl
    mov     al, byte ptr [esi + 015h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 090h], bh
    mov     byte ptr [edx + 096h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 09bh], bh
    mov     byte ptr [edx + 0a1h], bl
    mov     al, byte ptr [esi + 016h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0a9h], bh
    mov     byte ptr [edx + 0afh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0b4h], bh
    mov     byte ptr [edx + 0bah], bl
    mov     al, byte ptr [esi + 017h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0c2h], bh
    mov     byte ptr [edx + 0c8h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0cdh], bh
    mov     byte ptr [edx + 0d3h], bl
    lea     edx, [edx + 0f7h]
    mov     al, byte ptr [esi + 020h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bh
    mov     byte ptr [edx + 011h], bl
    mov     al, byte ptr [esi + 021h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bh
    mov     byte ptr [edx + 01fh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bh
    mov     byte ptr [edx + 02ah], bl
    mov     al, byte ptr [esi + 022h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bh
    mov     byte ptr [edx + 038h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bh
    mov     byte ptr [edx + 043h], bl
    mov     al, byte ptr [esi + 023h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bh
    mov     byte ptr [edx + 051h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bh
    mov     byte ptr [edx + 05ch], bl
    mov     al, byte ptr [esi + 02ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 077h], bh
    mov     byte ptr [edx + 07dh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 082h], bh
    mov     byte ptr [edx + 088h], bl
    mov     al, byte ptr [esi + 02dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 090h], bh
    mov     byte ptr [edx + 096h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 09bh], bh
    mov     byte ptr [edx + 0a1h], bl
    mov     al, byte ptr [esi + 02eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0a9h], bh
    mov     byte ptr [edx + 0afh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0b4h], bh
    mov     byte ptr [edx + 0bah], bl
    mov     al, byte ptr [esi + 02fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0c2h], bh
    mov     byte ptr [edx + 0c8h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0cdh], bh
    mov     byte ptr [edx + 0d3h], bl
    push    ebp
    push    esi
    mov     bx, word ptr [esi]
    mov     dx, word ptr [esi + 2]
    mov     cx, word ptr [esi + 4]
    mov     bp, word ptr [esi + 6]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48c544
; The preceding selector stores rewrite ModR/M fields here.
patch_48c544:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     bx, word ptr [eax + 0ch]
    mov     dx, word ptr [eax + 0eh]
    mov     cx, word ptr [eax + 010h]
    mov     bp, word ptr [eax + 012h]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    lea     eax, [esi*8 - 8]
    sub     edi, eax
    mov     eax, dword ptr [esp]
    mov     bx, word ptr [eax + 018h]
    mov     dx, word ptr [eax + 01ah]
    mov     cx, word ptr [eax + 01ch]
    mov     bp, word ptr [eax + 01eh]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     bx, word ptr [eax + 024h]
    mov     dx, word ptr [eax + 026h]
    mov     cx, word ptr [eax + 028h]
    mov     bp, word ptr [eax + 02ah]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    pop     esi
    pop     ebp
    add     esi, 030h
    sub     edi, 8
    sub     edi, dword ptr [ebp - 010h]
    ret
loc_48c720:
    test    word ptr [esi + 010h], 08000h
    jne     loc_48caa8
    xor     eax, eax
    mov     ecx, offset FLAT:word_selectors
    mov     edx, offset FLAT:patch_48c8f0 + 2
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bh
    mov     byte ptr [edx + 011h], bl
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bh
    mov     byte ptr [edx + 01fh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bh
    mov     byte ptr [edx + 02ah], bl
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bh
    mov     byte ptr [edx + 038h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bh
    mov     byte ptr [edx + 043h], bl
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bh
    mov     byte ptr [edx + 051h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bh
    mov     byte ptr [edx + 05ch], bl
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 064h], bh
    mov     byte ptr [edx + 06ah], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 06fh], bh
    mov     byte ptr [edx + 075h], bl
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 07dh], bh
    mov     byte ptr [edx + 083h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 088h], bh
    mov     byte ptr [edx + 08eh], bl
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 096h], bh
    mov     byte ptr [edx + 09ch], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0a1h], bh
    mov     byte ptr [edx + 0a7h], bl
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0afh], bh
    mov     byte ptr [edx + 0b5h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bah], bh
    mov     byte ptr [edx + 0c0h], bl
    lea     edx, [edx + 0e4h]
    mov     al, byte ptr [esi + 018h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bh
    mov     byte ptr [edx + 011h], bl
    mov     al, byte ptr [esi + 019h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 019h], bh
    mov     byte ptr [edx + 01fh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 024h], bh
    mov     byte ptr [edx + 02ah], bl
    mov     al, byte ptr [esi + 01ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 032h], bh
    mov     byte ptr [edx + 038h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 03dh], bh
    mov     byte ptr [edx + 043h], bl
    mov     al, byte ptr [esi + 01bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 04bh], bh
    mov     byte ptr [edx + 051h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 056h], bh
    mov     byte ptr [edx + 05ch], bl
    mov     al, byte ptr [esi + 01ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 064h], bh
    mov     byte ptr [edx + 06ah], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 06fh], bh
    mov     byte ptr [edx + 075h], bl
    mov     al, byte ptr [esi + 01dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 07dh], bh
    mov     byte ptr [edx + 083h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 088h], bh
    mov     byte ptr [edx + 08eh], bl
    mov     al, byte ptr [esi + 01eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 096h], bh
    mov     byte ptr [edx + 09ch], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0a1h], bh
    mov     byte ptr [edx + 0a7h], bl
    mov     al, byte ptr [esi + 01fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0afh], bh
    mov     byte ptr [edx + 0b5h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bah], bh
    mov     byte ptr [edx + 0c0h], bl
    push    ebp
    push    esi
    mov     bx, word ptr [esi]
    and     ebx, 07fffh
    mov     dx, word ptr [esi + 2]
    mov     cx, word ptr [esi + 4]
    mov     bp, word ptr [esi + 6]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48c8f0
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48c8f0:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    lea     eax, [esi*8 - 8]
    sub     edi, eax
    mov     eax, dword ptr [esp]
    mov     bx, word ptr [eax + 010h]
    mov     dx, word ptr [eax + 012h]
    mov     cx, word ptr [eax + 014h]
    mov     bp, word ptr [eax + 016h]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    pop     esi
    pop     ebp
    add     esi, 020h
    sub     edi, 8
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4
loc_48caa8:
    xor     eax, eax
    mov     ecx, offset FLAT:word_selectors
    mov     edx, offset FLAT:patch_48cc64 + 2
    mov     al, byte ptr [esi + 8]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bh
    mov     byte ptr [edx + 011h], bl
    mov     al, byte ptr [esi + 9]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 017h], bh
    mov     byte ptr [edx + 01dh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 023h], bh
    mov     byte ptr [edx + 029h], bl
    mov     al, byte ptr [esi + 0ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bh
    mov     byte ptr [edx + 037h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 03ch], bh
    mov     byte ptr [edx + 042h], bl
    mov     al, byte ptr [esi + 0bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 048h], bh
    mov     byte ptr [edx + 04eh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 054h], bh
    mov     byte ptr [edx + 05ah], bl
    mov     al, byte ptr [esi + 0ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 062h], bh
    mov     byte ptr [edx + 068h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 06dh], bh
    mov     byte ptr [edx + 073h], bl
    mov     al, byte ptr [esi + 0dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 079h], bh
    mov     byte ptr [edx + 07fh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 085h], bh
    mov     byte ptr [edx + 08bh], bl
    mov     al, byte ptr [esi + 0eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 093h], bh
    mov     byte ptr [edx + 099h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 09eh], bh
    mov     byte ptr [edx + 0a4h], bl
    mov     al, byte ptr [esi + 0fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0aah], bh
    mov     byte ptr [edx + 0b0h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0b6h], bh
    mov     byte ptr [edx + 0bch], bl
    lea     edx, [edx + 0ddh]
    mov     al, byte ptr [esi + 018h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx], bh
    mov     byte ptr [edx + 6], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0bh], bh
    mov     byte ptr [edx + 011h], bl
    mov     al, byte ptr [esi + 019h]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 017h], bh
    mov     byte ptr [edx + 01dh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 023h], bh
    mov     byte ptr [edx + 029h], bl
    mov     al, byte ptr [esi + 01ah]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 031h], bh
    mov     byte ptr [edx + 037h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 03ch], bh
    mov     byte ptr [edx + 042h], bl
    mov     al, byte ptr [esi + 01bh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 048h], bh
    mov     byte ptr [edx + 04eh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 054h], bh
    mov     byte ptr [edx + 05ah], bl
    mov     al, byte ptr [esi + 01ch]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 062h], bh
    mov     byte ptr [edx + 068h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 06dh], bh
    mov     byte ptr [edx + 073h], bl
    mov     al, byte ptr [esi + 01dh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 079h], bh
    mov     byte ptr [edx + 07fh], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 085h], bh
    mov     byte ptr [edx + 08bh], bl
    mov     al, byte ptr [esi + 01eh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 093h], bh
    mov     byte ptr [edx + 099h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 09eh], bh
    mov     byte ptr [edx + 0a4h], bl
    mov     al, byte ptr [esi + 01fh]
    mov     ebx, dword ptr [ecx + eax*4]
    mov     byte ptr [edx + 0aah], bh
    mov     byte ptr [edx + 0b0h], bl
    shr     ebx, 010h
    mov     byte ptr [edx + 0b6h], bh
    mov     byte ptr [edx + 0bch], bl
    push    ebp
    push    esi
    mov     bx, word ptr [esi]
    and     ebx, 07fffh
    mov     dx, word ptr [esi + 2]
    mov     cx, word ptr [esi + 4]
    mov     bp, word ptr [esi + 6]
    mov     esi, dword ptr FLAT:[_movie_width_bytes]
    jmp     patch_48cc64
    align 4
; The preceding selector stores rewrite ModR/M fields here.
patch_48cc64:
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     eax, dword ptr [esp]
    mov     bx, word ptr [eax + 010h]
    and     ebx, 07fffh
    mov     dx, word ptr [eax + 012h]
    mov     cx, word ptr [eax + 014h]
    mov     bp, word ptr [eax + 016h]
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    add     edi, esi
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 4], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 8], eax
    mov     ax, bx
    shl     eax, 010h
    mov     ax, bx
    mov     dword ptr [edi + 0ch], eax
    pop     esi
    pop     ebp
    add     esi, 020h
    sub     edi, dword ptr [ebp - 010h]
    ret

public mve_block_c_b_
mve_block_c_b_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 4]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 8]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 0ch]
    mov     dword ptr [edi + 0ch], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 010h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 014h]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 018h]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 01ch]
    mov     dword ptr [edi + 0ch], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 020h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 024h]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 028h]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 02ch]
    mov     dword ptr [edi + 0ch], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 030h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 034h]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 038h]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 03ch]
    mov     dword ptr [edi + 0ch], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 040h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 044h]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 048h]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 04ch]
    mov     dword ptr [edi + 0ch], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 050h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 054h]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 058h]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 05ch]
    mov     dword ptr [edi + 0ch], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 060h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 064h]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 068h]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 06ch]
    mov     dword ptr [edi + 0ch], eax
    add     edi, edx
    mov     eax, dword ptr [esi + 070h]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 074h]
    mov     dword ptr [edi + 4], eax
    mov     eax, dword ptr [esi + 078h]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 07ch]
    mov     dword ptr [edi + 0ch], eax
    add     esi, 080h
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_c_c_
mve_block_c_c_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     ax, word ptr [esi]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + edx], ebx
    mov     ax, word ptr [esi + 2]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx + 4], ebx
    mov     ax, word ptr [esi + 4]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + edx + 8], ebx
    mov     ax, word ptr [esi + 6]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 0ch], ebx
    mov     dword ptr [edi + edx + 0ch], ebx
    lea     edi, [edi + edx*2]
    mov     ax, word ptr [esi + 8]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + edx], ebx
    mov     ax, word ptr [esi + 0ah]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx + 4], ebx
    mov     ax, word ptr [esi + 0ch]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + edx + 8], ebx
    mov     ax, word ptr [esi + 0eh]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 0ch], ebx
    mov     dword ptr [edi + edx + 0ch], ebx
    lea     edi, [edi + edx*2]
    mov     ax, word ptr [esi + 010h]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + edx], ebx
    mov     ax, word ptr [esi + 012h]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx + 4], ebx
    mov     ax, word ptr [esi + 014h]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + edx + 8], ebx
    mov     ax, word ptr [esi + 016h]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 0ch], ebx
    mov     dword ptr [edi + edx + 0ch], ebx
    lea     edi, [edi + edx*2]
    mov     ax, word ptr [esi + 018h]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + edx], ebx
    mov     ax, word ptr [esi + 01ah]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + edx + 4], ebx
    mov     ax, word ptr [esi + 01ch]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + edx + 8], ebx
    mov     ax, word ptr [esi + 01eh]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     dword ptr [edi + 0ch], ebx
    mov     dword ptr [edi + edx + 0ch], ebx
    add     edi, edx
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 020h
    ret
    align 4

public mve_block_c_d_
mve_block_c_d_:
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     ax, word ptr [esi]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     ax, word ptr [esi + 2]
    shrd    ecx, eax, 010h
    mov     cx, ax
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ecx
    mov     dword ptr [edi + 0ch], ecx
    mov     dword ptr [edi + edx], ebx
    mov     dword ptr [edi + edx + 4], ebx
    mov     dword ptr [edi + edx + 8], ecx
    mov     dword ptr [edi + edx + 0ch], ecx
    lea     edi, [edi + edx*2]
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ecx
    mov     dword ptr [edi + 0ch], ecx
    mov     dword ptr [edi + edx], ebx
    mov     dword ptr [edi + edx + 4], ebx
    mov     dword ptr [edi + edx + 8], ecx
    mov     dword ptr [edi + edx + 0ch], ecx
    lea     edi, [edi + edx*2]
    mov     ax, word ptr [esi + 4]
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     ax, word ptr [esi + 6]
    shrd    ecx, eax, 010h
    mov     cx, ax
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ecx
    mov     dword ptr [edi + 0ch], ecx
    mov     dword ptr [edi + edx], ebx
    mov     dword ptr [edi + edx + 4], ebx
    mov     dword ptr [edi + edx + 8], ecx
    mov     dword ptr [edi + edx + 0ch], ecx
    lea     edi, [edi + edx*2]
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ecx
    mov     dword ptr [edi + 0ch], ecx
    mov     dword ptr [edi + edx], ebx
    mov     dword ptr [edi + edx + 4], ebx
    mov     dword ptr [edi + edx + 8], ecx
    mov     dword ptr [edi + edx + 0ch], ecx
    add     edi, edx
    sub     edi, dword ptr [ebp - 010h]
    add     esi, 8
    ret
    align 4

public mve_block_c_e_
mve_block_c_e_:
    mov     ax, word ptr [esi]
    add     esi, 2
    shrd    ebx, eax, 010h
    mov     bx, ax
    mov     edx, dword ptr FLAT:[_movie_width_bytes]
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + 0ch], ebx
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + 0ch], ebx
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + 0ch], ebx
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + 0ch], ebx
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + 0ch], ebx
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + 0ch], ebx
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + 0ch], ebx
    add     edi, edx
    mov     dword ptr [edi], ebx
    mov     dword ptr [edi + 4], ebx
    mov     dword ptr [edi + 8], ebx
    mov     dword ptr [edi + 0ch], ebx
    sub     edi, dword ptr [ebp - 010h]
    ret
    align 4

public mve_block_c_f_
mve_block_c_f_:
    ret

public _movie_present_mapped
_movie_present_mapped:
    push    ebp
    mov     ebp, esp
    add     esp, -014h
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr [ebp + 01ch]
    shr     eax, 2
    mov     dword ptr [ebp - 8], eax
    cmp     dword ptr FLAT:[_movie_display_mode], 4
    jne     loc_48d16d
    mov     eax, dword ptr [ebp + 0ch]
    sub     eax, dword ptr [ebp + 01ch]
    mov     dword ptr [ebp - 0ch], eax
    jmp     loc_48d175
loc_48d16d:
    mov     eax, dword ptr FLAT:[_movie_display_59a8c0]
    mov     dword ptr [ebp - 0ch], eax
loc_48d175:
    mov     eax, dword ptr FLAT:[_movie_display_pitch]
    cmp     dword ptr [ebp + 02ch], 0
    je      loc_48d182
    add     eax, eax
loc_48d182:
    mov     dword ptr [ebp - 010h], eax
    sub     eax, dword ptr [ebp + 01ch]
    mov     dword ptr [ebp - 014h], eax
    mov     eax, dword ptr [ebp + 018h]
    mul     dword ptr [ebp + 0ch]
    add     eax, dword ptr [ebp + 014h]
    add     dword ptr [ebp + 8], eax
    mov     eax, dword ptr [ebp + 014h]
    add     dword ptr [ebp + 024h], eax
    mov     eax, dword ptr [ebp + 0ch]
    shr     eax, 1
    cmp     dword ptr [ebp + 02ch], 0
    je      loc_48d1b0
    cmp     dword ptr [ebp + 014h], eax
    jb      loc_48d1b0
    sub     dword ptr [ebp + 024h], eax
loc_48d1b0:
    mov     eax, dword ptr [ebp + 018h]
    add     dword ptr [ebp + 028h], eax
    cmp     dword ptr FLAT:[_movie_bank_callback], 0
    jne     loc_48d25b
    mov     edi, dword ptr FLAT:[_movie_bank_overlap]
    mov     eax, dword ptr [ebp + 028h]
    mul     dword ptr [ebp - 010h]
    add     eax, dword ptr [ebp + 024h]
    add     edi, eax
    test    dword ptr [ebp + 02ch], 1
    je      loc_48d1e3
    add     edi, dword ptr FLAT:[_movie_display_pitch]
loc_48d1e3:
    mov     eax, dword ptr [ebp - 0ch]
    mov     edx, dword ptr [ebp - 014h]
    mov     esi, dword ptr [ebp + 8]
    mov     ebx, dword ptr [ebp + 020h]
    cmp     dword ptr FLAT:[_movie_display_mode], 3
    jne     loc_48d24a
    sub     edi, 8
loc_48d1fb:
    mov     ecx, dword ptr [ebp - 8]
    shr     ecx, 2
    align 4
loc_48d204:
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 3]
    mov     dword ptr [edi + 0ch], eax
    add     edi, 010h
    mov     eax, dword ptr [esi + 6]
    mov     dword ptr [edi], eax
    mov     eax, dword ptr [esi + 9]
    mov     dword ptr [edi + 4], eax
    add     esi, 0ch
    dec     ecx
    jne     loc_48d204
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi + 8], eax
    mov     eax, dword ptr [esi + 3]
    mov     dword ptr [edi + 0ch], eax
    add     edi, 0ch
    mov     eax, dword ptr [esi + 6]
    mov     dword ptr [edi + 4], eax
    add     esi, 9
    add     esi, dword ptr [ebp - 0ch]
    add     edi, edx
    dec     ebx
    jne     loc_48d1fb
    add     edi, 8
    jmp     loc_48d3b8
loc_48d24a:
    mov     ecx, dword ptr [ebp - 8]
    rep movsd
    add     esi, eax
    add     edi, edx
    dec     ebx
    jne     loc_48d24a
    jmp     loc_48d3b8
loc_48d25b:
    mov     esi, dword ptr [ebp + 8]
    mov     eax, dword ptr [ebp - 010h]
    mul     dword ptr [ebp + 028h]
    test    dword ptr [ebp + 02ch], 1
    je      loc_48d273
    add     eax, dword ptr FLAT:[_movie_display_pitch]
loc_48d273:
    add     eax, dword ptr [ebp + 024h]
    mov     edx, 0
    div     dword ptr FLAT:[_movie_bank_size]
    mov     dword ptr [ebp - 4], eax
    mov     edi, edx
    add     edi, dword ptr FLAT:[_movie_bank_overlap]
    mov     bh, 0
    mov     bl, byte ptr FLAT:[_movie_screen_segment]
    mov     edx, dword ptr [ebp - 4]
    call    dword ptr FLAT:[_movie_bank_callback]
loc_48d29d:
    mov     eax, dword ptr FLAT:[_movie_bank_aperture]
    sub     eax, edi
    add     eax, dword ptr [ebp - 010h]
    sub     eax, dword ptr [ebp + 01ch]
    mov     edx, 0
    div     dword ptr [ebp - 010h]
    cmp     dword ptr [ebp + 020h], eax
    jae     loc_48d2ba
    mov     eax, dword ptr [ebp + 020h]
loc_48d2ba:
    or      eax, eax
    je      loc_48d32b
    sub     dword ptr [ebp + 020h], eax
    mov     ebx, dword ptr [ebp - 0ch]
    mov     edx, dword ptr [ebp - 014h]
    cmp     dword ptr FLAT:[_movie_display_mode], 3
    jne     loc_48d31f
    sub     edi, 8
loc_48d2d3:
    mov     ecx, dword ptr [ebp - 8]
    shr     ecx, 2
    align 4
loc_48d2dc:
    mov     ebx, dword ptr [esi]
    mov     dword ptr [edi + 8], ebx
    mov     ebx, dword ptr [esi + 3]
    mov     dword ptr [edi + 0ch], ebx
    add     edi, 010h
    mov     ebx, dword ptr [esi + 6]
    mov     dword ptr [edi], ebx
    mov     ebx, dword ptr [esi + 9]
    mov     dword ptr [edi + 4], ebx
    add     esi, 0ch
    dec     ecx
    jne     loc_48d2dc
    mov     ebx, dword ptr [esi]
    mov     dword ptr [edi + 8], ebx
    mov     ebx, dword ptr [esi + 3]
    mov     dword ptr [edi + 0ch], ebx
    add     edi, 0ch
    mov     ebx, dword ptr [esi + 6]
    mov     dword ptr [edi + 4], ebx
    add     esi, 9
    add     esi, dword ptr [ebp - 0ch]
    add     edi, edx
    dec     eax
    jne     loc_48d2d3
    add     edi, 8
    jmp     loc_48d32b
loc_48d31f:
    mov     ecx, dword ptr [ebp - 8]
    rep movsd
    add     esi, ebx
    add     edi, edx
    dec     eax
    jne     loc_48d31f
loc_48d32b:
    or      eax, dword ptr [ebp + 020h]
    je      loc_48d3b8
    mov     ecx, dword ptr FLAT:[_movie_bank_aperture]
    sub     ecx, edi
    sar     ecx, 2
    jns     loc_48d346
    mov     ecx, 0
loc_48d346:
    push    ecx
    cmp     dword ptr FLAT:[_movie_display_mode], 3
    jne     loc_48d363
    or      ecx, ecx
    je      loc_48d361
loc_48d354:
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    add     esi, 3
    add     edi, 4
    dec     ecx
    jne     loc_48d354
loc_48d361:
    jmp     loc_48d365
loc_48d363:
    rep movsd
loc_48d365:
    mov     eax, dword ptr FLAT:[_movie_banks_per_window]
    add     dword ptr [ebp - 4], eax
    sub     edi, dword ptr FLAT:[_movie_bank_window]
    mov     bh, 0
    mov     bl, byte ptr FLAT:[_movie_screen_segment]
    mov     edx, dword ptr [ebp - 4]
    call    dword ptr FLAT:[_movie_bank_callback]
    pop     eax
    mov     ecx, dword ptr [ebp - 8]
    sub     ecx, eax
    cmp     dword ptr FLAT:[_movie_display_mode], 3
    jne     loc_48d3a7
    align 4
    or      ecx, ecx
    je      loc_48d3a5
loc_48d398:
    mov     eax, dword ptr [esi]
    mov     dword ptr [edi], eax
    add     esi, 3
    add     edi, 4
    dec     ecx
    jne     loc_48d398
loc_48d3a5:
    jmp     loc_48d3a9
loc_48d3a7:
    rep movsd
loc_48d3a9:
    add     esi, dword ptr [ebp - 0ch]
    add     edi, dword ptr [ebp - 014h]
    dec     dword ptr [ebp + 020h]
    jne     loc_48d29d
loc_48d3b8:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public mve_48d3bd_
mve_48d3bd_:
    push    ebp
    mov     ebp, esp
    add     esp, -014h
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr [ebp + 01ch]
    shr     eax, 1
    mov     dword ptr [ebp - 8], eax
    mov     eax, dword ptr [ebp + 0ch]
    sub     eax, dword ptr [ebp + 01ch]
    mov     dword ptr [ebp - 0ch], eax
    mov     eax, dword ptr FLAT:[_movie_display_pitch]
    cmp     dword ptr [ebp + 02ch], 0
    je      loc_48d3ea
    add     eax, eax
loc_48d3ea:
    mov     dword ptr [ebp - 010h], eax
    sub     eax, dword ptr [ebp + 01ch]
    sub     eax, dword ptr [ebp + 01ch]
    mov     dword ptr [ebp - 014h], eax
    mov     eax, dword ptr [ebp + 018h]
    mul     dword ptr [ebp + 0ch]
    add     eax, dword ptr [ebp + 014h]
    add     dword ptr [ebp + 8], eax
    mov     eax, dword ptr [ebp + 014h]
    add     dword ptr [ebp + 024h], eax
    mov     eax, dword ptr [ebp + 0ch]
    shr     eax, 1
    cmp     dword ptr [ebp + 02ch], 0
    je      loc_48d41b
    cmp     dword ptr [ebp + 014h], eax
    jb      loc_48d41b
    sub     dword ptr [ebp + 024h], eax
loc_48d41b:
    mov     eax, dword ptr [ebp + 018h]
    add     dword ptr [ebp + 028h], eax
    cmp     dword ptr FLAT:[_movie_bank_callback], 0
    jne     loc_48d48b
    mov     edi, dword ptr FLAT:[_movie_bank_overlap]
    mov     eax, dword ptr [ebp + 028h]
    mul     dword ptr [ebp - 010h]
    add     eax, dword ptr [ebp + 024h]
    add     eax, dword ptr [ebp + 024h]
    add     edi, eax
    test    dword ptr [ebp + 02ch], 1
    je      loc_48d44d
    add     edi, dword ptr FLAT:[_movie_display_pitch]
loc_48d44d:
    mov     esi, dword ptr [ebp + 8]
    mov     ebx, dword ptr [ebp + 020h]
loc_48d453:
    mov     ecx, dword ptr [ebp - 8]
    push    ebx
    mov     ebx, offset FLAT:_movie_pixel_translation
    xor     eax, eax
loc_48d45e:
    mov     al, byte ptr [esi]
    add     esi, 2
    mov     dx, word ptr [ebx + eax*2]
    mov     al, byte ptr [esi - 1]
    shl     edx, 010h
    mov     dx, word ptr [ebx + eax*2]
    rol     edx, 010h
    mov     dword ptr [edi], edx
    add     edi, 4
    dec     ecx
    jne     loc_48d45e
    pop     ebx
    add     esi, dword ptr [ebp - 0ch]
    add     edi, dword ptr [ebp - 014h]
    dec     ebx
    jne     loc_48d453
    jmp     loc_48d5c6
loc_48d48b:
    mov     esi, dword ptr [ebp + 8]
    mov     eax, dword ptr [ebp - 010h]
    mul     dword ptr [ebp + 028h]
    test    dword ptr [ebp + 02ch], 1
    je      loc_48d4a3
    add     eax, dword ptr FLAT:[_movie_display_pitch]
loc_48d4a3:
    add     eax, dword ptr [ebp + 024h]
    add     eax, dword ptr [ebp + 024h]
    mov     edx, 0
    div     dword ptr FLAT:[_movie_bank_size]
    mov     dword ptr [ebp - 4], eax
    mov     edi, edx
    add     edi, dword ptr FLAT:[_movie_bank_overlap]
    mov     bh, 0
    mov     bl, byte ptr FLAT:[_movie_screen_segment]
    mov     edx, dword ptr [ebp - 4]
    call    dword ptr FLAT:[_movie_bank_callback]
loc_48d4d0:
    mov     eax, dword ptr FLAT:[_movie_bank_aperture]
    sub     eax, edi
    add     eax, dword ptr [ebp - 014h]
    mov     edx, 0
    div     dword ptr [ebp - 010h]
    cmp     dword ptr [ebp + 020h], eax
    jae     loc_48d4ea
    mov     eax, dword ptr [ebp + 020h]
loc_48d4ea:
    or      eax, eax
    je      loc_48d524
    sub     dword ptr [ebp + 020h], eax
    mov     ebx, offset FLAT:_movie_pixel_translation
loc_48d4f6:
    mov     ecx, dword ptr [ebp - 8]
    push    eax
    xor     eax, eax
loc_48d4fc:
    mov     al, byte ptr [esi]
    add     esi, 2
    mov     dx, word ptr [ebx + eax*2]
    mov     al, byte ptr [esi - 1]
    shl     edx, 010h
    mov     dx, word ptr [ebx + eax*2]
    rol     edx, 010h
    mov     dword ptr [edi], edx
    add     edi, 4
    dec     ecx
    jne     loc_48d4fc
    pop     eax
    add     esi, dword ptr [ebp - 0ch]
    add     edi, dword ptr [ebp - 014h]
    dec     eax
    jne     loc_48d4f6
loc_48d524:
    or      eax, dword ptr [ebp + 020h]
    je      loc_48d5c6
    mov     ecx, dword ptr FLAT:[_movie_bank_aperture]
    sub     ecx, edi
    sar     ecx, 2
    jns     loc_48d53f
    mov     ecx, 0
loc_48d53f:
    push    ecx
    or      ecx, ecx
    je      loc_48d569
    xor     eax, eax
    mov     ebx, offset FLAT:_movie_pixel_translation
loc_48d54b:
    mov     al, byte ptr [esi]
    add     esi, 2
    mov     dx, word ptr [ebx + eax*2]
    mov     al, byte ptr [esi - 1]
    shl     edx, 010h
    mov     dx, word ptr [ebx + eax*2]
    rol     edx, 010h
    mov     dword ptr [edi], edx
    add     edi, 4
    dec     ecx
    jne     loc_48d54b
loc_48d569:
    mov     eax, dword ptr FLAT:[_movie_banks_per_window]
    add     dword ptr [ebp - 4], eax
    sub     edi, dword ptr FLAT:[_movie_bank_window]
    mov     bh, 0
    mov     bl, byte ptr FLAT:[_movie_screen_segment]
    mov     edx, dword ptr [ebp - 4]
    call    dword ptr FLAT:[_movie_bank_callback]
    pop     eax
    mov     ecx, dword ptr [ebp - 8]
    sub     ecx, eax
    or      ecx, ecx
    je      loc_48d5b7
    mov     ebx, offset FLAT:_movie_pixel_translation
    xor     eax, eax
loc_48d599:
    mov     al, byte ptr [esi]
    add     esi, 2
    mov     dx, word ptr [ebx + eax*2]
    mov     al, byte ptr [esi - 1]
    shl     edx, 010h
    mov     dx, word ptr [ebx + eax*2]
    rol     edx, 010h
    mov     dword ptr [edi], edx
    add     edi, 4
    dec     ecx
    jne     loc_48d599
loc_48d5b7:
    add     esi, dword ptr [ebp - 0ch]
    add     edi, dword ptr [ebp - 014h]
    dec     dword ptr [ebp + 020h]
    jne     loc_48d4d0
loc_48d5c6:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

; Row copies use computed entry points into runs of MOVSD.
public mve_copy_rows_a_
mve_copy_rows_a_:
    push    ebp
    mov     ebp, esp
    add     esp, -02ch
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 3
    mov     dword ptr [ebp - 4], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr FLAT:[_movie_width_bytes]
    mul     ebx
    mov     dword ptr [ebp - 8], eax
    imul    eax, eax, 7
    mov     dword ptr [ebp - 010h], eax
    add     eax, dword ptr [ebp - 8]
    sub     eax, dword ptr [ebp - 4]
    mov     dword ptr [ebp - 018h], eax
    mov     eax, dword ptr FLAT:[_movie_display_pitch]
    mul     ebx
    mov     dword ptr [ebp - 0ch], eax
    imul    eax, eax, 7
    mov     dword ptr [ebp - 014h], eax
    dec     eax
    mov     dword ptr [ebp - 01ch], eax
    mov     eax, dword ptr [ebp - 0ch]
    sub     eax, dword ptr [ebp - 4]
    inc     eax
    mov     dword ptr [ebp - 020h], eax
    mov     eax, dword ptr [ebp - 01ch]
    add     eax, dword ptr [ebp - 4]
    mov     dword ptr [ebp - 024h], eax
    cmp     dword ptr [ebp + 8], 0
    je      loc_48d639
    mov     esi, dword ptr FLAT:[_movie_previous_pixels]
    jmp     loc_48d63f
loc_48d639:
    mov     esi, dword ptr FLAT:[_movie_pixels]
loc_48d63f:
    mov     eax, dword ptr [ebp + 010h]
    shl     eax, 3
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     esi, eax
    mov     eax, dword ptr [ebp + 0ch]
    shl     eax, 3
    add     esi, eax
    and     dword ptr [ebp + 020h], 0fffffffch
    mov     ebx, dword ptr [ebp + 01ch]
    mov     dx, 0
    mov     cl, byte ptr FLAT:[_movie_field_count]
loc_48d666:
    push    ecx
    push    esi
    mov     ecx, dword ptr [ebp + 018h]
    push    ebx
    push    edx
    mov     eax, dword ptr FLAT:[_movie_display_pitch]
    mul     dword ptr [ebp + 024h]
    add     eax, dword ptr [ebp + 020h]
    mov     edx, 0
    div     dword ptr FLAT:[_movie_bank_size]
    mov     dword ptr [ebp - 028h], eax
    mov     edi, edx
    add     edi, dword ptr FLAT:[_movie_bank_overlap]
    cmp     dword ptr FLAT:[_movie_bank_callback], 0
    je      loc_48d6a8
    mov     bh, 0
    mov     bl, byte ptr FLAT:[_movie_screen_segment]
    mov     edx, dword ptr [ebp - 028h]
    call    dword ptr FLAT:[_movie_bank_callback]
loc_48d6a8:
    pop     edx
    pop     ebx
loc_48d6aa:
    push    ecx
    mov     eax, edi
    add     eax, dword ptr [ebp - 024h]
    sub     eax, dword ptr FLAT:[_movie_bank_aperture]
    jb      loc_48d6dd
    jmp     mve_48d783_
loc_48d6bd:
    pop     ecx
    add     esi, dword ptr [ebp - 018h]
    add     edi, dword ptr [ebp - 01ch]
    add     edi, dword ptr [ebp - 020h]
    loop    loc_48d6aa
    pop     esi
    pop     ecx
    add     esi, dword ptr FLAT:[_movie_width_bytes]
    inc     dword ptr [ebp + 024h]
    dec     cl
    jne     loc_48d666
    jmp     mve_restore_a_
loc_48d6dd:
    mov     ecx, dword ptr [ebp + 014h]
    mov     eax, 0
    jmp     loc_48d6ed
loc_48d6e7:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48d6ed:
    add     dx, dx
    je      loc_48d6e7
    jb      loc_48d70b
    add     esi, 8
    add     edi, 8
    loop    loc_48d6ed
    jmp     loc_48d6bd
loc_48d6fe:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48d704:
    add     dx, dx
    ja      loc_48d717
    je      loc_48d6fe
loc_48d70b:
    add     eax, 2
    loop    loc_48d704
    call    mve_48d72b_
    jmp     loc_48d6bd
loc_48d717:
    call    mve_48d72b_
    add     esi, 8
    add     edi, 8
    mov     eax, 0
    loop    loc_48d6ed
    jmp     loc_48d6bd

public mve_48d72b_
mve_48d72b_:
    push    ebx
    push    ecx
    push    edx
    mov     ecx, eax
    shl     ecx, 2
    mov     ebx, dword ptr [ebp - 8]
    sub     ebx, ecx
    mov     edx, dword ptr [ebp - 0ch]
    sub     edx, ecx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    sub     esi, dword ptr [ebp - 010h]
    sub     edi, dword ptr [ebp - 014h]
    pop     edx
    pop     ecx
    pop     ebx
    ret

public mve_48d783_
mve_48d783_:
    push    ebx
    push    edx
    push    esi
    push    edi
    mov     ecx, dword ptr [ebp + 014h]
    mov     eax, 0
    jmp     loc_48d797
loc_48d791:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48d797:
    add     dx, dx
    je      loc_48d791
    jb      loc_48d7b8
    add     esi, 8
    add     edi, 8
    loop    loc_48d797
    jmp     mve_48d87f_
loc_48d7ab:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48d7b1:
    add     dx, dx
    ja      loc_48d7c7
    je      loc_48d7ab
loc_48d7b8:
    add     eax, 2
    loop    loc_48d7b1
    call    mve_48d7de_
    jmp     mve_48d87f_
loc_48d7c7:
    call    mve_48d7de_
    add     esi, 8
    add     edi, 8
    mov     eax, 0
    loop    loc_48d797
    jmp     mve_48d87f_

public mve_48d7de_
mve_48d7de_:
    push    ebx
    push    ecx
    push    edx
    push    esi
    push    edi
    mov     ecx, eax
    shl     ecx, 2
    mov     ebx, dword ptr [ebp - 8]
    sub     ebx, ecx
    mov     edx, dword ptr [ebp - 0ch]
    sub     edx, ecx
    sub     ecx, dword ptr FLAT:[_movie_bank_aperture]
    neg     ecx
    mov     dword ptr [ebp - 02ch], ecx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48d861
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48d861
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48d861
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48d861
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48d861
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48d861
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48d861
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48d861
    mov     ecx, eax
    jmp     loc_48d86e
loc_48d861:
    mov     ecx, dword ptr FLAT:[_movie_bank_aperture]
    sub     ecx, edi
    js      loc_48d870
    shr     ecx, 2
loc_48d86e:
    rep movsd
loc_48d870:
    pop     edi
    pop     esi
    mov     ecx, eax
    shl     ecx, 2
    add     esi, ecx
    add     edi, ecx
    pop     edx
    pop     ecx
    pop     ebx
    ret

public mve_48d87f_
mve_48d87f_:
    pop     edi
    pop     esi
    mov     eax, dword ptr FLAT:[_movie_banks_per_window]
    add     dword ptr [ebp - 028h], eax
    sub     edi, dword ptr FLAT:[_movie_bank_window]
    cmp     dword ptr FLAT:[_movie_bank_callback], 0
    je      loc_48d8a9
    mov     bh, 0
    mov     bl, byte ptr FLAT:[_movie_screen_segment]
    mov     edx, dword ptr [ebp - 028h]
    call    dword ptr FLAT:[_movie_bank_callback]
loc_48d8a9:
    pop     edx
    pop     ebx
    mov     ecx, dword ptr [ebp + 014h]
    mov     eax, 0
    jmp     loc_48d8bb
loc_48d8b5:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48d8bb:
    add     dx, dx
    je      loc_48d8b5
    jb      loc_48d8dc
    add     esi, 8
    add     edi, 8
    loop    loc_48d8bb
    jmp     loc_48d6bd
loc_48d8cf:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48d8d5:
    add     dx, dx
    ja      loc_48d8eb
    je      loc_48d8cf
loc_48d8dc:
    add     eax, 2
    loop    loc_48d8d5
    call    mve_48d902_
    jmp     loc_48d6bd
loc_48d8eb:
    call    mve_48d902_
    add     esi, 8
    add     edi, 8
    mov     eax, 0
    loop    loc_48d8bb
    jmp     loc_48d6bd

public mve_48d902_
mve_48d902_:
    push    ebx
    push    ecx
    push    edx
    mov     ecx, eax
    shl     ecx, 2
    neg     ecx
    mov     dword ptr [ebp - 02ch], ecx
    mov     ebx, dword ptr [ebp - 8]
    mov     edx, dword ptr [ebp - 0ch]
    sub     edi, dword ptr FLAT:[_movie_bank_overlap]
    mov     ecx, offset FLAT:copy_48d9d5
    jns     loc_48d9ae
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48d9be
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48d9dd
    jns     loc_48d9ae
    cmp     dword ptr [ebp - 02ch], edi
    js      short loc_48d9be
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48d9e5
    jns     loc_48d9ae
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48d9be
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48d9ed
    jns     loc_48d9ae
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48d9be
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48d9f5
    jns     loc_48d9ae
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48d9be
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48d9fd
    jns     loc_48d9ae
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48d9be
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48da05
    jns     loc_48d9ae
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48d9be
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48da0d
    jns     loc_48d9ae
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48d9be
    add     edi, dword ptr FLAT:[_movie_bank_overlap]
    shl     eax, 2
    add     esi, eax
    add     edi, eax
    jmp     loc_48da0f
loc_48d9ae:
    push    ecx
    mov     ecx, eax
    add     ebx, dword ptr [ebp - 02ch]
    add     edx, dword ptr [ebp - 02ch]
    add     edi, dword ptr FLAT:[_movie_bank_overlap]
    ret
loc_48d9be:
    push    ecx
    mov     ecx, eax
    sub     esi, edi
    sar     edi, 2
    add     ecx, edi
    mov     edi, dword ptr FLAT:[_movie_bank_overlap]
    add     ebx, dword ptr [ebp - 02ch]
    add     edx, dword ptr [ebp - 02ch]
    ret
; Enter the unrolled row copy at a selected REP MOVSD via RET.
copy_48d9d5:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48d9dd:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48d9e5:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48d9ed:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48d9f5:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48d9fd:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48da05:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48da0d:
    rep movsd
loc_48da0f:
    sub     esi, dword ptr [ebp - 010h]
    sub     edi, dword ptr [ebp - 014h]
    pop     edx
    pop     ecx
    pop     ebx
    ret

; Common frame restore for the first copy family.
public mve_restore_a_
mve_restore_a_:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public mve_copy_rows_b_
mve_copy_rows_b_:
    push    ebp
    mov     ebp, esp
    add     esp, -02ch
    push    esi
    push    edi
    push    ebx
    mov     ax, ds
    mov     es, ax
    mov     eax, dword ptr [ebp + 014h]
    shl     eax, 4
    mov     dword ptr [ebp - 4], eax
    xor     ebx, ebx
    mov     bl, byte ptr FLAT:[_movie_field_count]
    mov     eax, dword ptr FLAT:[_movie_width_bytes]
    mul     ebx
    mov     dword ptr [ebp - 8], eax
    imul    eax, eax, 7
    mov     dword ptr [ebp - 010h], eax
    add     eax, dword ptr [ebp - 8]
    sub     eax, dword ptr [ebp - 4]
    mov     dword ptr [ebp - 018h], eax
    mov     eax, dword ptr FLAT:[_movie_display_pitch]
    mul     ebx
    mov     dword ptr [ebp - 0ch], eax
    imul    eax, eax, 7
    mov     dword ptr [ebp - 014h], eax
    dec     eax
    mov     dword ptr [ebp - 01ch], eax
    mov     eax, dword ptr [ebp - 0ch]
    sub     eax, dword ptr [ebp - 4]
    inc     eax
    mov     dword ptr [ebp - 020h], eax
    mov     eax, dword ptr [ebp - 01ch]
    add     eax, dword ptr [ebp - 4]
    mov     dword ptr [ebp - 024h], eax
    cmp     dword ptr [ebp + 8], 0
    je      loc_48da8c
    mov     esi, dword ptr FLAT:[_movie_previous_pixels]
    jmp     loc_48da92
loc_48da8c:
    mov     esi, dword ptr FLAT:[_movie_pixels]
loc_48da92:
    mov     eax, dword ptr [ebp + 010h]
    shl     eax, 3
    mul     dword ptr FLAT:[_movie_width_bytes]
    add     esi, eax
    mov     eax, dword ptr [ebp + 0ch]
    shl     eax, 4
    add     esi, eax
    and     dword ptr [ebp + 020h], 0fffffffch
    mov     ebx, dword ptr [ebp + 01ch]
    mov     dx, 0
    mov     cl, byte ptr FLAT:[_movie_field_count]
loc_48dab9:
    push    ecx
    push    esi
    mov     ecx, dword ptr [ebp + 018h]
    push    ebx
    push    edx
    mov     eax, dword ptr FLAT:[_movie_display_pitch]
    mul     dword ptr [ebp + 024h]
    add     eax, dword ptr [ebp + 020h]
    mov     edx, 0
    div     dword ptr FLAT:[_movie_bank_size]
    mov     dword ptr [ebp - 028h], eax
    mov     edi, edx
    add     edi, dword ptr FLAT:[_movie_bank_overlap]
    cmp     dword ptr FLAT:[_movie_bank_callback], 0
    je      loc_48dafb
    mov     bh, 0
    mov     bl, byte ptr FLAT:[_movie_screen_segment]
    mov     edx, dword ptr [ebp - 028h]
    call    dword ptr FLAT:[_movie_bank_callback]
loc_48dafb:
    pop     edx
    pop     ebx
loc_48dafd:
    push    ecx
    mov     eax, edi
    add     eax, dword ptr [ebp - 024h]
    sub     eax, dword ptr FLAT:[_movie_bank_aperture]
    jb      loc_48db30
    jmp     mve_48dbd6_
loc_48db10:
    pop     ecx
    add     esi, dword ptr [ebp - 018h]
    add     edi, dword ptr [ebp - 01ch]
    add     edi, dword ptr [ebp - 020h]
    loop    loc_48dafd
    pop     esi
    pop     ecx
    add     esi, dword ptr FLAT:[_movie_width_bytes]
    inc     dword ptr [ebp + 024h]
    dec     cl
    jne     loc_48dab9
    jmp     mve_restore_b_
loc_48db30:
    mov     ecx, dword ptr [ebp + 014h]
    mov     eax, 0
    jmp     loc_48db40
loc_48db3a:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48db40:
    add     dx, dx
    je      loc_48db3a
    jb      loc_48db5e
    add     esi, 010h
    add     edi, 010h
    loop    loc_48db40
    jmp     loc_48db10
loc_48db51:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48db57:
    add     dx, dx
    ja      loc_48db6a
    je      loc_48db51
loc_48db5e:
    add     eax, 4
    loop    loc_48db57
    call    mve_48db7e_
    jmp     loc_48db10
loc_48db6a:
    call    mve_48db7e_
    add     esi, 010h
    add     edi, 010h
    mov     eax, 0
    loop    loc_48db40
    jmp     loc_48db10

public mve_48db7e_
mve_48db7e_:
    push    ebx
    push    ecx
    push    edx
    mov     ecx, eax
    shl     ecx, 2
    mov     ebx, dword ptr [ebp - 8]
    sub     ebx, ecx
    mov     edx, dword ptr [ebp - 0ch]
    sub     edx, ecx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    mov     ecx, eax
    rep movsd
    sub     esi, dword ptr [ebp - 010h]
    sub     edi, dword ptr [ebp - 014h]
    pop     edx
    pop     ecx
    pop     ebx
    ret

public mve_48dbd6_
mve_48dbd6_:
    push    ebx
    push    edx
    push    esi
    push    edi
    mov     ecx, dword ptr [ebp + 014h]
    mov     eax, 0
    jmp     loc_48dbea
loc_48dbe4:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48dbea:
    add     dx, dx
    je      loc_48dbe4
    jb      loc_48dc0b
    add     esi, 010h
    add     edi, 010h
    loop    loc_48dbea
    jmp     mve_48dcd2_
loc_48dbfe:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48dc04:
    add     dx, dx
    ja      loc_48dc1a
    je      loc_48dbfe
loc_48dc0b:
    add     eax, 4
    loop    loc_48dc04
    call    mve_48dc31_
    jmp     mve_48dcd2_
loc_48dc1a:
    call    mve_48dc31_
    add     esi, 010h
    add     edi, 010h
    mov     eax, 0
    loop    loc_48dbea
    jmp     mve_48dcd2_

public mve_48dc31_
mve_48dc31_:
    push    ebx
    push    ecx
    push    edx
    push    esi
    push    edi
    mov     ecx, eax
    shl     ecx, 2
    mov     ebx, dword ptr [ebp - 8]
    sub     ebx, ecx
    mov     edx, dword ptr [ebp - 0ch]
    sub     edx, ecx
    sub     ecx, dword ptr FLAT:[_movie_bank_aperture]
    neg     ecx
    mov     dword ptr [ebp - 02ch], ecx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48dcb4
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48dcb4
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48dcb4
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48dcb4
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48dcb4
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48dcb4
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48dcb4
    mov     ecx, eax
    rep movsd
    add     esi, ebx
    add     edi, edx
    cmp     edi, dword ptr [ebp - 02ch]
    jns     loc_48dcb4
    mov     ecx, eax
    jmp     loc_48dcc1
loc_48dcb4:
    mov     ecx, dword ptr FLAT:[_movie_bank_aperture]
    sub     ecx, edi
    js      loc_48dcc3
    shr     ecx, 2
loc_48dcc1:
    rep movsd
loc_48dcc3:
    pop     edi
    pop     esi
    mov     ecx, eax
    shl     ecx, 2
    add     esi, ecx
    add     edi, ecx
    pop     edx
    pop     ecx
    pop     ebx
    ret

public mve_48dcd2_
mve_48dcd2_:
    pop     edi
    pop     esi
    mov     eax, dword ptr FLAT:[_movie_banks_per_window]
    add     dword ptr [ebp - 028h], eax
    sub     edi, dword ptr FLAT:[_movie_bank_window]
    cmp     dword ptr FLAT:[_movie_bank_callback], 0
    je      loc_48dcfc
    mov     bh, 0
    mov     bl, byte ptr FLAT:[_movie_screen_segment]
    mov     edx, dword ptr [ebp - 028h]
    call    dword ptr FLAT:[_movie_bank_callback]
loc_48dcfc:
    pop     edx
    pop     ebx
    mov     ecx, dword ptr [ebp + 014h]
    mov     eax, 0
    jmp     loc_48dd0e
loc_48dd08:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48dd0e:
    add     dx, dx
    je      loc_48dd08
    jb      loc_48dd2f
    add     esi, 010h
    add     edi, 010h
    loop    loc_48dd0e
    jmp     loc_48db10
loc_48dd22:
    mov     dx, word ptr [ebx]
    add     ebx, 2
loc_48dd28:
    add     dx, dx
    ja      loc_48dd3e
    je      loc_48dd22
loc_48dd2f:
    add     eax, 4
    loop    loc_48dd28
    call    mve_48dd55_
    jmp     loc_48db10
loc_48dd3e:
    call    mve_48dd55_
    add     esi, 010h
    add     edi, 010h
    mov     eax, 0
    loop    loc_48dd0e
    jmp     loc_48db10

public mve_48dd55_
mve_48dd55_:
    push    ebx
    push    ecx
    push    edx
    mov     ecx, eax
    shl     ecx, 2
    neg     ecx
    mov     dword ptr [ebp - 02ch], ecx
    mov     ebx, dword ptr [ebp - 8]
    mov     edx, dword ptr [ebp - 0ch]
    sub     edi, dword ptr FLAT:[_movie_bank_overlap]
    mov     ecx, offset FLAT:copy_48de28
    jns     loc_48de01
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48de11
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48de30
    jns     loc_48de01
    cmp     dword ptr [ebp - 02ch], edi
    js      short loc_48de11
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48de38
    jns     loc_48de01
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48de11
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48de40
    jns     loc_48de01
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48de11
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48de48
    jns     loc_48de01
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48de11
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48de50
    jns     loc_48de01
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48de11
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48de58
    jns     loc_48de01
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48de11
    add     esi, ebx
    add     edi, edx
    mov     ecx, offset FLAT:copy_48de60
    jns     loc_48de01
    cmp     dword ptr [ebp - 02ch], edi
    js      loc_48de11
    add     edi, dword ptr FLAT:[_movie_bank_overlap]
    shl     eax, 2
    add     esi, eax
    add     edi, eax
    jmp     loc_48de62
loc_48de01:
    push    ecx
    mov     ecx, eax
    add     ebx, dword ptr [ebp - 02ch]
    add     edx, dword ptr [ebp - 02ch]
    add     edi, dword ptr FLAT:[_movie_bank_overlap]
    ret
loc_48de11:
    push    ecx
    mov     ecx, eax
    sub     esi, edi
    sar     edi, 2
    add     ecx, edi
    mov     edi, dword ptr FLAT:[_movie_bank_overlap]
    add     ebx, dword ptr [ebp - 02ch]
    add     edx, dword ptr [ebp - 02ch]
    ret
; Enter the unrolled row copy at a selected REP MOVSD via RET.
copy_48de28:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48de30:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48de38:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48de40:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48de48:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48de50:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48de58:
    rep movsd
    mov     ecx, eax
    add     esi, ebx
    add     edi, edx
copy_48de60:
    rep movsd
loc_48de62:
    sub     esi, dword ptr [ebp - 010h]
    sub     edi, dword ptr [ebp - 014h]
    pop     edx
    pop     ecx
    pop     ebx
    ret

; Common frame restore for the second copy family.
public mve_restore_b_
mve_restore_b_:
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

; Default palette callback at 00499efc.
public _movie_write_palette
_movie_write_palette:
    push    ebp
    mov     ebp, esp
    push    esi
    push    ebx
    mov     eax, dword ptr [ebp + 0ch]
    mov     ecx, dword ptr [ebp + 010h]
    mov     esi, dword ptr [ebp + 8]
    cmp     eax, 0100h
    jb      loc_48de8a
    pop     ebx
    pop     esi
    leave
    ret
loc_48de8a:
    lea     ebx, [eax + ecx]
    cmp     ebx, 0100h
    jbe     loc_48de9c
    mov     ecx, 0100h
    sub     ecx, eax
loc_48de9c:
    add     esi, eax
    add     esi, eax
    add     esi, eax
    lea     ecx, [ecx + ecx*2]
    mov     edx, 03c8h
    out     dx, al
    inc     edx
    rep outsb
    pop     ebx
    pop     esi
    leave
    ret

public _movie_decode_palette
_movie_decode_palette:
    push    ebp
    mov     ebp, esp
    push    esi
    push    edi
    mov     ax, ds
    mov     es, ax
    mov     cx, 020h
    mov     esi, dword ptr [ebp + 8]
    mov     edi, offset FLAT:_movie_palette_data
loc_48dec9:
    lodsb
    or      al, al
    jne     loc_48ded5
    add     edi, 018h
    loop    loc_48dec9
    jmp     loc_48df47
loc_48ded5:
    test    al, 1
    je      loc_48df11
    movsw
    movsb
    test    al, 2
    je      loc_48df18
loc_48dee0:
    movsw
    movsb
    test    al, 4
    je      loc_48df1f
loc_48dee7:
    movsw
    movsb
    test    al, 8
    je      loc_48df26
loc_48deee:
    movsw
    movsb
    test    al, 010h
    je      loc_48df2d
loc_48def5:
    movsw
    movsb
    test    al, 020h
    je      loc_48df34
loc_48defc:
    movsw
    movsb
    test    al, 040h
    je      loc_48df3b
loc_48df03:
    movsw
    movsb
    or      al, al
    jns     loc_48df42
loc_48df0a:
    movsw
    movsb
    loop    loc_48dec9
    jmp     loc_48df47
loc_48df11:
    add     edi, 3
    test    al, 2
    jne     loc_48dee0
loc_48df18:
    add     edi, 3
    test    al, 4
    jne     loc_48dee7
loc_48df1f:
    add     edi, 3
    test    al, 8
    jne     loc_48deee
loc_48df26:
    add     edi, 3
    test    al, 010h
    jne     loc_48def5
loc_48df2d:
    add     edi, 3
    test    al, 020h
    jne     loc_48defc
loc_48df34:
    add     edi, 3
    test    al, 040h
    jne     loc_48df03
loc_48df3b:
    add     edi, 3
    or      al, al
    js      loc_48df0a
loc_48df42:
    add     edi, 3
    loop    loc_48dec9
loc_48df47:
    pop     edi
    pop     esi
    leave
    ret

public mve_bios_video_
mve_bios_video_:
    push    ebp
    mov     ebp, esp
    push    ebp
    push    esi
    push    edi
    push    ebx
    mov     eax, dword ptr [ebp + 8]
    int     010h
    pop     ebx
    pop     edi
    pop     esi
    pop     ebp
    leave
    ret

public mve_48df5d_
mve_48df5d_:
    push    ebp
    mov     ebp, esp
    push    esi
    push    edi
    push    ebx
    mov     edx, 03c4h
    mov     al, 4
    mov     ah, byte ptr [ebp + 0ch]
    out     dx, ax
    mov     dx, 03dah
loc_48df73:
    in      al, dx
    test    al, 8
    jne     loc_48df73
loc_48df78:
    in      al, dx
    test    al, 8
    je      loc_48df78
    cli
    mov     edx, 03c4h
    mov     eax, 0100h
    out     dx, ax
    mov     edx, 03c2h
    mov     al, byte ptr [ebp + 010h]
    out     dx, al
    mov     edx, 03c4h
    mov     eax, 0300h
    out     dx, ax
    mov     edx, 03d4h
    mov     esi, dword ptr [ebp + 8]
    mov     al, 011h
    mov     ah, byte ptr [esi + 011h]
    and     ah, 07fh
    out     dx, ax
    mov     ecx, 018h
    mov     ebx, 0
loc_48dfbb:
    mov     al, bl
    mov     ah, byte ptr [esi + ebx]
    out     dx, ax
    inc     bl
    loop    loc_48dfbb
    sti
    pop     ebx
    pop     edi
    pop     esi
    leave
    ret

public mve_48dfcc_
mve_48dfcc_:
    push    ebp
    mov     ebp, esp
    push    esi
    push    ebx
    mov     edx, 03d4h
    mov     esi, dword ptr [ebp + 8]
    mov     ecx, 018h
    mov     ebx, 0
loc_48dfe3:
    mov     al, bl
    out     dx, al
    inc     dx
    in      al, dx
    dec     dx
    mov     byte ptr [esi + ebx], al
    inc     bl
    loop    loc_48dfe3
    pop     ebx
    pop     esi
    leave
    ret

public _movie_write_vga
_movie_write_vga:
    push    ebp
    mov     ebp, esp
    push    ebx
    mov     edx, 03dah
loc_48dfff:
    in      al, dx
    test    al, 8
    jne     loc_48dfff
loc_48e004:
    in      al, dx
    test    al, 8
    je      loc_48e004
    cli
    mov     edx, 03c4h
    mov     eax, 0100h
    out     dx, ax
    mov     edx, 03cch
    in      al, dx
    and     al, 03fh
    mov     edx, 03c2h
    and     byte ptr [ebp + 8], 0c0h
    or      al, byte ptr [ebp + 8]
    out     dx, al
    mov     edx, 03c4h
    mov     eax, 0300h
    out     dx, ax
    mov     edx, 03d4h
    mov     ebx, dword ptr [ebp + 0ch]
    mov     al, 011h
    out     dx, al
    inc     dx
    in      al, dx
    dec     dx
    mov     ah, al
    mov     al, 011h
    and     ah, 07fh
    out     dx, ax
    mov     al, 3
    out     dx, al
    inc     dx
    in      al, dx
    dec     dx
    mov     ah, al
    mov     al, 3
    or      ah, 080h
    out     dx, ax
    mov     al, 6
    mov     ah, byte ptr [ebx + 6]
    out     dx, ax
    mov     al, 7
    out     dx, al
    inc     dx
    in      al, dx
    dec     dx
    mov     ah, al
    mov     al, 7
    and     ah, 010h
    or      ah, byte ptr [ebx + 7]
    out     dx, ax
    mov     al, 9
    out     dx, al
    inc     dx
    in      al, dx
    dec     dx
    mov     ah, al
    mov     al, 9
    and     ah, 040h
    or      ah, byte ptr [ebx + 9]
    out     dx, ax
    mov     al, 010h
    mov     ah, byte ptr [ebx + 010h]
    out     dx, ax
    mov     al, 011h
    out     dx, al
    inc     dx
    in      al, dx
    dec     dx
    mov     ah, al
    mov     al, 011h
    and     ah, 070h
    or      ah, byte ptr [ebx + 011h]
    or      ah, 080h
    out     dx, ax
    mov     al, 012h
    mov     ah, byte ptr [ebx + 012h]
    out     dx, ax
    mov     al, 015h
    mov     ah, byte ptr [ebx + 015h]
    out     dx, ax
    mov     al, 016h
    mov     ah, byte ptr [ebx + 016h]
    out     dx, ax
    sti
    pop     ebx
    leave
    ret

public mve_48e0c7_
mve_48e0c7_:
    push    ebp
    mov     ebp, esp
    mov     edx, 03dah
    mov     eax, dword ptr [ebp + 8]
    or      eax, eax
    jne     loc_48e0dd
loc_48e0d6:
    in      al, dx
    and     al, 8
    jne     loc_48e0d6
    leave
    ret
loc_48e0dd:
    in      al, dx
    and     al, 8
    je      loc_48e0dd
    leave
    ret

public mve_set_line_compare_
mve_set_line_compare_:
    push    ebp
    mov     ebp, esp
    mov     edx, 03dah
loc_48e0ec:
    in      al, dx
    and     al, 8
    jne     loc_48e0ec
loc_48e0f1:
    in      al, dx
    and     al, 8
    je      loc_48e0f1
    mov     edx, 03d4h
    mov     ecx, dword ptr [ebp + 8]
    shr     ecx, 4
    and     cl, 010h
    mov     al, 7
    out     dx, al
    inc     dx
    in      al, dx
    dec     dx
    mov     ah, al
    mov     al, 7
    and     ah, 0efh
    or      ah, cl
    out     dx, ax
    mov     ecx, dword ptr [ebp + 8]
    shr     ecx, 3
    and     cl, 040h
    mov     al, 9
    out     dx, al
    inc     dx
    in      al, dx
    dec     dx
    mov     ah, al
    mov     al, 9
    and     ah, 0bfh
    or      ah, cl
    out     dx, ax
    mov     al, 018h
    mov     ah, byte ptr [ebp + 8]
    out     dx, ax
    leave
    ret
; Exclusive end passed to VirtualProtect. The reader names this address
; after the first transfer thunk, which follows the historical decoder.
public _set_file_pointer_thunk
_set_file_pointer_thunk:
end
