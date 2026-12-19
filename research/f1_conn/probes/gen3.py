"""Body generator v3: per-arm statement structure following the PS1 line evidence (separate if statements)."""
def cr(a,b,k): return "((%s < %s) ^ (%s < %s))"%(a,k,b,k)
def inr(a,lo,hi): return "(%s >= %s && %s <= %s)"%(a,lo,a,hi)
def span_expr(ax, lo=None, hi=None):
    lo=lo or ("h->area.min.%s"%ax + ("-5.0f" if ax=='z' else ""))
    hi=hi or "h->area.max.%s"%ax
    a="p->%s"%ax; b="last->%s"%ax
    return "%s || %s || %s"%(inr(a,lo,hi),cr(a,b,lo),cr(a,b,hi))
def span_stmt(ax, form):
    e=span_expr(ax)
    a="p->%s"%ax; b="last->%s"%ax
    lo="h->area.min.%s"%ax + ("-5.0f" if ax=='z' else ""); hi="h->area.max.%s"%ax
    if form=='not':   return "if (!(%s)) continue;"%e
    if form=='else':  return "if (%s) ; else continue;"%e
    if form=='dem':   return "if (!%s && !%s && !%s) continue;"%(inr(a,lo,hi),cr(a,b,lo),cr(a,b,hi))
    if form=='dem2':  return "if ((%s < %s || %s > %s) && !%s && !%s) continue;"%(a,lo,a,hi,cr(a,b,lo),cr(a,b,hi))
    if form=='eq0':   return "if ((%s) == 0) continue;"%e
    if form=='nest':  return "if (!%s) if (!%s) if (!%s) continue;"%(inr(a,lo,hi),cr(a,b,lo),cr(a,b,hi))
    if form=='nest2': return "if (!%s) { if (!%s) { if (!%s) continue; } }"%(inr(a,lo,hi),cr(a,b,lo),cr(a,b,hi))
    raise KeyError(form)
R="return &arena_list.g_arenas[h->id];"
PX="(p->x-h->area.min.x)"; PY="(p->y-h->area.min.y)"; W="(h->area.max.x-h->area.min.x)"; H="(h->area.max.y-h->area.min.y)"
DET=PX+"*"+H+" - "+PY+"*"+W
ARMS=[('0','zy',"if (p->x < h->area.min.x && last->x >= h->area.min.x) "+R),
      ('1','zy',"if (p->x > h->area.min.x && last->x <= h->area.min.x) "+R),
      ('2','zx',"if (p->y < h->area.min.y && last->y >= h->area.min.y) "+R),
      ('3','zx',"if (p->y > h->area.min.y && last->y <= h->area.min.y) "+R),
      ('6','xy',"if (p->z < h->area.min.z-0.5 && last->z >= h->area.min.z-0.5) "+R),
      ('7','xy',"if (p->z > h->area.min.z-0.5 && last->z <= h->area.min.z-0.5) "+R),
      ('5','zxy',"nz = "+DET+";\n if (nz > 0) "+R),
      ('e','zxy',"nz = "+DET+";\n if (nz < 0) "+R)]
def body(label, forms='not', tail=None, decl="    int count = arena->nhot;\n    struct hotspot_struct *h = arena->hotlist;\n    float nz;\n", loop="for (; count > 0; --count, ++h) {", typetest="if (h->type != 6) continue;", close="}"):
    """forms: one form name for all, or dict arm->(list of forms per span)"""
    out=["{ /* %s */"%label, decl, "    "+loop, "        "+typetest]
    for k,(name,axes,final) in enumerate(ARMS):
        fs=forms if isinstance(forms,str) else forms.get(name, forms.get('*','not'))
        if isinstance(fs,str): fs=[fs]*len(axes)
        head=("if (h->param == %s) {"%name) if k==0 else (("} else if (h->param == %s) {"%name) if name!='e' else "} else {")
        out.append("        "+head)
        for ax,fm in zip(axes,fs): out.append("            "+span_stmt(ax,fm))
        out.append("            "+(tail[name] if tail and name in tail else final))
    out.append("        }")
    out.append("    "+close)
    out.append("    return NULL;")
    out.append("}")
    return '\n'.join(out)+'\n'
def write(fn, bodies):
    open(fn,'w').write('\n=====\n'.join(bodies))
