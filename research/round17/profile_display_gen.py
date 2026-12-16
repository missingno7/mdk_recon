"""Writes the template of profile_display_ with only natural forms; the same column code in both loops. python profile_display_gen.py OUT"""
import sys
def col(ind, f):
    q = ' '*ind; p = lambda k: 'pixels[pitch]' if k == 1 else f'pixels[{k} * pitch]'; S = lambda ks: ''.join(f'{q}{p(k)} = color;\n' for k in ks); ch = lambda ks: ' = '.join(p(k) for k in ks)
    alt = [f'{q}*pixels++ = {ch(range(1, 8))} = color;\n', S((7, 6, 5, 4, 3, 2, 1))+f'{q}*pixels++ = color;\n', S((7, 6, 5, 4, 3, 2))+f'{q}*pixels++ = {p(1)} = color;\n', S((7, 6, 5, 4, 3))+f'{q}*pixels++ = {ch((1, 2))} = color;\n',
           S((7, 6, 5, 4))+f'{q}*pixels++ = {ch((1, 2, 3))} = color;\n', f'{q}{ch((4, 5, 6, 7))} = color;\n{q}*pixels++ = {ch((1, 2, 3))} = color;\n', ''.join(f'{q}{ch((a, a+1))} = color;\n' for a in (6, 4, 2))+f'{q}*pixels++ = {p(1)} = color;\n',
           f'{q}{ch(range(1, 8))} = color;\n{q}*pixels++ = color;\n', ''.join(f'{q}{ch((a, a+1))} = color;\n' for a in (6, 4, 2))+S((1,))+f'{q}*pixels++ = color;\n']
    return f'[[{f}'+'~~'.join(alt)+']]'
T = '''{
<<
    int pitch;
    unsigned short *pixels;
    int drawn = 0;
    unsigned total = 0;
    int i;
    int [[C=color~~color, colour]];
[[E=    int end;
~~]][[V=    int value;
~~]][[J=~~    int n;
]]>>

    if (start_cycles && enabled) {
        start_cycles = read_cycles() - start_cycles;
        if (start_cycles > 0) {
            lockFrame(&pixels, &pitch);
            pitch >>= 1;
            pixels += y * pitch + x;
            for (i = 0; i < 32; i++) {
                if (used & (1u << i)) {
<<
[[E?~~                    int end;
]][[V?~~                    int value;
]][[N=~~                    int number = i + 1;
~~                    int number;
]][[S=~~                    unsigned sample = profile_cycles[i];
]]>>
[[N?~~~~                    number = i + 1;
]][[S?                    total += profile_cycles[i];
~~                    total += sample;
]]                    end = total * 512.0 / start_cycles;
                    if (end > 512)
                        end = 512;
[[N?[[                    color = i + 1;
                    draw_small(color, x, y + 8, profile_names[i]);
~~                    draw_small(i + 1, x, y + 8, profile_names[i]);
]]~~                    draw_small(number, x, y + 8, profile_names[i]);
~~                    draw_small(number, x, y + 8, profile_names[i]);
]][[X=                    value = end - drawn;
                    x += value;
                    color = palette_remap[ [[N?i + 1~~number~~number]] ];
~~                    x += value = end - drawn;
                    color = palette_remap[ [[N?i + 1~~number~~number]] ];
~~                    value = end - drawn;
                    color = palette_remap[ [[N?i + 1~~number~~number]] ];
                    x += value;
~~                    x += end - drawn;
                    value = end - drawn;
                    color = palette_remap[ [[N?i + 1~~number~~number]] ];
]]                    while (value-- > 0) {
'''+col(24, 'Q=')+'''                    }
                    if (end > drawn)
                        drawn = end;
                }
            }
[[I=            i = 512 - drawn;
            color = palette_remap[0];
            while (i-- > 0) {
~~            end = 512 - drawn;
            color = palette_remap[0];
            while (end-- > 0) {
~~            value = 512 - drawn;
            color = palette_remap[0];
            while (value-- > 0) {
~~            for (i = drawn; i < 512; i++) {
]]'''+col(16, 'Q?')+'''            }
            unlockFrame();
        }
    }
    start_cycles = read_cycles();
    used = 0;
}
'''
T = T.replace('[[C=color~~color, colour]]', 'color').replace('[[J=~~    int n;\n]]', '')
open(sys.argv[1], 'w', newline='\n').write(T)
