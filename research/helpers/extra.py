"""A paired pause expression control and a single-function change to isolate the viewport effect."""
from apply_lanes import *
from homes import trace
def paired():
    extra=[]
    for stem,phase in [('strikean','pause'),('xform3d','isolate')]:
        src=paths(stem)[1].read_text()
        patched=dest(stem,'after').read_text()
        if phase=='pause':
            patched=one(patched,'            if (pause_enabled && (pause_button || (pause_key | escape_key)) && menu_mode != 6) {',
            '''            int resume_keys;
            if (pause_enabled &&
                (pause_button || (resume_keys = pause_key, resume_keys |= escape_key)) &&
                menu_mode != 6) {''')
        else:
            marker='void project_point('
            patched=src[:src.index(marker)]+inc+'\n\n'+patched[patched.index(marker):]
        out=copy(stem,phase,patched)
        shutil.copyfile(R/'patches/mat_inline.h',out.parent/'mat_inline.h')
        fn=paths(stem,True)[1].as_posix()
        (R/f'patches/{jobs[stem][0]}-{stem}-{phase}.patch').write_text(''.join(difflib.unified_diff(
            src.splitlines(True),patched.splitlines(True),'a/'+fn,'b/'+fn)),encoding='utf-8',newline='\n')
        replay(stem,phase)
        extra+=trace(stem,phase)
    for stem in ('xform3d','strikean','drawbsp','optd3d'):extra+=trace(stem,'call')
    (R/'extra_homes.json').write_text(json.dumps(extra,indent=1)+'\n')
if __name__=='__main__':paired()
