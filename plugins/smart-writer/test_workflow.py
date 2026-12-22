import tempfile
import unittest
from pathlib import Path
from workflow import initialize, stage, approve, check_locks, mode, audit_digest


class PaperTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.paper = Path(tmp.name)/'my paper'
        initialize(self.paper)
        self.draft = self.paper/'draft.md'
        self.text = '# Results\n\nFirst. Second [@A].\n\nThird.\n\n# Discussion\n\nFirst. Second [@A].'
        self.draft.write_text(self.text, encoding='utf-8')

    def test_initialize_twice(self):
        (self.paper/'notes.md').write_text('author')
        initialize(self.paper)
        self.assertEqual(self.draft.read_text(), self.text)
        self.assertEqual((self.paper/'notes.md').read_text(), 'author')

    def test_modes(self):
        notes = 'drafting: section — Methods, RESULTS'
        self.assertEqual(mode('Results', notes), 'section')
        self.assertEqual(mode('Methods', notes, 'paragraph'), 'paragraph')
        self.assertEqual(mode('abstract', notes, 'paragraph'), 'section')
        self.assertEqual(mode('Intro', notes), 'paragraph')
        self.assertEqual(mode('Intro', notes, plan_size=1), 'section')
        self.assertEqual(mode('Intro', 'drafting: section — all'), 'section')

    def test_lock(self):
        self.assertEqual(stage(self.paper,'Results',1,3,3),'First. Second [@A].')
        approve(self.paper)
        stage(self.paper,'Results',2,5,5)
        approve(self.paper)
        check_locks(self.paper, self.text.replace('First. ', 'First.\n⚠️ DISPUTED: reason\n\n'))
        for change in ['First. Third [@A].','First. Second [@B].','New. First. Second [@A].','']:
            changed = self.text.replace('First. Second [@A].',change,1)
            self.assertRaises(ValueError, check_locks, self.paper, changed)

    def test_stale(self):
        stage(self.paper,'Results',1,3,3)
        before = audit_digest(self.paper)
        (self.paper/'notes.md').write_text('edited')
        self.assertNotEqual(before,audit_digest(self.paper))
        self.assertRaises(ValueError,approve,self.paper)

    def test_author_revision(self):
        stage(self.paper,'Results',1,3,3)
        approve(self.paper)
        self.draft.write_text(self.text.replace('Second','Revised'))
        stage(self.paper,'Results',1,3,3)
        approve(self.paper)
        check_locks(self.paper)
        self.assertRaises(ValueError,stage,self.paper,'Results',1,9,9)

    def test_report_handoff(self):
        from workflow import save_report, REPORT_HEADINGS
        text = '\n'.join(REPORT_HEADINGS['reviewer']) + '\n<!-- smart-writer:complete -->'
        digest = audit_digest(self.paper)
        self.assertRaises(ValueError,save_report,self.paper,'reviewer',digest,text[:-5])
        self.assertFalse((self.paper/'review.md').exists())
        (self.paper/'citation-review.json').write_text('previous')
        self.assertRaises(ValueError,save_report,self.paper,'reviewer',digest,text)
        digest = audit_digest(self.paper)
        report = save_report(self.paper, 'reviewer', digest, text)
        self.assertEqual(report.read_text(), text)
        self.assertFalse((self.paper/'citation-review.json').exists())
        self.assertEqual(next(self.paper.glob('citation-review.json.*.bak')).read_text(),'previous')
        self.assertRaises(ValueError,save_report,self.paper,'reviewer',digest,text)

    def test_verdicts_guard(self):
        digest = audit_digest(self.paper)
        (self.paper/'verdicts.json').write_text('{}')
        self.assertNotEqual(digest, audit_digest(self.paper))

    def test_scope(self):
        from workflow import save_report, REPORT_HEADINGS
        text = '\n'.join(REPORT_HEADINGS['verifier']) + '\nMetadata: not checked in this run (scoped)\n<!-- smart-writer:complete -->'
        full = self.paper/'citation-review.md'
        full.write_text('previous full report')
        for scope in (None, '../escape-p1-r1', 'results-p1-r4', 'results-edit2', 'results-edit2-p0-r1'):
            self.assertRaises(ValueError,save_report,self.paper,'verifier',audit_digest(self.paper),text,scope)
        path = save_report(self.paper, 'verifier', audit_digest(self.paper), text, 'results-p1-r1')
        self.assertEqual(path.parent.name,'paragraph-reports')
        self.assertRaises(ValueError,save_report,self.paper,'verifier',audit_digest(self.paper),text,'results-p1-r1')
        edited = save_report(self.paper, 'verifier', audit_digest(self.paper), text, 'results-edit2-p2-r1')
        self.assertEqual(edited.name, 'results-edit2-p2-r1.md')
        self.assertEqual(path.read_text(), text)
        self.assertEqual(full.read_text(),'previous full report')

    def test_inline_dispute_rejected(self):
        stage(self.paper, 'Results', 1, 3, 3)
        approve(self.paper)
        inline = self.text.replace('First.', 'First. ⚠️ DISPUTED: check', 1)
        self.assertRaises(ValueError, check_locks, self.paper, inline)

    def test_disputed_marker_survives(self):
        text = self.text.replace('First. Second', 'First.\n⚠️ DISPUTED: evidence\nSecond', 1)
        self.draft.write_text(text, encoding='utf-8')
        stage(self.paper,'Results',1,3,5)
        approve(self.paper)
        self.assertRaises(ValueError,check_locks,self.paper,self.text)

    def test_order(self):
        stage(self.paper,'Results',1,3,3)
        approve(self.paper)
        stage(self.paper,'Results',2,5,5)
        approve(self.paper)
        self.assertRaises(ValueError,check_locks,self.paper,'# Results\n\nThird.\n\nFirst. Second [@A].')

    def test_unexpected_files(self):
        from workflow import save_report, REPORT_HEADINGS
        text = '\n'.join(REPORT_HEADINGS['reviewer']) + '\n<!-- smart-writer:complete -->'
        initial = audit_digest(self.paper)
        path = self.paper / 'unexpected.md'
        path.write_text('a')
        self.assertRaisesRegex(ValueError, 'inputs changed', save_report, self.paper, 'reviewer', initial, text)
        self.assertFalse((self.paper / 'review.md').exists())
        before = audit_digest(self.paper)
        path.write_text('b')
        self.assertNotEqual(before, audit_digest(self.paper))
        path.unlink()
        self.assertEqual(initial, audit_digest(self.paper))
        nested = self.paper/'.hidden'
        nested.mkdir()
        before = audit_digest(self.paper)
        (nested/'new.bin').write_bytes(b'test')
        self.assertNotEqual(before, audit_digest(self.paper))

    def test_guard_does_not_follow_links(self):
        try:
            (self.paper/'alias').symlink_to(self.draft)
        except OSError:
            self.skipTest('Symlinks unavailable')
        self.assertRaisesRegex(ValueError, 'linked inputs', audit_digest, self.paper)
