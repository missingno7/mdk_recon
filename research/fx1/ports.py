"""Cross-build boundary. Run after census.py and the MDK95 ExportMdk job."""
from soft import *
funcmap.EXPORT=tmp/'sw.csv'
sg,si=funcmap.ghidra(sw)
def stem(a):
    t=tu(a)
    return t[4:].split('.')[0] if t.startswith('src/') else ('movie/' if a>=0x485b80 else 'main/')+t
def nm(a):
    return {0x40272c:'WinMain',0x433b50:'STREAM_init'}.get(a,re.sub('@[0-9]+$','',name(a)).lstrip('_'))
byname={nm(a):a for a in games}
P=dict(S)
basis={a:'masked' for a in S}
def pair(a,v,reason):
    if a in P:assert P[a]==v,(nm(a),hx(v),hx(P[a]))
    else:
        assert v not in P.values(),(nm(a),hx(v))
        P[a]=v
        basis[a]='masked' if matches(a,v) else reason
for a,c in votes.items():
    if a in games and len(c)==1 and a not in S and a not in [0x416358,0x46ef78]:pair(a,next(iter(c)),'call')
for v in game:
    if 0x46dc50<=v<0x46e317:pair(Z[v],v-0x1cd0,'sound order')
manual='''
40103c event_loop
401abc WinMain
403c20 blit_scaled_to_buffer
409724 draw_damp_anim
4097b0 rle_draw_mirrored
415698 rle_blit
41599c rle_blit_indexed
415678 clear_frame_color
416b54 draw_disabled_box
403f64 CHUNK_UnInit
4206d0 optload_action
420cf0 optmenu_init
420df8 optmenu_item
420eac optmenu_action
422dec optsave_action
423384 sound_item
4233d8 optsound_action
425190 texture_set_frame
428340 setup_stub
4696d0 ReadNPickups
46d780 scale_words
46d8e2 combine_bytes
41a584 get_materials
41d194 cycle_brightness
421e70 optperf_init
42b270 STREAM_init
42c8b0 STREAM_action
42cf4c STREAM_RenderFrame
42e100 STREAM_Draw
42e49c STREAM_DrawLight
42e55c STREAM_DrawPlanet
42e620 STREAM_DrawTri
42e684 STREAM_DrawBG
42ff9c profile_display
436d60 draw_view
4370a0 free_arena
437660 draw_sniper_bullets
437aa8 HandleAirstrikeTargetGFX
46c670 move_video_view
46c92c present_indexed_frame
46d010 init_window
46d130 init_direct_draw_palette
46d348 flush_palette
46d4fc set_palette_effect
47aa74 init_direct_draw
47ade8 shutdown_dd
47ae80 set_movie_palette
47af4c show_movie_frame
47c504 muse_action
47c9e0 muse_draw_arena
'''
for line in manual.strip().splitlines():
    k,n=line.split()
    pair(byname[n],num(k),'role/order')
# One-for-one frame runs bracketed by both neighbours in the same TU.
for u in set(map(stem,games)):
    aa=[a for a in games if stem(a)==u and a<0x4793c0]
    idx=[j for j,a in enumerate(aa) if a in P and P[a] in swframes]
    for i,j in zip(idx,idx[1:]):
        if j==i+1:continue
        vs=[v for v in swframes if P[aa[i]]<v<P[aa[j]]]
        if len(vs)!=j-i-1 or any(v in P.values() for v in vs):continue
        for a,v in zip(aa[i+1:j],vs):
            if a not in P:pair(a,v,'bracketed order')

