; MDKD3D reconstruction (D28, exclusive ends) - pixel_remap 00401010-00401314
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
; The bias at 00490010 has a separate, equal-valued copy in DGROUP.
;
; EAX points to a byte remap table. Convert three vertex pairs using
; the floating bias. Step 16.16 edges in two halves, with both orderings.
; Remap four destination indices per iteration, then handle the tail.
.386
.387
_DATA segment para public use32 'DATA'
_DATA ends
.model flat
extrn _screen:dword
.data
public _remap_bias
_remap_bias dd 6755399441055744.0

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
span_length      equ 72
groups_left      equ 76

public pixel_remap_

pixel_remap_:
    push esi
    push edi
    push ebp
    sub esp, 80
    mov dword ptr [esp + span_value], eax
    fld FLAT:_remap_bias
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
    mov eax, ebx
    mov esi, dword ptr [esp + span_value]
    shr ecx, 16
    shr eax, 16
    sub ecx, eax
    lea edi, [ebp + eax]
    xor eax, eax
    add ebp, 600
    mov dword ptr [esp + span_length], ecx
    shr ecx, 2
    je short tail_ua
    mov dword ptr [esp + groups_left], ecx
    xor ecx, ecx

quad_ua:
    mov al, byte ptr [edi]
    mov cl, byte ptr [edi + 1]
    mov al, byte ptr [esi + eax]
    mov cl, byte ptr [esi + ecx]
    mov byte ptr [edi], al
    mov byte ptr [edi + 1], cl
    mov al, byte ptr [edi + 2]
    mov cl, byte ptr [edi + 3]
    mov al, byte ptr [esi + eax]
    mov cl, byte ptr [esi + ecx]
    mov byte ptr [edi + 2], al
    mov byte ptr [edi + 3], cl
    add edi, 4
    dec dword ptr [esp + groups_left]
    jne short quad_ua

tail_ua:
    mov ecx, dword ptr [esp + span_length]
    and ecx, 3
    je short step_ua

single_ua:
    mov al, byte ptr [edi]
    mov al, byte ptr [esi + eax]
    mov byte ptr [edi], al
    inc edi
    dec ecx
    jne short single_ua

step_ua:
    add ebx, dword ptr [esp + long_step]
    add edx, dword ptr [esp + short_step]
    dec dword ptr [esp + rows_left]
    jne short upper_a
    jmp short lower_half

upper_b:
    mov ecx, ebx
    mov eax, edx
    mov esi, dword ptr [esp + span_value]
    shr ecx, 16
    shr eax, 16
    sub ecx, eax
    lea edi, [ebp + eax]
    xor eax, eax
    add ebp, 600
    mov dword ptr [esp + span_length], ecx
    shr ecx, 2
    je short tail_ub
    mov dword ptr [esp + groups_left], ecx
    xor ecx, ecx

quad_ub:
    mov al, byte ptr [edi]
    mov cl, byte ptr [edi + 1]
    mov al, byte ptr [esi + eax]
    mov cl, byte ptr [esi + ecx]
    mov byte ptr [edi], al
    mov byte ptr [edi + 1], cl
    mov al, byte ptr [edi + 2]
    mov cl, byte ptr [edi + 3]
    mov al, byte ptr [esi + eax]
    mov cl, byte ptr [esi + ecx]
    mov byte ptr [edi + 2], al
    mov byte ptr [edi + 3], cl
    add edi, 4
    dec dword ptr [esp + groups_left]
    jne short quad_ub

tail_ub:
    mov ecx, dword ptr [esp + span_length]
    and ecx, 3
    je short step_ub

single_ub:
    mov al, byte ptr [edi]
    mov al, byte ptr [esi + eax]
    mov byte ptr [edi], al
    inc edi
    dec ecx
    jne short single_ub

step_ub:
    add edx, dword ptr [esp + short_step]
    add ebx, dword ptr [esp + long_step]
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
    jge lower_b

lower_a:
    mov ecx, edx
    mov eax, ebx
    mov esi, dword ptr [esp + span_value]
    shr ecx, 16
    shr eax, 16
    sub ecx, eax
    lea edi, [ebp + eax]
    xor eax, eax
    add ebp, 600
    mov dword ptr [esp + span_length], ecx
    shr ecx, 2
    je short tail_la
    mov dword ptr [esp + groups_left], ecx
    xor ecx, ecx

quad_la:
    mov al, byte ptr [edi]
    mov cl, byte ptr [edi + 1]
    mov al, byte ptr [esi + eax]
    mov cl, byte ptr [esi + ecx]
    mov byte ptr [edi], al
    mov byte ptr [edi + 1], cl
    mov al, byte ptr [edi + 2]
    mov cl, byte ptr [edi + 3]
    mov al, byte ptr [esi + eax]
    mov cl, byte ptr [esi + ecx]
    mov byte ptr [edi + 2], al
    mov byte ptr [edi + 3], cl
    add edi, 4
    dec dword ptr [esp + groups_left]
    jne short quad_la

tail_la:
    mov ecx, dword ptr [esp + span_length]
    and ecx, 3
    je short step_la

single_la:
    mov al, byte ptr [edi]
    mov al, byte ptr [esi + eax]
    mov byte ptr [edi], al
    inc edi
    dec ecx
    jne short single_la

step_la:
    add ebx, dword ptr [esp + long_step]
    add edx, dword ptr [esp + short_step]
    dec dword ptr [esp + rows_left]
    jne short lower_test_a
    jmp finish

lower_test_b:
    cmp ebx, edx
    jl lower_a

lower_b:
    mov ecx, ebx
    mov eax, edx
    mov esi, dword ptr [esp + span_value]
    shr ecx, 16
    shr eax, 16
    sub ecx, eax
    lea edi, [ebp + eax]
    xor eax, eax
    add ebp, 600
    mov dword ptr [esp + span_length], ecx
    shr ecx, 2
    je short tail_lb
    mov dword ptr [esp + groups_left], ecx
    xor ecx, ecx

quad_lb:
    mov al, byte ptr [edi]
    mov cl, byte ptr [edi + 1]
    mov al, byte ptr [esi + eax]
    mov cl, byte ptr [esi + ecx]
    mov byte ptr [edi], al
    mov byte ptr [edi + 1], cl
    mov al, byte ptr [edi + 2]
    mov cl, byte ptr [edi + 3]
    mov al, byte ptr [esi + eax]
    mov cl, byte ptr [esi + ecx]
    mov byte ptr [edi + 2], al
    mov byte ptr [edi + 3], cl
    add edi, 4
    dec dword ptr [esp + groups_left]
    jne short quad_lb

tail_lb:
    mov ecx, dword ptr [esp + span_length]
    and ecx, 3
    je short step_lb

single_lb:
    mov al, byte ptr [edi]
    mov al, byte ptr [esi + eax]
    mov byte ptr [edi], al
    inc edi
    dec ecx
    jne short single_lb

step_lb:
    add edx, dword ptr [esp + short_step]
    add ebx, dword ptr [esp + long_step]
    dec dword ptr [esp + rows_left]
    jne short lower_test_b

finish:
    add esp, 80
    pop ebp
    pop edi
    pop esi
    ret

end
