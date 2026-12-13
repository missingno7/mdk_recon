; MDKD3D reconstruction (D28, exclusive ends) - mve_vga 00485e40-00485e68
; Names and unit boundaries are reconstructed. TASM32 5.0 reproduces the encoding.
;
; Enable double scanning if the VGA CRTC maximum scan line lacks bit 7.
.386
_TEXT segment para public use32 'CODE'
assume cs:_TEXT
public mve_vga_

crtc_index equ 03d4h
crtc_data  equ 03d5h
max_scan   equ 9
double_scan equ 80h

mve_vga_:
    mov edx, crtc_index
    mov al, max_scan
    out dx, al
    mov edx, crtc_data
    in al, dx
    test al, double_scan
    mov cl, al
    jnz short done
    mov edx, crtc_index
    mov al, max_scan
    out dx, al
    or cl, double_scan
    mov edx, crtc_data
    mov al, cl
    out dx, al
done:
    ret
_TEXT ends
end
