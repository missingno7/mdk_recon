; MDKD3D reconstruction (D28, exclusive ends) - scan_words 0045d8c0-0045da3e
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
;
; ESI reads word commands and byte indices. EBP holds the palette.
; ECX counts remaining pixels on a row. Saved EBX is the row adjustment.
.386
.387
_TEXT segment para public use32 'CODE'
assume cs:_TEXT
public draw_scan_pixels_

draw_scan_pixels_:
    push esi
    push edi
    push ebp
    push ebx
    mov esi, eax
    mov ebp, ecx
    mov edi, edx
    mov ecx, 600

read_run:
    xor ebx, ebx
    mov bx, word ptr [esi]
    add esi, 2
    cmp ebx, 8000h
    jae control

group4:
    sub ecx, 4
    jle short wrap4
    xor eax, eax
    xor edx, edx
    mov al, byte ptr [esi]
    mov dl, byte ptr [esi + 1]
    mov ax, word ptr [ebp + eax*2]
    mov dx, word ptr [ebp + edx*2]
    mov word ptr [edi], ax
    mov word ptr [edi + 2], dx
    xor eax, eax
    xor edx, edx
    mov al, byte ptr [esi + 2]
    mov dl, byte ptr [esi + 3]
    mov ax, word ptr [ebp + eax*2]
    mov dx, word ptr [ebp + edx*2]
    mov word ptr [edi + 4], ax
    mov word ptr [edi + 6], dx
    add esi, 4
    add edi, 8
    dec ebx
    jne short group4
    jmp short read_run

wrap4:
    add ecx, 4
    xor eax, eax
    xor edx, edx
    mov al, byte ptr [esi]
    mov dl, byte ptr [esi + 1]
    mov ax, word ptr [ebp + eax*2]
    mov dx, word ptr [ebp + edx*2]
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne short second_word
    add edi, dword ptr [esp]
    mov ecx, 600

second_word:
    mov word ptr [edi], dx
    add edi, 2
    dec ecx
    jne short third_word
    add edi, dword ptr [esp]
    mov ecx, 600

third_word:
    xor eax, eax
    xor edx, edx
    mov al, byte ptr [esi + 2]
    mov dl, byte ptr [esi + 3]
    mov ax, word ptr [ebp + eax*2]
    mov dx, word ptr [ebp + edx*2]
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne short fourth_word
    add edi, dword ptr [esp]
    mov ecx, 600

fourth_word:
    mov word ptr [edi], dx
    add edi, 2
    dec ecx
    jne short next_group
    add edi, dword ptr [esp]
    mov ecx, 600

next_group:
    add esi, 4
    dec ebx
    jne group4
    jmp read_run

control:
    cmp bh, 0ffh
    jne short skip
    cmp bl, 0
    je finish
    xor eax, eax
    mov al, byte ptr [esi]
    inc esi
    mov ax, word ptr [ebp + eax*2]
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne short tail2
    add edi, dword ptr [esp]
    mov ecx, 600

tail2:
    dec bl
    je read_run
    xor eax, eax
    mov al, byte ptr [esi]
    inc esi
    mov ax, word ptr [ebp + eax*2]
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne short tail3
    add edi, dword ptr [esp]
    mov ecx, 600

tail3:
    dec bl
    je read_run
    xor eax, eax
    mov al, byte ptr [esi]
    inc esi
    mov ax, word ptr [ebp + eax*2]
    mov word ptr [edi], ax
    add edi, 2
    dec ecx
    jne short tail_end
    add edi, dword ptr [esp]
    mov ecx, 600

tail_end:
    jmp read_run

skip:
    and ebx, 0fffh
    lea edi, [edi + ebx*2]
    sub ecx, ebx

check_skip:
    cmp ecx, 0
    jg read_run
    add ecx, 600
    add edi, dword ptr [esp]
    jmp short check_skip

finish:
    pop ebx
    pop ebp
    pop edi
    pop esi
    ret
_TEXT ends
end
