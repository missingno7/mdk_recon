; MDKD3D reconstruction (D28, exclusive ends) - scale_words 00470b40-00470cdc, combine_bytes 00470cdc-00470dbb
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
;
; Build a word lookup index from two byte streams in BH and BL.
; ECX accumulates fractional steps. The middle run uses a separate palette.
; The second entry combines destination and source indices in groups of four.
.386
.387
_DATA segment para public use32 'DATA'
_DATA ends
_TEXT segment para public use32 'CODE'
assume cs:_TEXT
public scale_words_
public combine_bytes_

scale_words_:
    push eax
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 16
    mov edi, dword ptr [eax + 44]
    mov ebp, dword ptr [eax + 32]
    mov esi, dword ptr [eax + 24]
    mov dword ptr [esp + 4], 360

word_row:
    mov dword ptr [esp + 8], ebp
    mov ebx, dword ptr [ebp]
    add ebp, 4
    mov dword ptr [esp], ebx
    mov ecx, dword ptr [eax]
    cmp ebx, 0
    je short middle_run
    xor ebx, ebx
    xor edx, edx

left_words:
    mov bh, byte ptr [ebp]
    add ecx, dword ptr [eax + 8]
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [eax + ebx*2 + 52]
    mov bh, byte ptr [ebp + 1]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [eax + ebx*2 + 52]
    mov bh, byte ptr [ebp + 2]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi + 2], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [eax + ebx*2 + 52]
    mov bh, byte ptr [ebp + 3]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi + 4], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [eax + ebx*2 + 52]
    add ebp, 4
    mov word ptr [edi + 6], dx
    add edi, 8
    dec dword ptr [esp]
    jne short left_words

middle_run:
    mov ebx, dword ptr [ebp]
    add ebp, 4
    cmp ebx, 0
    je short right_run
    mov dword ptr [esp], ebx
    xor ebx, ebx
    push ebp
    mov ebp, dword ptr [eax + 48]

middle_words:
    add ecx, dword ptr [eax + 8]
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [ebp + ebx*2]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [ebp + ebx*2]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi + 2], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [ebp + ebx*2]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi + 4], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [ebp + ebx*2]
    mov word ptr [edi + 6], dx
    add edi, 8
    dec dword ptr [esp + 4]
    jne short middle_words
    pop ebp

right_run:
    mov ebx, dword ptr [ebp]
    add ebp, 4
    cmp ebx, 0
    je short step_row
    mov dword ptr [esp], ebx
    xor ebx, ebx
    xor edx, edx

right_words:
    mov bh, byte ptr [ebp]
    add ecx, dword ptr [eax + 8]
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [eax + ebx*2 + 52]
    mov bh, byte ptr [ebp + 1]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [eax + ebx*2 + 52]
    mov bh, byte ptr [ebp + 2]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi + 2], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [eax + ebx*2 + 52]
    mov bh, byte ptr [ebp + 3]
    add ecx, dword ptr [eax + 8]
    mov word ptr [edi + 4], dx
    mov bl, byte ptr [esi]
    adc esi, dword ptr [eax + 16]
    mov dx, word ptr [eax + ebx*2 + 52]
    add ebp, 4
    mov word ptr [edi + 6], dx
    add edi, 8
    dec dword ptr [esp]
    jne short right_words

step_row:
    mov esi, dword ptr [eax + 24]
    mov edx, dword ptr [eax + 4]
    add esi, dword ptr [eax + 20]
    add edi, dword ptr [eax + 40]
    add edx, dword ptr [eax + 12]
    jae short save_phase
    add esi, 1024

save_phase:
    mov ebx, dword ptr [esp + 4]
    mov dword ptr [eax + 24], esi
    test ebx, 1
    jne short next_word_row
    mov ebp, dword ptr [esp + 8]

next_word_row:
    mov dword ptr [eax + 4], edx
    dec dword ptr [esp + 4]
    jne word_row
    add esp, 16
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop eax
    ret

combine_bytes_:
    push ecx
    push esi
    push edi
    push ebp
    mov edi, eax
    mov esi, edx
    sub esp, 16
    mov ebp, ebx
    xor eax, eax
    xor edx, edx
    xor ecx, ecx
    mov dword ptr [esp + 4], 360

byte_row:
    mov dword ptr [esp + 8], esi
    mov ebx, dword ptr [esi]
    add esi, 4
    cmp ebx, 0
    je short skip_middle
    mov dword ptr [esp], ebx
    xor ebx, ebx

left_bytes:
    mov al, byte ptr [edi]
    mov bl, byte ptr [edi + 1]
    mov cl, byte ptr [edi + 2]
    mov dl, byte ptr [edi + 3]
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    mov ch, byte ptr [esi + 2]
    mov dh, byte ptr [esi + 3]
    mov al, byte ptr [ebp + eax]
    mov bl, byte ptr [ebp + ebx]
    mov cl, byte ptr [ebp + ecx]
    mov dl, byte ptr [ebp + edx]
    mov byte ptr [edi], al
    mov byte ptr [edi + 1], bl
    mov byte ptr [edi + 2], cl
    mov byte ptr [edi + 3], dl
    add edi, 4
    add esi, 4
    dec dword ptr [esp]
    jne short left_bytes

skip_middle:
    mov ebx, dword ptr [esi]
    add esi, 4
    lea edi, [edi + ebx*4]
    mov ebx, dword ptr [esi]
    add esi, 4
    cmp ebx, 0
    je short step_bytes
    mov dword ptr [esp], ebx
    xor ebx, ebx

right_bytes:
    mov al, byte ptr [edi]
    mov bl, byte ptr [edi + 1]
    mov cl, byte ptr [edi + 2]
    mov dl, byte ptr [edi + 3]
    mov ah, byte ptr [esi]
    mov bh, byte ptr [esi + 1]
    mov ch, byte ptr [esi + 2]
    mov dh, byte ptr [esi + 3]
    mov al, byte ptr [ebp + eax]
    mov bl, byte ptr [ebp + ebx]
    mov cl, byte ptr [ebp + ecx]
    mov dl, byte ptr [ebp + edx]
    mov byte ptr [edi], al
    mov byte ptr [edi + 1], bl
    mov byte ptr [edi + 2], cl
    mov byte ptr [edi + 3], dl
    add edi, 4
    add esi, 4
    dec dword ptr [esp]
    jne short right_bytes

step_bytes:
    mov ebx, dword ptr [esp + 4]
    test ebx, 1
    jne short next_byte_row
    mov esi, dword ptr [esp + 8]

next_byte_row:
    dec dword ptr [esp + 4]
    jne byte_row
    add esp, 16
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
_TEXT ends
end
