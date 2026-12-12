"""Candidate identities only. No updates to project state."""
import sys
from pathlib import Path
from collections import Counter, defaultdict
from math import log
import json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from features import inputs, readcsv, OUT, table, sha

# Reviewed changes of subject in printed Mac order. A label denotes a proposed PC
# counterpart, not a recovered object name. '-' deliberately leaves the run unassigned.
RUNS = """
0 - 4 main 6 - 7 main 8 - 9 traverse 63 stream 89 streamer 98 input 101 endlev 115 keys 122 -
124 message 127 debug 135 memblock 144 mem 149 timer 159 pause 162 mdkinit
166 loading 169 stats 184 muse5 197 strikean 199 fan 215 strmatch 216 main
217 - 218 tr_alcmd 244 tr_pick 258 tr_damp 291 tr_alien 341 tr_alops
380 tr_bull 405 findhit 407 control 413 chunks 442 allocenm 448 setupob
450 derivs 453 interbsp 459 ray_test 460 cyl_coll 467 trig 472 loadbsp
473 readcfg 476 - 477 bni 486 strmatch 487 mdkfopen 502 - 507 readbin
513 loadmto 520 options 537 optutil 550 soundset 568 - 570 3d_sound
600 winsound 610 loadmats 622 sprite_draw 624 drawobj 637 - 638 drawbsp 652 draw_tri
655 - 656 hud 663 flic 674 gf_text 688 col_lut 696 - 719 - 721 gfx_rect
725 gfx_fade 733 - 737 fall_3d 765 abortcon 771 finish 779 optdispl
784 opthelp 788 optkey 793 optmenu 797 optmouse 805 optsound 812 blit_scale
814 xform3d 827 - 831 password 835 - 836 - 849 optsave 854 optload
857 savegame 881 cdcheck 883 optperf
"""
# Only allow reviewed or exact spelling anchors in non-monotone families.
UNORDERED = {'winsound','main','strmatch'}
# Independently inspected pairs. Mac indexes are zero based. Only use in the
# production pass. The ablation has no explicit pairs, including these.
REVIEW = {
    '00477248': (771,'both set mode 8, store 1 and store logical negation of the argument'),
    '00401cb8': (5,'central loop dispatches menus, traversal, stats, stream and fall'),
    '0040272c': (4,'startup/shutdown around event_loop, PC WinMain candidate, role only'),
    '00402a84': (7,'error exit with sound/keyboard/debug teardown, role only'),
    '00401464': (622,'draw_damp calls this wrapper, two calls to draw_anim'),
    '004014c8': (623,'shared sprite helper in wrapper, pickup and bullet display'),
    '0040e770': (653,'shared triangle callers and repeated xform_pt3D2D calls'),
    '0040f698': (654,'Draw3DLine and draw_trilist, calls xform_pt3D2D'),
    '0046e2e0': (826,'test +8, zero +12/+16 else indirect projection call'),
    '00424e7c': (147,'MemFree wrapper before MemAllocMsg on PC, after on Mac'),
    '0043a0d8': (486,'bounded byte compare in verify_copy_levelx, PC folds case, Mac differs'),
    '0046ef78': (600,'SOUND_Init backend, role only'),
    '0046ef9c': (601,'SOUND_UnInit backend, role only'),
    '0046efcc': (609,'volume backend, role only'),
    '0046f018': (608,'frequency backend, Mac stub, role only'),
    '0046f408': (607,'sample disposal backend, role only'),
    '004211b8': (99,'startup calls keyboard and joystick setup in sequence'),
    '00421130': (98,'second call from input_init, joystick backend differs'),
    '00421920': (116,'first call from input_init, before keyboard teardown function'),
    '0042196c': (117,'called in both normal and error teardown, Mac stub'),
    '00421990': (118,'traversal_init calls this before gameplay, Mac stub'),
    '0040a35c': (129,'startup next to debug teardown, Mac stub'),
    '0040a370': (130,'both teardown paths, Mac stub'),
    '0043a4ac': (154,'first of two timer stubs around font initialization'),
    '0043a4b4': (155,'second timer stub after font initialization'),
    '0043a58c': (158,'traversal_action timer display slot, Mac stub'),
    '0041738c': (731,'flash called by tcmd_alien, Mac stub'),
    '0042e654': (474,'startup config read before memblock_init, between default and write'),
    '004235c0': (487,'path helper called by event_loop and PC save/load code'),
    '00423f24': (501,'last file helper at shutdown, shared caller MDK_Main'),
    '00425ab4': (782,'event_loop brightness control between display teardown and action'),
}
# Avoid elevating weak port-specific roles and indistinguishable no-op stubs.
CAP_MED = {4,7,98,116,117,129,130,154,155,158,408,474,486,487,501,600,601,607,608,609,731,812}
CAP_LOW = {118,158,608,731,812}
rows,mac,tus,pc,ps,sym,db = inputs()
names = [r[3] for r in rows]
tokens = RUNS.split()
bounds = [(int(i),t) for i,t in zip(tokens[::2],tokens[1::2])]+[(len(rows),'-')]
units = {t['tu_name']:t for t in readcsv('research/tumap/tus.csv')}
P,M = defaultdict(list),defaultdict(list)
for i,t in enumerate(tus):
    P[t].append(i)
