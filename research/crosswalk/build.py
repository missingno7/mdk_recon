"""Write reviewed crosswalk, without modifying any canonical inputs."""
from data import *
from difflib import SequenceMatcher
from itertools import chain
def read(p):
    with open('research/'+p+'.csv',encoding='utf-8-sig') as h:return list(csv.DictReader(h))
L=read('demo/lines')
demo={hex8(int(r['retail_MDKD3D_address'],16)):r for r in read('demo/correspondence') if r['retail_MDKD3D_address']}
paths={r['ps1']:r['pc'] for r in J(PS/'pc_paths.json') if r['ps1']}
direct={a:f['paths'][0][1] for a,f in P.items() if f['paths']}
lines=c.defaultdict(list)
line_details=[]
for r in L:
    if r['image']!='MDKD3D.EXE':continue
    a=hex8(int(r['frame'],16))
    assert direct[a]==r['source']
    v=int(r['operand'],16)
    site,path,w=next(t for t in P[a]['paths'] if 0<=v-int(t[0],16)<=5)
    assert [hex8(int(r['call'],16)),hex8(int(r['helper'],16))] in P[a]['calls']
    assert int(r['possible_line']) in P[a]['constants']
    lines[a].append(int(r['possible_line']))
    line_details.append(dict(pc_va=a,path=path,site=site,possible_line=r['possible_line'],basis='demo/lines.csv retail row, call and path checked',setup=hex8(int(r['setup'],16)),call=hex8(int(r['call'],16))))
# Manually inspected scheduled arguments and additional helpers. Uncertain sites remain blank.
extra={'03d1c':46,'041d9':105,'05033':250,'05087':259,'050f1':242,'0511e':269,
       '0a641':108,'12fd9':2169,'1e556':3902,'2391a':156,'28e0b':117,
       '2a8f1':107,'2edaf':243,'31425':191,'766a9':346,'767ce':378,'7754c':316}
for a,g in P.items():
    for site,path,w in g['paths']:
        if site[3:] in extra:
            k=extra[site[3:]]
            assert k in g['constants']
            lines[a].append(k)
            line_details.append(dict(pc_va=a,path=path,site=site,possible_line=k,basis='manual immediate near path, tentative across intervening calls',setup='',call=''))
assert len(set(r['site'] for r in line_details))==len(line_details)==sum(len(f['paths']) for f in P.values())
def tu(i):
    return direct.get(M[i],paths.get(F[i]['source_file'],''))
def hint(i):
    # Bare demo stems give weaker evidence than retail paths.
    stem=U(i).lower()+'.c'
    if stem in ['tr_damp.c','tr_pick.c','hud.c']:return stem+' (DOS demo stem only)'
    return ''
def calls(m):
    e=edges(m)
    callbacks={(i,j)for i,a in m.items() for j,b in m.items() if i!=j and b in R(P[a]) and A[j]['disc'] in R(S[i])}
    return e,callbacks
def windows(m,skip=()):
    # Paired call order within common dispatchers can distinguish single-caller leaves.
    out={}
    for i,a in m.items():
        def seq(f,rev):
            result=[]
            for site,t in f['calls']:
                if t in rev and rev[t] not in skip and (not result or result[-1][0]!=rev[t]):result.append((rev[t],site))
            return result
        x=seq(S[i],{A[j]['disc']:j for j in m})
        y=seq(P[a],{m[j]:j for j in m})
        for l,r,n in SequenceMatcher(None,[j for j,_ in x],[j for j,_ in y],autojunk=False).get_matching_blocks():
            for k in range(1,n-1):
                j=x[l+k][0]
                u=x[l+k-1][0];v=x[l+k+1][0]
                if u!=v and i!=j and (j not in out or n>out[j][0]):out[j]=(n,i,u,v,x[l+k][1],y[r+k][1])
    return out
