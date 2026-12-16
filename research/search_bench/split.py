"""dev.json for tuning and held.json for the final check: different functions, at least 14 choices each."""
import json, random
a, b = (json.load(open(f'build/search_bench/planted_24_{s}.json')) for s in (1, 2)); f = sorted({c[1] for c in a+b}); random.Random(7).shuffle(f); dev = set(f[:len(f)//2])
d, t = [c for c in a if c[1] in dev and len(c[7]) >= 14], [c for c in b if c[1] not in dev and len(c[7]) >= 14]
json.dump(d, open('build/search_bench/dev.json', 'w')); json.dump(t, open('build/search_bench/held.json', 'w')); print(len(d), 'tuning', len(t), 'held out; choices', sorted(len(c[7]) for c in d)[::8], 'names', sorted(c[5] for c in d)[::8])
