"""Reviewed candidate blocks, indexed as in anchors.csv. '-' leaves a hole.
A block is an inspection queue only. build.py tests individual edges and literals."""
from extract import *
M={}
def block(i,addrs):
    for j,k in enumerate(addrs.split(),i):
        if k!='-':
            assert j not in M and '004'+k not in M.values()
            M[j]='004'+k
block(8,'02b24')
block(18,'17480')
block(45,'174d0 17ee8 183f0')
block(54,'193d8')
block(60,'19c54 - 19cb0 - 19d00 19f78 1a11c 1a1ac 1a244 1a2d0 1a304 1ab2c 1accc 1afcc 1b0c0 1ba68 - 1bce4 - 1bf1c 1c22c 1c550 1d2c4')
block(88,'1d4d8 1e53c - 1e5a0 - - - 1e8f4 1eaa4 1eb10')
block(103,'240a0 240c4 24194 24224')
block(110,'645c8 - 646a4 65e34 66340')
block(125,'66368 66fd8 67068 - - 67384 678b0 - 67f7c 67fa4 687a4 68800 688d0 68954 689c8 68b64 68be0 68db8 694bc 69868 69e68 69efc 6a498 6a77c 6a840 6ac4c - 6bf40 6c3e4')
block(151,'6be98')
block(159,'09270 0934c')
block(162,'04b70')
block(164,'05138 05250 052d4 0564c 05900 05b44 05ea0 06004 06070 061d8 06434 06590 067b8 0690c 06b3c 06ccc')
block(180,'06e24 07048 07394')
block(187,'07e0c')
block(183,'0741c 075e4 07774 07974 - 07e2c')
block(202,'3a7e0 3a89c 3ab70 - - 3b65c 3bc20 3bd38 3c0f8 3c258 3c794 3c7dc 3ca00 3cb2c 3cc68 3cf9c 3cfe8 3d224 3d670 3d6d4 3d734 3d7bc 3d884 - 3d93c 3d96c 3d99c 3d9cc 3da80 3daf4 3deac 3e690 3e860 3e980 3ea84 3eb48 3ee98 3ef18 3efcc 3f18c 3f258 3f284 3fa0c 3ffd4 40074')
block(247,'6dd8c 6de70 6df5c 6dfe8 6e0d4 6e170')
block(255,'5da40 5da90 - - 5dbac - - 5dfac 5e2bc 5e430 5e448 5e74c 5e810 5ec18 5edf4 5ee40 5ee88 5ef08 5ef80 5f588 5f97c 5fa88 5fc38 5fc68 5fce0 5fd4c 5fec4 602c8 603d4 6046c 60518 605d0 60730 608b0 60968 60a6c 60d24 60f00 61024 611e4 612e0 614d0')
block(305,'40300 40384 405d0 40944 40a34 - 40bc8 5a184 5a1dc 5a434 5a7d4 5ae74 5b6c8 5c498 5c510 5c9a0 - - 5ca88 5cb04 5cb88 5cca8 5cdec 5cf60 - 5d594 5d6d4 5d770')
block(336,'30cf0 30fc8')
block(341,'21470 21680 21708 2178c')
block(349,'093e0 09674')
block(363,'616f0 - - - 61e88 62384 623c0 62608 6269c 62708 62eb4 62f24 63028 63174 634ac 635b0 6360c 638cc 63958 63a94 641ac 6428c')
block(386,'6c448 6c900 6ca38 6cb74 6cbfc - 6cce4 6ce78 6d0c0 - - 6d1e8 6d478 6d6b0 6d718')
block(402,'04080 040e0 04188 - 04374 044d4')
block(417,'0c694 0c7e8 0c828 0cbe0 0d014 - 0d560')
block(425,'144c0 14668 13a10 13a48 13a94 13ba0 13c24 13c80 13d14 13fa0 - 14070 140e4 14110 141bc 14210 1421c 14230 3a040')
block(447,'398f0 - 0a790 0a7cc 0a8cc 0a958 20830 20bd0 20cb0 20d88 2100c')
block(458,'210ac 21128')
block(461,'0dafc 0db48 0db94')
block(474,'39000 39058 39088 390bc 390ec 3911c 392a4 - 39454 39690')
block(491,'159d4 15620 - - - - - 15a20 15b30 15d8c - 15ff0 - 25400 25474')
block(509,'31b00 31ee0 31f1c 3200c 322a0 325b0 32818 328a4 32d40 32de0 33268 33538 3357c 335c0 3390c')
block(604,'0a2d0')
block(697,'03c38')
block(726,'02d04 02d5c 02d98 02db0 02ed8 02f08 02fd8')
block(738,'032a8 032e8')
block(849,'779b0 779e0 77ac4 77b30 77b44 77c34 77c84 - 77cf4')
block(882,'2c5f0')
block(918,'0ff78 0ff9c 10018 10874 10a84 10ae8 10b80 10c28 10cc0 1106c 114a4 - 11aa4 11e84 11ee8 123e8 12568 126ac 1275c 128fc 12a38 12af8 12f94 130ac 13158 133b8 13440')
block(951,'33b50 347b0 34838 34f64 350dc 351a0 35210 - 352ac 3596c 35a34 35b18 35c4c 3637c 36440 364bc 3650c 36668 366f4 36828')
block(971,'36b00')
F=sorted(J(PS/'functions.json'),key=lambda f:(f['overlay'],f['address']))
S=J(X/'ps1_features.json')
A=list(csv.DictReader(open(X/'anchors.csv')))
P=J(X/'pc_features.json')
C={r['va']:r for r in J(Path('config/functions.json'))['functions']}
G=J(PS/'globals.json')
B=lambda i:F[i]['name'].split('__F')[0]
U=lambda i:F[i]['source_file'].split(chr(92))[-1].split('.')[0]
V=lambda f:[t for _,t in f['calls']]
R=lambda f:[t for _,t,*_ in f['refs']]
def shared(i):
    return {s for _,s in S[i]['strings']}&{s for _,s in P[M[i]]['strings']}
def edges(m):
    return {(i,j) for i,a in m.items() for j,b in m.items() if i!=j and b in V(P[a]) and A[j]['disc'] in V(S[i])}
if __name__=='__main__':
    e=edges(M)
    print(len(M),len(e))
    for i,a in M.items():
        n={x for p in e if i in p for x in p if x!=i}
        if len(n)<2 and not shared(i):print(i,B(i),a[3:],' '.join(B(j) for j in n))
    print('shared',[(i,B(i)) for i in M if shared(i)])
