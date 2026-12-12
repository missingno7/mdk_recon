"""Token usage per Codex worker session (from ~/.codex/sessions rollouts).
usage: python research/efficiency/tokens.py name=session-id-prefix ...  -> CSV on stdout
Cost: USD-like units per 1M tokens (uncached input, cached input, output incl. reasoning).
terra: published API price (openai.com introducing-gpt-6-1-terra, 2026): 1 / 0.05 / 5.
sol: terra page says terra is 50% cheaper than 6.1 sol -> 2 / 0.10 / 10 (6.2 sol assumed equal).
astra: owner says 4x sol -> 8 / 0.40 / 40. luna: unknown, assumed 0.5x terra (calibrate).
Older rows in lanes.csv used a relative index (cached 0.1, output 8, astra weight 4, sol 1): index/1e6*2 ~ USD."""
import glob, json, os, sys
P = {'gpt-6.3-astra': (8, .4, 40), 'gpt-6.2-sol': (2, .1, 10), 'gpt-6.1-sol': (2, .1, 10),
     'gpt-6.1-terra': (1, .05, 5), 'gpt-6-luna': (.5, .025, 2.5)}
root = os.path.expanduser('~/.codex/sessions')
print('name,model,input,cached,output,usd')
for arg in sys.argv[1:]:
    name, sid = arg.split('=')
    f = glob.glob(f'{root}/**/*{sid}*.jsonl', recursive=True)[0]
    last = None; model = '?'
    for line in open(f, encoding='utf-8'):
        if '"token_count"' in line and '"total_token_usage"' in line:
            last = line
        if model == '?' and '"model"' in line:
            try:
                j = json.loads(line); p = j.get('payload', {})
                model = p.get('model') or model
            except Exception: pass
    u = json.loads(last)['payload']['info']['total_token_usage']
    inp, cached, out = u['input_tokens'], u['cached_input_tokens'], u['output_tokens']
    pi, pc, po = P.get(model, P['gpt-6.2-sol'])
    cost = ((inp - cached) * pi + cached * pc + out * po) / 1e6
    print(f'{name},{model},{inp},{cached},{out},{cost:.2f}')
