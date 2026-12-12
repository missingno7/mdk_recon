"""Manual role annotations indexed by the locked sequence offsets, plus negative controls."""
from census import *
mapping={
    0x4094b3:('origdir','origdir','maxslidedot'),
    0x4097eb:('dir','node normal','PnRd'),
    0x4098d8:('origdir','node normal','dot'),
    0x45e9b5:('collision normal via [ebp-30]','motion at esi+28','float at ebp-2c'),
    0x45eaa4:('collision normal via [esi+2b4]','motion at esi+28','float at ebp-28'),
    0x462991:('plane normal','velocity','normal_speed'),
    0x4096c9:('startpos','node plane','startdot'),
    0x40973c:('endpos','node plane','enddot'),
    0x40be94:('bbox.min','node plane','first distance'),
    0x40beb9:('bbox.max','node plane','second distance'),
    0x40c0b9:('centre','node plane','first distance'),
    0x417fef:('eye','last plane','side'),
    0x462bd2:('oldpos','node plane','side'),
    0x412415:('r2','r3','r1'),0x4124f8:('r1','r2','r3'),
    0x434b52:('edge','side','wall[0].normal'),0x434bfa:('edge','side','wall[1].normal'),
    0x436762:('forward','up','right'),0x4367a5:('right','forward','up'),
    0x4368b6:('stream_camera_up','forward','right'),0x4368fb:('forward','right','stream_camera_up'),
    0x439e02:('up','forward','right'),0x439e45:('forward','right','up'),
    0x476885:('test_up','forward','right'),0x4768ca:('forward','right','test_up'),
    0x43b095:('matrix from animation keys','base vertex','obj->verts[i]'),
    0x46dcd7:('matrix','point','out'),0x46dd3b:('matrix','point','out'),
    0x46e1ee:('matrix','point','out XYZ before clipping'),
}
for v,i in zip((0x43f39c,0x43f408,0x43f474,0x43f4dd,0x43f546,0x43f5af,0x43f618,0x43f681),(7,0,1,2,3,4,5,6)):
    mapping[v]=('matrix','corner',f'points[{i}]')
def annotate():
    sites=table(R/'sites.csv')
    rows=[]
    for r in sites:
        base=int(r['primary'],16)
        primary=base+int(r['site'],16)-int(r['owner'],16)
        x,y,z=mapping[primary]
        rows.append(dict(image=r['image'],site=r['site'],primary_site=va(primary),owner=r['name'],
            kernel=r['kernel'],proposed_eax=x,proposed_edx=y,proposed_ebx=z))
    assert {int(r['primary_site'],16) for r in rows}==set(mapping)
    csvwrite(R/'roles.csv',rows)
    controls=[]
    for a in [0x4398f0,0x476afc,0x4779e0,0x40e770,0x477d94,0x409cec,0x409d6c]:
        if a not in inventory:continue
        row=inventory[a]
        seq=decode(img.read_va(a,row['size']),a)
        controls.append(dict(va=va(a),size=row['size'],calls=' '.join(va(i)+'='+o for i,l,m,o in seq if m=='call'),
            kernels=' '.join(r['kernel'] for r in sites if r['primary']==va(a) and r['image']=='mdkd3d'),
            x87=sum(m.startswith('f') for _,_,m,o in seq)))
    csvwrite(R/'controls.csv',controls)
    resident=Path('extracted/ps1/SCPS_100.52').read_bytes()[2048:]
    mi=cs.Cs(cs.CS_ARCH_MIPS,cs.CS_MODE_MIPS32|cs.CS_MODE_LITTLE_ENDIAN)
    rows=[]
    for v in [0x8003bcc4,0x8003bce8]:
        buf=resident[v-0x80010000:v-0x80010000+36]
        seq=list(mi.disasm_lite(buf,v))
        ptr=0x800c0000+int(seq[4][3].split(', ')[2],0)
        s=resident[ptr-0x80010000:].split(b'\0',1)[0].decode('ascii')
        rows.append(dict(proposed_disc=va(v),sym=va(v-180),ptr=va(ptr),text=repr(s),instructions=ins(seq)))
    csvwrite(R/'ps1_xform.csv',rows)
if __name__=='__main__':annotate()
