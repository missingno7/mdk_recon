"""Test incremental edits when each handler already has private storage."""
import csv
import re
from measure import scan
from skeleton import OUT, cc, source


def trial(size, repeat, pos, prefix='d', flags=None):
    stem = f'{prefix}{size}x{repeat}p{pos}'
    if flags is None:
        flags = [x for x in cc.profile('base')['flags'] if x != '-oaxt'] + ['-od']
    lines = ['extern void sample(float *, int);']
    for line in source(size, repeat):
        label = re.match(r'\s+case (\d+):', line)
        if label:
            n = int(label[1])
            lines.append(line + ' {')
            lines.append('            float pt[3];')
            if n == pos:
                lines.append('            float more[3]; sample(more,*p++); a->v[1]=more[2];')
            lines.append('            sample(pt,*p++); a->v[0]=pt[0];')
        elif line.strip() == 'break;':
            lines.append(line + ' }')
        else:
            lines.append(line)
    path = OUT/(stem+'.c')
    path.write_text('\n'.join(lines)+'\n')
    rc, log = cc.compile_one(path, OUT/(stem+'.obj'), flags, as_name='main/scale.c')
    if rc:
        raise RuntimeError(log)
    return scan(stem)


def main(prefix='d',flags=None,outfile='homes.csv'):
    with open('research/vm/'+outfile,'w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow('n,repeat,edited,others,frame_before,frame_after,operands_changed,ignoring_homes_changed,first_changed,last_changed'.split(','))
        for size, repeat in [(32, 1), (253, 5)]:
            _, left, frame = trial(size, repeat, 0, prefix, flags)
            for pos in (1, size//2, size):
                _, right, newframe = trial(size, repeat, pos, prefix, flags)
                def changes(idx):
                    return sorted(i for i in left if i != pos and
                                  [r[idx] for r in left[i]] != [r[idx] for r in right[i]])
                shifted = changes(1)
                row = [size, repeat, pos, size-1, frame, newframe, len(shifted), len(changes(2)),
                       min(shifted,default=''), max(shifted,default='')]
                writer.writerow(row)
                print(row, flush=True)

if __name__ == '__main__':
    main()

