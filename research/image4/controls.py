"""Controlled relinks from the exact objects already built. No program launch."""
from audit import *
import shutil
p.compiler_directory=lambda prefix,dir: tempfile.TemporaryDirectory(prefix='',dir=dir)
wc=p.setup(load_json(idata.RESEARCH/'inputs.json'))
live=lane/'live'
clean=lane/'clean'
def copy(d,source):
    d.mkdir(exist_ok=True)
    for f in [*source.glob('u*.obj'),source/'movie.lib']:
        shutil.copyfile(f,d/f.name)
copy(live,w)
for i,t in enumerate(src):
    if sha256_file(w/t)!=load_json(lane/'hashes.json')[t]:
        shutil.copyfile(work/f'u{i}.obj',live/f'u{i}.obj')
cmd=(w/'image.lnk').read_text().splitlines()[3:]
img,rep,seq,log=idata.link(wc,live,'image',cmd,True)
print(len(undefined(log)),undef-set(undefined(log)))
copy(clean,work)
for i in [124,125,126]:
    file=Path((order+['play/views.c'])[i])
    assert sha256_file(file)==load_json(lane/'hashes.json')[file.as_posix()]
    content=file.read_text()
    if i==124:
        for first,end in [('/* 490db0.', '/* 490e2c.'),('/* 491ef0.', '/* 4921fc.')]:
            content=content[:content.index(first)]+content[content.index(end):]
    if i==125:
        for first,end in [('/* MAIN.CPP','/* FISTP'),('/* Only DAMP','void __cdecl movie_setup'),('/* Player creates surfaces','/* The movie library')]:
            content=content[:content.index(first)]+content[content.index(end):]
        content=content.replace('../src/movie/', '../../src/movie/')
    if i==126:
        content=''.join(line for line in content.splitlines(True) if not line.startswith('VIEW(') or '_'+line.split('(')[1].split(',')[0] in undef)
    f=lane/file.name
    f.write_text(content)
    prof=cc.profile(cc.default_profile(str(file)))
    rc,log=cc.compile_one(f,clean/f'u{i}.obj',prof['flags'],prof['install'],prof['tool'])
    assert not rc,log
objs=p.export_views([clean/f'u{i}.obj' for i,t in enumerate(order) if not t.startswith('src/movie/')],clean/'u126.obj')
cmd=[f"libpath {wc / 'lib386/nt'};{wc / 'lib386'}","option verbose",*[f'file {f.name}' for f in objs],
    *[f'library {dx3sdk.LIB / name}' for name in p.DX],'library movie.lib','reference _movie_open_context']
img,rep,seq,log=idata.link(wc,clean,'clean',cmd,True)
print(log,len(img.reloc_sites()),img.dirs[5],len(img.data),hex(idata.transfer(rep)))
assert 'undefsok' not in (clean/'clean.lnk').read_text()
assert 'W1027' not in log and len(img.reloc_sites())==len(osites)

# Independent dependency control. password_shift is the sole game tolower user.
# Place its FILE before readcfg (strtol). No target addresses used in the link.
cmd=(work/'play.lnk').read_text().splitlines()[3:]
def file(t):
    return 'file u%d.obj'%order.index(t)
def trial(label,cmd):
    img,rep,seq,log=idata.link(wc,work,label,cmd,True)
    result={k:re.search(r'^([0-9a-f]{8})[+* ] +'+re.escape(k)+r'$',rep,re.M)[1] for k in ['tolower_','strtol_','_set_file_pointer_thunk','memset_']}
    result.update(idata=img.section_bytes('.idata')==l.section_bytes('.idata'),transfer=hx(idata.transfer(rep)),sites=len(img.reloc_sites()))
    print(label,result)
    return result
cmd.insert(0,'option verbose')
saved={}
cmd.remove(file('src/main/password_shift.c'))
cmd.insert(cmd.index(file('src/main/readcfg.c')),file('src/main/password_shift.c'))
saved['dependency']=trial('dependency',cmd)
cmd=(work/'play.lnk').read_text().splitlines()[3:]
cmd.insert(0,'option verbose')
cmd.remove(file('play/decoder_end.asm'))
cmd.insert(cmd.index(file('src/asm/mve_decode.asm'))+1,file('play/decoder_end.asm'))
saved['endpoint']=trial('endpoint',cmd)
cmd.remove(file('play/nocd.c'))
main=file('src/main/main.c')
shutil.copyfile(w/main.split()[1],work/'historical.obj')
cmd[cmd.index(main)]='file historical.obj'
saved['historical']=trial('historical',cmd)
dump_json(lane/'trials.json',saved)
