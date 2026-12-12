"""Materialize diagnostic edits ONLY in build/helpers. Generate patches against the frozen input."""
from probes import *
chosen=dict(cross='products',planedist='columns',dot='staged',vecmult34='cascade64',vecmult34_nt='cascade64')
def header(forms,link,kernels):
    text='''#ifndef MDK_MAT_INLINE_H
#define MDK_MAT_INLINE_H

/* Diagnostic C reconstruction of the five inasm_MAT operations.
 * Use stable pointers only. An argument can be read more than once.
 * All vector and matrix fields are binary32. The x87 may retain
 * intermediates at a wider precision than C assignments suggest. */
'''
    for k in spec:
        if k not in kernels:continue
        text+='\n'+definition(k,forms[k],link)
        if k=='dot' and 'planedist' in kernels:
            # Keep the plane type at the second argument. No type punning is needed.
            normal=definition(k,forms[k],link).replace('MAT_dot','MAT_normal_dot').replace('Point3D *b','Plane3D *b')
            for x,y in zip('xyz','ABC'):
                normal=normal.replace('B_PTR)->'+x,'B_PTR)->'+y).replace('b->'+x,'b->'+y)
            text+='\n'+normal
            plane_first=definition(k,forms[k],link).replace('MAT_dot','MAT_plane_dot').replace('Point3D *a','Plane3D *a')
            for x,y in zip('xyz','ABC'):
                plane_first=plane_first.replace('A_PTR)->'+x,'A_PTR)->'+y).replace('a->'+x,'a->'+y)
            text+='\n'+plane_first
    if link=='ordinary':
        text=''.join('extern '+line+';\n' for line in text.splitlines() if line.startswith('void MAT_'))
        return text
    return text+'\n#endif\n'
