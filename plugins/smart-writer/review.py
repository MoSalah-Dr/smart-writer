"""Bind a separate evidence review to the exact manuscript and bibliography."""
from hashlib import sha256
import json
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'skills/citations/scripts'))
from format_refs import CITE_RE, FENCED_RE, INLINE_CODE_RE, YAML_RE, bib_keys
from verify_refs import parse_bib

OPEN = re.compile(r'⚠|\bDISPUTED\b|\b(?i:NEEDS-CITATION|NO-SOURCE|AUTHOR-INPUT|DISPUTED(?=\s*:))\b')


def packet(draft, bib):
    text = draft.decode('utf-8-sig')
    refs = bib.decode('utf-8-sig')
    keys, duplicates = bib_keys(refs)
    if duplicates:
        raise ValueError('Duplicate citation keys: ' + ', '.join(duplicates))
    fields = {k: f for k, _, f in parse_bib(refs)}
    if set(keys) != set(fields):
        raise ValueError('Inconsistent bibliography parsing')
    rows = []
    clean = INLINE_CODE_RE.sub('', FENCED_RE.sub('', YAML_RE.sub('', text, count=1)))
    for block in re.split(r'\n[ \t\r]*\n', clean):
        for m in CITE_RE.finditer(block):
            key = (m[1] or m[2]).strip()
            if key not in fields:
                raise ValueError('Missing reference: ' + key)
            f = fields[key]
            rows.append(dict(id=len(rows)+1, key=key, pmid=f.get('pmid',''),
                             doi=f.get('doi',''), context=block, offset=m.start(),
                             verdict='UNCHECKED', location='', reason=''))
    return dict(draft_sha256=sha256(draft).hexdigest(), bib_sha256=sha256(bib).hexdigest(),
                reviewer='', coverage_checked=False, citations=rows)


def read_report(path):
    if not path.is_file():
        raise ValueError('Missing ' + path.name)
    obj = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(obj, dict):
        raise ValueError('Invalid ' + path.name)
    return obj


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def validate(draft, bib, paper):
    expected = packet(draft, bib)
    if OPEN.search(draft.decode('utf-8-sig')):
        raise ValueError('Unresolved author or citation markers')
    if not expected['citations']:
        raise ValueError('No citations to verify. Use preview for uncited drafts.')
    meta = read_report(paper / 'verify-report.json')
    keys, _ = bib_keys(bib.decode('utf-8-sig'))
    if (meta.get('bib_sha256') != expected['bib_sha256'] or
            meta.get('results') != [[key, 'PASS'] for key in keys]):
        raise ValueError('Run verify on this bibliography and resolve all WARN/FAIL results')
    review = read_report(paper / 'citation-review.json')
    if any(review.get(k) != expected[k] for k in ('draft_sha256','bib_sha256')):
        raise ValueError('Review is stale. Regenerate and review the current files.')
    rows = review.get('citations')
    if not isinstance(rows, list) or len(rows) != len(expected['citations']):
        raise ValueError('Incomplete review')
    for row, original in zip(rows, expected['citations']):
        if not isinstance(row, dict) or any(row.get(k) != v for k,v in original.items()
                                             if k not in ('verdict','location','reason')):
            raise ValueError('Citation or context changed')
        if row.get('verdict') != 'SUPPORTS' or not all(filled(row.get(k)) for k in ('location','reason')):
            raise ValueError(f"Evidence missing or unsupported at citation {original['id']} ({original['key']})")
    if not filled(review.get('reviewer')) or review.get('coverage_checked') is not True:
        raise ValueError('Reviewer and coverage check required')


def record(draft, bib, paper, answer):
    """Join the verifier's decisions to immutable contexts without retyping the draft."""
    request = read_report(paper / 'review-request.json')
    if request != packet(draft, bib):
        raise ValueError('Stale request. Regenerate it and repeat the review.')
    if not isinstance(answer, dict):
        raise ValueError('Expected a verifier JSON object')
    for name in ('draft_sha256', 'bib_sha256'):
        if answer.get(name) != request[name]:
            raise ValueError('Verifier answered a different request')
    rows = answer.get('citations')
    if not isinstance(rows, list) or len(rows) != len(request['citations']):
        raise ValueError('Missing citation decisions')
    if not filled(answer.get('reviewer')) or type(answer.get('coverage_checked')) is not bool:
        raise ValueError('Missing reviewer or coverage decision')
    request.update(reviewer=answer['reviewer'], coverage_checked=answer['coverage_checked'])
    for target, row in zip(request['citations'], rows):
        if not isinstance(row, dict) or row.get('id') != target['id']:
            raise ValueError('Unexpected citation order')
        if row.get('verdict') not in ('SUPPORTS','PARTIAL','DOES NOT SUPPORT','UNCHECKED'):
            raise ValueError('Unknown verdict')
        for field in ('verdict','location','reason'):
            if not filled(row.get(field)):
                raise ValueError('Missing ' + field)
            target[field] = row[field]
    output = paper / 'citation-review.json'
    output.write_text(json.dumps(request, indent=2, ensure_ascii=False), encoding='utf-8')
    return output
