"""Template of draw_effect_: where each variable lives, and differences kept in variables. python draw_effect_gen.py OUT"""
import sys
def block(flag, fr, dx):
    q = ' '*12; b = [f'        if (flags & CLIP_{flag}) {{\n<<\n[[F?~~~~{q}float fraction;\n]][[Z?~~~~~~']
    b = f'        if (flags & CLIP_{flag}) {{\n<<\n[[F?~~~~{q}float fraction;\n]]'
    if flag == 'NEAR': b += f'[[Z?~~~~~~{q}float depth;\n~~]]'
    b += f'[[D?~~~~~~{q}float {dx};\n]]>>\n{q}if (a->clipflags & CLIP_{flag})\n{q}    SWAP_ENDPOINTS();\n'
    return b+fr
q = ' '*12
tail2 = '''            if (b->y > b->z)
                b->clipflags = CLIP_TOP;
            else if (b->y < -b->z)
                b->clipflags = CLIP_BOTTOM;
            else {
                b->clipflags = 0;
                project_clipped_point(b);
            }
            flags = a->clipflags | b->clipflags;
        }
'''
tail1 = '''            b->clipflags = 0;
            project_clipped_point(b);
            flags = a->clipflags;
        }
'''
W = '            weight_b *= fraction;\n'
D = lambda a, b: f'[[D?{a}~~{b}~~{b}~~{b}]]'
near = D('            fraction = (0.05 - a->z) / (b->z - a->z);\n', '            delta = b->z - a->z;\n            fraction = (0.05 - a->z) / delta;\n')+'''            b->x = (b->x - a->x) * fraction + a->x;
            b->y = (b->y - a->y) * fraction + a->y;
            b->z = 0.05f;
'''+W+'''[[Z?~~            depth = -b->z;
~~            depth = -b->z;
~~            depth = -b->z;
~~]]            if (b->x < [[Z?-b->z~~depth~~depth~~depth~~-0.05f]])
                b->clipflags = CLIP_LEFT;
            else if (b->x > b->z)
                b->clipflags = CLIP_RIGHT;
            else if (b->y > b->z)
                b->clipflags = CLIP_TOP;
            else if (b->y < [[Z?-b->z~~depth~~depth~~depth~~-0.05f]])
                b->clipflags = CLIP_BOTTOM;
            else {
                b->clipflags = 0;
                project_clipped_point(b);
            }
            flags = a->clipflags | b->clipflags;
        }
'''
left = D('''            fraction = (-a->z - a->x) / ((b->z - a->z) + (b->x - a->x));
            b->x = a->x + fraction * (b->x - a->x);
''', '''            delta = b->x - a->x;
            fraction = (-a->z - a->x) / ((b->z - a->z) + delta);
            b->x = a->x + fraction * delta;
''')+'''            b->y = (b->y - a->y) * fraction + a->y;
            b->z = -b->x;
'''+W+tail2
right = D('''            fraction = (a->z - a->x) / ((b->x - a->x) - (b->z - a->z));
            b->x = a->x + fraction * (b->x - a->x);
''', '''            delta = b->x - a->x;
            fraction = (a->z - a->x) / (delta - (b->z - a->z));
            b->x = a->x + fraction * delta;
''')+'''            b->y = (b->y - a->y) * fraction + a->y;
            b->z = b->x;
'''+W+tail2
top = '''            fraction = (a->z - a->y) / ((b->y - a->y) - (b->z - a->z));
            b->x = (b->x - a->x) * fraction + a->x;
            b->y = (b->y - a->y) * fraction + a->y;
            b->z = b->y;
'''+W+tail1
bottom = '''            fraction = (-a->z - a->y) / ((b->y - a->y) + (b->z - a->z));
            b->x = (b->x - a->x) * fraction + a->x;
            b->y = (b->y - a->y) * fraction + a->y;
            b->z = -b->y;
'''+W+tail1
T = '''{
<<
    [[CL=struct {
        Point3D2D b, a;
    } clipped~~Point3D2D clipped_a, clipped_b~~Point3D2D clipped[2] ]];
    int flags;
    float weight_a, weight_b;
[[P=    Point3D2D *point;
~~~~]][[C=    int color;
~~~~]][[H=    float weight;
~~~~]][[CC=    int clipped_color_a, clipped_color_b;
~~]][[Z=~~    float depth;
~~~~~~]][[F=    float fraction;
~~~~]][[D=~~    float delta;
~~~~]]>>

    if (a->clipflags & b->clipflags)
        return;

    flags = a->clipflags | b->clipflags;
    weight_a = weight_b = 1;

    if (flags) {
<<
[[P?~~        Point3D2D *point;
~~]][[C?~~        int color;
~~]][[H?~~        float weight;
~~]][[F?~~        float fraction;
~~]][[Z?~~~~        float depth;
~~~~]][[D?~~~~        float delta;
~~]]>>
        if (a->clipflags) {
            [[CL?clipped.a~~clipped_a~~clipped[1] ]] = *a;
            a = &[[CL?clipped.a~~clipped_a~~clipped[1] ]];
        }
        if (b->clipflags) {
            [[CL?clipped.b~~clipped_b~~clipped[0] ]] = *b;
            b = &[[CL?clipped.b~~clipped_b~~clipped[0] ]];
        }
'''+''.join(block(f, c, 'delta') for f, c in (('NEAR', near), ('LEFT', left), ('RIGHT', right), ('TOP', top), ('BOTTOM', bottom)))+'''    }

    if (!flags) {
<<
[[CC?~~        int clipped_color_a, clipped_color_b;
]]>>
        clipped_color_a = (int)((color_a - color_b) * weight_a + color_b);
        clipped_color_b = (int)((color_b - color_a) * weight_b + color_a);
        emit_effect_line(a, b, -clipped_color_a, -clipped_color_b);
    }
}
'''
T = T.replace('[[D?~~~~~~            float delta;\n]]>>\n            if (a->clipflags & CLIP_TOP)', '>>\n            if (a->clipflags & CLIP_TOP)').replace('[[D?~~~~~~            float delta;\n]]>>\n            if (a->clipflags & CLIP_BOTTOM)', '>>\n            if (a->clipflags & CLIP_BOTTOM)')
swap = '''            {
<<
[[P?~~~~                Point3D2D *point;
]][[C?~~~~                int color;
]][[H?~~~~                float weight;
]]>>
                point = a; a = b; b = point;
                color = color_a; color_a = color_b; color_b = color;
                weight = weight_a; weight_a = weight_b; weight_b = weight;
            }
'''
T = T.replace('                SWAP_ENDPOINTS();\n', swap)
open(sys.argv[1], 'w', newline='\n').write(T)
