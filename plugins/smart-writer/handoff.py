"""Parent-only helpers. No file writes. Only --pubmed sends validated PMIDs to NCBI."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.request import urlopen
import xml.etree.ElementTree as ET

from review import packet


def select_samples(base, name):
    folder = base / name
    if not folder.exists() and base.is_dir():
        matches = [p for p in base.iterdir() if p.name.casefold() == name.casefold()]
        if len(matches) > 1:
            raise ValueError(f'Ambiguous sample directory: {name}')
        if matches:
            folder = matches[0]
    if folder.is_symlink():
        raise ValueError(f'Linked sample folder: {folder}')
    if not folder.is_dir():
        return []
    selected = {}
    for path in sorted(folder.iterdir(), key=lambda x: (x.name.casefold(), x.name)):
        if path.is_symlink() or not path.is_file() or path.name.casefold() == 'readme.md':
            continue
        ext = path.suffix.casefold()
        if ext not in ('.md', '.txt', '.pdf'):
            continue
        key = path.stem.casefold()
        if key not in selected or selected[key].suffix.casefold() == '.pdf':
            selected[key] = path
    return [selected[key] for key in sorted(selected)[:3]]


def samples(paper, base):
    result = {}
    for name in ('Papers Examples', 'My Papers Style'):
        files = select_samples(paper,name) or select_samples(base,name)
        result[name] = [str(path) for path in files]
    return result


def source_plan(paper, ids=None):
    data = packet((paper/'draft.md').read_bytes(), (paper/'references.bib').read_bytes())
    groups = {}
    pending = set(ids or [])
    for row in data['citations']:
        if ids is not None and row['id'] not in pending:
            continue
        pending.discard(row['id'])
        source = groups.setdefault(row['key'], dict(pmid=row['pmid'], doi=row['doi'],
                                   occurrences=[], retrieval='not requested'))
        source['occurrences'].append(row['id'])
    if pending:
        raise ValueError('Unknown citation occurrence IDs: ' + str(sorted(pending)))
    return groups


def abstracts(groups, fetch=urlopen):
    """One lookup per unique PMID, irrespective of key count or response order."""
    wanted = {}
    for row in groups.values():
        pmid = row['pmid'].strip()
        if re.fullmatch(r'[1-9][0-9]{0,8}', pmid):
            wanted.setdefault(pmid, []).append(row)
            row['retrieval'] = 'no abstract returned'
        else:
            row['retrieval'] = 'no valid PMID; parent must obtain source separately'
    for start in range(0, len(wanted), 50):
        if start:
            time.sleep(0.5)
        batch = list(wanted)[start:start+50]
        url = ('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi'
               '?db=pubmed&retmode=xml&id=' + ','.join(batch))
        try:
            with fetch(url, timeout=25) as response:
                articles = ET.parse(response).getroot()
        except (OSError, ET.ParseError) as error:
            for pmid in batch:
                for row in wanted[pmid]:
                    row['retrieval'] = 'lookup failed: ' + type(error).__name__
            continue
        for article in articles.findall('./PubmedArticle'):
            pmid = article.findtext('MedlineCitation/PMID')
            if pmid not in batch:
                continue
            content = article.find('MedlineCitation/Article')
            if content is None:
                continue
            title = ''
            title_node = content.find('ArticleTitle')
            if title_node is not None:
                title = ''.join(title_node.itertext())
            blocks = [' '.join(filter(None, [node.get('Label'), ''.join(node.itertext()).strip()]))
                      for node in content.findall('Abstract/AbstractText') if ''.join(node.itertext()).strip()]
            doi = article.findtext("PubmedData/ArticleIdList/ArticleId[@IdType='doi']", '')
            for row in wanted[pmid]:
                if row['doi'] and doi and row['doi'].casefold() != doi.casefold():
                    row['retrieval'] = 'DOI mismatch; resolve identity before use'
                    continue
                if blocks:
                    row.update(retrieval='abstract only', title=title, source_doi=doi,
                               abstract='\n'.join(blocks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paper', type=Path)
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('samples')
    sources = actions.add_parser('sources')
    sources.add_argument('--ids', nargs='+', type=int)
    sources.add_argument('--pubmed', action='store_true')
    args = parser.parse_args()
    paper = args.paper.resolve()
    if not paper.is_dir():
        parser.error('Expected a paper directory')
    try:
        if args.action == 'samples':
            base = os.environ.get('SMART_WRITER_BASE_DIR') or '~/Documents/Smart Writer'
            result = samples(paper, Path(base).expanduser())
        else:
            result = source_plan(paper, args.ids)
            if args.pubmed:
                abstracts(result)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
