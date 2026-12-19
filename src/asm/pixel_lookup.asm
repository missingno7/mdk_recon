; MDKD3D reconstruction (D28, exclusive ends) - pixel_lookup 0045d800-0045d860, pixel_lookup_opaque 0045d860-0045d8bb
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
;
; EAX points to blit state with a word palette at +52.
; The second entry stores index zero too. MOV preserves carry for ADC.
.386
.387
_DATA segment para public use32 'DATA'
_DATA ends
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
palette          equ 52

public blit_skull_row_
public pixel_lookup_opaque_

blit_skull_row_:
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

masked_row:
    mov esi, dword ptr [eax + x_start]
    push dword ptr [eax + pixels_left]
    xor edx, edx

masked_sample:
    mov dl, byte ptr [ebp]
    add esi, ecx
    adc ebp, dword ptr [eax + x_step]
    mov bx, word ptr [eax + edx*2 + palette]
    cmp dl, 0
    je short masked_advance
    mov word ptr [edi], bx

masked_advance:
    add edi, 2
    dec dword ptr [esp]
    jne short masked_sample
    add esp, 4
    add edi, dword ptr [eax + dest_skip]
    mov ebp, dword ptr [eax + source_ptr]
    mov esi, dword ptr [eax + y_phase]
    add ebp, dword ptr [eax + y_step]
    add esi, dword ptr [eax + y_fraction]
    jae short masked_save
    add ebp, dword ptr [eax + source_pitch]

masked_save:
    mov dword ptr [eax + y_phase], esi
    mov dword ptr [eax + source_ptr], ebp
    dec dword ptr [eax + rows_left]
    jne short masked_row
    add esp, 20
    pop ebx
    pop ecx
    pop edx
    pop ebp
    pop edi
    pop esi
    ret

pixel_lookup_opaque_:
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

opaque_row:
    mov esi, dword ptr [eax + x_start]
    push dword ptr [eax + pixels_left]
    xor edx, edx

opaque_sample:
    mov dl, byte ptr [ebp]
    add esi, ecx
    mov bx, word ptr [eax + edx*2 + palette]
    adc ebp, dword ptr [eax + x_step]
    mov word ptr [edi], bx
    add edi, 2
    dec dword ptr [esp]
    jne short opaque_sample
    add esp, 4
    add edi, dword ptr [eax + dest_skip]
    mov ebp, dword ptr [eax + source_ptr]
    mov esi, dword ptr [eax + y_phase]
    add ebp, dword ptr [eax + y_step]
    add esi, dword ptr [eax + y_fraction]
    jae short opaque_save
    add ebp, dword ptr [eax + source_pitch]

opaque_save:
    mov dword ptr [eax + y_phase], esi
    mov dword ptr [eax + source_ptr], ebp
    dec dword ptr [eax + rows_left]
    jne short opaque_row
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
