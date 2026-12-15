"""Test semantic cursor choices at the canonical length. No directory search."""
from observe import *
variants = {
    'geometry': ('#include "materials.h"', '#include "geometry.h"'),
    'used_only': ('#include "materials.h"', ''),
    'pivot_copy': ('memcpy(&obj->pivot, obptr, sizeof(Point3D));','obj->pivot = *(Point3D *)obptr;'),
    'pivot_step': ('obptr += sizeof(Point3D);','obptr = (byte *)((Point3D *)obptr + 1);'),
    'pivot_size': ('sizeof(Point3D)', 'sizeof(obj->pivot)'),
    'count_step': ('obptr += sizeof(int);', 'obptr = (byte *)((int *)obptr + 1);'),
    'ref_size': ('nrefs * sizeof(Point3D)', 'nrefs * sizeof(enemy->refs[0])'),
    'ref_limit': ('#define MAX_REFS 8','enum { MAX_REFS = 8 };'),
    'ref_capacity': ('#define MAX_REFS 8', '#define MAX_REFS ((int)(sizeof(enemy->refs) / sizeof(enemy->refs[0])))'),
    'ref_in_function': ('#define MAX_REFS 8', ''),
    'tri_step': ('obptr += obj->ntris * sizeof(Triangle);','obptr = (byte *)((Triangle *)obptr + obj->ntris);'),
    'bbox_step': ('obptr += sizeof(BoundBox);','obptr = (byte *)((BoundBox *)obptr + 1);'),
    'bbox_size': ('sizeof(BoundBox)','sizeof(obj->bbox)'),
    'matnames_init': ('matnames = (char *)obptr;\n    mnptr = matnames;', 'mnptr = matnames = (char *)obptr;\n'),
    'obj_size': ('sizeof(Object)', 'sizeof(*enemy->objlist)'),
    'name_step': ('obptr += sizeof(obj->oname);', 'obptr += sizeof(obj->oname) + sizeof(obj->pivot);'),
    'tri_size': ('sizeof(Triangle)', 'sizeof(*obj->tris)'),
    'vertices_end': ('(Point3D *)obptr + obj->nverts', 'obj->verts + obj->nverts'),
    'block_buffer': ('extern char diagnostic_buffer[];', ''),
}
def make(keys):
    s=cursor.read_text()
    for k in keys:
        a,b=variants[k]
        assert a in s
        if k=='pivot_size':
            left,right=s.split('        obj->nverts =')
            s=left.replace(a,b)+'        obj->nverts ='+right
        else:s=s.replace(a,b)
        if k=='ref_in_function':
            s=s.replace('    Object *obj;\n\n','    Object *obj;\n    enum { MAX_REFS = sizeof(enemy->refs)/sizeof(enemy->refs[0]) };\n')
        if k=='block_buffer':
            s=s.replace('        nrefs = MAX_REFS;', '        extern char diagnostic_buffer[];\n        nrefs = MAX_REFS;')
        if k=='name_step':
            s=s.replace('            obptr += sizeof(obj->oname) + sizeof(obj->pivot);\n            memcpy(&obj->pivot, obptr, sizeof(Point3D));\n            obptr += sizeof(Point3D);',
                        '            memcpy(&obj->pivot, obptr + sizeof(obj->oname), sizeof(obj->pivot));\n            obptr += sizeof(obj->oname) + sizeof(obj->pivot);')
    assert '__LINE__' in s.splitlines()[47]
    return s
def trial(keys):
    src=B/'experiment.c'
    src.write_text(make(keys))
    z=observe(Mul,42,src=src)
    mod=compare.object_module(z.out)
    size=next(o for name,_,o,_ in mod.publics if name=='setup_all_ob_')
    ops=[(int.from_bytes(bytes.fromhex(r['raw'])[16:20],'little'),r['cls'],r['low'],r['check']) for r in z.rows]
    row=dict(keys=keys,ops=ops,size=size,body=sha(text(mod)[:size]),text=z.meta['text'],control=z.meta['omf_control'])
    print(keys,size,row['body'][:9],ops)
    return row
if __name__=='__main__':
    B.mkdir(exist_ok=True,parents=True)
    rows=[trial([])]+[trial([k]) for k in variants]
    for k in ('geometry','used_only'):
        rows.extend([trial([k,'pivot_step']),trial([k,'count_step','bbox_step','pivot_step'])])
    save(R/'variants.json',rows)

