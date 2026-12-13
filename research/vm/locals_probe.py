"""Hold table length fixed. Introduce a real case-local via a new address-taking operation."""
import csv
from measure import scan
from skeleton import OUT, cc


def run():
    flags = [x for x in cc.profile('base')['flags'] if x != '-oaxt'] + ['-od']
    for repeat, size in [(1, 32), (5, 253)]:
        stem = f'd{size}x{repeat}'
        original = (OUT/(stem+'.c')).read_text()
        a, left, frame = scan(stem)
        for pos in (1, size//2, size):
            changed = 'extern void sample(float *, int);\n' + original.replace(
                f'case {pos}:', f'case {pos}:\n            {{ float pt[3]; sample(pt, *p++); a->v[0] = pt[0]; }}')
            name = stem+'l'+str(pos)
            src = OUT/(name+'.c')
            src.write_text(changed)
            rc, log = cc.compile_one(src, OUT/(name+'.obj'), flags, as_name='main/scale.c')
            if rc:
                raise RuntimeError(log)
            b, right, newframe = scan(name)
            others = left.keys()-{pos}
            def count(index):
                return sum([x[index] for x in left[i]] != [x[index] for x in right[i]] for i in others)
            yield [stem, pos, len(others), frame, newframe, count(0), count(1), count(2)]


if __name__ == '__main__':
    with open('research/vm/locals.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow('stem,edited,others,frame_before,frame_after,encoded_changed,operands_changed,ignoring_homes_changed'.split(','))
        writer.writerows(run())
