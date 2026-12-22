"""Run from any directory. Python 3.9+."""
import argparse
import tempfile
import time
import json
from review import packet, validate, record
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parent / 'skills'
styles = root / 'citations/references/csl'
parser = argparse.ArgumentParser()
parser.add_argument('task', choices=['check', 'fetch', 'verify', 'review', 'record', 'preview', 'word'])
parser.add_argument('paper', type=Path)
parser.add_argument('--style', choices=sorted(p.stem for p in styles.glob('*.csl')), default='vancouver')
args = parser.parse_args()
paper = args.paper.resolve()
if not paper.is_dir():
    parser.error('Paper directory missing')
draft = paper / 'draft.md'
bib = paper / 'references.bib'


def run(tool, *params, allowed=(0,)):
    script, = root.glob('*/scripts/' + tool + '.py')
    code = subprocess.run([sys.executable, str(script), *params], cwd=paper).returncode
    if code not in allowed:
        sys.exit(code)
    return code


def archive_report(name):
    path = paper / name
    if path.is_file():
        path.rename(paper / f'{name}.{time.time_ns()}.bak')


if args.task == 'check':
    run('word_count', draft)
    run('story_skeleton', draft, '--out', paper / 'story-skeleton.md')
    sys.exit(run('style_lint', draft, '--out', paper / 'style-report.md', allowed=(0, 1)))
elif args.task == 'fetch':
    ids = paper / 'ids.txt'
    if not ids.is_file():
        parser.error('Missing ids.txt')
    lines = list(dict.fromkeys(s.strip() for s in ids.read_text(encoding='utf-8-sig').splitlines() if s.strip()))
    if not lines or any(not re.fullmatch(r'[0-9]{1,9}|10\.[0-9]{4,9}/\S+', s) for s in lines):
        parser.error('Expected one bare PMID or DOI per line in ids.txt')
    run('fetch_bib', '--bib', bib, *lines)
elif args.task == 'verify':
    archive_report('verify-report.json')
    run('verify_refs', bib, '--out', paper / 'verify-report.md')
else:
    try:
        raw, refs = draft.read_bytes(), bib.read_bytes()
        if args.task == 'record':
            archive_report('citation-review.json')
            print(record(raw, refs, paper, json.loads((paper/'verdicts.json').read_text(encoding='utf-8-sig'))))
            sys.exit(0)
        if args.task == 'review':
            archive_report('citation-review.json')
            template = paper / 'review-request.json'
            template.write_text(json.dumps(packet(raw, refs), ensure_ascii=False, indent=2), encoding='utf-8')
            print('Send', template, 'to a separate reviewer. Save response as verdicts.json and run record.')
            sys.exit(0)
        preview = args.task == 'preview'
        if preview:
            raw = b'# UNVERIFIED DRAFT\n\n' + raw.decode('utf-8-sig').encode('utf-8')
        else:
            validate(raw, refs, paper)
        output = paper / (('preview-' if preview else 'final-') + args.style + '.docx')
        if output.exists():
            parser.error('Move the previous Word export first')
        with tempfile.TemporaryDirectory(dir=paper) as tmp:
            source, bibliography = Path(tmp)/'draft.md', Path(tmp)/'references.bib'
            source.write_bytes(raw)
            bibliography.write_bytes(refs)
            run('format_refs', source, bibliography, styles / (args.style + '.csl'), output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
