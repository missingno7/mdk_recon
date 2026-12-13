; MDKD3D reconstruction (D28, exclusive ends) - masked_pixel 00416260-004162b1
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
;
; EAX points to blit state. Skip index zero. EBX accumulates fractional X.
; Carry advances the source by one extra byte. Save Y phase after each row.
.386
.387
_TEXT segment para public use32 'CODE'
assume cs:_TEXT

source_ptr       equ 0
dest_ptr         equ 4
dest_skip        equ 8
source_pitch     equ 12
pixels_left      equ 16
rows_left        equ 20
x_step           equ 24
x_fraction       equ 28
x_start          equ 32
y_step           equ 36
y_fraction       equ 40
y_phase          equ 44

public blit_transparent_pixels_

blit_transparent_pixels_:
    push esi
    push edi
    push ebp
    push edx
    push ecx
    push ebx
    sub esp, 20
    mov edi, dword ptr [eax + dest_ptr]
    mov ecx, dword ptr [eax + x_fraction]
    mov ebp, dword ptr [eax + source_ptr]

row:
    mov ebx, dword ptr [eax + x_start]
    mov esi, dword ptr [eax + pixels_left]

pixel:
    mov dl, byte ptr [ebp]
    add ebx, ecx
    adc ebp, dword ptr [eax + x_step]
    cmp dl, 0
    je short advance_x
    mov byte ptr [edi], dl

advance_x:
    inc edi
    dec esi
    jne short pixel
    add edi, dword ptr [eax + dest_skip]
    mov ebp, dword ptr [eax + source_ptr]
    mov esi, dword ptr [eax + y_phase]
    add ebp, dword ptr [eax + y_step]
    add esi, dword ptr [eax + y_fraction]
    jae short save_y
    add ebp, dword ptr [eax + source_pitch]

save_y:
    mov dword ptr [eax + y_phase], esi
    mov dword ptr [eax + source_ptr], ebp
    dec dword ptr [eax + rows_left]
    jne short row
    add esp, 20
    pop ebx
    pop ecx
    pop edx
    pop ebp
    pop edi
    pop esi
    ret
_TEXT ends
end
