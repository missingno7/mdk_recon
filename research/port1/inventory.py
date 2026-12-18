"""Static inventory. Run from repository root with Python 3."""
import re, csv, hashlib, collections
from pathlib import Path
out = Path(__file__).parent
def table(name, header, rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)
def blank(m):
    return re.sub('[^\n]',' ',m[0])
def lineno(s,i):
    return s.count('\n',0,i)+1
sources={}
functions={}
for p in sorted(Path('src').rglob('*')):
    if not p.is_file(): continue
    path=p.as_posix()
    t=p.read_text(errors='replace')
    if p.suffix=='.asm':
        sources[path]=t
        continue
    s=re.sub(r'''(?s)/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*' '''.strip(),blank,t)
    sources[path]=s
    if p.suffix!='.c':continue
    body=re.sub(r'(?m)^[ \t]*#(?:\\\n|[^\n])*',blank,s)
    depth=start=0
    for m in re.finditer('[{};]',body):
        if m[0]=='{':
            if depth==0:
                sig=body[start:m.start()].strip()
                match=re.match(r'^[\w\s*]+?\b(\w+)\s*\([^;]*\)$',sig)
                if not match and '=' not in sig and not re.search(r'\b(struct|union|enum)\b',sig):print('check',path,sig[:150])
            depth+=1
        if m[0]=='}':
            depth-=1
            if depth==0 and match:
                a=lineno(s,body.index(sig,start))
                b=lineno(s,m.start())
                functions[path,a]=(match[1],b)
        if depth==0:start=m.end()
    assert depth==0,path

# Proposed ownership of C translation units. Role refers to host/backend work.
roles={
'host':'cdcheck ddraw processor winvideo window wininput winkeys winsound wintime d3d_device d3d_init',
'mixed':'d3d_execute gfxtback optd3d palette texture main timer finish mdkfopen optload optperf stream sprite_draw mve_player mve_setup gifwrite demo fade readcfg',
}
role={x:k for k,v in roles.items() for x in v.split()}
def group(path):
    if path.endswith('.c'):return role.get(Path(path).stem,'core')
    return 'asm' if path.endswith('.asm') else 'interface'
imports=set()
for path,s in sources.items():
    imports.update(re.findall(r'(?:WINIMPORT|__declspec\(dllimport\))[^;{}#]*?\b(\w+)\s*\(',s))
