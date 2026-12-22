import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from workflow import initialize
from review import packet

ROOT = Path(__file__).resolve().parent


class CLITests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.paper = Path(tmp.name)/'my paper'
        initialize(self.paper)
        self.draft = self.paper/'draft.md'
        self.draft.write_text('---\ntitle: Study\n---\n\n# Results\n\nOutcome was unchanged.\n')

    def sw(self, action, *opts, status=0):
        result = subprocess.run([sys.executable,ROOT/'sw.py',action,self.paper,*opts],
                                capture_output=True,text=True)
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        return result

    def test_limits(self):
        result = self.sw('check','--limit','1',status=1)
        self.assertIn('OVER the main-text limit',result.stdout)
        for name in ('story-skeleton.md','style-report.md'):
            self.assertTrue((self.paper/name).is_file())

    @unittest.skipUnless(shutil.which('pandoc'), 'Pandoc not installed')
    def test_preview(self):
        before = self.draft.read_bytes()
        self.sw('preview')
        out = self.paper/'preview-vancouver.docx'
        with zipfile.ZipFile(out) as doc:
            xml=doc.read('word/document.xml')
            self.assertIn(b'UNVERIFIED DRAFT',xml)
            self.assertIn(b'Study',xml)
            self.assertNotIn(b'title: Study',xml)
        self.assertEqual(self.draft.read_bytes(),before)
        self.assertFalse((self.paper/'references.bib').exists())
        self.sw('preview',status=2)

    def test_missing_key(self):
        self.draft.write_text('Statement [@Missing].')
        self.sw('preview',status=1)
        self.assertFalse(list(self.paper.glob('*.docx')))

    @unittest.skipUnless(shutil.which('pandoc'), 'Pandoc not installed')
    def test_export(self):
        self.draft.write_text('# Results\n\nStatement [@K].')
        bib = self.paper/'references.bib'
        bib.write_text('@article{K,title={Fixture},author={Test, A},year={2026},journal={Example},pmid={1}}')
        self.sw('review')
        answer = packet(self.draft.read_bytes(),bib.read_bytes())
        answer.update(reviewer='fixture',coverage_checked=True)
        answer['citations'][0].update(verdict='SUPPORTS',location='abstract',reason='fixture')
        (self.paper/'verdicts.json').write_text(json.dumps(answer))
        self.sw('record')
        self.sw('word',status=2)
        (self.paper/'verify-report.json').write_text(json.dumps(
            dict(bib_sha256=answer['bib_sha256'], results=[['K','PASS']])))
        for style in ('vancouver','apa','american-medical-association','elsevier-harvard'):
            self.sw('word','--style',style)
            with zipfile.ZipFile(self.paper/f'final-{style}.docx') as doc:
                xml=doc.read('word/document.xml')
                self.assertIn(b'Fixture',xml)
                self.assertNotIn(b'[@K]',xml)
        self.sw('review')
        self.sw('record',status=2)
