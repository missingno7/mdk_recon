"""Body generator with options."""
def cr(a,b,k,xor='^'): return "((%s < %s) %s (%s < %s))"%(a,k,xor,b,k)
def spans(a,b,lo,hi,xor='^'): return "((%s >= %s && %s <= %s) || %s || %s)"%(a,lo,a,hi,cr(a,b,lo,xor),cr(a,b,hi,xor))
def body(label, z5='5.0f', zero5='0', zeroE='0', half6='0.5', half7='0.5', nzdecl='    float nz;\n', nz5=True, nzE=True, pre='', post_decl='', xor='^', loop='for', D=None, extra5='', extraE='', ret='&arena_list.g_arenas[h->id]'):
    X=spans("p->x","last->x","h->area.min.x","h->area.max.x",xor)
    Y=spans("p->y","last->y","h->area.min.y","h->area.max.y",xor)
    Z=spans("p->z","last->z","h->area.min.z-%s"%z5,"h->area.max.z",xor)
    D=D or "(p->x-h->area.min.x)*(h->area.max.y-h->area.min.y) - (p->y-h->area.min.y)*(h->area.max.x-h->area.min.x)"
    R="return %s;"%ret
    if nz5: a5=f"""if ({Z} && {X} && {Y}) {{
                {extra5}nz = {D};
                if (nz > {zero5}) {R}
            }}"""
    else: a5=f"if ({Z} && {X} && {Y} && {D} > {zero5}) {R}"
    if nzE: aE=f"""if ({Z} && {X} && {Y}) {{
            {extraE}nz = {D};
            if (nz < {zeroE}) {R}
        }}"""
    else: aE=f"if ({Z} && {X} && {Y} && {D} < {zeroE}) {R}"
    return f"""{{ /* {label} */
    int count = arena->nhot;
    struct hotspot_struct *h = arena->hotlist;
{nzdecl}{post_decl}
    for (; count > 0; --count, ++h) {{
        if (h->type != 6) continue;
        {pre}if (h->param == 0) {{
            if ({Z} && {Y} && p->x < h->area.min.x && last->x >= h->area.min.x) {R}
        }} else if (h->param == 1) {{
            if ({Z} && {Y} && p->x > h->area.min.x && last->x <= h->area.min.x) {R}
        }} else if (h->param == 2) {{
            if ({Z} && {X} && p->y < h->area.min.y && last->y >= h->area.min.y) {R}
        }} else if (h->param == 3) {{
            if ({Z} && {X} && p->y > h->area.min.y && last->y <= h->area.min.y) {R}
        }} else if (h->param == 6) {{
            if ({X} && {Y} && p->z < h->area.min.z-{half6} && last->z >= h->area.min.z-{half6}) {R}
        }} else if (h->param == 7) {{
            if ({X} && {Y} && p->z > h->area.min.z-{half7} && last->z <= h->area.min.z-{half7}) {R}
        }} else if (h->param == 5) {{
            {a5}
        }} else {aE}
    }}
    return NULL;
}}
"""
def write(fn, bodies):
    open(fn,'w').write('\n=====\n'.join(bodies))