# Explicitly inspected additional independent signals.
extra_sig={
 8:'both multiply the sole argument by a helper return, then arithmetic shift by 15',
 18:'two point parameters, squared xyz deltas without sqrt, PS shifts each delta by 16, PC x87',
 60:'two globals and a string loop stepping by the respective arena stride (PS 0x4e0, PC 0x466)',
 88:'DEM_PLY1/2 also occur in PS Main_Loop. PC contains the traversal call sequence',
 89:'traverse.c 3902 after action, single conditional release of arena+0x20 in both builds',
 105:'clears camera then player, width at +30 hex near 2.4 (PS 0x26666, PC 0x4019999a), health 100',
 151:'controlled alien mask 0x04000000 in word vs mask 0x04 in high byte on PC, between snowboard and bomber',
 180:'installed in chunk.drawme at +10 hex, PS stub only',
 181:'five creators write this blit callback at +10 hex, PS stub only',
 182:'debris setup callback compared in CHUNK_Process, PS stub only',
 187:'creator takes address. Both wrappers dereference +28 hex then streamer (PS +1d0 vs PC +8c) with camera+58',
 162:'TRAIL vs trail, 0x9fc0/0x1aa vs 0x5e60/0x25c, both circular lists with next/prev and unusedchunks sentinel',
 165:'tests 4 then 2 at flags, clears pending arena, unlinks and inserts at sentinel',
 208:'six defaults in order 50/10/15/30/64/32 in PS 16.16 vs PC binary32',
 214:'current vs pending arena and linked-list transfer',
 256:'comparison cases 1 and 2 then opposite tolerances for 3 and 4, PS 0xccd fixed vs PC +/-0.05 at 00497158/60',
 319:'allocation/free PS lines 6724/6786 vs PC 6033/6094, shifts -691/-692',
 308:'selector 2 four slots at alien+238/234 hex, selector 1 arena+48, selector 0 damp_vars. Three arguments',
 309:'parallel selector family, flags at alien+248/244 hex and arena+58, two arguments',
 263:'target XY minus alien+10/+14 hex then both zero test, three distinct home helpers call it',
 264:'two-argument adapter passes address of stack scratch as third argument to thome_turn2 on both',
 375:'timer <234 on PS vs <=233 PC, target active byte +6 then shifted hidden-part mask',
 279:'links to free_alien after clearing a record',
 280:'linked pool, 0x3a0 vs 0x32e clear, BOLT paths',
 367:'writes three movement callback addresses, 0xfc PC stride',
 443:'case-sensitive byte equality to NUL, returns 1 for equality',
 402:'allocenm.c 13,15 and paired release callers. PS lines shifted',
 403:'both tiny stubs with four shared callers',
 404:'allocenm.c 92,105,118 within 67-154, three allocations, gen_blit_alien caller',
 406:'PC allocenm.c 176,182,190 overlaps PS make_enemy_clone_orig body. PS wrapper has shared callers. Exact original suffix uncertain',
 407:'allocenm.c 207,209,211 and three frees, shifted vs PS',
 453:'shared HUD coordinate set 552,304,315,564,155',
 454:'decimal display thresholds 10,100,999,1000 in both builds',
 455:'two angles wrapped using 6.28318530717958 at PC 0049486c, exactly PS double 411921fb54442d11 divided by 65536',
 456:'HUD dimensions +28/+24 hex, halves first then multiplies by second, loads +18 next',
 458:'21 bitmap pointers with 21 triples, follows draw_blit_m. PS stub only',
 459:'empty release follows HUD_ReadBitmaps in both, shared exit callers',
 971:'six negative immediates -1349..-1029 in steps of 64, first five individually unique. PC call via extra wrapper',
 474:'0x634 link stride on both, 32 PS records vs 64 PC',
 854:'event 93 vs sibling 91',855:'event 91 vs sibling 93'}
