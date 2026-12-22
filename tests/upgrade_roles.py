"""Check migration from the last published TOML files in an isolated home."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = '5cc249a3ac314e5f27052d34f4331f6cf60fc0ae'
STAMP = b'# Managed by smart-writer/install.py\n'
with tempfile.TemporaryDirectory() as tmp:
    dest = Path(tmp)/'agents'
    dest.mkdir()
    files = sorted(Path('plugins/smart-writer/agents').glob('sw_*.toml'))
    assert len(files) == 5
    for path in files:
        original = subprocess.check_output(['git','show',BASE+':'+path.as_posix()])
        (dest/path.name).write_bytes(STAMP+original)
    invocation = [sys.executable,'install.py','--agents-only']
    env = dict(os.environ,CODEX_HOME=tmp)
    subprocess.run(invocation,env=env,check=True)
    for path in files:
        assert (dest/path.name).read_bytes() == STAMP+path.read_bytes()
    custom = dest/'sw_writer.toml'
    edited = custom.read_bytes()+b'# custom\n'
    custom.write_bytes(edited)
    result = subprocess.run(invocation,env=env,capture_output=True)
    assert result.returncode and b'Existing role differs' in result.stderr
    assert custom.read_bytes() == edited
    print('All five roles upgraded and custom edits protected.')
