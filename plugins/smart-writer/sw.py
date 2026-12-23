"""Run from any directory. Python 3.11+."""
import argparse
import tempfile
import time
import json
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parent / 'skills'
sys.path.insert(0, str(root / 'citations/scripts'))
from format_refs import YAML_RE
from review import packet, validate, record
from workflow import check_locks

styles = root / 'citations/references/csl'
parser = argparse.ArgumentParser()
parser.add_argument('task', choices=['auto', 'check', 'fetch', 'verify', 'review', 'record', 'preview', 'word'])
parser.add_argument('paper', type=Path)
parser.add_argument('--style', choices=sorted(p.stem for p in styles.glob('*.csl')), default='vancouver')
parser.add_argument('--limit', type=int)
parser.add_argument('--abstract-limit', type=int)
parser.add_argument('--section')
parser.add_argument('--pandoc', help='Explicit executable for Word export')
parser.add_argument('--minimum',type=int,default=0,help='Minimum body length in auto mode')
parser.add_argument('--all-styles',action='store_true',help='Export all four citation styles in auto mode')
parser.add_argument('--papers',type=int,default=30,help='PubMed search result cap for auto with query.txt')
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


if args.task == 'auto':
    from automatic import main
    try:
        selected=sorted(p.stem for p in styles.glob('*.csl')) if args.all_styles else [args.style]
        main(paper,args.minimum,selected,args.limit,args.papers)
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as error:
        parser.error(str(error))
elif args.task == 'check':
    section = ['--section', args.section] if args.section else []
    limits = []
    for flag, n in [('--limit',args.limit), ('--abstract-limit',args.abstract_limit)]:
        if n is not None:
            limits.extend([flag,str(n)])
    over = run('word_count', draft, *section, *limits, allowed=(0, 1))
    run('story_skeleton', draft, *section, '--out', paper / 'story-skeleton.md')
    flags = run('style_lint', draft, *section, '--out', paper / 'style-report.md', allowed=(0, 1))
    sys.exit(over or flags)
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
    archive_report('verify-report.md')
    run('verify_refs', bib, '--out', paper / 'verify-report.md')
else:
    try:
        preview = args.task == 'preview'
        raw = draft.read_bytes()
        refs = b'' if preview and not bib.exists() else bib.read_bytes()
        if not preview:
            check_locks(paper, raw.decode('utf-8-sig'))
        if args.task == 'record':
            archive_report('citation-review.json')
            print(record(raw, refs, paper, json.loads((paper/'verdicts.json').read_text(encoding='utf-8-sig'))))
            sys.exit(0)
        if args.task == 'review':
            archive_report('citation-review.json')
            archive_report('verdicts.json')
            template = paper / 'review-request.json'
            template.write_text(json.dumps(packet(raw, refs), ensure_ascii=False, indent=2), encoding='utf-8')
            print('Send', template, 'to a separate reviewer. Save response as verdicts.json and run record.')
            sys.exit(0)
        if preview:
            text = raw.decode('utf-8-sig')
            header = YAML_RE.match(text)
            pos = header.end() if header else 0
            raw = (text[:pos] + '\n# UNVERIFIED DRAFT\n\n' + text[pos:]).encode('utf-8')
        else:
            validate(raw, refs, paper)
        output = paper / (('preview-' if preview else 'final-') + args.style + '.docx')
        if output.exists():
            parser.error('Move the previous Word export first')
        with tempfile.TemporaryDirectory(dir=paper) as tmp:
            source, bibliography = Path(tmp)/'draft.md', Path(tmp)/'references.bib'
            source.write_bytes(raw)
            bibliography.write_bytes(refs)
            result = Path(tmp)/'result.docx'
            options = ['--pandoc', args.pandoc] if args.pandoc else []
            run('format_refs', source, bibliography, styles / (args.style + '.csl'), result, *options)
            if not preview:
                if draft.read_bytes() != raw or bib.read_bytes() != refs:
                    raise ValueError('Inputs changed during export')
                check_locks(paper)
                validate(raw, refs, paper)
            result.replace(output)
            print('Saved', output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
