"""Token usage per Codex worker session (from ~/.codex/sessions rollouts).
usage: python research/efficiency/tokens.py name=session-id-prefix ...  -> CSV on stdout
Cost index: uncached input 1.0, cached input 0.1, output (incl. reasoning) 8.0 per token, times model weight
(astra 4.0, sol 1.0 per the owner's price ratio); a relative index, not a price."""
import glob, json, os, sys
W = {'gpt-6.3-astra': 4.0, 'gpt-6.2-sol': 1.0, 'gpt-6.1-sol': 1.0}
root = os.path.expanduser('~/.codex/sessions')
print('name,model,input,cached,output,cost_index')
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
    cost = ((inp - cached) + 0.1 * cached + 8 * out) * W.get(model, 1.0)
    print(f'{name},{model},{inp},{cached},{out},{cost:.0f}')
