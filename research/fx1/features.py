"""Generate the comparison with entry addresses from the three-way map."""
from ports import *
items=[]
def section(text):
    for line in text.strip().splitlines():
        title,dnames,fnames,delta,sites=line.split('|')
        def render(names,fx):
            def fmt(n):
                if n.startswith('@'):return roles[num(n[1:])]+' '+hx(num(n[1:]))
                a=byname[n]
                return n+' '+hx(M[a] if fx else a)
            return ', '.join(map(fmt,names.split())) or 'No peer found'
        items.append({'feature':title,'d3d functions':render(dnames,False),
            '3dfx functions':render(fnames.replace('=',dnames),True),'difference':delta,'evidence':sites})
section("""
Texture filtering|enumerate_devices d3d_reset_batch|@46f9d0|D linear min and mag if both filter option and hardware bit, otherwise nearest. F fixed bilinear, wrap, mip selection off.|d3d_init.c:87, d3d_execute.c:79. F 46fa15/20/2b TMU0
Perspective and clipping|draw_tri d3d_submit_triangle d3d_submit_fan|=|Both clip near z=0.05 and four sides in CPU code. D normalized UV and rhw, F scaled s/w,t/w and reciprocal depth. Sky is special.|draw_tri.c near and side macros, d3d_execute.c:408-565. F 470074/4706b4
Z and ordering|draw_bsp DRAW_objects DRAW_SortAndDrawPolyList DRAW_objects_nosort d3d_reset_batch|draw_bsp DRAW_objects DRAW_SortAndDrawPolyList DRAW_objects_nosort init_direct_draw|BSP traversal and descending depth sort with explicit unsorted paths in both. D disables depth test and writes. F requests no auxiliary buffer, disables depth writes.|share/drawobj.c compare and qsort, d3d_execute.c:72. F 470e95-470ebf
Glass and translucent tints|traversal_init d3d_set_material d3d_submit_triangle|=|Both use four DTI RGBA colours for -1024 through -1027. Skip -1028, further negative IDs select tints. Source alpha over destination. D can stipple and halve RGB.|traverse.c:2144, d3d_execute.h:121, d3d_execute.c:239-332. F 46fb71/46fdc2 table 544860, 46fed0/46ff52 blend
Water and shields|draw_trilist draw_tri d3d_set_material|=|Generic material path available to both. No verified binding from a particular water or shield object to a specific material or unique pass.|geometry.h Triangle.matindx, drawbsp.c draw_trilist, glass.h, F 40abd0 to 40dd30 to 470074
Masked textures|create_device setup_texture_desc load_texture_surface d3d_set_material|load_texture_surface d3d_set_material @46f9d0|D uses key zero or binary alpha from index zero in ARGB1555/4444. F uses palette textures and a zero chroma key toggled by option bit 0 of the texture.|d3d_device.c:123, texture.c:363/432/469/580. F 46fa45/46fd33/46fbf6
Explosion frames|explosion_textures_init draw_alien FALL3D_RenderAliens|=|Both create frame-specific materials pointing into the same indexed sheet. Visibility follows material flags. No dedicated additive explosion pass identified.|texture.c:100, tr_alien.c:335, fall_3d.c explosion_materials. F 47143c,457914,410eb8
Particles and ribbons|CHUNK_CreateSmoke CHUNK_CreateBubble CHUNK_CreateWound CHUNK_DrawBlit STREAMER_Draw2 STREAMER_Draw3|=|Shared simulation, billboard triangles and ribbon geometry. Detail gating is in game logic.|chunks.c and streamer.c to draw_tri or direct submit, tr_alien.c:1258, edges.csv
Actor sprites|draw_blit_alien draw_damp_anim damp_sprite_draw_d3d rle_blit|draw_blit_alien draw_damp_anim draw_anim rle_blit|Both can billboard alien images. D optionally renders Kurt via a texture. F directly blits shadow and RLE sprite without the quad switch.|sprite_draw.c:106, tr_alien.c. F 40aa93-40aac2,457ac0
Fog and depth cue|FALL3D_GenerateLUTs FALL3D_RenderLandscape COL_GenerateTransparencyLUT|=|Both build fall haze colours and lookup tables and composite clouds. No global hardware fog state or distance-fog pass identified.|fall_3d.c:266-299 and 2331-2408, glass.h, D reset states, F import set and 40fc44
Lighting and Gouraud|d3d_set_material STREAM_DrawClippedTri d3d_submit_colored_triangle d3d_submit_colored_fan|=|Flat palette or white textured faces, CPU-supplied colour and alpha. Stream gradients optional on D, F supplies iterated components. No general GPU light calculation found.|stream.c:1403, d3d_execute.c:267/463/580, F 42e69c and 470440 to grDrawTriangle at 47067c
Lines and trails|draw_line_3d draw_effect d3d_submit_line|=|Solid or two-colour clipped segments. D explicitly asks for smooth shading when endpoint materials differ. F uses Glide line vertices.|draw_effect.c, d3d_execute.c:608-612. F 40caa0/40ec58 to 470be8
Sky background|backdrop_setup refresh_display sky_draw|= @471d28 @470fd8|D scrolls DirectDraw tiles with Blt and edge fills. F converts a memory backdrop and writes via LFB, clips fills, can tint sky before world draw.|gfxtback.c, F 471df4/471ff6/47208f/472149/472301/47232e
Sky polygons|sky_setup d3d_backdrop_uv d3d_submit_triangle|=|Both derive sky sampling from view position and backdrop origin for reserved material range -1010 to -990.|d3d_execute.c:336/428 and d3d_execute.h, F 46faa8 and 46fc8e
Sniper zoom and sight|DAMP_SniperControls draw_view draw_sniper_overlay draw_scan draw_sniper_bullets|=|Both change view width, use the scope sky rectangle and draw scan artwork plus bullet views. D also brackets model drawing in execute batches.|tr_damp.c zoom_speed, traverse.c:3210-3262. F 438671/4386aa/4386f6-438700,40dd12
HUD and text|draw_status draw_hud gf_text gf_fillrect blit_scaled_to_frame|=|Shared health, targeting, messages and scaled graphics. Bitmap and glyph paths use the backend lock. D fills rectangles via locked spans, F via a clipped clear.|traverse.c:3280, hud.c, gf_text.c, gfx_rect.c. F 4387f0/418c20,470f78,416e1e
Pickup boxes|draw_pickups draw_box_shadow|=|D adds components in a locked RGB565-style word with saturation. F draws a four-vertex translucent polygon with material -1029 minus tint.|tr_pick.c:269, d3d_overlay.c. F 46f99e/46f9a8/46f9b6
""")
section("""
Damage flashes and whiteout|set_palette_effect draw_view d3d_submit_triangle|set_palette_effect set_palette sky_draw draw_view|D optionally draws two -1037 triangles over the 600x360 scene before pickups. F changes palette, remap and tint colours, and submits the overlay in the backdrop path. Coverage can differ.|palette.c, traverse.c:3223. F 46f2ac-46f3df/472149/47228e/472306 before 438691
Palette fades and brightness|gfx_makefade screen_flash_white cycle_brightness write_palette FALL3D_FadeToWhite|= set_palette|Both interpolate palettes. D adds brightness shifted left four and refreshes textures and backdrop. F uses a gamma table and explicitly updates the texture palette in fall and stream paths.|gfx_fade.c, palette.c, F 46f0df table 492c10,4100ac and 42c614
Freefall|FALL3D_RenderLandscape scale_words FALL3D_RenderAliens|=|Both use fixed-point landscape sampling, cloud LUTs and a locked frame, with separate model rendering. D has extra batch calls.|fall_3d.c:2331-2408, asm/scale_words.asm. F 412978/410eb8
Stream background|STREAM_CreateBackground STREAM_ReleaseBackground STREAM_DrawBG STREAM_RenderFrame|=|D allocates and blits a surface. F lifecycle peers are empty, frame code writes via a lock. Coloured geometry remains.|stream.c STREAM_BLT, F 42fdf0/42fdf8/42fe00 and edges.csv
Resolution and colour depth|init_direct_draw init_direct_draw_palette pack_rgb565 pack_rgb555|init_direct_draw pack_rgb565 lockFrame|D normally sets 640x480x16 with 555 or 565, debug desktop path separate. F opens mode 7, two colour buffers, 565 LFB. Both normally use 600x360 at (20,60).|ddraw.c SetDisplayMode, winvideo.c. F 470e95-470ea8,470f98,492c0c points to 46ef70
Moving borders and page flip|move_video_view end_frame|= @471d28|Both compare origins and blacken exposed strips with a one-pixel margin. D conditionally flips, F swaps with interval zero and reclips. Neither move routine unconditionally clears the page.|winvideo.c:16-92. F 46e354-46e45d, 46e3bd/46e3f9 and 46e49b
View and whole-screen clears|start_frame clear_frame_color clearVideo present_indexed_frame|=|View clear uses palette 0 on D and black on F, alternative palette 16 on both. Separate full clears and indexed 640x480 presentation handle both pages when flipping.|winvideo.c:93-167. F 46e713/46e71e,46e7a9,46e67b-46e69f,46e4d4
Texture assets and animation|load_mats_level_mem load_mats_levelx_mem arena_register_textures texture_set_frame|=|Same indexed inputs and delta-frame changes, invalidating changed textures in both. No exclusive texture pack established.|share/loadmats.c, main/picture_frame.c, functions.csv
Texture size and upload|setup_texture_limits constrain_texture_size load_texture_surface copy_indexed scale_indexed|constrain_texture_size setup_texture_desc load_texture_surface copy_indexed scale_indexed @471294|D can select a 64,128,256 or 512 cap and stages converted DirectDraw surfaces. F caps at 256 and uploads single-level P8 into managed TMU memory.|texture.c:184/432, readcfg.c:243. F 492c98/4713d1-4713fe/471840/471b92,46fd5b/46fd6a
Renderer menu and diagnostics|optmenu_action open_d3d update_d3d_options render_d3d_test optperf_diagnostics parse_option|optmenu_action optperf_action parse_option|D adds controller for seven renderer settings and feature test, adapter diagnostics and -HEL override. F retains performance test without these paths.|optmenu.c case 8, optd3d.c:141-235, main.c:245. F 420f90/42114c/422630/402310
Gameplay and detail|parse_option check_passwords tcmd_alien draw_alien STREAM_HandlePlayer|=|Both expose effect detail logic and matching script dispatch. No verified exclusive 3DFX gameplay mechanic.|main.c:277, password.c:214, tr_alcmd.c:899/1120/2730/3508, dispatch.csv
Save previews and capture|captureThumbnail setup_stub|=|D uses frame lock and F calls Glide directly for thumbnail. Debug screenshot hook is empty in both, implemented in MDK95.|savegame.c, setup_stub.c. F 427b30/427c0b. S 428354/4283b9
Movies and indexed video|play_end_movie set_movie_palette show_movie_frame present_indexed_frame|= @471054|Both retain movie and 8-bit playback. F still uses DirectDraw for movie setup but maps front LFB for the movie pixel copy.|finish.c. F 4724b5/47250b and platform.csv
GOG capabilities|enum_device enumerate_devices enum_texture_format create_device read_config||Bundled D wrapper advertises all four queried capabilities on its v1 hardware path. Supplied settings request linear, Gouraud stream, texture alpha, textured Kurt and scene fades.|wrapper.csv, assets/gog/MDK.CFG, d3d_device.c:123, readcfg.c:242. Static only
""")
section('''
Scanline displacement (-1028)|d3d_submit_triangle d3d_submit_fan d3d_submit_colored_triangle d3d_submit_colored_fan|=|Both accelerated paths discard this material. MDK95 shifts existing screen pixels by a signed offset per row. Which assets use it remains open.|d3d_execute.c:418/471/505/572. F 470083/470454/4706c9/470ab5. S 40c967/40c975,46da0a-46da62,46ea39-46ebaa
Immunity indicator|draw_hud draw_number|=|Health digits blink on alternate frames during immunity in both. This proves an indicator, not a shield geometry binding.|hud.c:67, F 418c20 and 418fc0
''')
write('features.csv',items)
print(len(items),'comparisons')

