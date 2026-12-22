"""Install the local marketplace, plugin, and five standalone Codex roles."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PLUGIN = ROOT / 'plugins' / 'smart-writer'
ID = 'smart-writer@smart-writer'
STAMP = b'# Managed by smart-writer/install.py\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, help='Limit agent registration to this trusted project')
    parser.add_argument('--agents-only', action='store_true', help='Skip plugin installation')
    parser.add_argument('--remove', action='store_true', help='Remove managed roles and plugin')
    args = parser.parse_args()
    home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
    dest = (args.project.resolve() / '.codex' if args.project else home) / 'agents'
    files = {dest / p.name: STAMP + p.read_bytes() for p in sorted((PLUGIN/'agents').glob('sw_*.toml'))}
    if len(files) != 5:
        parser.error('Expected five Smart Writer agents')
    upgrades = set()
    for path, data in files.items():
        if path.is_symlink():
            parser.error(f'Refusing to replace a symbolic link: {path}')
        if not path.exists():
            continue
        existing = path.read_bytes()
        if existing == data:
            continue
        # fc1211d installed precisely the same managed roles without model pins.
        old = b''.join(line for line in data.splitlines(keepends=True)
                       if not line.startswith((b'model = ', b'model_reasoning_effort = ')))
        # Match the exact two previously distributed Astra profiles from 32bca3c.
        previous = data
        if path.stem in ('sw_writer', 'sw_reviewer'):
            previous = data.replace(b'model = "gpt-6.3-astra"', b'model = "gpt-6.2-astra"', 1)
            if path.stem == 'sw_reviewer':
                previous = previous.replace(b'model_reasoning_effort = "high"',
                                            b'model_reasoning_effort = "xhigh"', 1)
        if existing in (old, previous):
            upgrades.add(path)
        else:
            parser.error(f'Existing role differs. Back it up and move it first: {path}')
    if not args.agents_only:
        cli = shutil.which('codex')
        if not cli:
            parser.error('Install the current Codex CLI first')
        def plugin(*params):
            subprocess.run([cli, 'plugin', *params], check=True)
        if args.remove:
            plugin('remove', ID)
            plugin('marketplace', 'remove', 'smart-writer')
        else:
            plugin('marketplace', 'add', str(ROOT))
            plugin('add', ID)
    if not args.remove:
        dest.mkdir(parents=True, exist_ok=True)
    for path, data in files.items():
        if args.remove:
            path.unlink(missing_ok=True)
        elif path in upgrades:
            pending = path.with_suffix('.toml.upgrade')
            with pending.open('xb') as file:
                file.write(data)
            pending.replace(path)
        elif not path.exists():
            with path.open('xb') as file:
                file.write(data)
    print('Removed' if args.remove else 'Installed', len(files), 'Smart Writer agents in', dest)


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
