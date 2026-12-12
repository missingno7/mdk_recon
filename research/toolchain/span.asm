 ; MDK95 inner loop sample, 0046ee4d..0046ee6d (exclusive)
.386
_TEXT segment para public use32 'CODE'
    mov cl,[edi+32]
    add ebp,eax
    sbb ecx,ecx
    mov [edi],dl
    add ebx,edx
    mov dl,[esi]
    adc esi,[esp+ecx*4+4]
    add ebp,eax
    sbb ecx,ecx
    mov [edi+1],dl
    add ebx,edx
    mov dl,[esi]
    adc esi,[esp+ecx*4+4]
_TEXT ends
end
