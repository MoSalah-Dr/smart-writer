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
    for path, data in files.items():
        if path.is_symlink() or (path.exists() and path.read_bytes() != data):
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
        elif not path.exists():
            with path.open('xb') as file:
                file.write(data)
    print('Removed' if args.remove else 'Installed', len(files), 'Smart Writer agents in', dest)


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
