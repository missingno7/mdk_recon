from sites import *
ps={a['name']:a for a in json.load(open('research/ps1/types.json')) if a['kind'] in ('struct','union')}
mt={r['type']:r for r in read('mac/types')}
cross=json.load(open('research/crosswalk/structs.json'))
basis={(s['name'],x['name'],x['pc_offset']):x['basis'] for s in cross for x in s['pc_observed_offsets']}
pc=collections.defaultdict(list)
for r in read('crosswalk/field_sites'):
 k=r['struct'],r['field'],int(r['pc_offset'],0)
 pc[k].append(r['pc_site']+' '+r['pc_instruction']+' ('+basis.get(k,'unreviewed')+')')
alias=dict(BspObject='bsp_object',CameraView='cameracam',Demo='demomode',Timing='FRAMERATE',Pickup='pickup_data',Player='PLAYER',STREAMER='streamer',Fan='a_fan_struct',Bullet='bullet_data',PathKey='59912',ChunkStreamer='62048',ChunkBlit='61820',Joystick='JoyStruct',Movie='flic',ColourNode='clnode',ColourTree='coltree',Thumbnail='thumbnail',TraverseSounds='soundies',FALL3D='fall3d')
views=dict(AlienKind=4,AlienMotion=16,ScreenBounds=100,AlienTransform=124,PathState=240,AlienContact=384,ScriptVars=564,StuckState=636,PickupState=770)
rename=dict(Timing='scale:uframerate g_frame_ticks:iframerate rate:iframeratex4 g_frame_dt_ticks:framerate g_frame_dt:secsframe',alien_data='target_kind:dummy model:enemy action:command lost_part:hitob hitType:hittype hitPart:wasshot hitFlags:hitcolor hitCount:hitpoly hitAngle:hitvpn hitPitch:hitvpnz gluePart:gluer1 glueRef:gluer2 max_hp:orighitpts contact:hitloc moreLimits:stuckdiff',Joystick='mask:axlist buttons:butts axis:axes',ChunkStreamer='stream:streamer obj:dummy',ChunkBlit='mat:data width:xsize height:ysize area:framesize frames:nframes size:scale rate:speed',Animation='frames:numframes offset:Anim',ScriptVars='flags:varflags depth:gosubcnt',StuckState='box:limitbox count:stuckcnt total:stuckdcnt max_hp:orighitpts diff:stuckdiff',PathKey='pos:x incoming:dsx outgoing:ddx',Triangle='extra.flags:flags',matdef='distance.MinNonPerspDist:MinNonPerspDist lookup:mmask')
manual={('alien_data','lost_part'):('0045d154 cmp byte [eax+0x21c],0 / ja, 0045d23e mov al,[eax+0x21c] / and eax,0xff','unsigned byte use confirmed, PS1 agrees, candidate byte'),
('chunk','data.chunk.basecol'):('00406f7a movsx ax,byte [edi+0x94]','signed load confirmed, declaration supported by explicit PC cast'),
('chunk','data.chunk.ncols'):('00406f6c movsx ax,byte [edi+0x95]','retain signed byte'),
('AlienAnim','npieces'):('0043ab8d mov edx,dword [ebx+4]','PC dword confirmed'),
('AlienAnim','nframes'):('0043ab9b mov edx,dword [ebx+8]','PC dword confirmed'),
('AlienAnim','offpieces'):('0043ab96 lea eax,[ebx+0xc]','PC array base confirmed')}
manual.update({
 ('Bullet','type'):('00462454 cmp dword [ecx+0xd0],0','PC dword confirmed'),
 ('Bullet','timer'):('00463933 mov dword [ecx+0x10],30','PC dword confirmed'),
 ('Bullet','timer2'):('00463947 mov dword [ecx+0x14],eax','PC dword confirmed'),
 ('Bullet','frame'):('0046393a mov dword [ecx+0xf4],0','PC dword confirmed'),
 ('ScriptVars','depth'):('004462e5 mov eax,dword [eax+0x248], 004462eb add eax,eax','PC dword index confirmed'),
 ('alien_data','timers'):('004462eb double index, 004462f2 xor eax,eax, 004462f4 mov ax,word [edx+0x26c], 004464b0 add word [eax+0x26c],dx','unsigned word use confirmed, PS1 agrees on five elements'),
})
for n,reg,base,addresses in [('alien_data','esi',100,[0x43b89a,0x43b8c6,0x43b8b0,0x43b8dc]),('Bullet','ecx',44,[0x46251d,0x462549,0x462533,0x46255f])]:
 for j,(f,addr) in enumerate(zip(('minsx','minsy','maxsx','maxsy'),addresses)):
  i=next(md.disasm(im.read_va(addr,12),addr))
  assert i.mnemonic=='fild' and i.operands[0].mem.disp==base+4*j
  manual[n,f]=(f'{addr:08x} fild {i.op_str}','retain PC signed dword, PS short')
  if n=='alien_data':manual['ScreenBounds',f]=manual[n,f]
