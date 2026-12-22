import io
import json
import subprocess
import sys
from workflow import REPORT_HEADINGS
from pathlib import Path
import tempfile
import unittest

from handoff import samples, source_plan, abstracts


class HandoffTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.paper = Path(tmp.name)
        (self.paper/'draft.md').write_text('Private claim [@A; @B]. Second [@A].')
        (self.paper/'references.bib').write_text('@article{A,pmid={123}}\n@article{B,pmid={456}}')

    def test_sample_priority(self):
        global_dir = self.paper/'global'
        for name in ['Papers Examples','My Papers Style']:
            path = global_dir/name
            path.mkdir(parents=True)
            (path/'Global.txt').touch()
        local = self.paper/'papers examples'
        local.mkdir()
        for name in ('README.md','C.txt','a.pdf','a.md','B.md','d.md'):
            (local/name).touch()
        chosen = samples(self.paper,global_dir)
        self.assertEqual([Path(x).name for x in chosen['Papers Examples']],['a.md','B.md','C.txt'])
        self.assertEqual(chosen['My Papers Style'],[str(global_dir/'My Papers Style/Global.txt')])

    def test_scope_and_occurrences(self):
        self.assertEqual(source_plan(self.paper)['A']['occurrences'],[1,3])
        self.assertEqual(list(source_plan(self.paper,[2])),['B'])
        self.assertRaises(ValueError,source_plan,self.paper,[4])

    def test_reordered_pubmed_batch(self):
        requests = []
        def fetch(url,timeout):
            requests.append(url)
            return io.BytesIO(('<PubmedArticleSet>'+''.join(
                f'<PubmedArticle><MedlineCitation><PMID>{n}</PMID><Article><Abstract>'
                f'<AbstractText>Study <i>{n}</i></AbstractText></Abstract></Article>'
                '</MedlineCitation></PubmedArticle>' for n in [456,123,789])+'</PubmedArticleSet>').encode())
        plan = source_plan(self.paper)
        plan['fake'] = dict(pmid='33&extra=Private',doi='')
        abstracts(plan,fetch)
        self.assertEqual(len(requests),1)
        self.assertTrue(requests[0].endswith('&id=123,456'))
        self.assertNotIn('Private',requests[0])
        self.assertEqual(plan['A']['abstract'],'Study 123')
        self.assertEqual(plan['B']['abstract'],'Study 456')
        self.assertNotIn('abstract',plan['fake'])

    def test_unavailable_lookup(self):
        def fail(url,timeout):
            raise TimeoutError
        plan = source_plan(self.paper)
        abstracts(plan,fail)
        self.assertTrue(all('lookup failed' in r['retrieval'] and 'abstract' not in r for r in plan.values()))

    def test_results_revision_cli(self):
        # Synthetic author decisions and verifier output exercise the complete file handoff.
        root = Path(__file__).resolve().parent
        draft = self.paper/'draft.md'
        draft.write_text('# Results\n\nThe mean was 2.1 [@A].\n\nThe median was 1.5 [@B].\n')
        def wf(*args, stdin=None, expected=0):
            command = [sys.executable,root/'workflow.py',self.paper,*args]
            result = subprocess.run(command, input=stdin, text=True, capture_output=True)
            self.assertEqual(result.returncode, expected, result.stdout+result.stderr)
            return result.stdout.strip()
        self.assertEqual(wf('show','Results','1','3','3'), 'The mean was 2.1 [@A].')
        wf('approve')
        wf('show','Results','2','5','5')
        wf('approve')
        draft.write_text(draft.read_text().replace('1.5','1.6'))
        wf('check',expected=2)
        guard = wf('guard')
        bundle = json.loads(subprocess.check_output(
            [sys.executable,root/'handoff.py',self.paper,'sources','--ids','2']))
        self.assertEqual(list(bundle), ['B'])
        self.assertEqual(bundle['B']['occurrences'],[2])
        report = ('\n'.join(REPORT_HEADINGS['verifier']) +
                  '\nMetadata: not checked in this run (scoped)\n<!-- smart-writer:complete -->')
        args = ('report','verifier','--guard',guard,'--scope')
        wf(*args,'results-edit2',stdin=report,expected=2)
        saved = Path(wf(*args,'results-edit2-p2-r1',stdin=report))
        self.assertEqual(saved.read_text(),report)
        self.assertFalse((self.paper/'citation-review.md').exists())
        self.assertEqual(wf('show','Results','2','5','5'),'The median was 1.6 [@B].')
        wf('approve')
        self.assertEqual(wf('check'),'Checks passed')
        self.assertEqual(wf('check','--guard',wf('guard')),'Checks passed')
