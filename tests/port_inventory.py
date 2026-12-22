"""Compare all tracked upstream paths with the actual plugin. Run from a Git checkout."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tomllib

REPO = Path(__file__).resolve().parents[1]
PLUGIN = Path('plugins/smart-writer')
BASE = 'ce27ef8912abd46fe6e82e7d64e4b57ec8236417'


def git(*args):
    return subprocess.check_output(['git',*args],cwd=REPO)


def target(path):
    if path == '.claude-plugin/marketplace.json':
        return Path('.agents/plugins/marketplace.json')
    if path == '.claude-plugin/plugin.json':
        return PLUGIN/'plugin.json'
    if path == 'commands/new-paper.md':
        return PLUGIN/'skills/new-paper/SKILL.md'
    if path.startswith('agents/'):
        return PLUGIN/'agents'/('sw_'+Path(path).stem.replace('-','_')+'.toml')
    if path.startswith(('skills/', 'hooks/', 'assets/', 'workflows/')):
        return PLUGIN/path
    return Path(path)


def compare(ref):
    original = git('ls-tree','-r','--name-only',ref).decode().splitlines()
    rows = []
    for path in original:
        source = git('show',f'{ref}:{path}')
        dest = target(path)
        new = (REPO/dest).read_bytes().replace(b'\r\n', b'\n') if dest.suffix!='.png' else (REPO/dest).read_bytes()
        if path.startswith('agents/'):
            profile = tomllib.loads(new.decode())
            assert profile['name'] == dest.stem
            assert profile['model'] and profile['model_reasoning_effort']
        if path.startswith(('agents/', 'commands/', 'workflows/')) or path.endswith('SKILL.md'):
            old = source.decode().replace('Step 6: Write review.md','Step 6: Return review.md')
            headings = re.findall('^##+ .+$', old, re.M)
            lost = [h for h in headings if h not in new.decode()]
            assert not lost, (path,lost)
        if path.startswith('skills/') and path.endswith('.py'):
            flags = set(re.findall(rb'["\x27](--[a-z][a-z-]+)["\x27]',source))
            assert all(flag in new for flag in flags),path
        if path == 'hooks/hooks.json':
            assert set(json.loads(new)['hooks']) == set(json.loads(source)['hooks']) | {'PreToolUse'}
        if path.endswith(('.csl','.png')) or path in ('LICENSE','THIRD_PARTY_NOTICES.md'):
            assert new == source,path
        if path.startswith('skills/academic-writing/references/'):
            assert new == source.replace(b'agents/writer.md',b'agents/sw_writer.toml'),path
        rows.append((path,dest.as_posix(),'identical' if new==source else 'adapted'))
    assert len({row[1] for row in rows}) == len(original)
    return rows


if __name__ == '__main__':
    ref = sys.argv[1] if len(sys.argv)>1 else BASE
    rows = compare(ref)
    for source,target_path,status in rows:
        print(f'| `{source}` | `{target_path}` | {status} |')
    print(f'\n{len(rows)} tracked paths checked, {sum(r[2]=="identical" for r in rows)} unchanged.')
