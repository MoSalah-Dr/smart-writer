"""Local state for the Smart Writer orchestrator. No model or network access."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import sys
import time

TEMPLATE = '---\ntitle: ""\n---\n\n' + '\n\n'.join(
    '# ' + title for title in ('Introduction', 'Methods', 'Results', 'Discussion', 'References')
) + '\n'
MARK = re.compile(r'^[ \t]*⚠️?\s*(?:NEEDS-CITATION|DISPUTED)\b.*$', re.M)
HEADING = re.compile(r'^(#{1,6})[ \t]+(.+?)\s*$')
AUDIT_INPUTS = ('draft.md', 'notes.md', 'references.bib', 'citation-log.md', 'study-ledger.md',
                'story-spine.md', 'section-plan.md', 'sources-seen.md', 'changes-for-approval.md',
                'draft.previous.md', 'style-report.md', 'verify-report.md', 'story-skeleton.md')


def initialize(paper):
    paper.mkdir(exist_ok=True, parents=True)
    for name, text in [('draft.md', TEMPLATE), ('notes.md', '')]:
        try:
            with (paper / name).open('x', encoding='utf-8') as file:
                file.write(text)
        except FileExistsError:
            if not (paper / name).is_file():
                raise


def mode(section, notes, override=None, plan_size=None):
    section = section.strip().casefold()
    if section == 'abstract' or plan_size == 1:
        return 'section'
    if override:
        return override
    lines = re.findall(r'^[ \t]*drafting:[ \t]*section[ \t]*[—–-][ \t]*(.+)$', notes, re.I | re.M)
    whole = {s.strip().casefold() for s in lines[-1].split(',')} if lines else set()
    return 'section' if section in whole or 'all' in whole else 'paragraph'


def state_path(paper, name):
    folder = paper / '.smart-writer'
    if folder.is_symlink() or (folder / name).is_symlink():
        raise ValueError('State must stay inside the paper directory')
    return folder / name


def write_state(path, data):
    path.parent.mkdir(exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', encoding='utf-8', delete=False) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(f.name, path)


def approval_digest(paper):
    manifest = {}
    for name in (*AUDIT_INPUTS, 'review.md', 'citation-review.md', 'verify-report.json',
                 'review-request.json', 'citation-review.json', 'verdicts.json', '.smart-writer/approved.json'):
        path = paper / name
        manifest[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
    reports = paper / 'paragraph-reports'
    if reports.is_dir() and not reports.is_symlink():
        for report in sorted(reports.glob('*.md')):
            if report.is_file() and not report.is_symlink():
                manifest[str(report.relative_to(paper))] = hashlib.sha256(report.read_bytes()).hexdigest()
    return hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()


def audit_digest(paper):
    """Detect lasting changes anywhere under the paper, including new and hidden paths."""
    manifest = {}
    def visit(folder):
        for path in folder.iterdir():
            relative = path.relative_to(paper).as_posix()
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                raise ValueError(f'Cannot audit linked inputs. Use a self-contained copy: {relative}')
            if stat.S_ISDIR(info.st_mode):
                manifest[relative] = ('dir', info.st_mode)
                visit(path)
            elif stat.S_ISREG(info.st_mode):
                with path.open('rb') as handle:
                    digest = hashlib.file_digest(handle, 'sha256').hexdigest()
                manifest[relative] = ('file', info.st_mode, digest)
            else:
                raise ValueError(f'Unsupported audit input: {relative}')
    visit(paper)
    return hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()


def section_lines(text, title):
    lines = text.splitlines()
    start = end = level = None
    fence = None
    for index, line in enumerate(lines):
        if fence:
            if re.fullmatch(r' {0,3}' + re.escape(fence[0]) + '{' + str(len(fence)) + r',}\s*', line):
                fence = None
            continue
        opened = re.match(r' {0,3}(`{3,}|~{3,})', line)
        if opened:
            fence = opened[1]
            continue
        match = HEADING.fullmatch(line)
        if not match:
            continue
        if level and end is None and len(match[1]) <= level:
            end = index
        if match[2].strip().casefold() == title.casefold().strip():
            if start is not None:
                raise ValueError('Ambiguous section heading: ' + title)
            start, level = index + 1, len(match[1])
    if start is None:
        raise ValueError('Section missing: ' + title)
    return start, lines[start:end]


def wording(text):
    # Marker insertion may split an approved paragraph. Preserve case, punctuation and citations.
    return ' '.join(MARK.sub('', text).split())


def check_locks(paper, draft=None, locks=None):
    path = state_path(paper, 'approved.json')
    if locks is None:
        locks = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    if not isinstance(locks, dict):
        raise ValueError('Invalid paragraph state')
    if draft is None:
        draft = (paper / 'draft.md').read_text(encoding='utf-8-sig')
    for title, entries in locks.items():
        _, lines = section_lines(draft, title)
        if not isinstance(entries, dict) or not entries:
            raise ValueError('Invalid paragraph state')
        # Match complete paragraphs in order. Ignore line breaks added for marker placement.
        # Previously approved disputes cannot silently vanish. Author resolutions
        # are staged and approved under the same paragraph ID.
        original_markers = [line.strip() for text in entries.values() for line in text.splitlines()
                            if re.match(r'^[ \t]*⚠️?\s*DISPUTED\b', line)]
        for marker in set(original_markers):
            if sum(line.strip() == marker for line in lines) < original_markers.count(marker):
                raise ValueError(f'Approved dispute changed: {title}')
        haystack = MARK.sub('', '\n'.join(lines))
        at = 0
        for number, text in sorted(entries.items(), key=lambda pair: int(pair[0])):
            words = wording(text)
            parts = [re.escape(word) for word in words.split()]
            # Strip only standalone inserted marker lines before comparing.
            match = re.compile(r'(?:\A|\n[ \t]*\n)\s*' + r'\s+'.join(parts) +
                               r'(?=[ \t]*(?:\n[ \t]*\n|\s*\Z))').search(haystack, at)
            if not words or not match:
                raise ValueError(f'Approved text changed or moved: {title} paragraph {number}')
            at = match.end()
    return locks


def stage(paper, title, number, first, last):
    draft = (paper / 'draft.md').read_text(encoding='utf-8-sig')
    start, lines = section_lines(draft, title)
    if not (number > 0 and start < first <= last <= start + len(lines)):
        raise ValueError('Select 1-based inclusive draft lines inside the requested section')
    text = '\n'.join(lines[first-start-1:last-start])
    if not wording(text) or any(HEADING.match(line) for line in text.splitlines()):
        raise ValueError('Expected paragraph text')
    proposal = dict(section=title.strip().casefold(), number=number, text=text, digest=approval_digest(paper))
    write_state(state_path(paper, 'shown.json'), proposal)
    return text


def approve(paper):
    shown = state_path(paper, 'shown.json')
    entry = json.loads(shown.read_text(encoding='utf-8'))
    if entry['digest'] != approval_digest(paper):
        raise ValueError('Inputs changed after display. Recheck and show the paragraph again.')
    path = state_path(paper, 'approved.json')
    locks = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    locks.setdefault(entry['section'], {})[str(entry['number'])] = entry['text']
    check_locks(paper, locks=locks)
    write_state(path, locks)
    shown.unlink()


REPORT_HEADINGS = {
    'reviewer': ('# Review', '## What is sound', '## MAJOR', '## MINOR',
                 '## To be marked DISPUTED', '## Flags dismissed', '## For the author, not the writer'),
    'verifier': ('# Citation review', '## Support problems', '## To be marked DISPUTED',
                 '## All citations', '## Checked from abstract only'),
}


def save_report(paper, role, guard, text, scope=None):
    """Reject a partial handoff or changed inputs before publishing an agent report."""
    if audit_digest(paper) != guard:
        raise ValueError('Audit inputs changed. Repeat the audit.')
    lines = {line.strip() for line in text.splitlines()}
    for heading in REPORT_HEADINGS[role]:
        if heading not in lines:
            raise ValueError('Incomplete report. Missing ' + heading)
    if not text.rstrip().endswith('<!-- smart-writer:complete -->'):
        raise ValueError('Truncated report. Request the remaining text.')
    if scope is not None:
        if role != 'verifier' or not re.fullmatch(r'[\w-]+-p[1-9]\d*-r[123]', scope):
            raise ValueError('Expected a verifier scope such as results-p1-r1')
        if 'Metadata: not checked in this run (scoped)' not in text:
            raise ValueError('Missing scoped audit disclosure')
        folder = paper / 'paragraph-reports'
        if folder.is_symlink():
            raise ValueError('Expected a local paragraph-reports folder')
        folder.mkdir(exist_ok=True)
        out = folder / (scope + '.md')
    else:
        if role == 'verifier' and ('## Metadata problems (from verify_refs.py)' not in lines
                                   or 'not checked in this run (scoped)' in text):
            raise ValueError('Expected a full citation review')
        out = paper / ('review.md' if role == 'reviewer' else 'citation-review.md')
    if out.is_symlink():
        raise ValueError('Refusing to replace a report symlink')
    if scope and out.exists():
        raise ValueError('Scoped report exists. Preserve it and use a new run identifier.')
    with tempfile.NamedTemporaryFile(dir=out.parent, delete=False) as handle:
        handle.write(text.encode('utf-8'))
    # Peer review is independent of the citation audit. Keep valid decisions
    # only if the report explicitly accepts the current paper without disputes.
    preserve = False
    if role == "reviewer" and re.search(r"(?im)^- Verdict: accept(?:$|[ .—])", text):
        section = text.split("## To be marked DISPUTED",1)[-1].split("##",1)[0].strip()
        if section.rstrip(".").lower() == "none" and re.search(r"(?m)^- MAJOR: 0\b", text):
            from review import validate
            try:
                validate((paper/"draft.md").read_bytes(), (paper/"references.bib").read_bytes(), paper)
                preserve = True
            except (ValueError, OSError, KeyError, TypeError):
                pass
    for name in (() if preserve else ('citation-review.json', 'verdicts.json')):
        previous = paper / name
        if previous.is_file():
            previous.rename(paper / f'{name}.{time.time_ns()}.bak')
    os.replace(handle.name, out)
    if out.read_bytes() != text.encode('utf-8'):
        raise ValueError('Report read-back failed')
    return out


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paper', type=Path)
    sub = parser.add_subparsers(dest='action', required=True)
    for action in ('init','guard','check','approve'):
        cmd = sub.add_parser(action)
        if action == 'check':
            cmd.add_argument('--guard')
    cmd = sub.add_parser('report')
    cmd.add_argument('role', choices=REPORT_HEADINGS)
    cmd.add_argument('--guard', required=True)
    cmd.add_argument('--scope')
    cmd = sub.add_parser('mode')
    cmd.add_argument('section')
    cmd.add_argument('--override', choices=('paragraph','section'))
    cmd.add_argument('--plan-size', type=int)
    cmd = sub.add_parser('show')
    cmd.add_argument('section')
    for field in ('number','first','last'):
        cmd.add_argument(field, type=int)
    args = parser.parse_args()
    paper = args.paper.resolve()
    try:
        if args.action == 'init':
            initialize(paper)
        elif args.action == 'report':
            print(save_report(paper, args.role, args.guard, sys.stdin.buffer.read().decode('utf-8-sig'), args.scope))
        elif args.action == 'mode':
            print(mode(args.section, (paper/'notes.md').read_text(encoding='utf-8-sig'),
                       args.override, args.plan_size))
        elif args.action == 'guard':
            print(audit_digest(paper))
        elif args.action == 'show':
            print(stage(paper, args.section, args.number, args.first, args.last))
        elif args.action == 'approve':
            approve(paper)
        else:
            if args.guard and args.guard != audit_digest(paper):
                raise ValueError('Audit inputs changed during read-only work')
            check_locks(paper)
            print('Checks passed')
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