# Separate software entries. Names describe inferred roles, not symbols.
swextra={
0x40c860:('sw_submit','mode, shade, 3 projected points, 3 UVs, material','Sort vertices by y and dispatch material'),
0x416b14:('sw_fill','dst, width, height','Fill indexed rows with 16'),
0x41c640:('sw_copy_sky','dst, src, origin*, dimensions*','Copy wrapped backdrop rows'),
0x46d0d0:('sw_adjust','entries, start, count','Adjust palette entries'),

0x46d9d0:('sw_tables','void','Prepare raster lookup tables'),
0x46da6c:('sw_dispatch','selector','Choose one of two sets of 12 span addresses'),
0x46daac:('sw_texture','material*, 3 points and UVs','Set up texture gradients and call selected span routine'),
0x46e52c:('sw_span_setup','material*, 3 points and UVs (inferred from forwarding at 46e194)','Alternate span setup, opts low two bits select routine'),
0x46e940:('sw_ripple','3 projected points','Material -1028 shifts framebuffer pixels horizontally per scanline'),
0x47a770:('sw_sky_tri','material + 1000, 3 points','Map backdrop onto polygon')}
spans=[sw.u32_va(0x49bcb4+i*4) for i in range(24)]
for i,v in enumerate(spans):
    swextra[-v]=('sw_span_%02d'%i,'internal register and global inputs','Texture span entry in table '+str(i//12))
fxargs=['void','frame and pitch outputs','frame and pitch outputs','TMU base, extent','void','range','bytes','void','unknown','x0, y0, x1, y1, color']
fxextra={v:('fx_'+hx(v),arg,roles[v]) for v,arg in zip(sorted(roles),fxargs)}
def side(a):
    t=stem(a).split('/')[-1]
    n=nm(a)
    if n in 'movie_memory movie_io movie_sound movie_mode movie_frame movie_palette movie_video rmprepmovie rmstepmovie rmendmovie'.split():return 'movie'
    for group,units in [
      ('video','ddraw winvideo d3d_init d3d_device window'),
      ('primitive','draw_tri draw_effect d3d_execute d3d_overlay float_raster_wrap'),
      ('texture','texture loadmats picture_frame gfxtback'),
      ('colour','fade gfx_fade palette col_lut'),
      ('2D','sprite_draw draw_scan gfx_rle gfx_span gfx_rect gf_text blit_scale'),
      ('platform','wininput winkeys winsound wintime processor keys input timer cdcheck'),
      ('settings','optd3d optperf')]:
        if t in units.split():return group
    if stem(a).startswith('asm/') and not t.startswith('mve'):return 'raster'
    if n.startswith(('STREAM_Draw','STREAM_CreateBackground','STREAM_ReleaseBackground','STREAMER_Draw')) or n in '''
    draw_hud draw_blit_m draw_pickups FALL3D_RenderLandscape FALL3D_RenderAliens draw_sniper_bullets
    HandleAirstrikeTargetGFX airstrike_anim play_end_movie STREAM_RenderFrame stats_draw_heads muse_draw_arena
    captureThumbnail previewSave set_movie_palette show_movie_frame setup_stub save_screenshot
    CHUNK_InitBlits CHUNK_UnInit CHUNK_BuildBlit CHUNK_GetBlit CHUNK_DrawBlit CHUNK_DrawDebris
    draw_view draw_arena draw_blit_alien draw_sniper_overlay draw_status SOUND_Init SOUND_UnInit
    FALL3D_DrawIntroBackground FALL3D_DrawIntroCity FALL3D_DrawIntroGlobe'''.split():return 'integration'
    if M.get(a) not in identity or basis.get(a)!='masked':return 'variant'
    return 'core'
def nkey(k):return (swextra.get(k) or fxextra.get(k) or [nm(k)])[0]
def skey(k):return 'Glide' if k in fxextra else 'software' if k in swextra else side(k)
ds={a:a for a in games}
fs={v:Z[v] or v for v in game}
ss={v:a for a,v in P.items()}|{abs(v):v for v in swextra}
assert len(ss)==len(P)+len(swextra) and not (set(ds)&(set(swextra)|set(fxextra)))
keys=sorted(set(ds)|set(swextra)|set(fxextra))
calls=defaultdict(set)
edges=[]
def edge(build,source,target,site,kind='direct'):
    if source==target:return
    calls[build,target].add(nkey(source))
    edges.append(dict(build=build,site=hx(site),caller=nkey(source),callee=nkey(target),kind=kind))
for build,img,tab in [('D',d,ds),('F',f,fs),('S',sw,ss)]:
    vv=sorted(tab)
    for i,v in enumerate(vv):
        a=tab[v]
        if img==d or (img==f and v in identity) or (img==sw and basis.get(a)=='masked'):
            rel=fields[a][1]
            end=v+D[a]['size']
        elif img==f:
            end=E[v]
            rel=relfields(img,v,end)
        else:
            end=min(vv[i+1] if i+1<len(vv) else v+32,0x47d1a0)
            # Direct E8 landings in known game entries, including switch arms missed by Ghidra.
            rel=[j+1 for j in range(end-v-4) if img.text[v-lo+j]==232 or (img.text[v-lo+j]==233 and si.get(v+j)==5)]
        for j in rel:
            q=dest(img,v+j,True)
            if q in tab:edge(build,a,tab[q],v+j-1,'scan' if img==sw and si.get(v+j-1)!=5 else 'direct')
        for j in sub(img.sites,v,end):
            q=img.u32_va(j)
            if q in tab:edge(build,a,tab[q],j,'address')
for i,v in enumerate(spans):edge('S',0x46da6c,-v,0x49bcb4+i*4,'table')
def normalize(s):
    return ' '.join(re.sub(r'/\*.*?\*/|//[^\n]*',' ',s,flags=re.S).split())
headers=normalize('\n'.join(p.read_text('latin1') for p in Path('src/include').glob('*.h')))
def signature(k):
    if k in swextra:return swextra[k][1]
    if k in fxextra:return fxextra[k][1]
    p=Path(tu(k))
    n=nm(k)
    n=dict(draw_picture='gf_copyrect',timer_compute='TIMER_fillout_framerate',update_joystick='joy_set_axlist',SndExit='SndUnInitialize',SndVolume='SndSetVolume',SndFrequency='SndSetRate',SndFree='SndUnLoad').get(n,n)
    for s,tail in [(normalize(p.read_text('latin1')) if p.is_file() else '','{'),(headers,';')]:
        z=re.search(r'\b'+n+r'\s*\(([^;{}()]*)\)\s*'+tail,s)
        if z:return z[1].strip() or 'void'
    return '?'

manualargs=dict(WinMain='HINSTANCE instance, HINSTANCE previous, LPSTR command, int show',movie_mode='width, height, pitch, segment, overlap, window, bankSize, bankCallback, switchBank',pixel_remap='LUT, 3 projected points',raster_float='colour, 3 projected points',
 raster_line='colour, x1, y1, x2, y2',raster_line_lut='table, x1, y1, x2, y2',clip600='x, y, dimensions*, runs',
 blit_transparent_pixels='BLITPASS *',pixel_lookup_opaque='blit state*',scale_words='Landscape *',
 combine_bytes='dest, source, LUT')
notes={}
def addnotes(s):
    for line in s.strip().splitlines():
        ns,why=line.split('|')
        for n in ns.split():
            assert n in byname,n
            notes[n]=why
addnotes("""
WinMain|Initialize platform and game, run loop and shut down
event_loop|Pump messages and dispatch current game or menu mode
parse_option|Decode a command-line option
make_blit_enemy_clone|Build sprite enemy from named texture
CHUNK_ProcessChunkList CHUNK_ProcessBubble|Update active particles
CHUNK_CreateSmoke CHUNK_CreateBubble CHUNK_CreateWound CHUNK_CreateSlime|Spawn particle effects
CHUNK_DestroyDebris|Release debris resources
nextDemo|Advance demonstration playback
ENDLEV_HandleDamp|Apply player input to end-level motion
FALL3D_Init FALL3D_UnInit|Manage freefall level resources
FALL3D_FadeToBlack FALL3D_FadeToWhite|Apply freefall palette transition
FALL3D_Intro FALL3D_Action|Advance freefall sequence and render
flic_palette64|Decode six-bit palette chunk
continue_material_load|Continue material and palette setup
traversal_load traversal_init traversal_resume|Load or resume level state and render resources
traversal_action|Update play state, flash, render and present
free_arena traversal_finit|Release arena or level resources
CreateBonesEffectLuts|Build effect colour lookups
mdk_file_copy|Copy data with progress callback
HandleMessages|Update and optionally draw messages
cycle_brightness|Advance brightness and refresh colours
options_action|Process options UI
unrle_pic|Expand compressed menu picture
options_runintro1 options_runintro2 intro_playmate|Present introductory menu images or animation
free_gif_pict|Release GIF image
optload_finit optload_action optsave_init optsave_action|Handle load or save UI and previews
optmenu_init optmenu_item optmenu_action|Build and navigate options menu
sound_item optsound_action|Draw sound controls and process volume changes
speed_grid|Submit benchmark geometry
read_config write_config|Load or persist options including D renderer flags
SAVE_ReadTravData SAVE_LoadSavedGame|Restore saved gameplay state
setup_one_ob|Interpret packed object geometry
sound_load_ovarena|Load arena audio
stats_init stats_rundebrief stats_runmap stats_runinterior stats_runstats stats_draw_bar|Set up or draw statistics and level debriefing
STREAM_init STREAM_finit|Manage stream scene and background lifetime
STREAM_CreateLightBlob|Spawn stream light
STREAM_action|Update and present stream sequence
draw_alien draw_damp|Prepare actor materials, model and sprite draws
tcmd_alien|Dispatch actor commands including effects
special_130|Locate hit and stamp onto material bitmap
damp_debug_keys|Process player debug controls
DAMP_HandlePickups|Apply pickup state changes
finish_run_flic|Play ending animation
muse_action|Update and present museum
movie_memory movie_io|Install movie allocation or read callbacks
movie_sound movie_video|Pass DirectSound or DirectDraw to decoder
movie_mode|Set movie display dimensions, stride and banking
movie_frame movie_palette|Install frame or palette output callback
rmprepmovie rmstepmovie rmendmovie|Prepare, step or finish movie playback
play_end_movie|Bind movie I/O and devices and pump messages during playback
draw_hud draw_blit_m draw_pickups|Composite HUD images, counter or pickup tiles
FALL3D_RenderLandscape|Scale terrain and blend clouds
FALL3D_RenderAliens|Render falling actors including explosion frames
draw_sniper_bullets|Render ammunition models in scope
HandleAirstrikeTargetGFX airstrike_anim|Render target graphics or airstrike animation
STREAM_RenderFrame|Submit stream scene
stats_draw_heads muse_draw_arena|Submit models in statistics or museum
pixel_remap|Remap covered destination indices through LUT
rle_bounds|Intersect sprite bounds with view
draw_damp_anim|Draw Kurt and optional shadow via RLE or D-only textured path
draw_anim rle_draw_mirrored|Apply hotspot and decode sprite, optionally mirrored
init_sprite_texture free_sprite_texture|Manage D-only character texture
damp_sprite_draw_d3d rle_blit_to_texture|Expand runs into texture for character quad
SOUND_Init SOUND_UnInit|Manage mixer state and platform sound lifetime
blit_scaled_to_frame blit_scaled_to_buffer|Scale bitmap into visible or memory target
CHUNK_BuildBlit CHUNK_InitBlits CHUNK_GetBlit CHUNK_UnInit|Manage debris sprite cache (S lacks accelerated cache)
CHUNK_DrawBlit CHUNK_DrawDebris draw_blit_alien|Place effect or debris sprite in view
COL_Init COL_Reset free_colour_tree COL_GeneratePaletteTree insert_colour free_colour_node COL_GetNode COL_FindColour|Maintain or search nearest palette colour tree
COL_GenerateTransparencyLUT|Precompute indexed colour blends
draw_effect|Clip a gradient line and interpolate endpoint colours
draw_scan draw_scan_pixels|Composite sight scan pixels in view
draw_tri|Clip projected textured face with UVs, emit triangles or fan
draw_line_3d|Clip and submit 3D segment
raster_float raster_triangle_clipped|Indexed triangle scan conversion
raster_line raster_line_lut gfx_line_fade|Draw indexed solid or table-shaded line
FALL3D_DrawIntroBackground FALL3D_DrawIntroGlobe FALL3D_DrawIntroCity|Composite fall introduction layer
resetPalette setPalette flash_palette_color|Control base palette or transient tint
gf_text_find lookup_string lookup_or_default|Resolve localized message
gf_font_init|Initialize bitmap font
gf_char gf_text gf_text_highlight gf_text_bigleft gf_text_bigcen gf_text_smallleft gf_text_smallcen gf_text_bigleft_zoom gf_text_bigcen_zoom|Draw bitmap glyphs with requested style and alignment
gf_text_bigwidth gf_text_smallwidth|Measure bitmap text
clip600 rle_blit rle_blit_flipped rle_blit_indexed rle_blit_indexed_flipped|Clip and decode run stream with transparency
blit_transparent_pixels blit_skull_row pixel_lookup_opaque|Copy sampled pixels using blit state and palette where applicable
screen_plot|Write indexed pixel
alloc_screen gfx_finit|Start or stop indexed screen with guard rows
gfx_setfade gfx_makefade gfx_makecrossfade|Build or apply interpolated palette
strike_fade_out strike_fade_in gfx_fadeout fade_through_white screen_flash_white|Time palette transition
draw_arena draw_view|Order world, actors and overlays, including device calls
draw_sniper_overlay draw_status|Composite scope or status graphics
gf_rect|Draw outline
gf_fillrect|Fill rectangle with palette colour
draw_disabled_box|Grey disabled area by lookup in S, empty in D and F
draw_picture|Copy palette indices to view
save_screenshot|Write indexed GIF
update_joystick input_init mouse_key_read|Initialize or update input bindings and state
clear_key_bits init_keys close_keys wait_for_key_release reset_keys clear_history key_history first_key read_key key_character key_held key_pressed update_keys|Maintain key state, transitions, characters and history
load_mat_table_mem register_materials load_mats_level_mem load_mats_levelx_mem|Read or register packed material table
free_mats free_omats|Drop material set and associated resources
get_materials mat_find_mat mat_find_mat_fromall fix_mat_lookup_x fix_mat_lookup fix_mat_lookup_err|Resolve material references and indices
arena_register_textures|Register arena material textures
optperf_init optperf_finit optperf_draw draw_bar optperf_action|Run performance test and display results
optperf_diagnostics primary_adapter draw_diagnostic_lines|Report adapter diagnostics (omitted F)
texture_set_frame apply_texture_delta|Patch animated indexed bitmap, invalidate changed GPU texture in D and F
processor_type cyrix_type|Detect CPU
captureThumbnail previewSave|Capture or preview indexed save image
setup_stub|Debug screenshot in S, empty in D and F
STREAM_Draw STREAM_DrawLight STREAM_DrawPlanet STREAM_DrawTri STREAM_DrawClippedTri|Render stream scene layers or clipped coloured geometry
STREAM_CreateBackground STREAM_ReleaseBackground|Manage D surface, empty in F
STREAM_DrawBG|Composite stream background
STREAMER_Draw2 STREAMER_Draw3|Draw ribbon sections
zap_framerate timer_frame TIMER_do_framerate timer_compute finish_frame timer_init timer_start timer_now TIMER_GetTimer|Maintain frame clock, simulation ticks and pacing
profile_display|Draw timing statistics
update_scan_code poll_keyboard|Track keyboard scan codes
init_joystick sample_joystick joystick_caps joystick_available sample_mouse|Discover and sample controllers or mouse
init_direct_input shutdown_direct_input|Manage DirectInput
dsb_volume|Convert mixer volume to device units
alloc_sound_buffer release_sound_buffer free_sound_buffer sound_buffer_status dump_sound_buffers collect_sound_duplicates collect_finished_sounds create_sample_buffer|Manage DirectSound buffers, status and lifetime
SoundInit SndInit SndInitAlternate SndExit|Open or close sound device (D has alternate wrapper, F and S initialize directly)
SndVolume SndFrequency SndPan|Adjust voice gain, pitch or stereo position
SndPlay SndStop SndPause SndResume|Control sample voice
SndPoll|Service completed sounds
SndLoad SndFree|Manage sample data
time_ms|Read millisecond clock
""")

addnotes("""
move_video_view|Clear exposed strips and change current and prior view origins, S copies indexed pixels
end_frame|Present and recenter view
present_indexed_frame|Display full 640 by 480 indexed frame
clearVideo|Clear full display pages
start_frame clear_frame_color|Clear view with background or colour 16
showBitmap expand_video_pixels draw_palette_span draw_video_rows|Expand indexed bitmap, span or rows into display words
hide_window_cursor center_window_cursor|Manage system pointer
quit_window window_proc pumpEvents|Dispatch messages, focus and quit
init_instance init_application init_window close_window|Register window and manage display lifecycle
pack_rgb565 pack_rgb555 pack_rgb888 convert_palette_rgb32 palette_565 palette_555 palette_444|Pack palette components for chosen pixel format
init_direct_draw_palette store_palette write_palette flush_palette set_palette_range read_palette wait_palette|Initialize, read, update or synchronize palette
set_palette_effect|Set screen tint and update colour mapping
scale_words|Sample falling landscape and cloud layers through LUT
combine_bytes|Combine indexed streams through LUT (S intro)
d3d_reset_batch begin_batch d3d_unlock_batch end_batch|Set default states and delimit execute buffer writes
d3d_set_material|Bind texture or signed colour, update blend and shading
d3d_backdrop_uv|Derive sky coordinates from projected position
d3d_submit_triangle d3d_submit_fan|Submit material primitive with projected positions and UVs
d3d_submit_colored_triangle d3d_submit_colored_fan|Submit vertex-coloured primitive
d3d_submit_line|Submit line with endpoint colours
draw_box_shadow|Tint rectangle by saturating CPU addition in D or blended polygon in F
begin_scene resume_scene|Enter device scene, F advances residency counter
end_scene suspend_scene|Leave device scene, empty in F
enum_texture_format enum_device enumerate_devices enumerate_draw_driver|Collect devices, formats or capabilities
create_device init_background_material release_device query_direct3d shutdown_d3d init_d3d|Manage D3D interface, viewport, materials and execute storage
d3d_error_string display_d3d_error|Translate or show API failure
start_screen_display stop_screen_display|Initialize or finalize raster state
init_direct_draw shutdown_dd|Manage mode, front and back targets or Glide context
lockFrame unlockFrame|Map or unmap view pixels and byte pitch
texture_start_level|Per-level hook, empty body
constrain_texture_size texture_log2 setup_texture_limits|Choose supported image dimensions
explosion_textures_init explosion_textures_finit|Build or free per-frame explosion materials
sky_setup sky_release_texture|Manage sky material
query_free_texture_memory texture_surface_changes_memory|Probe texture memory
set_palette refresh_colors|Refresh texture lookup colours
setup_material_textures create_texture release_texture|Associate or detach material and texture slot
init_texture_pool free_all_texture_slots alloc_texture_slot free_texture_slot|Manage slot pool
prepare_texture setup_texture_desc|Prepare resident image layout
evict_texture load_texture_surface reacquire_texture_handles|Manage residency, transfers or restored handles
upload_565 upload_555 upload_argb1555 upload_argb4444 copy_indexed copy_mapped scale_indexed scale_mapped|Convert, copy or resize texture pixels
backdrop_setup backdrop_release refresh_display sky_draw|Prepare, update or draw scrolling sky
open_d3d close_d3d draw_d3d_option update_d3d_options|Run D-only renderer settings
init_d3d_test close_d3d_test set_test_camera test_color render_d3d_test|Draw or manage D-only preview
set_movie_palette show_movie_frame|Movie callbacks for palette and presentation
verify_cd find_cd_drive cd_dialog|Check installation media or prompt
""")
if __name__=='__main__':
    data=[]
    boundary=[]
    invs=[{k:v for v,k in z.items()} for z in [ds,fs,ss]]
    for k in keys:
        av,v,w=[z.get(k) for z in invs]
        x=side(k) if av else skey(k)
        label3=stem(k) if av else ''
        softunit=label3
        if w and not av:softunit='software/raster' if w!=0x46d0d0 else 'software/palette'
        if w and av and label3.startswith('d3d/'):softunit='software/'+label3.split('/')[-1]
        data.append(dict(function=nkey(k),side=x,d3d=hx(k) if av else '',d3d_tu=label3,
            fx=hx(v) if v else '',fx_tu=unit(v) if v else '',fx_class=tags(v)[0] if v else '',
            sw=hx(w) if w else '',sw_group=softunit if w else '',sw_basis=basis.get(k,'software entry' if w else '')))
        if x=='core':continue
        builds=''.join(b for b,t in zip('DFS',[av,v,w]) if t)
        groups=defaultdict(str)
        for b in builds:groups[', '.join(sorted(calls[b,k])) or '-']+=b
        args=manualargs.get(nkey(k),signature(k))
        assert args!='?',nkey(k)
        if k in ds:
            purpose=notes[nkey(k)]
            if nm(k)=='sound_item':args='row, key, [D only: fallback text]'
            if nm(k)=='SoundInit':args+=' (D only), F/S no alternate selector'
            if nm(k)=='constrain_texture_size':args='width, height, [F only: texture info*], out_width*, out_height*'
        else:purpose=(swextra.get(k) or fxextra[k])[2]
        boundary.append({'function':nkey(k),'side':x,'builds':builds,'called from':' | '.join(b+' '+s for s,b in groups.items()),'arguments':args,'purpose':purpose})
    assert len(ds)==1267 and len(fs)==1224 and len(set(nkey(k) for k in keys))==len(keys)
    order='primitive video texture colour 2D platform movie settings integration variant Glide software raster'.split()
    boundary.sort(key=lambda r:(order.index(r['side']),r['function']))
    data.sort(key=lambda r:(r['d3d'] or 'z',r['fx'] or 'z',r['sw']))
    write('ports.csv',data)
    write('boundary.csv',boundary)
    write('edges.csv',edges)
    print(len(data),len(boundary),len(edges),Counter(basis.values()))

