from pathlib import Path
import sys,json
sys.path.insert(0,'tools')
import gate,symbols,cc,pe,promote,object_data
cc.install(cc.profile()['install'])
state=symbols.ledger()
ctx=gate.context(state)
cat=symbols.load()
def test(tu,tag,edits):
    path=Path('build/bind2')/(tag+'.c')
    s=Path(tu).read_text()
    for a,b in edits:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    path.write_text(s)
    print(tag,flush=True)
    try:
        build=gate.compile_checked(path,tu,state['tus'][tu]['profile'])
        m=build[0]
        print([(i.name,i.size,object_data.OMF_ALIGNMENT.get(i.align)) for i in m.segments if i and i.name in ('_DATA','_BSS')])
        print([(n,x) for n,i,x,l in m.publics if m.segments[i].name=='_BSS'])
        at={n:int(r['va'],16) for n,r in state['tus'][tu]['functions'].items()}
        prop,rows,_=promote.prepare(state,tu,build,at,ctx,cat)
        print('prepared',[(k,r['va'],r['size']) for k,r in prop['tus'][tu]['data'].items()])
    except Exception as e: print(type(e).__name__,str(e)[:230])
dev='src/d3d/d3d_device.c'
h=[('#include "d3d_device.h"','#include "d3d_device.h"\n#include "win_types.h"')]
test(dev,'device',h)
for typ in ('DWORD','short','char'):
    test(dev,'dev'+typ,h+[('DWORD background_handle;', 'DWORD background_handle;\nstatic '+typ+' data_00581e94;')])
test('src/d3d/d3d_init.c','init',h)
test('src/main/gf_text.c','fonts',[('extern unsigned char *fontsml','unsigned char *fontsml')])
test('src/main/main.c','startup',[('int game_paused = 0, ignore_cpu = 0;\nextern int cheat_mask, code_pending, force_hel;', '''int stereo_eye = 0, collide_aliens = 1;
char game_version[8] = "1.1";
int cheat_mask = 0, code_pending = 0;
int level_order[8] = { 7, 6, 3, 4, 8, 5, 2, 1 };
int game_paused = 0, ignore_cpu = 0;
extern int force_hel;''')])
test('src/main/fall_3d.c','fall',[('extern Point3D fall_intro_view;', '''byte haze_blend[24] = { 0, 0, 0, 0, 0, 0, 0, 0, 3, 6, 12, 18, 24, 48, 72, 96, 120, 144, 168, 192, 215, 230, 245, 255 };
Point3D fall_intro_view = { 0, 0, 0 };'''),('extern Point3D fall_world_up;', 'Point3D fall_world_up = { 0, 0, 1 };')])
test('src/main/tr_alien.c','mortar',[('extern int mortar_frames[];', 'int mortar_frames[15] = { 28, 54, 64, 71, 77, 82, 87, 92, 97, 102, 107, 112, 117, 122, 127 };')])
for hname in ('mve_internal.h','mve_player.h'):
    (Path('build/bind2')/hname).write_bytes((Path('src/movie')/hname).read_bytes())
test('src/movie/mve_setup.c','mode',[('extern unsigned movie_display_width, movie_display_height, movie_display_pitch;', 'unsigned movie_display_width, movie_display_height;\nextern unsigned movie_display_pitch;')])
test('src/movie/mve_player.c','gradient',[('#include "mve_player.h"', '#include "mve_player.h"\nbyte movie_gradient_palette[256][3];')])
test('src/main/gf_text.c','fontorder',[('extern unsigned char *fontsml, *fontbig, *font8;', 'unsigned char *fontsml;'),('#include "gf_text.h"','unsigned char *fontbig, *font8;\n#include "gf_text.h"')])
test('src/main/gfx_rle.c','screen',[('#include "gfx_rle.h"', '#include "gfx_rle.h"\n#include "win_types.h"')])