for (lo,t),(hi,_) in zip(bounds,bounds[1:]):
    assert lo<hi and (t=='-' or t in units)
    M[t].extend(range(lo,hi))
psfiles = defaultdict(set)
for mangled,files in sym.items():
    psfiles[mangled.partition('__F')[0]].update(files)


def freq(d):
    return Counter(x for group in d.values() for x in group)


psf,msf,pff,mff = map(freq,(pc.strings,mac.strings,pc.floats,mac.floats))


def spell(i,j):
    return i in ps and ps[i]['c_name']==names[j]


def exact_db(i,j):
    return any(n==names[j] for n,_ in db[i])


def anchors():
    a = {}
    for i,t in enumerate(tus):
        for j in M[t]:
            if spell(i,j) or exact_db(i,j):
                assert i not in a and j not in a.values()
                a[i] = j
    ix = {v:k for k,v in pc.addr.items()}
    for va,(j,_) in REVIEW.items():
        i = ix[va]
        if a.get(i)==j:
            continue
        assert i not in a and j not in a.values() and j in M[tus[i]]
        a[i]=j
    return a


def features(i,j,links):
    strings = sorted(pc.strings[i]&mac.strings[j],key=lambda s:(psf[s]*msf[s],s))
    floats = sorted((x for x in pc.floats[i]&mac.floats[j] if max(pff[x],mff[x])<=18),
                    key=lambda x:(pff[x]*mff[x],x))
    def common(a,b):
        return sorted({links[x] for x in a if x!=i and x in links and links[x]!=j}&set(b))
    up = common(pc.parents[i],mac.parents[j])
    down = common(pc.calls[i],mac.calls[j])
    calls = len(pc.calls[i]),len(mac.calls[j])
    ratio = (pc.size[i]+16)*1.24/(mac.size[j]+16)
    cost = abs(log(ratio))*3.5+abs(log((calls[0]+1)/(calls[1]+1)))*1.5
    support = (sum(10 if psf[x]==msf[x]==1 else 3 for x in strings)
             + sum(4 if max(pff[x],mff[x])<=3 else 1.5 for x in floats)
             + 3.8*len(up)+4*len(down))
    return support+1.65-cost,strings,floats,up,down,support


def align(pp,mm,weights):
    # Maximum weight increasing subsequence, free unmatched functions on either side.
    score = [[0]*(len(mm)+1) for _ in range(len(pp)+1)]
    for x,i in enumerate(pp,1):
        for y,j in enumerate(mm,1):
            score[x][y] = max(score[x-1][y],score[x][y-1],score[x-1][y-1]+weights[i,j])
    x,y = len(pp),len(mm)
    result = {}
    while x and y:
        if score[x][y]==score[x-1][y]:
            x -= 1
        elif score[x][y]==score[x][y-1]:
            y -= 1
        else:
            result[pp[x-1]] = mm[y-1]
            x -= 1
            y -= 1
    return result


