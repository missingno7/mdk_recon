from sweep import *
rows=[]
for n in (54,52,53,42,47,77,80,40,43,46,50,51,55,61):
    for letter in 'qqqqqqqpxm':
        row=one('check',n,cwd(n,letter),alcmd,Path('src')/alcmd,'base-d2')
        rows.append(dict(row,folder=letter))
with (R/'repeat.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