# Keep implementation-specific names, compiler stubs and unresolved alternatives out of proposals.
weak={18,88,106,216,403,406,447,604,697,726,727,728,729,730,731,732,738,739}
# Strong diagnostics or content identifiers checked against TU and sibling order.
strong={67,68,72,74,80,104,106,125,142,150,152,209,214,231,232,245,279,305,311,319,323,326,336,337,367,386,393,400,428,429,461,462,463,509,513,514,853,882,920,922,937,940,951,952}
def select():
    assert all(shared(i) for i in strong)
    # Strip unsupported leaves and components. Preserve calls between ordered dispatch anchors.
    m=dict(M)
    while True:
        e,cb=calls(m); links=e|cb
        win=windows(m,{305,604,443,8,308,256}) | windows(m,{305,604,443}) | windows(m)
        keep=set(strong)|{8,89,105,162,187,256,308,375,404,453,454,455,456,474,854,855,971}
        for i in m:
            near={j for edge in links if i in edge for j in edge if j!=i}
            if len(near)>=2 or i in win:keep.add(i)
        reach=set(strong)|{8,89,105,162,187,256,308,375,404,453,454,455,456,474,854,855,971}
        while True:
            new=reach|{j for edge in links if reach.intersection(edge) for j in edge}
            if new==reach:break
            reach=new
        keep&=reach
        if set(m)==keep:return m,e,cb,win
        m={i:a for i,a in m.items() if i in keep}
m,e,cb,win=select()
def adj(i):
    return {j for edge in e|cb if i in edge for j in edge if j!=i}
def level(i):
    if F[i]['size']==8 and i not in weak:return 'low'
    if i in [151,187,263,264,375,453,454,456,971]:return 'medium'
    if i in weak:return 'low' if i in (406,447) else 'medium'
    if F[i]['declaration']['storage']=='static' and not tu(i):return 'medium'
    if i in {245,386,400,509,514,97,491,215,244,518}:return 'medium'
    if i in strong or i in [8,60,105,162,165,256,280,308,309,455,402,404,407,443,474] or len(adj(i))>=5:return 'high'
    if len(adj(i))>=3 or shared(i) or i in win and len(adj(i))>=2:return 'medium'
    return 'low'
def evidence(i):
    a=m[i]; parts=[]
    if shared(i):parts.append('shared '+', '.join(repr(x) for x in sorted(shared(i),key=lambda x:(-len(x),x))[:4]))
    if a in lines:parts.append('PC lines '+','.join(map(str,sorted(lines[a]))))
    if i in extra_sig:parts.append(extra_sig[i])
    for edgeset,label,rev in [(e,'calls',False),(e,'called by',True),(cb,'takes address of',False),(cb,'address taken by',True)]:
        linked=sorted(j if not rev else k for k,j in edgeset if (j if rev else k)==i)
        if linked:parts.append(label+' '+', '.join(B(j) for j in linked[:6])+(' et al.' if len(linked)>6 else ''))
    if i in win:
        n,caller,u,v,x,y=win[i]
        parts.append('in '+B(caller)+' between '+B(u)+' and '+B(v)+' at PS '+x+' / PC '+y)
    const=sorted(k for k in set(P[a]['constants'])&set(S[i]['constants']) if 20<=k<0xfffffff0 and sum(k in f['constants'] for f in S)<12)
    if const:parts.append('shared immediates '+', '.join(map(hex,const[:6])))
    if i in weak and i not in extra_sig:parts.append('possible port-specific replacement or stub')
    if a not in direct and tu(i):parts.append('TU inferred by stem and order')
    return ' | '.join(parts)
if __name__=='__main__':
    print(len(m),len(e),len(cb),c.Counter(map(level,m)))
    print('excluded',' '.join(B(i) for i in M if i not in m))
    print('single',[(i,B(i),evidence(i))for i in m if len(adj(i))<2 and not shared(i)])
    print('high',' '.join(B(i) for i in m if level(i)=='high'))