def solve(seeds):
    links = dict(seeds)
    for _ in range(10):
        pairs = dict(seeds)
        reliable = dict(seeds)
        for t,mm in M.items():
            if t=='-' or t in UNORDERED:
                continue
            pp = P[t]
            if t=='mem' and seeds:
                # The two releases reverse LevelFree and MemAllocMsg.
                mm = [144,145,147,146,148]
            weights = {}
            for i in pp:
                for j in mm:
                    weights[i,j] = features(i,j,links)[0] + (10000 if seeds.get(i)==j else 0)
            out = align(pp,mm,weights)
            assert all(i not in seeds or out.get(i)==seeds[i] for i in pp)
            pairs.update(out)
            for i,j in out.items():
                score,st,fp,up,down,support = features(i,j,links)
                if score>=3 and support>=3.8:
                    reliable[i]=j
        if reliable==links:
            break
        links = reliable
    return pairs,links


def grade(i,j,pairs,links,seeds):
    t = tus[i]
    score,st,fp,up,down,support = features(i,j,links)
    a,b = P[t].index(i),M[t].index(j)
    pslevel = ps[i]['confidence'] if i in ps and spell(i,j) and seeds.get(i)==j else ''
    known = seeds.get(i)==j
    rare = [s for s in st if psf[s]==msf[s]==1]
    near = []
    for k in P[t]:
        if k!=i and k in links and abs(k-i)<=4 and (links[k]-j)==(k-i):
            near.append(k)
    bracket = any(k<i for k in near) and any(k>i for k in near)
    same = len(P[t])==len(M[t]) and a==b and len(P[t])>=3
    ratio = pc.size[i]/mac.size[j]
    compatible = .43<=ratio<=1.48
    edges = len(up)+len(down)
    if (len(rare)>=2 or (rare and (edges or known or bracket or (compatible and len(rare[0])>=12)))
            or (pslevel in ('high','medium') and (edges or fp or bracket or same))
            or (edges>=3 and (compatible or bracket or same))
            or (edges>=2 and (known or bracket or (same and compatible) or fp))):
        level = 'high'
    elif (rare or known or edges>=2 or (edges and (compatible or bracket or same))
          or (fp and (near or compatible)) or (compatible and (bracket or (same and len(near)>=2)))):
        level = 'medium'
    elif ((compatible and (near or same or fp)) or (edges and score>0)):
        level = 'low'
    else:
        return None
    facts = [f'Mac +{mac.addr[j]}',f'{t} PC {a+1}/{len(P[t])} Mac {b+1}/{len(M[t])}',
             f'bytes PC/Mac {pc.size[i]}/{mac.size[j]}',f'calls {len(pc.calls[i])}/{len(mac.calls[j])}']
    if seeds and pc.addr[i] in REVIEW:
        facts.append(REVIEW[pc.addr[i]][1])
    if pslevel:
        facts.append(f"PS1 {pslevel} {ps[i]['ps1_file'].split(chr(92))[-1]} {ps[i]['ps1_lines']}")
    if known and exact_db(i,j):
        facts.append('same DB name')
    if st:
        facts.append('strings '+repr(st[:4]))
    if fp:
        facts.append('FP '+', '.join(fp[:6]))
    for label,idx in [('called by',up),('calls',down)]:
        if idx:
            facts.append(label+' '+', '.join(names[x] for x in idx[:5]))
    if near and t not in UNORDERED and t!='mem':
        facts.append('same spacing to '+', '.join(names[links[k]] for k in sorted(near,key=lambda k:abs(i-k))[:2]))
    if not known and not (edges or st or fp):
        facts.append('order/shape only')
    if seeds and j in (771,826):
        level = 'high'
    if j in CAP_LOW:
        level = 'low'
    elif level=='high' and (j in CAP_MED or (not known and not rare and (ratio<.32 or ratio>3.2))):
        level = 'medium'
    if min(pc.size[i],mac.size[j])<=8:
        facts.append('tiny body, possible stub')
    return level,' | '.join(facts)


def result(seeds):
    pairs,links = solve(seeds)
    out = {}
    for i,j in sorted(pairs.items()):
        g = grade(i,j,pairs,links,seeds)
        if g:
            out[i]=(j,*g)
    return out


if __name__=='__main__':
    a = anchors()
    out = result(a)
    print('anchors',len(a),'mapped',Counter(x[1] for x in out.values()))
    print('omitted PS',[(tus[i],ps[i]['c_name'],names[out[i][0]] if i in out else '-') for i in ps if i not in a])
