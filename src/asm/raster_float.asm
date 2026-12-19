; MDKD3D reconstruction (D28, exclusive ends) - raster_float 0040f9c0-0040fbad
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
; The bias at 00490c90 has a separate, equal-valued copy in DGROUP.
;
; Expand AL into a solid span color. Bias six floating coordinates before
; storing doubles and reading their low dwords as 32-bit integers.
; Advance 16.16 edges and split each span into dwords and trailing bytes.
.386
.387
_DATA segment para public use32 'DATA'
_DATA ends
.model flat
extrn _screen:dword
extrn _raster_bias:dword

.code

short_step       equ 8
long_step        equ 12
span_value       equ 16
top_x            equ 20
top_y            equ 28
middle_x         equ 36
middle_y         equ 44
bottom_x         equ 52
bottom_y         equ 60
rows_left        equ 68

public raster_float_

raster_float_:
    push esi
    push edi
    push ebp
    sub esp, 72
    mov ah, al
    mov word ptr [esp + span_value], ax
    mov word ptr [esp + 18], ax
    fld FLAT:_raster_bias
    fld dword ptr [ebx + 16]
    fld dword ptr [ebx + 12]
    fld dword ptr [edx + 12]
    fld dword ptr [edx + 16]
    fld dword ptr [ecx + 12]
    fld dword ptr [ecx + 16]
    fadd st, st(6)
    fxch st(5)
    fadd st, st(6)
    fxch st(4)
    fadd st, st(6)
    fxch st(3)
    fadd st, st(6)
    fxch st(2)
    fadd st, st(6)
    fxch st(6)
    faddp st(1), st
    fxch st(4)
    fstp qword ptr [esp + bottom_y]
    fstp qword ptr [esp + top_x]
    fstp qword ptr [esp + middle_x]
    fstp qword ptr [esp + middle_y]
    fstp qword ptr [esp + bottom_x]
    fstp qword ptr [esp + top_y]

    ; Calculate the long edge from top to bottom.
    mov ebx, dword ptr [esp + top_x]
    mov ecx, dword ptr [esp + bottom_y]
    mov eax, dword ptr [esp + bottom_x]
    mov esi, dword ptr [esp + top_y]
    sub eax, ebx
    sub ecx, esi
    jle finish
    cdq
    shl ebx, 16
    shl eax, 16
    mov bh, 128
    idiv ecx
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp], ebx

    ; Row offset = (512 + 8*(3 + 8)) * top_y.
    lea ebx, [esi + esi*2]
    mov ebp, FLAT:_screen
    lea ebx, [ebx + esi*8]
    shl esi, 9
    lea ebx, [esi + ebx*8]
    mov dword ptr [esp + long_step], eax
    lea ebp, [ebp + ebx]
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [esp + middle_x]
    mov ecx, dword ptr [esp + middle_y]
    sub eax, dword ptr [esp + top_x]
    sub ecx, dword ptr [esp + top_y]
    jle lower_half
    cdq
    mov dword ptr [esp + rows_left], ecx
    shl eax, 16
    idiv ecx
    mov edx, dword ptr [esp]
    mov esi, dword ptr [esp + long_step]
    mov dword ptr [esp + short_step], eax
    mov eax, dword ptr [esp + span_value]
    cmp esi, dword ptr [esp + short_step]
    jge short upper_b

upper_a:
    mov ecx, edx
    mov esi, ebx
    shr ecx, 16
    shr esi, 16
    sub ecx, esi
    lea edi, [ebp + esi]
    inc ecx
    add ebp, 600
    mov esi, ecx
    shr ecx, 2
    and esi, 3
    rep stosd
    mov ecx, esi
    add ebx, dword ptr [esp + long_step]
    add edx, dword ptr [esp + short_step]
    rep stosb
    dec dword ptr [esp + rows_left]
    jne short upper_a
    jmp short lower_half

upper_b:
    mov ecx, ebx
    mov esi, edx
    shr ecx, 16
    shr esi, 16
    sub ecx, esi
    lea edi, [ebp + esi]
    inc ecx
    add ebp, 600
    mov esi, ecx
    shr ecx, 2
    and esi, 3
    rep stosd
    mov ecx, esi
    add edx, dword ptr [esp + short_step]
    add ebx, dword ptr [esp + long_step]
    rep stosb
    dec dword ptr [esp + rows_left]
    jne short upper_b

lower_half:
    mov eax, dword ptr [esp + bottom_x]
    mov ecx, dword ptr [esp + bottom_y]
    mov edi, dword ptr [esp + middle_x]
    sub ecx, dword ptr [esp + middle_y]
    jle finish
    sub eax, edi
    mov dword ptr [esp + rows_left], ecx
    shl eax, 16
    shl edi, 16
    cdq
    add edi, 32768
    idiv ecx
    mov edx, edi
    mov dword ptr [esp + short_step], eax
    mov eax, dword ptr [esp + span_value]

lower_test_a:
    cmp ebx, edx
    jge short lower_b

lower_a:
    mov ecx, edx
    mov esi, ebx
    shr ecx, 16
    shr esi, 16
    sub ecx, esi
    lea edi, [ebp + esi]
    inc ecx
    add ebp, 600
    mov esi, ecx
    shr ecx, 2
    and esi, 3
    rep stosd
    mov ecx, esi
    add ebx, dword ptr [esp + long_step]
    add edx, dword ptr [esp + short_step]
    rep stosb
    dec dword ptr [esp + rows_left]
    jne short lower_test_a
    jmp short finish

lower_test_b:
    cmp ebx, edx
    jl short lower_a

lower_b:
    mov ecx, ebx
    mov esi, edx
    shr ecx, 16
    shr esi, 16
    sub ecx, esi
    lea edi, [ebp + esi]
    inc ecx
    add ebp, 600
    mov esi, ecx
    shr ecx, 2
    and esi, 3
    rep stosd
    mov ecx, esi
    add edx, dword ptr [esp + short_step]
    add ebx, dword ptr [esp + long_step]
    rep stosb
    dec dword ptr [esp + rows_left]
    jne short lower_test_b

finish:
    add esp, 72
    pop ebp
    pop edi
    pop esi
    ret

end
