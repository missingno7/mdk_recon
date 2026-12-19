; MDKD3D reconstruction (D28, exclusive ends) - raster_line 0040fbb0-0040fc50, raster_line_lut 0040fc50-0040fd15
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
;
; Order endpoints by X. Use signed pitch and split the run length into
; integer ECX and fractional EDX. EBX carries into the next run.
; The second entry uses EAX to select a 256-byte lighting table.
.386
.387
_DATA segment para public use32 'DATA'
_DATA ends
.model flat
extrn _screen:dword
extrn _light_luts:dword

.code

public raster_line_
public raster_line_lut_

raster_line_:
    push ebp
    push esi
    push edi
    cmp edx, ecx
    jle short ordered
    mov edi, edx
    mov ebp, ebx
    mov edx, ecx
    mov ebx, dword ptr [esp + 16]
    mov ecx, edi
    mov dword ptr [esp + 16], ebp

ordered:
    mov edi, FLAT:_screen
    mov esi, dword ptr [esp + 16]
    sub ecx, edx
    sub esi, ebx
    add edi, edx
    imul ebx, ebx, 600
    add edi, ebx
    mov ebp, 600
    test esi, esi
    jge short slope
    neg ebp
    neg esi

slope:
    cmp ecx, esi
    jl short steep
    inc esi
    inc ecx
    push eax
    mov eax, ecx
    xor edx, edx
    shl eax, 16
    div esi
    mov edx, eax
    mov ecx, eax
    shl edx, 16
    shr ecx, 16
    xor ebx, ebx
    pop eax
    push ecx

horizontal:
    rep stosb
    add edi, ebp
    mov ecx, dword ptr [esp]
    add ebx, edx
    adc ecx, 0
    dec esi
    jne short horizontal
    pop ecx

restore:
    pop edi
    pop esi
    pop ebp
    ret

steep:
    inc esi
    inc ecx
    push eax
    mov eax, esi
    mov esi, ecx
    xor edx, edx
    shl eax, 16
    div esi
    mov edx, eax
    mov ecx, eax
    shl edx, 16
    shr ecx, 16
    xor ebx, ebx
    pop eax
    push ecx

vertical:
    mov byte ptr [edi], al
    add edi, ebp
    dec ecx
    jne short vertical
    inc edi
    mov ecx, dword ptr [esp]
    add ebx, edx
    adc ecx, 0
    dec esi
    jne short vertical
    pop ecx
    jmp short restore

raster_line_lut_:
    push ebp
    push esi
    push edi
    shl eax, 8
    mov edi, FLAT:_light_luts
    add eax, edi
    cmp edx, ecx
    jle short lut_ordered
    mov edi, edx
    mov ebp, ebx
    mov edx, ecx
    mov ebx, dword ptr [esp + 16]
    mov ecx, edi
    mov dword ptr [esp + 16], ebp

lut_ordered:
    mov edi, FLAT:_screen
    mov esi, dword ptr [esp + 16]
    sub ecx, edx
    sub esi, ebx
    add edi, edx
    imul ebx, ebx, 600
    add edi, ebx
    mov ebp, 600
    test esi, esi
    jge short lut_slope
    neg ebp
    neg esi

lut_slope:
    cmp ecx, esi
    jl short lut_steep
    inc esi
    inc ecx
    push eax
    mov eax, ecx
    xor edx, edx
    shl eax, 16
    div esi
    mov edx, eax
    mov ecx, eax
    shl edx, 16
    shr ecx, 16
    xor ebx, ebx
    pop eax
    push ecx
    push edx
    xor edx, edx

lut_horizontal:
    mov dl, byte ptr [edi]
    mov dl, byte ptr [eax + edx]
    mov byte ptr [edi], dl
    inc edi
    dec ecx
    jne short lut_horizontal
    add edi, ebp
    mov ecx, dword ptr [esp + 4]
    add ebx, dword ptr [esp]
    adc ecx, 0
    dec esi
    jne short lut_horizontal
    pop edx
    pop ecx

lut_restore:
    pop edi
    pop esi
    pop ebp
    ret

lut_steep:
    inc esi
    inc ecx
    push eax
    mov eax, esi
    mov esi, ecx
    xor edx, edx
    shl eax, 16
    div esi
    mov edx, eax
    mov ecx, eax
    shl edx, 16
    shr ecx, 16
    xor ebx, ebx
    pop eax
    push ecx
    push edx
    xor edx, edx

lut_vertical:
    mov dl, byte ptr [edi]
    mov dl, byte ptr [eax + edx]
    mov byte ptr [edi], dl
    add edi, ebp
    dec ecx
    jne short lut_vertical
    inc edi
    mov ecx, dword ptr [esp + 4]
    add ebx, dword ptr [esp]
    adc ecx, 0
    dec esi
    jne short lut_vertical
    pop edx
    pop ecx
    jmp short lut_restore

end