imports.update('DirectDrawEnumerateA_thunk DirectSoundCreate_thunk'.split())
areas={
'texture':{n for (p,a),(n,b) in functions.items() if Path(p).stem in ['texture','gfxtback','palette']},
'memblock':set('MemBlockInit memblock_game memblock_level memblock_overlay memblock_corridor memblock_reset_level FreeCorridor memblock_finit'.split()),
'math':set('sqrt sin cos asin atan2 fabs'.split()),
'host_call':{n for (p,a),(n,b) in functions.items() if group(p)=='host'}|set('SndExit SndVolume SndFrequency SndFree'.split()),
'sample':set('SndInit SndInitAlternate SndExit SndVolume SndFrequency SndFree SndPlay SndPause SndStop SndResume SndPoll SndPan SndLoad'.split()),
'events':set('sample_joystick sample_mouse init_direct_input shutdown_direct_input init_joystick joystick_caps joystick_available update_scan_code pumpEvents poll_keyboard'.split()),
'win32':imports,
'draw':set('DirectDrawCreate DirectDrawEnumerateA_thunk STREAM_BLT'.split()),
'd3d':{'BEGIN_SCENE','END_SCENE'},
'input':{'DirectInputCreateA'}, 'sound':{'DirectSoundCreate_thunk'},
'clock':set('timeGetTime clock time time_ms timer_frame finish_frame timer_now TIMER_GetTimer TIMER_do_framerate TIMER_fillout_framerate zap_framerate inasm_timestamp'.split()),
'cpu':set('processor_type cyrix_type inasm_cpu_id inasm_has_cpuid inasm_cyrix_div_flags inasm_cyrix_read inasm_cyrix_write inasm_timestamp'.split()),
'file':set('fopen fread fgetc fwrite fgets fprintf fclose rewind fseek ftell stat access remove utime getenv _dos_findfirst _dos_findnext _dos_findclose'.split()),
'resources':set('readBinAlloc FindData SavePath OpenDirect HardDiskPath open_archive open_local_archive load_overlay load_overlay_init load_overlay_alloc arena_parse_world load_mat_table_mem setup_one_ob setup_all_ob enemy_resolve arena_register_textures mto_arena_buffer mto_load_arena_chunk'.split()),
'alloc':set('mem_free LevelFree FreeCorridor MemBlockInit malloc free ALLOC FREE'.split()),
'crt':set('_stricmp stricmp strnicmp access utime stat _dos_findfirst _dos_findnext _dos_findclose matherr'.split()),
'rng':{'srand','rand','rndint'},
'framebuffer':set('lockFrame unlockFrame present_indexed_frame move_video_view start_frame end_frame clear_frame_color clearVideo showBitmap expand_video_pixels draw_video_rows draw_palette_span'.split()),
'submission':set('begin_scene end_scene suspend_scene resume_scene begin_batch end_batch'.split()),
}
apis={'win32','draw','d3d','input','sound'}
extras={
'sentinel_review':r'\(\w+\s*\*\)\s*-?\d+',
'alias_review':r'\*\(\s*(?:float|int|unsigned)\s*\*\s*\)\s*&',
'abi':r'\b(?:__stdcall|__cdecl|__declspec|__inline|__int64|WINIMPORT|WINAPI|_exception|_+far|_+near|_+watcall|_+pascal|_+interrupt|_+asm)\b',
'pack':r'#pragma\s+pack\s*\([^)]*\)',
'aux':r'#pragma\s+aux\s+\w+',
'win_types':r'\b(?:HWND|HINSTANCE|LPARAM|WPARAM|DWORD|BOOL|LRESULT|RECT|GUID|POINT|MSG|HDC|LONG|UINT|HRESULT|WNDCLASSA|LPSTR|PAINTSTRUCT)\b',
'long':r'\blong\b',
'timing':r'\b(?:g_timing|g_frame_ticks|g_frame_dt_ticks|g_frame_dt|drawscreen|frame_count|blink_counter|timer_mode)\b',
'raw_access':r'\*\s*\(\s*(?:const\s+)?(?:unsigned\s+)?(?:float|int|long|short|unsigned|double)\s*\*\s*\)',
'cast_review':r'\(\s*(?:unsigned(?: long| int)?|int|long)\s*\)\s*(?=[a-zA-Z_(&*])',
'shift_review':r'<<|>>',
'pointer_idiom':r'\b(?:STORE_ID|STORE_SCRIPT|STORE_ARENA|LOAD_ID|LOAD_SCRIPT|LOAD_ARENA|ENCODE_PTR|DECODE_PTR|CREATE_PTR|relativeOffset)\b',
}
ids={k:re.compile(v) for k,v in extras.items()}
events=[]
decls=[]
asmnames={x.strip('_') for p,s in sources.items() if p.endswith('.asm') for x in re.findall(r'(?im)^public\s+(\w+)',s)}
for path,s in sources.items():
    if path.endswith('.asm'):continue
    stem=Path(path).stem
    names={i:n for (p,a),(n,b) in functions.items() if p==path for i in range(a,b+1)}
    for i,line in enumerate(s.splitlines(),1):
        func=names.get(i,'')
        for k,r in ids.items():
            for m in r.finditer(line):events.append((k,path,i,func,m[0].strip()))
        if not func:continue
        for m in re.finditer(r'\b(\w+)\b',line):
            x=m[1]
            if x in asmnames:events.append(('assembly_ref',path,i,func,x))
            if not re.match(r'\s*\(',line[m.end():]):continue
            if (path,i) in functions and func==x:continue
            tags={k for k,v in areas.items() if x in v}
            if x.startswith('inasm_'):tags.add('inline')
            if x.startswith('SAVE_') or x in {'readSizedPacket','skipPacket','checkSave','getBuffer','putByte','getByte','openSave','openDemoSave','closeSave','probeSave','previewSave'}:tags.add('save')
            if x.startswith('d3d_submit_'):tags.add('primitive')
            if x.startswith('IDirectDraw'):tags.add('draw')
            if x.startswith('IDirectSound'):tags.add('sound')
            if x.startswith('d3d_submit_'):tags.add('submission')
            if x.startswith(('mdk_fopen','binfile_','read_bin_','load_mats_','verify_copy_')):tags.add('resources')
            if x.startswith(('MemAlloc','memblock_')):tags.add('alloc')
            if re.search(r'(?:lpVtbl|vtbl|methods|vt)->\s*$',line[:m.start()]):
                if stem in ['wininput','winkeys']:tags.add('input')
                elif stem=='winsound' or (stem=='mve_player' and 'sound' in line):tags.add('sound')
                elif stem in ['d3d_execute','d3d_init','d3d_device']:
                    tags.add('d3d')
                    if x=='QueryInterface':tags.add('draw')
                elif stem=='texture' and ('interface->' in line or re.search(r'\b(?:texture|staging_texture)->',line)):tags.add('d3d')
                else:
                    tags.add('draw')
                    if stem=='texture' and x=='QueryInterface':tags.add('d3d')
            if tags & (apis-{'win32'}):tags.discard('win32')
            for k in tags:events.append((k,path,i,func,x))
table('sites','category file line function token',sorted(events))
where=collections.defaultdict(list)
for k,p,i,n,x in events:
    where[k].append((p,i,n,x))
where['os_dx']=sorted({v for k in apis for v in where[k]})
table('counts','category files functions occurrences files_with_function_sites',[
(k,len({p for p,i,n,x in v}),len({(p,n) for p,i,n,x in v if n}),len(v),len({p for p,i,n,x in v if n})) for k,v in sorted(where.items())])
tags=collections.defaultdict(set)
for k,p,i,n,x in events:tags[p,n].add(k)
table('functions','file first last function proposed_role hits',[(p,a,b,n,group(p),' '.join(sorted(tags[p,n]))) for (p,a),(n,b) in functions.items()])
table('files','file proposed_role lines functions os_dx_functions sha256',[
(p,group(p),len(s.splitlines()),sum(q==p for q,a in functions),len({n for q,i,n,x in where['os_dx'] if q==p}),hashlib.sha256(Path(p).read_bytes()).hexdigest()) for p,s in sources.items()])


# Cross-file calls to a proposed host TU, with aliases resolved for winsound.
providers={n:p for (p,a),(n,b) in functions.items() if group(p)=='host'}
for name in 'SndExit SndVolume SndFrequency SndFree'.split():
    providers[name]='src/share/winsound.c'
edges=[(p,i,n,x,providers[x]) for p,i,n,x in where['host_call'] if p!=providers[x]]
table('boundary','caller_file line function callee provider',sorted(edges))

