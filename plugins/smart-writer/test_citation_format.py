"""Offline export regression tests. All bibliography records are synthetic."""
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


@unittest.skipUnless(shutil.which('pandoc'), 'Pandoc not installed')
class CitationFormatTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.paper = Path(tmp.name)
        (self.paper/'references.bib').write_text(
            '@article{A,title={First fixture},author={Alpha, Ann},year={2020},journal={Test}}\n'
            '@article{B,title={Second fixture},author={Beta, Bob},year={2021},journal={Test}}\n',
            encoding='utf-8')

    def export(self, text, style='apa', valid=True):
        draft = self.paper/'draft.md'
        draft.write_text(text, encoding='utf-8')
        p = subprocess.run([sys.executable, ROOT/'sw.py', 'preview', self.paper, '--style', style],
                           capture_output=True, text=True)
        self.assertEqual(draft.read_text(encoding='utf-8'), text)
        target = self.paper/f'preview-{style}.docx'
        if not valid:
            self.assertNotEqual(p.returncode, 0)
            self.assertIn('Smart Writer citation', p.stderr)
            self.assertFalse(target.exists())
            return
        self.assertEqual(p.returncode, 0, p.stderr)
        with zipfile.ZipFile(target) as z:
            tree = ET.fromstring(z.read('word/document.xml'))
        for para in tree.iter(W+'p'):
            runs = []
            for run in para.iter(W+'r'):
                b = run.find(W+'rPr/'+W+'b')
                bold = b is not None and b.get(W+'val') not in ('0','false','off')
                runs.extend((ch,bold) for t in run.iter(W+'t') for ch in (t.text or ''))
            plain = ''.join(ch for ch,_ in runs)
            if plain.startswith('Result'):
                self.assertTrue(plain.endswith('.'), plain)
                self.assertFalse(runs[-1][1])
                label = plain[len('Result'):-1].strip()
                self.assertTrue(label and not label.startswith('.') and '@' not in label, plain)
                self.assertEqual(plain, 'Result'+('' if style=='american-medical-association' else ' ')+label+'.')
                self.assertEqual(''.join(ch for ch,b in runs if b), label)
                self.seen += 1
            if 'fixture' in plain.lower():
                self.assertFalse(any(b for ch,b in runs), plain)
                self.refs += 1

    def test_all_styles(self):
        for style in ('apa','elsevier-harvard','vancouver','american-medical-association'):
            with self.subTest(style=style):
                self.seen = self.refs = 0
                self.export('Result [@A].\n\nResult **[@A; @B]**.\n\nResult. [@B]\n\nResult [@A] .\n\nResult **[@B].**\n\nResult [@B]',style)
                self.assertEqual((self.seen,self.refs),(6,2))

    def test_narrative_needs_rephrasing(self):
        self.export('@A found a result.',valid=False)

    def test_ambiguous_scope(self):
        self.export('One claim [@A], another claim [@B].',valid=False)


    def test_generated_markdown(self):
        from automatic import compose
        paper = dict(title='Example', abstract='Text.', introduction=['Text.'],
                     methods=['Text.'], discussion=['Text.'], limitations='Text.',
                     conclusion='Text.', sections=[dict(heading='Group',
                         paragraphs=[dict(pmid='1',text='Result.')])])
        draft, _ = compose(paper, {'A':dict(pmid='1')}, [dict(id=1,pmid='1',reason='Test')])
        self.assertIn('Result **[@A]**.', draft)
