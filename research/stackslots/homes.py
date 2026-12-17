import json,sys
t=json.load(open(sys.argv[1])); fr=int(sys.argv[2])
p=[p for p in t['passes'] if p['frame']==fr][0]
for n in sorted(p['after'],key=lambda n:-((n['loc']+2**31)%2**32-2**31)):
  l=(n['loc']+2**31)%2**32-2**31
  if n['loc']!=2147483647: print(hex(-l),hex(0x14-l),n['id'],'sz',n['size'],'use',n['usage'],'fl',n['flags'],'blk',n['block'],'refs',n['refs'],'sym',n['sym'])