inc='#include "mat_inline.h"'
def one(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def cut(s,a,b,repl):
    i=s.index(a);j=s.index(b,i)
    return s[:i]+repl+s[j:]
def edits(stem,s,link):
    if stem=='optd3d':
        s=cut(s,'#define CROSS(dst, a, b)','#define DOT(',inc+'\n\n')
        s=one(s,'    /* C equivalent of the two inasm_MAT_cross sequences. */\n','')
        s=one(s,'CROSS(&right, &test_up, &forward);','MAT_cross(&test_up, &forward, &right);')
        s=one(s,'CROSS(&test_up, &forward, &right);','MAT_cross(&forward, &right, &test_up);')
    if stem=='strikean':
        s=cut(s,'#define CROSS(out,a,b)','#define VIEW_ROW',inc+'\n\n')
        s=one(s,'CROSS(basis[RIGHT],basis[UP],basis[FORWARD]);','MAT_cross(&basis[UP], &basis[FORWARD], &basis[RIGHT]);')
        s=one(s,'CROSS(basis[UP],basis[FORWARD],basis[RIGHT]);','MAT_cross(&basis[FORWARD], &basis[RIGHT], &basis[UP]);')
    if stem=='stream':
        s=one(s,'#include "plane.h"','#include "plane.h"\n'+inc)
        for i in [0,1]:
            s=one(s,f'CROSS(*(Point3D *)&wall[{i}], edge, side);',f'MAT_cross(&edge, &side, (Point3D *)&wall[{i}]);')
        s=cut(s,'    right.x = forward.y * up.z','    matvec_normalise(&right);','    MAT_cross(&forward, &up, &right);\n')
        s=cut(s,'    up.x = right.y * forward.z','    mat[0] = right.x;', '    MAT_cross(&right, &forward, &up);\n\n')
        s=one(s,'CROSS(right, stream_camera_up, forward);','MAT_cross(&stream_camera_up, &forward, &right);')
        s=one(s,'CROSS(stream_camera_up, forward, right);','MAT_cross(&forward, &right, &stream_camera_up);')
    if stem=='fall_3d':
        s=cut(s,'static __inline void cross_product','static __inline void normalize_direction', '''/* The two crosses also occur in the stream cameras.
 * los2mat uses the supplied up vector as the second operand.
 * The second product replaces the copied up vector.
 * Keep the local normalization between the two products.
 */
'''+inc+'\n\n')
        s=s.replace('cross_product(&r','MAT_cross(&r')
    if stem=='drawbsp':
        s=cut(s,'/* The PC endpoint calculation','void BSP_PlaceObjects(',inc+'\n\n')
        s=s.replace('PLANE_DISTANCE(','MAT_planedist(')
    if stem=='traverse':
        s=one(s,'\n\nvoid camera_check_walls(Point3D *pos','\n'+inc+'\nvoid camera_check_walls(Point3D *pos')
        s=one(s,'side = eye.x * plane->A + eye.y * plane->B + plane->D + eye.z * plane->C;','MAT_planedist(&eye, plane, &side);')
    if stem=='cyl_coll':
        s=one(s,'#include "geom.h"','#include "geom.h"\n'+inc)
        s=one(s,'maxslidedot = origdir.x*origdir.x + origdir.y*origdir.y + origdir.z*origdir.z;','MAT_dot(&origdir, &origdir, &maxslidedot);')
        for part in ('start','end'):
            s=cut(s,f'    {part}dot = (',f'    {part[0]}flags = 0;',f'    MAT_planedist(&{part}pos, &node->pln, &{part}dot);\n')
        s=one(s,'PnRd = DOT(node->pln,dir);','MAT_normal_dot(&dir, &node->pln, &PnRd);')
        s=one(s,'float dot = DOT(node->pln,origdir);','float dot;\n        MAT_normal_dot(&origdir, &node->pln, &dot);')
    if stem=='tr_bull':
        plane='#include "../../src/include/plane.h"'
        s=one(s,plane,plane+'\n'+inc)
        s=one(s,'normal_speed=DOT(*plane,velocity);','MAT_plane_dot(plane, &velocity, &normal_speed);')
        p='plane' if 'side=oldpos.x*plane->A;' in s else '&node->pln'
        s=cut(s,'                side=oldpos.x*', '                if (side>0', f'                MAT_planedist(&oldpos, {p}, &side);\n')
    if stem=='tr_alien':
        s=one(s,'#include "xform3d.h"','#include "xform3d.h"\n'+inc)
        s=cut(s,'        float x, y, z;\n\n        x = base->x','        ++base;','        MAT_vecmult34(mat, base, out);\n')
        assert s.count('transformPoint(matrix, &corner,')==8
        s=s.replace('transformPoint(matrix, &corner,','MAT_vecmult34(matrix, &corner,')
    if stem=='xform3d':
        s=cut(s,'/* The affine kernel here','void transformPoint(',inc+'\n\n')
        s=cut(s,'    float x, y, z;', 'void mat3_mul_vec(', '    MAT_vecmult34(mat, pnt, out);\n}\n\n')
        s=cut(s,'    float x, y, z;', 'void matmult3x3(', '    MAT_vecmult34_nt(mat, pnt, out);\n}\n\n')
        # For the macro case the output type can be either Point3D or Point3D2D.
        arg='out' if link=='macro' else '(Point3D *)out'
        s=cut(s,'    float x, y, z;', '    if (out->y > out->z)',f'    MAT_vecmult34(mat, pnt, {arg});\n\n')
    if stem=='muse5':
        s=one(s,'    damp_animlast = 100;\n    damp_anim = 100;', '    damp_anim = damp_animlast = 100;')
    if stem=='draw_tri':
        s=one(s,'        first = in = points[active];','        int input_bank = active; \\\n        first = in = points[input_bank];')
        s=one(s,'        first_uv = uv_in = uv[active];','        first_uv = uv_in = uv[input_bank];')
    return s
def materialize(phase='after',stems=None):
    link={'inline':'static __inline','call':'ordinary'}.get(phase,'macro')
    forms={k:'direct' for k in spec} if phase=='direct' else chosen
    common=header(forms,'macro',spec)
    if phase=='after':(R/'patches/mat_inline.h').write_text(common)
    for stem in stems or jobs:
        path=paths(stem)[1]
        src=path.read_text(encoding='utf-8')
        s=edits(stem,src,link)
        if '__LINE__' in src:
            positions=lambda txt:[j for j,t in enumerate(txt.splitlines()) if '__LINE__' in t]
            assert positions(src)==positions(s),stem
        out=copy(stem,phase,s)
        if inc in s:
            kernels=[k for k in spec if 'MAT_'+k+'(' in s or (k=='dot' and ('MAT_normal_dot(' in s or 'MAT_plane_dot(' in s))]
            (out.parent/'mat_inline.h').write_text(common if link=='macro' else header(forms,link,kernels))
        if phase=='after':
            ref=paths(stem,True)[1].as_posix()
            diff=''.join(difflib.unified_diff(src.splitlines(True),s.splitlines(True),'a/'+ref,'b/'+ref))
            assert diff
            (R/f'patches/{jobs[stem][0]}-{stem}.patch').write_text(diff,encoding='utf-8',newline='\n')
if __name__=='__main__':materialize(sys.argv[1],sys.argv[2:])
