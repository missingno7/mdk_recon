"""Body generator v2: per-arm diagonal forms."""
def cr(a,b,k,xor='^'): return "((%s < %s) %s (%s < %s))"%(a,k,xor,b,k)
def spans(a,b,lo,hi,xor='^'): return "((%s >= %s && %s <= %s) || %s || %s)"%(a,lo,a,hi,cr(a,b,lo,xor),cr(a,b,hi,xor))
X=spans("p->x","last->x","h->area.min.x","h->area.max.x")
Y=spans("p->y","last->y","h->area.min.y","h->area.max.y")
Z=spans("p->z","last->z","h->area.min.z-5.0f","h->area.max.z")
R="return &arena_list.g_arenas[h->id];"
PX="(p->x-h->area.min.x)"; PY="(p->y-h->area.min.y)"; W="(h->area.max.x-h->area.min.x)"; H="(h->area.max.y-h->area.min.y)"
def diag(form, op, ao=0, bo=0):
    A=(PX+'*'+H) if ao==0 else (H+'*'+PX)
    B=(PY+'*'+W) if bo==0 else (W+'*'+PY)
    if form=='one':   return f"nz = {A} - {B};\n if (nz {op} 0) {R}"
    if form=='two':   return f"nz = {B};\n nz = {A} - nz;\n if (nz {op} 0) {R}"
    if form=='split': return f"nz = {B};\n if ({A} - nz {op} 0) {R}"
    if form=='none':  return f"if ({A} - {B} {op} 0) {R}"
    if form=='twoB':  return f"nz = {A};\n nz = nz - {B};\n if (nz {op} 0) {R}"
    if form=='minus': return f"nz = {A};\n nz -= {B};\n if (nz {op} 0) {R}"
    if form=='splitA':return f"nz = {A};\n if (nz - {B} {op} 0) {R}"
    if form=='cmp':   return f"nz = {B};\n if ({A} {op} nz) {R}"
    if form=='cmpA':  return f"nz = {A};\n if (nz {op} {B}) {R}"
    raise KeyError(form)
def body(label, d5, dE, decl="    int count = arena->nhot;\n    struct hotspot_struct *h = arena->hotlist;\n    float nz;\n", loop="for (; count > 0; --count, ++h) {"):
    return f"""{{ /* {label} */
{decl}
    {loop}
        if (h->type != 6) continue;
        if (h->param == 0) {{
            if ({Z} && {Y} && p->x < h->area.min.x && last->x >= h->area.min.x) {R}
        }} else if (h->param == 1) {{
            if ({Z} && {Y} && p->x > h->area.min.x && last->x <= h->area.min.x) {R}
        }} else if (h->param == 2) {{
            if ({Z} && {X} && p->y < h->area.min.y && last->y >= h->area.min.y) {R}
        }} else if (h->param == 3) {{
            if ({Z} && {X} && p->y > h->area.min.y && last->y <= h->area.min.y) {R}
        }} else if (h->param == 6) {{
            if ({X} && {Y} && p->z < h->area.min.z-0.5 && last->z >= h->area.min.z-0.5) {R}
        }} else if (h->param == 7) {{
            if ({X} && {Y} && p->z > h->area.min.z-0.5 && last->z <= h->area.min.z-0.5) {R}
        }} else if (h->param == 5) {{
            if ({Z} && {X} && {Y}) {{
                {d5}
            }}
        }} else if ({Z} && {X} && {Y}) {{
            {dE}
        }}
    }}
    return NULL;
}}
"""
def write(fn, bodies):
    open(fn,'w').write('\n=====\n'.join(bodies))