rename.update(Movie='length:filelength pixels:dest pitch:bytesperline palette:pal',BspObject='owner.id:id',BulletAlienHit='pos:hitloc part_copy:hitob weapon:hittype part:wasshot effect:hitcolor triangle:hitpoly yaw:hitvpn pitch:hitvpnz',BLITPASS='source:tptr dest:vptr dest_skip:dvdy source_width:Xgfxsize x_step:Xintstep x_step_frac:Xfracstep x_start_frac:Xfracpos y_step:Yintstep y_step_frac:Yfracstep y_start_frac:Yfracpos colour_map:lut')
views.update(BulletAlienHit=528)
rename['alien_data']+=' command:unmapped lines:unmapped'

rename.update(MouseStruct='pointer_x:x pointer_y:y mouse_dx:rx mouse_dy:ry',ColourNode='child:next',ColourTree='root:rootnode palette:pal',Thumbnail='palette:lut image:data')
def norm(t):
 return re.sub(r'\s+','',' '+t.replace('struct ','').replace('anon_','').replace('byte','unsigned char').replace('flixed','float')).lower()
data=read('types1/layout')
used=set()
out=[]
for r in data:
 n,f,t,o,z=r['struct'],r['field'],r['type'],int(r['offset']),int(r['size'])
 name='alien_data' if n in views else alias.get(n,n)
 if n in ('RECT','POINT','GUID','Camera'):name='-'
 p=name if name in ps else 'anon_'+name
 macname=alias.get(n,n) if n not in views else 'alien_data'
 macinfo=macname+' parameter only' if macname in mt else 'no named parameter'
 off=o+views.get(n,0)
 fn=dict(x.split(':') for x in rename.get(n,'').split()).get(f,f)
 q=p
 if n=='chunk' and f.startswith('data.'):
  a=f.split('.')
  if len(a)==2:fn=a[1]
  else:q={'chunk':'anon_61290','object':'anon_61508','streamer':'anon_62048'}[a[1]];fn=a[2]
 if n=='arena_struct' and f.startswith('chunk.'):q='anon_67966';fn=f.split('.')[1]
 if n=='ChunkBlit' and o>=28:q='anon_61631';fn=dict(alien='owner',state='genfreq',dir='spurtoffs',age='spurtsleft').get(f,f)
 if n=='alien_data':
  if f in ('linecolour','lineflags','line'):q='anon_63105';fn='lines' if f=='line' else f
  if f.startswith('door.'):q='anon_63606';fn=dict(otherArena='arena',open='oanim',close='canim',opened='opensound',opening='openingsound',closed='closedsound',closing='closingsound').get(f[5:],f[5:])
  if f.startswith('pickup.'):q='anon_63414';fn=dict(stage='reserved',tooth='bombno',kind='type',ticks='lifetimer',chute='parachute')[f[7:]]
  if f in ('part_hp','part_max'):q='anon_63912';fn='hitpts' if f=='part_hp' else 'ohitpts'
 a=ps.get(q,{})
 m=next((x for x in a.get('members',[]) if x['name']==fn),None)
 positional=False
 if n in ('KeyInfo','TraverseSounds','BLIT','sorty') and not m and f!='@size':
  m=next((x for x in a['members'] if x['offset']==off and x['size']==z),None)
  if m:fn=m['name'];positional=True
 ev=pc[p,fn,off][:2]+sites[macname,off][:2]
 desc='no aligned member' if a else 'no established counterpart'
 v='unresolved view or PC-specific field' if a else 'unresolved'
 if f=='@size':
  if a:
   desc=q+' size '+str(a['size'])
   v='subview' if n in views else ('same size' if z==a['size'] else 'platform size delta '+str(z-a['size']))
  ev=[]
 elif m:
  used.add((n,q,fn))
  desc=f"{q}.{fn} +{m['offset']:#x} {m['type']} ({m['size']})"
  v='same representation'
  if norm(t)!=norm(m['type']):v='type or overlay differs, review' if z==m['size'] else 'width or array shape differs, review'
  elif 'flixed' in m['type']:v='PS fixed point vs PC float'
  elif 'char' in t and 'signed' not in t:v='plain char, sign unproven'
  if q!=p:v+=' / nested PS offset relative to '+q
  elif m['offset']!=off:v+=f" / offset delta {off-m['offset']:+}"
 if positional:v+=' / positional only'
 if n=='PathKey' and f in ('pos','incoming','outgoing'):
  desc+=' and following y,z components'
  v='Point3D groups three flixed scalars at matching offsets'
 if (n,f) in manual:
  e,v=manual[n,f];ev.insert(0,e)
 if n in views:v+=' / PC view at '+hex(views[n])
 out.append([n,f,f'+{o:#x} {t} ({z}) pack={r["pack"]}',desc,macinfo,' | '.join(ev) or 'no assigned site',v,r['source']])
 if p in ps and n not in views and f=='@size':used.add((n,p,'@size'))
for n,p,k in sorted(used):
 if k!='@size':continue
 for m in ps[p]['members']:
  if (n,p,m['name']) not in used:out.append([n,m['name'],'no direct alignment',f"{p} +{m['offset']:#x} {m['type']} ({m['size']})",'no layout','no assigned site','PS-only name or unresolved overlay',''])
with open(R/'diffs.csv','w',newline='') as g:
 w=csv.writer(g);w.writerow(['struct','field','ours','PS1','Mac','PC field-site evidence','verdict','source']);w.writerows(out)
print(len(out),sum(x[5]!='no assigned site' for x in out),len([x for x in out if x[1]=='@size']),[x[0] for x in out if x[1]=='@size' and x[3].startswith('anon_')])
