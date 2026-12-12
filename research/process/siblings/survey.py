"""Read committed metadata only. From MDK root, python research/process/siblings/survey.py"""
import csv, subprocess, re
from pathlib import Path
out=Path('research/process/siblings')
scratch=Path('build/process/siblings')
def git(name,*args):
    return subprocess.check_output(['git','--no-optional-locks','-C',str(Path.cwd().parent/(name+'_recon')),*args],encoding='utf8',errors='replace')
def write(file,fields,rows):
    with file.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(fields.split())
        w.writerows(rows)
def pins():
    p=out/'projects.csv'
    if p.exists():
        return {r['project']:r['head'] for r in csv.DictReader(p.open())}
    return {d.name[:-6]:git(d.name[:-6],'rev-parse','--verify','HEAD').strip()
            for d in sorted(Path.cwd().parent.glob('*_recon')) if d!=Path.cwd() and (d/'.git').exists()}
if __name__=='__main__':
    scratch.mkdir(exist_ok=True,parents=True)
    stats=[]
    docs=[]
    rules_log=[]
    for n,h in pins().items():
        log=git(n,'log','--format=%h %cs %s',h).splitlines()
        (scratch/(n+'.log')).write_text('\n'.join(log),encoding='utf8')
        paths=git(n,'ls-tree','-r','--name-only',h).splitlines()
        candidates=[p for p in paths if not re.match(r'(?i)^(assets|refs|extracted|vendor|third.party|original|external)/',p)
           and re.search(r'(?i)(agents|claude|readme|lessons?|retros?|decisions?|status|histori|playbook|orchestrat|worker|failure|mistake|backlog|strategy|roadmap|budget|cost|efficien|throughput|productiv|parallel|campaign|scaling|progress|handoff|bind(ing)?s?|audit|verif|residu|dispatch|permut|trac(er|ing)|integrat|supervis|workflow|postmortem|model.route|queue|frontier|fleet|correction|accounting|causes|debt|convergence|sibling|anomal|prior.search|search.log|ledger|matching|next|reuse|closure|parked|lanes|lever|proof.level|acceptance|blocker|blocked|census|naming)',p.split('/')[-1]) and re.search(r'(?i)\.(md|txt|rst)$',p)]
        rules=[p for p in candidates if p.lower() in ('agents.md','claude.md')]
        changes=git(n,'log','--format=%h %cs %s',h,'--','AGENTS.md','CLAUDE.md').splitlines()
        (scratch/(n+'.rules')).write_text('\n'.join(changes),encoding='utf8')
        rules_log.extend((n,*line.split(' ',2)) for line in changes)
        docs.extend((n,p) for p in candidates)
        dates=sorted(l.split()[1] for l in log)
        stats.append((n,h,len(log),len(set(dates)),dates[0],dates[-1],len(changes),' '.join(rules),len(candidates)))
    write(out/'projects.csv','project head commits commit_dates first_date last_date rules_commits root_rules candidate_docs',sorted(stats,key=lambda r:-r[2]))
    write(out/'documents.csv','project path',docs)
    write(out/'rules.csv','project commit commit_date subject',rules_log)
