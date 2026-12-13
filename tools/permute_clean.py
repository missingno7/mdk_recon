"""Prune recognized scratch only. Never follow links or remove a run's evidence."""
import json
from pathlib import Path
import re
import shutil
import stat

from common import BUILD


def linked(path):
    return path.is_symlink() or bool(getattr(path.lstat(),'st_file_attributes',0) &
                                     getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0))


def clean_runs(root):
    root=Path(root).resolve(strict=True)
    base=BUILD.resolve()
    if not root.is_dir() or root==base or not root.is_relative_to(base) or root.is_relative_to(base/'perm5'):
        raise ValueError('select a stale permuter directory below build, excluding perm5')
    removed=0

    def prune(path):
        nonlocal removed
        if linked(path) or not path.resolve().is_relative_to(root):
            raise ValueError('unsafe scratch path '+str(path))
        if path.is_dir():
            for child in path.rglob('*'):
                if linked(child):
                    raise ValueError('linked scratch entry '+str(child))
            shutil.rmtree(path)
        else:
            path.unlink()
        removed+=1

    def visit(folder,known=False):
        files={p.name:p for p in folder.iterdir() if not linked(p)}
        run=known
        for filename in ('summary.json','queue.json'):
            if filename not in files:
                continue
            try:
                data=json.loads(files[filename].read_bytes())
            except (ValueError,OSError):
                continue
            if not isinstance(data,dict):
                continue
            if {'argv','target','baseline','counts'}<=data.keys() or data.get('permuter')==3:
                run=True
            if {'workers','load','results'}<=data.keys() and isinstance(data['results'],list):
                run=all(isinstance(r,dict) and {'target','tu','directory'}<=r.keys() for r in data['results'])
        for name,path in files.items():
            if path.is_dir():
                if run and re.fullmatch(r'base|pp|[0-7]|w+(?:pp|[0-7])',name):
                    prune(path)
                elif run and name=='cc':
                    for child in path.iterdir():
                        if re.fullmatch('[pc][a-z0-9_]{8}',child.name) and child.is_dir():
                            prune(child)
                    if not any(path.iterdir()):
                        path.rmdir()
                elif run and re.fullmatch(r'review|confirm\d+',name):
                    for child in path.iterdir():
                        if child.is_file() and child.suffix.lower() in ('.h','.c','.obj','.i'):
                            prune(child)
                    if not any(path.iterdir()):
                        path.rmdir()
                else:
                    visit(path,run and bool(re.fullmatch(r'q\d{3,}',name)))
            elif run and name in ('diffs.jsonl','peers.json'):
                prune(path)
            elif run and name=='effects.jsonl' and 'trials.jsonl' in files:
                prune(path)
    visit(root)
    return removed
