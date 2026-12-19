; MDKD3D reconstruction (D28, exclusive ends) - clip600 004160c0-00416260
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
;
; EAX, EDX give the origin. EBX points at dimensions and ECX at runs.
; FEh advances a row, FFh stops. Zero pixels leave the _screen unchanged.
.386
.387
; Set the paragraph alignment before the flat model reopens _TEXT.
_TEXT segment para public use32 'CODE'
_TEXT ends
_DATA segment para public use32 'DATA'
_DATA ends
.model flat
extrn _screen:dword

.code

public clip600_

clip600_:
    push esi
    push edi
    push ebp
    sub esp, 20
    cmp eax, 600
    jge finish
    cmp edx, 360
    jge finish
    mov dword ptr [esp], eax
    mov dword ptr [esp + 4], edx
    mov esi, dword ptr [ebx]
    mov ebp, dword ptr [ebx + 4]
    mov dword ptr [esp + 8], esi
    mov dword ptr [esp + 12], ebp
    mov dword ptr [esp + 16], ecx
    add esi, eax
    jle finish
    add ebp, edx
    jle finish
    mov esi, ecx
    mov ebp, FLAT:_screen
    imul edx, edx, 600
    add ebp, eax
    add ebp, edx
    cmp edx, 0
    jge short check_left
    mov ecx, 0

skip_top:
    mov cl, byte ptr [esi]
    test cl, 80h
    je short skip_literal
    cmp cl, 0feh
    ja finish
    jne short skip_repeat
    inc esi
    add ebp, 600
    inc dword ptr [esp + 4]
    je short check_left
    jmp short skip_top

skip_literal:
    lea esi, [esi + ecx + 2]
    jmp short skip_top

skip_repeat:
    add esi, 2
    jmp short skip_top

check_left:
    mov ecx, 0
    mov eax, dword ptr [esp]
    mov edi, ebp
    cmp eax, 0
    jle short left_edge
    mov ebx, dword ptr [esp + 8]
    add ebx, eax
    cmp ebx, 600
    jg finish

read_run:
    mov cl, byte ptr [esi]
    test cl, 80h
    je short literal
    cmp cl, 0feh
    ja finish
    jne short fill_run
    inc dword ptr [esp + 4]
    add ebp, 600
    inc esi
    mov edi, ebp
    cmp dword ptr [esp + 4], 360
    jl short read_run
    jmp short end_rows

literal:
    inc esi

copy_pixel:
    mov al, byte ptr [esi]
    inc esi
    test al, al
    je short advance_pixel
    mov byte ptr [edi], al

advance_pixel:
    inc edi
    dec cl
    jge short copy_pixel
    xor ecx, ecx
    jmp short read_run

fill_run:
    inc esi
    sub cl, 7ch      ; repeat count = (command & 7fh) + 4
    mov al, byte ptr [esi]
    inc esi
    test al, al
    je short transparent
    rep stosb
    jmp short read_run

transparent:
    add edi, ecx
    jmp short read_run

end_rows:
    jmp finish

left_edge:
    xor ecx, ecx
    mov ebx, dword ptr [esp]

read_clipped:
    mov cl, byte ptr [esi]
    test cl, 80h
    je short clipped_literal
    cmp cl, 0feh
    ja finish
    jne short clipped_fill
    mov ebx, dword ptr [esp]
    inc dword ptr [esp + 4]
    add ebp, 600
    inc esi
    mov edi, ebp
    cmp dword ptr [esp + 4], 360
    jl short read_clipped
    jmp short end_clipped

clipped_literal:
    inc esi
    cmp ebx, 0
    jge short visible_pixel
    inc cl
    mov eax, ebx
    add eax, ecx
    jg short partial_literal
    mov ebx, eax
    add edi, ecx
    add esi, ecx
    jmp short read_clipped

partial_literal:
    sub edi, ebx
    sub esi, ebx
    add ecx, ebx
    dec cl
    xor ebx, ebx

visible_pixel:
    mov al, byte ptr [esi]
    inc esi
    test al, al
    je short next_pixel
    mov byte ptr [edi], al

next_pixel:
    inc edi
    dec cl
    jge short visible_pixel
    jmp short read_clipped

clipped_fill:
    inc esi
    sub cl, 7ch      ; repeat count = (command & 7fh) + 4
    mov al, byte ptr [esi]
    inc esi
    cmp ebx, 0
    jge short visible_fill
    mov edx, ecx
    add edx, ebx
    jge short partial_fill
    mov ebx, edx
    add edi, ecx
    jmp short read_clipped

partial_fill:
    add ecx, ebx
    sub edi, ebx
    xor ebx, ebx

visible_fill:
    test al, al
    je short skip_fill
    rep stosb
    jmp read_clipped

skip_fill:
    add edi, ecx
    jmp read_clipped

end_clipped:
    jmp short finish

finish:
    add esp, 20
    pop ebp
    pop edi
    pop esi
    ret

end
